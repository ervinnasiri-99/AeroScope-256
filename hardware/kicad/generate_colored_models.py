"""
Generates authentic KiCad-compatible VRML 2.0 (.wrl) 3D models using
IndexedFaceSet triangle meshes (supported natively by KiCad 3D viewer,
kicad-cli pcb render, AND kicad-cli pcb export glb!) with real 5-band
blue 1% metal film resistor color codes and silver bent leads.
KiCad VRML scale: 1 VRML unit = 2.54 mm (0.1 inch).
"""

from __future__ import annotations

import math
from pathlib import Path
from typing import List, Tuple

S = 1.0 / 2.54  # mm -> KiCad VRML units


def _mesh_shape(
    pts: List[Tuple[float, float, float]],
    faces: List[Tuple[int, ...]],
    rgb: Tuple[float, float, float],
    shiny: float = 0.35,
) -> str:
    pt_str = ", ".join(f"{x*S:.4f} {y*S:.4f} {z*S:.4f}" for x, y, z in pts)
    idx_str = ", ".join(" ".join(str(i) for i in f) + " -1" for f in faces)
    return (
        "Shape {\n"
        f"  appearance Appearance {{ material Material {{ diffuseColor {rgb[0]:.3f} {rgb[1]:.3f} {rgb[2]:.3f} "
        f"specularColor 0.45 0.45 0.45 shininess {shiny:.2f} }} }}\n"
        "  geometry IndexedFaceSet {\n"
        "    solid FALSE creaseAngle 0.8\n"
        f"    coord Coordinate {{ point [ {pt_str} ] }}\n"
        f"    coordIndex [ {idx_str} ]\n"
        "  }\n"
        "}\n"
    )


def _cyl_x(x0: float, x1: float, y: float, z: float, r: float, segs: int = 20) -> Tuple[List[Tuple[float, float, float]], List[Tuple[int, ...]]]:
    """Cylinder along X axis from x0 to x1 centered at (y, z)."""
    pts: List[Tuple[float, float, float]] = []
    for k in range(segs):
        a = 2.0 * math.pi * k / segs
        cy, cz = y + r * math.cos(a), z + r * math.sin(a)
        pts.append((x0, cy, cz))
        pts.append((x1, cy, cz))
    c0, c1 = len(pts), len(pts) + 1
    pts.append((x0, y, z))
    pts.append((x1, y, z))
    faces: List[Tuple[int, ...]] = []
    for k in range(segs):
        kn = (k + 1) % segs
        a0, a1 = 2 * k, 2 * k + 1
        b0, b1 = 2 * kn, 2 * kn + 1
        faces.append((a0, b0, b1, a1))
        faces.append((c0, b0, a0))
        faces.append((c1, a1, b1))
    return pts, faces


def _cyl_z(x: float, y: float, z0: float, z1: float, r: float, segs: int = 12) -> Tuple[List[Tuple[float, float, float]], List[Tuple[int, ...]]]:
    """Vertical cylinder along Z axis from z0 to z1 centered at (x, y)."""
    pts: List[Tuple[float, float, float]] = []
    for k in range(segs):
        a = 2.0 * math.pi * k / segs
        cx, cy = x + r * math.cos(a), y + r * math.sin(a)
        pts.append((cx, cy, z0))
        pts.append((cx, cy, z1))
    c0, c1 = len(pts), len(pts) + 1
    pts.append((x, y, z0))
    pts.append((x, y, z1))
    faces: List[Tuple[int, ...]] = []
    for k in range(segs):
        kn = (k + 1) % segs
        a0, a1 = 2 * k, 2 * k + 1
        b0, b1 = 2 * kn, 2 * kn + 1
        faces.append((a0, b0, b1, a1))
        faces.append((c0, b0, a0))
        faces.append((c1, a1, b1))
    return pts, faces


def write_axial_resistor_wrl(
    out_path: Path,
    pitch_mm: float,
    body_len_mm: float,
    body_rad_mm: float,
    body_rgb: Tuple[float, float, float],
    band_rgbs: List[Tuple[float, float, float]],
) -> None:
    z_body = body_rad_mm + 0.35
    mid_x = pitch_mm / 2.0
    silver = (0.76, 0.79, 0.84)
    lead_r = 0.28

    chunks = ["#VRML V2.0 utf8\n"]
    # Silver leads (2 vertical legs + horizontal bar)
    for px in (0.0, pitch_mm):
        p, f = _cyl_z(px, 0.0, -1.6, z_body + lead_r * 0.6, lead_r)
        chunks.append(_mesh_shape(p, f, silver, 0.75))
    p, f = _cyl_x(-lead_r * 0.6, pitch_mm + lead_r * 0.6, 0.0, z_body, lead_r)
    chunks.append(_mesh_shape(p, f, silver, 0.75))

    # Shaped resistor body (center waist + slightly thicker end caps)
    x_left = mid_x - body_len_mm / 2.0
    x_right = mid_x + body_len_mm / 2.0
    cap_w = body_len_mm * 0.22
    p, f = _cyl_x(x_left, x_left + cap_w, 0.0, z_body, body_rad_mm)
    chunks.append(_mesh_shape(p, f, body_rgb, 0.35))
    p, f = _cyl_x(x_left + cap_w, x_right - cap_w, 0.0, z_body, body_rad_mm * 0.90)
    chunks.append(_mesh_shape(p, f, body_rgb, 0.35))
    p, f = _cyl_x(x_right - cap_w, x_right, 0.0, z_body, body_rad_mm)
    chunks.append(_mesh_shape(p, f, body_rgb, 0.35))

    # Real color code bands
    n = len(band_rgbs)
    band_w = body_len_mm * 0.085
    for idx, rgb in enumerate(band_rgbs):
        frac = -0.35 + (idx / max(1, n - 1)) * 0.70
        bx = mid_x + frac * body_len_mm
        br = body_rad_mm * (1.03 if abs(frac) > 0.26 else 0.94)
        p, f = _cyl_x(bx - band_w / 2.0, bx + band_w / 2.0, 0.0, z_body, br)
        chunks.append(_mesh_shape(p, f, rgb, 0.25))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("\n".join(chunks), encoding="utf-8")


def generate_all(models_dir: Path) -> None:
    BROWN = (0.45, 0.20, 0.04)
    RED = (0.86, 0.08, 0.08)
    ORANGE = (0.96, 0.44, 0.04)
    BLACK = (0.05, 0.05, 0.05)
    GOLD = (0.84, 0.68, 0.16)

    BLUE_METAL_FILM = (0.12, 0.46, 0.82)
    TAN_CARBON = (0.84, 0.70, 0.48)

    # 20k 1% Metal Film (Red-Black-Black-Red-Brown)
    write_axial_resistor_wrl(
        models_dir / "R_20k_1pct_P7.5.wrl",
        pitch_mm=7.5,
        body_len_mm=5.6,
        body_rad_mm=1.15,
        body_rgb=BLUE_METAL_FILM,
        band_rgbs=[RED, BLACK, BLACK, RED, BROWN],
    )
    # 10k 1% Metal Film (Brown-Black-Black-Red-Brown)
    write_axial_resistor_wrl(
        models_dir / "R_10k_1pct_P4.0.wrl",
        pitch_mm=4.0,
        body_len_mm=3.0,
        body_rad_mm=0.82,
        body_rgb=BLUE_METAL_FILM,
        band_rgbs=[BROWN, BLACK, BLACK, RED, BROWN],
    )
    # 330R 5% (Orange-Orange-Brown-Gold)
    write_axial_resistor_wrl(
        models_dir / "R_330R_P4.0.wrl",
        pitch_mm=4.0,
        body_len_mm=3.0,
        body_rad_mm=0.82,
        body_rgb=TAN_CARBON,
        band_rgbs=[ORANGE, ORANGE, BROWN, GOLD],
    )


if __name__ == "__main__":
    generate_all(Path(__file__).resolve().parent / "models")
    print("Triangulated IndexedFaceSet colored WRL models generated!")
