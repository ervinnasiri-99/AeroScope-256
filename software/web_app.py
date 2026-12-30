"""
AeroScope-256 — Main Application, 3D PCB Simulator & Web Server
Aksu Ucak Bakim MTAL — 10. Sinif Dijital Elektrik Atolyesi Projesi

Supports:
  - Raspberry Pi 4 real R-2R DAC hardware (/dev/gpiomem)
  - Windows standalone .exe (pywebview + offline Three.js 3D KiCad PCB)
  - Live R-2R resistor tolerance (%0.2 matched vs %1 unmatched) & 100pF RC filter stress simulation
"""

from __future__ import annotations

import atexit
import os
import sys
import tempfile
import threading
import time
from pathlib import Path
from typing import Optional, Tuple

import numpy as np
from flask import Flask, jsonify, render_template, request
from werkzeug.utils import secure_filename

from button_controller import ButtonController
from dac_bridge import DACBridge
from media_converter import VideoVectorPlayer, image_file_to_xy
from vector_engine import (
    MULTIMETER_PRESETS,
    render_3d_jet_frame,
    render_calibration_frame,
    render_text_frame,
)

UPLOAD_DIR = Path(tempfile.gettempdir()) / "aeroscope256_uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


def _resource_root() -> Path:
    base = getattr(sys, "_MEIPASS", None)
    if base:
        return Path(base)
    return Path(__file__).resolve().parent


def _build_r2r_lut(seed: int, tol_msb: float, tol_lsb: float) -> np.ndarray:
    """Exact nodal G*V=I solver for 8-bit R-2R ladder (R=10k, 2R=20k, R_gpio=40, R_load=1M)."""
    rng = np.random.default_rng(seed)
    R_vals = 10e3 * (1.0 + rng.uniform(-1, 1, 7) * np.array([tol_lsb] * 4 + [tol_msb] * 3))
    R2_vals = 20e3 * (1.0 + rng.uniform(-1, 1, 8) * np.array([tol_lsb] * 5 + [tol_msb] * 3))
    R_term = 20e3 * (1.0 + rng.uniform(-tol_lsb, tol_lsb))
    R_gpio = 40.0
    R_load = 1e6

    G = np.zeros((8, 8))
    for i in range(8):
        G[i, i] += 1.0 / (R2_vals[i] + R_gpio)
    G[0, 0] += 1.0 / R_term
    for i in range(7):
        g = 1.0 / R_vals[i]
        G[i, i] += g
        G[i + 1, i + 1] += g
        G[i, i + 1] -= g
        G[i + 1, i] -= g
    G[7, 7] += 1.0 / R_load
    Ginv = np.linalg.inv(G)
    weights = np.array([Ginv[7, i] * (3.3 / (R2_vals[i] + R_gpio)) for i in range(8)])
    codes = np.arange(256)[:, None]
    bits = (codes >> np.arange(8)) & 1
    vout = bits @ weights
    # Map back to 0..255 ADC quantization scale
    return np.clip(np.round(vout / vout[-1] * 255.0), 0, 255).astype(np.uint8)


class AeroScopeApp:
    def __init__(self) -> None:
        self.dac = DACBridge(sample_rate_hz=180_000)
        self.lock = threading.Lock()
        self.mode = "jet3d"
        self.text = "AKSU UCAK\nBAKIM MTAL\nAEROSCOPE-256"
        self.border = True
        self.playing = True
        self.jet_angle = 0.0

        # Live hardware stress simulation parameters (for PC 3D simulator)
        self.resistor_mode = "matched"  # "matched" (0.2% MSB) or "random1pct" (1% worst-case)
        self.cap_filter = False         # False (18pF probe only) or True (100pF RC filter installed)
        self._lut_matched = _build_r2r_lut(42, 0.002, 0.01)
        self._lut_unmatched = _build_r2r_lut(7, 0.028, 0.01)  # exaggerated worst-case 1% non-monotonicity

        self.cached_text_frame: Tuple[np.ndarray, np.ndarray] = render_text_frame(self.text, border=True)
        self.cached_cal_frame: Tuple[np.ndarray, np.ndarray] = render_calibration_frame()
        self.cached_image_frame: Optional[Tuple[np.ndarray, np.ndarray]] = None
        self.video_player: Optional[VideoVectorPlayer] = None
        self.static_xy = (128, 128)
        self._stop = threading.Event()

        self.buttons = ButtonController(
            on_next_mode=self.next_mode,
            on_toggle_play=self.toggle_play,
            on_calibration=lambda: self.set_mode("calibration"),
        )
        self._thread = threading.Thread(target=self._render_loop, daemon=True)
        self._thread.start()

    def _apply_analog_stress(self, xs: np.ndarray, ys: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        """Simulate real R-2R resistor nonlinearity & optional 100pF RC filter on PC."""
        if self.dac.hardware_ready:
            return xs, ys

        lut = self._lut_unmatched if self.resistor_mode == "random1pct" else self._lut_matched
        ox = lut[xs]
        oy = lut[ys]

        if self.cap_filter and len(ox) > 2:
            # First-order RC low-pass filter: R_th = 10k, C = 118pF -> tau = 1.18 us
            dt = 1.0 / max(10_000, self.dac.sample_rate_hz)
            tau = 1.18e-6
            alpha = min(1.0, dt / (tau + dt))
            fx = ox.astype(np.float32).copy()
            fy = oy.astype(np.float32).copy()
            for i in range(1, len(fx)):
                fx[i] = fx[i - 1] + alpha * (fx[i] - fx[i - 1])
                fy[i] = fy[i - 1] + alpha * (fy[i] - fy[i - 1])
            ox = np.clip(np.round(fx), 0, 255).astype(np.uint8)
            oy = np.clip(np.round(fy), 0, 255).astype(np.uint8)

        return ox, oy

    def set_mode(self, mode: str) -> None:
        with self.lock:
            if mode not in ("text", "jet3d", "calibration", "image", "video", "multimeter"):
                return
            self.mode = mode
            if mode == "multimeter":
                self.dac.set_static_dc(*self.static_xy)
            else:
                self.dac.clear_static_dc()

    def next_mode(self) -> None:
        with self.lock:
            avail = ["jet3d", "text", "calibration"]
            if self.cached_image_frame is not None:
                avail.append("image")
            if self.video_player is not None:
                avail.append("video")
            idx = avail.index(self.mode) if self.mode in avail else -1
            self.mode = avail[(idx + 1) % len(avail)]
            self.dac.clear_static_dc()

    def toggle_play(self) -> None:
        with self.lock:
            self.playing = not self.playing

    def set_text(self, text: str, border: Optional[bool] = None) -> None:
        with self.lock:
            self.text = text.strip() or "AEROSCOPE-256"
            if border is not None:
                self.border = bool(border)
            self.cached_text_frame = render_text_frame(self.text, border=self.border)
            self.mode = "text"
            self.dac.clear_static_dc()

    def set_multimeter(self, x: int, y: int) -> None:
        with self.lock:
            self.static_xy = (max(0, min(255, int(x))), max(0, min(255, int(y))))
            self.mode = "multimeter"
            self.dac.set_static_dc(*self.static_xy)

    def load_image(self, file_path: Path) -> int:
        xs, ys = image_file_to_xy(file_path, max_points=1800)
        with self.lock:
            self.cached_image_frame = (xs, ys)
            self.mode = "image"
            self.dac.clear_static_dc()
        return int(len(xs))

    def load_video(self, file_path: Path) -> None:
        player = VideoVectorPlayer(file_path, max_points=1400, target_fps=20.0)
        with self.lock:
            if self.video_player is not None:
                self.video_player.close()
            self.video_player = player
            self.mode = "video"
            self.playing = True
            self.dac.clear_static_dc()

    def _render_loop(self) -> None:
        while not self._stop.is_set():
            with self.lock:
                mode = self.mode
                playing = self.playing

            if mode == "multimeter":
                self.buttons.set_leds(active=False, ready=True)
                time.sleep(0.05)
                continue

            self.buttons.set_leds(active=True, ready=True)

            if mode == "text":
                xs, ys = self._apply_analog_stress(*self.cached_text_frame)
                self.dac.push_frame(xs, ys, repeats=2)
                if not self.dac.hardware_ready:
                    time.sleep(0.04)
            elif mode == "calibration":
                xs, ys = self._apply_analog_stress(*self.cached_cal_frame)
                self.dac.push_frame(xs, ys, repeats=2)
                if not self.dac.hardware_ready:
                    time.sleep(0.04)
            elif mode == "jet3d":
                if playing:
                    self.jet_angle = (self.jet_angle + 0.045) % (2.0 * np.pi)
                xs, ys = self._apply_analog_stress(*render_3d_jet_frame(self.jet_angle))
                self.dac.push_frame(xs, ys, repeats=2)
                if not self.dac.hardware_ready:
                    time.sleep(0.033)
            elif mode == "image":
                if self.cached_image_frame is not None:
                    xs, ys = self._apply_analog_stress(*self.cached_image_frame)
                    self.dac.push_frame(xs, ys, repeats=2)
                if not self.dac.hardware_ready:
                    time.sleep(0.04)
            elif mode == "video":
                if self.video_player is not None and playing:
                    xs, ys = self._apply_analog_stress(*self.video_player.next_frame())
                    self.dac.push_frame(xs, ys, repeats=1)
                if not self.dac.hardware_ready:
                    time.sleep(0.045)

    def shutdown(self) -> None:
        self._stop.set()
        if self.video_player is not None:
            self.video_player.close()
        self.buttons.close()
        self.dac.close()


def create_app() -> Flask:
    root = _resource_root()
    app = Flask(
        __name__,
        template_folder=str(root / "templates"),
        static_folder=str(root / "static"),
    )
    engine = AeroScopeApp()
    app.config["ENGINE"] = engine
    atexit.register(engine.shutdown)

    @app.route("/")
    def index():
        return render_template("index.html", multimeter_presets=MULTIMETER_PRESETS)

    @app.route("/api/state")
    def api_state():
        with engine.lock:
            return jsonify(
                {
                    "mode": engine.mode,
                    "text": engine.text,
                    "border": engine.border,
                    "playing": engine.playing,
                    "sample_rate_hz": engine.dac.sample_rate_hz,
                    "resistor_mode": engine.resistor_mode,
                    "cap_filter": engine.cap_filter,
                    "hardware": engine.dac.hardware_ready,
                    "buttons_enabled": engine.buttons.enabled,
                    "has_image": engine.cached_image_frame is not None,
                    "has_video": engine.video_player is not None,
                }
            )

    @app.route("/api/frame")
    def api_frame():
        d = engine.dac.get_latest_frame()
        # Add mean live X/Y voltage for 3D PCB oscilloscope probe telemetry
        xs = d["x"]
        ys = d["y"]
        d["live_vx"] = round((sum(xs) / max(1, len(xs))) / 255.0 * 3.3, 2)
        d["live_vy"] = round((sum(ys) / max(1, len(ys))) / 255.0 * 3.3, 2)
        d["mode"] = engine.mode
        d["playing"] = engine.playing
        return jsonify(d)

    @app.route("/api/mode", methods=["POST"])
    def api_mode():
        data = request.get_json(silent=True) or {}
        engine.set_mode(str(data.get("mode", "text")))
        return jsonify({"ok": True, "mode": engine.mode})

    @app.route("/api/button/<btn>", methods=["POST"])
    def api_button(btn: str):
        if btn == "SW1":
            engine.next_mode()
        elif btn == "SW2":
            engine.toggle_play()
        elif btn == "SW3":
            engine.set_mode("calibration")
        return jsonify({"ok": True, "mode": engine.mode, "playing": engine.playing})

    @app.route("/api/text", methods=["POST"])
    def api_text():
        data = request.get_json(silent=True) or {}
        engine.set_text(str(data.get("text", "")), border=data.get("border"))
        return jsonify({"ok": True, "text": engine.text, "mode": engine.mode})

    @app.route("/api/settings", methods=["POST"])
    def api_settings():
        data = request.get_json(silent=True) or {}
        if "sample_rate_hz" in data:
            engine.dac.set_sample_rate(int(data["sample_rate_hz"]))
        if "playing" in data:
            with engine.lock:
                engine.playing = bool(data["playing"])
        if "resistor_mode" in data and data["resistor_mode"] in ("matched", "random1pct"):
            with engine.lock:
                engine.resistor_mode = str(data["resistor_mode"])
        if "cap_filter" in data:
            with engine.lock:
                engine.cap_filter = bool(data["cap_filter"])
        return jsonify(
            {
                "ok": True,
                "sample_rate_hz": engine.dac.sample_rate_hz,
                "playing": engine.playing,
                "resistor_mode": engine.resistor_mode,
                "cap_filter": engine.cap_filter,
            }
        )

    @app.route("/api/multimeter", methods=["POST"])
    def api_multimeter():
        data = request.get_json(silent=True) or {}
        x = int(data.get("x", 128))
        y = int(data.get("y", 128))
        engine.set_multimeter(x, y)
        return jsonify(
            {
                "ok": True,
                "x": x,
                "y": y,
                "expected_vx": round(x / 255.0 * 3.3, 3),
                "expected_vy": round(y / 255.0 * 3.3, 3),
            }
        )

    @app.route("/api/upload", methods=["POST"])
    def api_upload():
        if "file" not in request.files:
            return jsonify({"ok": False, "error": "Dosya bulunamadi"}), 400
        f = request.files["file"]
        if not f.filename:
            return jsonify({"ok": False, "error": "Gecersiz dosya adi"}), 400
        filename = secure_filename(f.filename)
        dest = UPLOAD_DIR / filename
        f.save(dest)
        ext = dest.suffix.lower()
        try:
            if ext in (".png", ".jpg", ".jpeg", ".bmp", ".webp"):
                pts = engine.load_image(dest)
                return jsonify({"ok": True, "mode": "image", "points": pts})
            elif ext in (".mp4", ".avi", ".mov", ".mkv", ".webm"):
                engine.load_video(dest)
                return jsonify({"ok": True, "mode": "video"})
            else:
                return jsonify({"ok": False, "error": f"Desteklenmeyen uzanti: {ext}"}), 400
        except Exception as exc:
            return jsonify({"ok": False, "error": str(exc)}), 500

    return app


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "5000"))
    flask_app = create_app()
    print(f"AeroScope-256 baslatildi -> http://0.0.0.0:{port}")
    flask_app.run(host="0.0.0.0", port=port, debug=False, threaded=True)
