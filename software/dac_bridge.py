"""
AeroScope-256 — Hardware / PC Simulator DAC Bridge
Automatically uses libdac.so (/dev/gpiomem) on Raspberry Pi 4,
or falls back to a thread-safe PC simulator buffer on Windows/macOS/Linux.
"""

from __future__ import annotations

import ctypes
import os
import threading
import time
from pathlib import Path
from typing import List, Tuple

import numpy as np


class DACBridge:
    """Unified interface for both real RPi 4 R-2R hardware and PC simulator."""

    def __init__(self, sample_rate_hz: int = 180_000):
        self.sample_rate_hz = sample_rate_hz
        self.hardware_ready = False
        self._lib = None
        self._lock = threading.Lock()
        self._latest_xs: np.ndarray = np.array([128], dtype=np.uint8)
        self._latest_ys: np.ndarray = np.array([128], dtype=np.uint8)
        self._static_mode = False
        self._static_xy: Tuple[int, int] = (128, 128)
        self._fps_actual = 0.0
        self._last_frame_ts = time.perf_counter()

        self._try_load_hardware()

    def _try_load_hardware(self) -> None:
        if os.name != "posix" or not os.path.exists("/dev/gpiomem"):
            return
        so_path = Path(__file__).resolve().parent / "libdac.so"
        if not so_path.exists():
            return
        try:
            lib = ctypes.CDLL(str(so_path))
            lib.dac_init.restype = ctypes.c_int
            lib.dac_write_xy.argtypes = [ctypes.c_uint8, ctypes.c_uint8]
            lib.dac_render_frame.argtypes = [
                ctypes.POINTER(ctypes.c_uint8),
                ctypes.POINTER(ctypes.c_uint8),
                ctypes.c_int,
                ctypes.c_int,
                ctypes.c_int,
            ]
            lib.dac_render_frame.restype = ctypes.c_int
            lib.dac_request_stop.restype = None
            lib.dac_cleanup.restype = None

            if lib.dac_init() == 0:
                self._lib = lib
                self.hardware_ready = True
        except Exception:
            self.hardware_ready = False
            self._lib = None

    def set_sample_rate(self, hz: int) -> None:
        self.sample_rate_hz = max(10_000, min(1_000_000, int(hz)))

    def set_static_dc(self, x: int, y: int) -> None:
        """Hold a constant DC level on X and Y for multimeter R-2R verification."""
        x_val = max(0, min(255, int(x)))
        y_val = max(0, min(255, int(y)))
        with self._lock:
            self._static_mode = True
            self._static_xy = (x_val, y_val)
            self._latest_xs = np.array([x_val], dtype=np.uint8)
            self._latest_ys = np.array([y_val], dtype=np.uint8)
        if self.hardware_ready and self._lib is not None:
            self._lib.dac_request_stop()
            self._lib.dac_write_xy(x_val, y_val)

    def clear_static_dc(self) -> None:
        with self._lock:
            self._static_mode = False

    def push_frame(
        self,
        xs: np.ndarray,
        ys: np.ndarray,
        repeats: int = 1,
    ) -> None:
        """Send an 8-bit (0..255) XY point array to hardware + simulator cache."""
        if len(xs) == 0 or len(ys) == 0:
            return
        xs_u8 = np.clip(np.asarray(xs, dtype=np.int32), 0, 255).astype(np.uint8)
        ys_u8 = np.clip(np.asarray(ys, dtype=np.int32), 0, 255).astype(np.uint8)

        now = time.perf_counter()
        dt = max(1e-6, now - self._last_frame_ts)
        self._last_frame_ts = now
        self._fps_actual = 0.85 * self._fps_actual + 0.15 * (1.0 / dt)

        with self._lock:
            self._static_mode = False
            self._latest_xs = xs_u8
            self._latest_ys = ys_u8

        if self.hardware_ready and self._lib is not None:
            c_xs = xs_u8.ctypes.data_as(ctypes.POINTER(ctypes.c_uint8))
            c_ys = ys_u8.ctypes.data_as(ctypes.POINTER(ctypes.c_uint8))
            self._lib.dac_render_frame(
                c_xs, c_ys, len(xs_u8), int(self.sample_rate_hz), int(repeats)
            )

    def get_latest_frame(self, max_points: int = 2400) -> dict:
        """Return latest XY points for the Web UI AA TECH ADS-1022B simulator."""
        with self._lock:
            xs = self._latest_xs
            ys = self._latest_ys
            static_mode = self._static_mode
            static_xy = self._static_xy

        if len(xs) > max_points:
            idx = np.linspace(0, len(xs) - 1, max_points, dtype=np.int32)
            xs = xs[idx]
            ys = ys[idx]

        return {
            "x": xs.tolist(),
            "y": ys.tolist(),
            "count": int(len(xs)),
            "hardware": self.hardware_ready,
            "sample_rate_hz": self.sample_rate_hz,
            "fps": round(self._fps_actual, 1),
            "static_mode": static_mode,
            "static_xy": list(static_xy),
            "voltage_x": round(static_xy[0] / 255.0 * 3.3, 3) if static_mode else None,
            "voltage_y": round(static_xy[1] / 255.0 * 3.3, 3) if static_mode else None,
        }

    def close(self) -> None:
        if self.hardware_ready and self._lib is not None:
            self._lib.dac_request_stop()
            self._lib.dac_cleanup()
            self.hardware_ready = False
