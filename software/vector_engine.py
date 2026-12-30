"""
AeroScope-256 — Vector Graphics Engine
Generates crisp 8-bit (0..255) XY point streams optimized for the
AA TECH ADS-1022B Digital Storage Oscilloscope (Dots & Vectors XY modes):
  1. Single-stroke vector text (Turkish-friendly: AKSU UCAK BAKIM MTAL, etc.)
  2. Real-time 3D rotating fighter jet wireframe
  3. 5-second oscilloscope calibration pattern (square + circle + crosshair)
  4. Multimeter DC calibration presets
"""

from __future__ import annotations

import math
from typing import Dict, List, Sequence, Tuple

import numpy as np

Point = Tuple[float, float]
Stroke = List[Point]

# Single-stroke vector font on a normalized [0..1] x [0..1] glyph box (y=0 bottom, y=1 top)
FONT_STROKES: Dict[str, List[Stroke]] = {
    "A": [[(0.0, 0.0), (0.5, 1.0), (1.0, 0.0)], [(0.2, 0.35), (0.8, 0.35)]],
    "B": [[(0.0, 0.0), (0.0, 1.0), (0.7, 1.0), (0.9, 0.85), (0.9, 0.65), (0.7, 0.5), (0.0, 0.5)],
          [(0.7, 0.5), (0.95, 0.35), (0.95, 0.15), (0.7, 0.0), (0.0, 0.0)]],
    "C": [[(1.0, 0.82), (0.75, 1.0), (0.25, 1.0), (0.0, 0.78), (0.0, 0.22), (0.25, 0.0), (0.75, 0.0), (1.0, 0.18)]],
    "Ç": [[(1.0, 0.82), (0.75, 1.0), (0.25, 1.0), (0.0, 0.78), (0.0, 0.22), (0.25, 0.0), (0.75, 0.0), (1.0, 0.18)],
          [(0.5, 0.0), (0.5, -0.18), (0.35, -0.22)]],
    "D": [[(0.0, 0.0), (0.0, 1.0), (0.65, 1.0), (1.0, 0.75), (1.0, 0.25), (0.65, 0.0), (0.0, 0.0)]],
    "E": [[(1.0, 1.0), (0.0, 1.0), (0.0, 0.0), (1.0, 0.0)], [(0.0, 0.5), (0.75, 0.5)]],
    "F": [[(1.0, 1.0), (0.0, 1.0), (0.0, 0.0)], [(0.0, 0.52), (0.75, 0.52)]],
    "G": [[(1.0, 0.82), (0.75, 1.0), (0.25, 1.0), (0.0, 0.75), (0.0, 0.25), (0.25, 0.0), (0.8, 0.0), (1.0, 0.25), (1.0, 0.48), (0.55, 0.48)]],
    "Ğ": [[(1.0, 0.82), (0.75, 1.0), (0.25, 1.0), (0.0, 0.75), (0.0, 0.25), (0.25, 0.0), (0.8, 0.0), (1.0, 0.25), (1.0, 0.48), (0.55, 0.48)],
          [(0.3, 1.18), (0.5, 1.1), (0.7, 1.18)]],
    "H": [[(0.0, 0.0), (0.0, 1.0)], [(1.0, 0.0), (1.0, 1.0)], [(0.0, 0.5), (1.0, 0.5)]],
    "I": [[(0.25, 1.0), (0.75, 1.0)], [(0.5, 1.0), (0.5, 0.0)], [(0.25, 0.0), (0.75, 0.0)]],
    "İ": [[(0.25, 1.0), (0.75, 1.0)], [(0.5, 1.0), (0.5, 0.0)], [(0.25, 0.0), (0.75, 0.0)], [(0.5, 1.16), (0.5, 1.24)]],
    "J": [[(0.2, 1.0), (0.9, 1.0)], [(0.65, 1.0), (0.65, 0.2), (0.4, 0.0), (0.15, 0.0), (0.0, 0.2)]],
    "K": [[(0.0, 0.0), (0.0, 1.0)], [(1.0, 1.0), (0.0, 0.48), (1.0, 0.0)]],
    "L": [[(0.0, 1.0), (0.0, 0.0), (1.0, 0.0)]],
    "M": [[(0.0, 0.0), (0.0, 1.0), (0.5, 0.45), (1.0, 1.0), (1.0, 0.0)]],
    "N": [[(0.0, 0.0), (0.0, 1.0), (1.0, 0.0), (1.0, 1.0)]],
    "O": [[(0.25, 1.0), (0.75, 1.0), (1.0, 0.78), (1.0, 0.22), (0.75, 0.0), (0.25, 0.0), (0.0, 0.22), (0.0, 0.78), (0.25, 1.0)]],
    "Ö": [[(0.25, 1.0), (0.75, 1.0), (1.0, 0.78), (1.0, 0.22), (0.75, 0.0), (0.25, 0.0), (0.0, 0.22), (0.0, 0.78), (0.25, 1.0)],
          [(0.3, 1.16), (0.3, 1.24)], [(0.7, 1.16), (0.7, 1.24)]],
    "P": [[(0.0, 0.0), (0.0, 1.0), (0.75, 1.0), (1.0, 0.82), (1.0, 0.62), (0.75, 0.48), (0.0, 0.48)]],
    "Q": [[(0.25, 1.0), (0.75, 1.0), (1.0, 0.78), (1.0, 0.22), (0.75, 0.0), (0.25, 0.0), (0.0, 0.22), (0.0, 0.78), (0.25, 1.0)],
          [(0.6, 0.3), (1.0, -0.05)]],
    "R": [[(0.0, 0.0), (0.0, 1.0), (0.75, 1.0), (1.0, 0.82), (1.0, 0.62), (0.75, 0.48), (0.0, 0.48)],
          [(0.55, 0.48), (1.0, 0.0)]],
    "S": [[(1.0, 0.85), (0.75, 1.0), (0.25, 1.0), (0.0, 0.82), (0.0, 0.65), (0.25, 0.52), (0.75, 0.48), (1.0, 0.32), (1.0, 0.15), (0.75, 0.0), (0.25, 0.0), (0.0, 0.15)]],
    "Ş": [[(1.0, 0.85), (0.75, 1.0), (0.25, 1.0), (0.0, 0.82), (0.0, 0.65), (0.25, 0.52), (0.75, 0.48), (1.0, 0.32), (1.0, 0.15), (0.75, 0.0), (0.25, 0.0), (0.0, 0.15)],
          [(0.5, 0.0), (0.5, -0.18), (0.35, -0.22)]],
    "T": [[(0.0, 1.0), (1.0, 1.0)], [(0.5, 1.0), (0.5, 0.0)]],
    "U": [[(0.0, 1.0), (0.0, 0.22), (0.25, 0.0), (0.75, 0.0), (1.0, 0.22), (1.0, 1.0)]],
    "Ü": [[(0.0, 1.0), (0.0, 0.22), (0.25, 0.0), (0.75, 0.0), (1.0, 0.22), (1.0, 1.0)],
          [(0.3, 1.16), (0.3, 1.24)], [(0.7, 1.16), (0.7, 1.24)]],
    "V": [[(0.0, 1.0), (0.5, 0.0), (1.0, 1.0)]],
    "W": [[(0.0, 1.0), (0.2, 0.0), (0.5, 0.55), (0.8, 0.0), (1.0, 1.0)]],
    "X": [[(0.0, 1.0), (1.0, 0.0)], [(0.0, 0.0), (1.0, 1.0)]],
    "Y": [[(0.0, 1.0), (0.5, 0.5), (1.0, 1.0)], [(0.5, 0.5), (0.5, 0.0)]],
    "Z": [[(0.0, 1.0), (1.0, 1.0), (0.0, 0.0), (1.0, 0.0)]],
    "0": [[(0.25, 1.0), (0.75, 1.0), (1.0, 0.78), (1.0, 0.22), (0.75, 0.0), (0.25, 0.0), (0.0, 0.22), (0.0, 0.78), (0.25, 1.0)],
          [(0.15, 0.2), (0.85, 0.8)]],
    "1": [[(0.25, 0.78), (0.55, 1.0), (0.55, 0.0)], [(0.25, 0.0), (0.85, 0.0)]],
    "2": [[(0.0, 0.78), (0.25, 1.0), (0.75, 1.0), (1.0, 0.78), (1.0, 0.58), (0.0, 0.0), (1.0, 0.0)]],
    "3": [[(0.0, 0.85), (0.25, 1.0), (0.75, 1.0), (1.0, 0.8), (1.0, 0.62), (0.7, 0.5), (0.35, 0.5)],
          [(0.7, 0.5), (1.0, 0.35), (1.0, 0.18), (0.75, 0.0), (0.25, 0.0), (0.0, 0.15)]],
    "4": [[(0.75, 0.0), (0.75, 1.0), (0.0, 0.32), (1.0, 0.32)]],
    "5": [[(1.0, 1.0), (0.05, 1.0), (0.05, 0.55), (0.75, 0.55), (1.0, 0.38), (1.0, 0.18), (0.75, 0.0), (0.2, 0.0), (0.0, 0.15)]],
    "6": [[(0.9, 0.88), (0.65, 1.0), (0.25, 1.0), (0.0, 0.72), (0.0, 0.2), (0.25, 0.0), (0.75, 0.0), (1.0, 0.22), (1.0, 0.42), (0.75, 0.55), (0.0, 0.55)]],
    "7": [[(0.0, 1.0), (1.0, 1.0), (0.35, 0.0)]],
    "8": [[(0.25, 0.5), (0.0, 0.68), (0.0, 0.84), (0.25, 1.0), (0.75, 1.0), (1.0, 0.84), (1.0, 0.68), (0.75, 0.5), (0.25, 0.5),
           (0.0, 0.34), (0.0, 0.16), (0.25, 0.0), (0.75, 0.0), (1.0, 0.16), (1.0, 0.34), (0.75, 0.5)]],
    "9": [[(1.0, 0.45), (0.25, 0.45), (0.0, 0.62), (0.0, 0.82), (0.25, 1.0), (0.75, 1.0), (1.0, 0.8), (1.0, 0.2), (0.7, 0.0), (0.15, 0.0)]],
    "-": [[(0.15, 0.5), (0.85, 0.5)]],
    ":": [[(0.5, 0.7), (0.5, 0.78)], [(0.5, 0.22), (0.5, 0.3)]],
    ".": [[(0.45, 0.05), (0.55, 0.05)]],
    "!": [[(0.5, 1.0), (0.5, 0.28)], [(0.5, 0.08), (0.5, 0.0)]],
    "/": [[(0.1, 0.0), (0.9, 1.0)]],
    " ": [],
}


def sample_strokes(
    strokes: Sequence[Stroke],
    step_px: float = 2.0,
) -> Tuple[np.ndarray, np.ndarray]:
    """Interpolate a list of 2D strokes in [0..255] into dense XY uint8 arrays."""
    xs: List[float] = []
    ys: List[float] = []

    for stroke in strokes:
        if len(stroke) == 0:
            continue
        if len(stroke) == 1:
            xs.append(stroke[0][0])
            ys.append(stroke[0][1])
            continue
        for i in range(len(stroke) - 1):
            x0, y0 = stroke[i]
            x1, y1 = stroke[i + 1]
            dist = math.hypot(x1 - x0, y1 - y0)
            n = max(2, int(math.ceil(dist / max(0.5, step_px))) + 1)
            for k in range(n):
                t = k / (n - 1)
                xs.append(x0 + (x1 - x0) * t)
                ys.append(y0 + (y1 - y0) * t)

    if not xs:
        return np.array([128], dtype=np.uint8), np.array([128], dtype=np.uint8)

    return (
        np.clip(np.round(xs), 0, 255).astype(np.uint8),
        np.clip(np.round(ys), 0, 255).astype(np.uint8),
    )


def _upper_tr(text: str) -> str:
    """Turkish-aware uppercase conversion."""
    mapping = str.maketrans({"i": "İ", "ı": "I", "ğ": "Ğ", "ü": "Ü", "ş": "Ş", "ö": "Ö", "ç": "Ç"})
    return text.translate(mapping).upper()


def render_text_frame(
    text: str,
    step_px: float = 2.2,
    border: bool = True,
) -> Tuple[np.ndarray, np.ndarray]:
    """Render multi-line text centered on the 256x256 oscilloscope screen."""
    lines = [_upper_tr(line.strip()) for line in text.splitlines() if line.strip()]
    if not lines:
        lines = ["AKSU UCAK", "BAKIM MTAL", "AEROSCOPE-256"]

    strokes: List[Stroke] = []
    if border:
        strokes.append([(8, 8), (247, 8), (247, 247), (8, 247), (8, 8)])

    margin_x = 22.0
    margin_y = 28.0
    avail_w = 255.0 - 2 * margin_x
    avail_h = 255.0 - 2 * margin_y

    max_chars = max(len(line) for line in lines)
    n_lines = len(lines)

    # Calculate glyph size to fit both horizontally and vertically
    char_w = min(avail_w / max(1.0, max_chars * 1.28 - 0.28), 32.0)
    char_h = min(avail_h / max(1.0, n_lines * 1.65 - 0.45), char_w * 1.45)
    char_w = min(char_w, char_h / 1.25)

    line_pitch = char_h * 1.65
    total_h = (n_lines - 1) * line_pitch + char_h
    top_y = 127.5 + total_h / 2.0 - char_h

    for line_idx, line in enumerate(lines):
        y_base = top_y - line_idx * line_pitch
        line_w = max(0.0, len(line) * char_w * 1.28 - char_w * 0.28)
        x_start = 127.5 - line_w / 2.0

        for ch_idx, ch in enumerate(line):
            glyph = FONT_STROKES.get(ch, FONT_STROKES[" "])
            x_off = x_start + ch_idx * char_w * 1.28
            for stroke in glyph:
                strokes.append([(x_off + px * char_w, y_base + py * char_h) for px, py in stroke])

    return sample_strokes(strokes, step_px=step_px)


# 3D Fighter Jet / Aircraft Wireframe (vertices in [-1..1] model space)
JET_VERTICES = np.array(
    [
        [0.00, 0.00, 1.35],   # 0: Nose cone tip
        [0.00, 0.14, 0.60],   # 1: Canopy front
        [0.00, 0.24, 0.15],   # 2: Canopy top
        [0.00, 0.14, -0.35],  # 3: Spine mid
        [0.00, 0.10, -1.15],  # 4: Tail cone top
        [0.00, -0.10, -1.15], # 5: Tail cone bottom
        [-0.22, 0.00, 0.45],  # 6: Left intake
        [0.22, 0.00, 0.45],   # 7: Right intake
        [-0.26, 0.00, -0.85], # 8: Left rear fuselage
        [0.26, 0.00, -0.85],  # 9: Right rear fuselage
        [-1.18, -0.04, -0.45],# 10: Left wingtip front
        [-1.10, -0.04, -0.78],# 11: Left wingtip rear
        [1.18, -0.04, -0.45], # 12: Right wingtip front
        [1.10, -0.04, -0.78], # 13: Right wingtip rear
        [-0.58, -0.02, -1.12],# 14: Left horizontal stabilizer tip
        [0.58, -0.02, -1.12], # 15: Right horizontal stabilizer tip
        [-0.20, 0.52, -1.10], # 16: Left vertical tail fin tip
        [0.20, 0.52, -1.10],  # 17: Right vertical tail fin tip
    ],
    dtype=np.float64,
)

JET_EDGES: List[Tuple[int, int]] = [
    # Nose & Spine
    (0, 1), (1, 2), (2, 3), (3, 4), (4, 5),
    (0, 6), (0, 7), (6, 8), (7, 9), (8, 5), (9, 5), (8, 4), (9, 4),
    (6, 1), (7, 1), (6, 2), (7, 2),
    # Main Swept Wings
    (6, 10), (10, 11), (11, 8),
    (7, 12), (12, 13), (13, 9),
    # Horizontal Stabilizers
    (8, 14), (14, 5),
    (9, 15), (15, 5),
    # Twin Vertical Tail Fins
    (8, 16), (16, 4),
    (9, 17), (17, 4),
]


def render_3d_jet_frame(
    angle_y: float,
    angle_x: float = 0.38,
    angle_z: float = 0.12,
    step_px: float = 2.5,
) -> Tuple[np.ndarray, np.ndarray]:
    """Project the 3D fighter jet wireframe onto 256x256 XY coordinates."""
    cy, sy = math.cos(angle_y), math.sin(angle_y)
    cx, sx = math.cos(angle_x), math.sin(angle_x)
    cz, sz = math.cos(angle_z), math.sin(angle_z)

    ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    rx = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
    rz = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])

    rotated = JET_VERTICES @ (ry @ rx @ rz).T
    cam_dist = 3.4
    scale = 215.0

    projected: List[Point] = []
    for vx, vy, vz in rotated:
        factor = scale / max(0.8, cam_dist - vz)
        px = 127.5 + vx * factor
        py = 127.5 + vy * factor
        projected.append((px, py))

    strokes: List[Stroke] = [[projected[a], projected[b]] for a, b in JET_EDGES]
    return sample_strokes(strokes, step_px=step_px)


def render_calibration_frame(step_px: float = 2.0) -> Tuple[np.ndarray, np.ndarray]:
    """5-second AA TECH ADS-1022B alignment pattern: square + inscribed circle + crosshair."""
    strokes: List[Stroke] = [
        # Outer square
        [(16, 16), (239, 16), (239, 239), (16, 239), (16, 16)],
        # Center crosshair
        [(16, 128), (239, 128)],
        [(128, 16), (128, 239)],
        # Inner diamond
        [(128, 48), (208, 128), (128, 208), (48, 128), (128, 48)],
    ]
    # Inscribed circle (radius 111)
    circle: Stroke = []
    n_pts = 96
    for i in range(n_pts + 1):
        theta = 2.0 * math.pi * i / n_pts
        circle.append((127.5 + 111.0 * math.cos(theta), 127.5 + 111.0 * math.sin(theta)))
    strokes.append(circle)

    return sample_strokes(strokes, step_px=step_px)


MULTIMETER_PRESETS = [
    {"label": "0% (0.00 V)", "x": 0, "y": 0, "expected_v": 0.00},
    {"label": "25% (0.83 V)", "x": 64, "y": 64, "expected_v": 0.83},
    {"label": "50% (1.66 V)", "x": 128, "y": 128, "expected_v": 1.66},
    {"label": "75% (2.48 V)", "x": 192, "y": 192, "expected_v": 2.48},
    {"label": "100% (3.30 V)", "x": 255, "y": 255, "expected_v": 3.30},
]
