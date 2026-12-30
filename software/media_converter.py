"""
AeroScope-256 — Image & Video to Oscilloscope XY Converter
Converts PNG/JPG images and MP4 videos into crisp 8-bit (0..255) XY point streams
optimized for the AA TECH ADS-1022B in X-Y Dots/Vectors mode.
Uses OpenCV if installed, with a pure Pillow+NumPy Sobel fallback for images.
"""

from __future__ import annotations

from pathlib import Path
from typing import List, Optional, Tuple

import numpy as np

try:
    import cv2  # type: ignore

    HAS_CV2 = True
except Exception:
    cv2 = None
    HAS_CV2 = False

try:
    from PIL import Image

    HAS_PIL = True
except Exception:
    Image = None
    HAS_PIL = False


def _fit_to_scope(xs: np.ndarray, ys: np.ndarray, w: int, h: int, margin: int = 12) -> Tuple[np.ndarray, np.ndarray]:
    """Scale image pixel coords (y-down) into oscilloscope 0..255 coords (y-up)."""
    if len(xs) == 0:
        return np.array([128], dtype=np.uint8), np.array([128], dtype=np.uint8)

    span = 255.0 - 2.0 * margin
    scale = span / max(1.0, float(max(w, h)))
    ox = 127.5 - (w * scale) / 2.0
    oy = 127.5 - (h * scale) / 2.0

    sx = ox + xs.astype(np.float64) * scale
    sy = oy + (h - 1 - ys.astype(np.float64)) * scale  # flip Y for oscilloscope
    return (
        np.clip(np.round(sx), 0, 255).astype(np.uint8),
        np.clip(np.round(sy), 0, 255).astype(np.uint8),
    )


def _downsample_xy(xs: np.ndarray, ys: np.ndarray, max_points: int) -> Tuple[np.ndarray, np.ndarray]:
    if len(xs) <= max_points:
        return xs, ys
    idx = np.linspace(0, len(xs) - 1, max_points, dtype=np.int32)
    return xs[idx], ys[idx]


def frame_gray_to_xy(
    gray: np.ndarray,
    max_points: int = 1800,
    canny_low: int = 60,
    canny_high: int = 150,
) -> Tuple[np.ndarray, np.ndarray]:
    """Convert a 2D uint8 grayscale image to an ordered 0..255 XY point stream."""
    h, w = gray.shape[:2]

    if HAS_CV2:
        blur = cv2.GaussianBlur(gray, (3, 3), 0)
        edges = cv2.Canny(blur, canny_low, canny_high)
        contours, _ = cv2.findContours(edges, cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE)

        # Sort contours by nearest endpoint to minimize jump lines in Vector mode
        ordered_x: List[np.ndarray] = []
        ordered_y: List[np.ndarray] = []
        remaining = [c.reshape(-1, 2) for c in contours if len(c) >= 4]

        cur = np.array([w / 2.0, h / 2.0])
        while remaining:
            best_i = 0
            best_d = float("inf")
            for idx, pts in enumerate(remaining):
                d = float(np.hypot(pts[0, 0] - cur[0], pts[0, 1] - cur[1]))
                if d < best_d:
                    best_d = d
                    best_i = idx
            pts = remaining.pop(best_i)
            ordered_x.append(pts[:, 0])
            ordered_y.append(pts[:, 1])
            cur = pts[-1]

        if not ordered_x:
            return np.array([128], dtype=np.uint8), np.array([128], dtype=np.uint8)

        xs = np.concatenate(ordered_x)
        ys = np.concatenate(ordered_y)
    else:
        # Pure NumPy Sobel edge fallback (works even without OpenCV!)
        g = gray.astype(np.float32)
        gx = np.abs(g[:, 2:] - g[:, :-2])
        gy = np.abs(g[2:, :] - g[:-2, :])
        mag = np.hypot(gx[1:-1, :], gy[:, 1:-1])
        thresh = max(25.0, float(np.percentile(mag, 90)))
        ey, ex = np.where(mag >= thresh)
        if len(ex) == 0:
            return np.array([128], dtype=np.uint8), np.array([128], dtype=np.uint8)
        xs = ex + 1
        ys = ey + 1

    sx, sy = _fit_to_scope(xs, ys, w, h)
    return _downsample_xy(sx, sy, max_points=max_points)


def image_file_to_xy(path: str | Path, max_points: int = 1800) -> Tuple[np.ndarray, np.ndarray]:
    """Load PNG/JPG/BMP image and convert to 256x256 XY points."""
    p = Path(path)
    if HAS_CV2:
        img = cv2.imread(str(p), cv2.IMREAD_GRAYSCALE)
        if img is None:
            raise ValueError(f"Gorsel okunamadi: {p}")
        scale = min(1.0, 320.0 / max(img.shape[:2]))
        if scale < 1.0:
            img = cv2.resize(img, (int(img.shape[1] * scale), int(img.shape[0] * scale)))
        return frame_gray_to_xy(img, max_points=max_points)

    if HAS_PIL:
        im = Image.open(p).convert("L")
        im.thumbnail((320, 320))
        return frame_gray_to_xy(np.asarray(im, dtype=np.uint8), max_points=max_points)

    raise RuntimeError("Gorsel donusturmek icin opencv-python veya Pillow gerekli.")


class VideoVectorPlayer:
    """Streams MP4/AVI video frames as XY oscilloscope vectors."""

    def __init__(self, path: str | Path, max_points: int = 1400, target_fps: float = 20.0):
        if not HAS_CV2:
            raise RuntimeError("Video oynatmak icin opencv-python kurulu olmali.")
        self.path = str(path)
        self.max_points = max_points
        self.target_fps = target_fps
        self.cap: Optional[cv2.VideoCapture] = cv2.VideoCapture(self.path)
        if not self.cap.isOpened():
            raise ValueError(f"Video acilamadi: {self.path}")
        src_fps = self.cap.get(cv2.CAP_PROP_FPS) or 25.0
        self.frame_skip = max(1, int(round(src_fps / target_fps)))

    def next_frame(self) -> Tuple[np.ndarray, np.ndarray]:
        if self.cap is None:
            return np.array([128], dtype=np.uint8), np.array([128], dtype=np.uint8)

        ret, frame = False, None
        for _ in range(self.frame_skip):
            ret, frame = self.cap.read()
            if not ret:
                self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                ret, frame = self.cap.read()
                break

        if not ret or frame is None:
            return np.array([128], dtype=np.uint8), np.array([128], dtype=np.uint8)

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        scale = min(1.0, 240.0 / max(gray.shape[:2]))
        if scale < 1.0:
            gray = cv2.resize(gray, (int(gray.shape[1] * scale), int(gray.shape[0] * scale)))
        return frame_gray_to_xy(gray, max_points=self.max_points)

    def close(self) -> None:
        if self.cap is not None:
            self.cap.release()
            self.cap = None
