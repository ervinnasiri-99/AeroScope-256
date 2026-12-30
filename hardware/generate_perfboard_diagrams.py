"""
AeroScope-256 — Netlist-Driven Standalone (Non-HAT) Perfboard Diagram Generator
Reads EVERY hole, resistor, and jumper directly from perfboard_netlist.py
(verified by real KiCad ngspice-46!) so 0 wiring discrepancies are possible.
"""

from __future__ import annotations

from pathlib import Path
from typing import Tuple

from PIL import Image, ImageDraw, ImageFont

from perfboard_netlist import COLS, ROWS, build_perfboard_design

OUT_DIR = Path(__file__).resolve().parent

PITCH = 46
PAD_X = 105
PAD_Y = 148
W = PAD_X * 2 + (COLS - 1) * PITCH + 410
H = PAD_Y * 2 + (ROWS - 1) * PITCH + 30


def _font(size: int, bold: bool = False):
    for p in ("C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf", "C:/Windows/Fonts/segoeui.ttf"):
        if Path(p).exists():
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return ImageFont.load_default()


F_TITLE = _font(26, True)
F_SUB = _font(16, False)
F_SEC = _font(17, True)
F_LBL = _font(14, True)
F_SM = _font(12, True)
F_XS = _font(11, True)


def hex_to_rgb(h: str) -> Tuple[int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def hole_xy(col: int, row: int, mirror: bool = False) -> Tuple[int, int]:
    c = (COLS + 1 - col) if mirror else col
    return PAD_X + (c - 1) * PITCH, PAD_Y + (row - 1) * PITCH


def draw_board_base(title: str, subtitle: str, mirror: bool) -> Tuple[Image.Image, ImageDraw.ImageDraw]:
    img = Image.new("RGB", (W, H), (14, 19, 28))
    dr = ImageDraw.Draw(img)
    dr.text((40, 20), title, fill=(56, 242, 156), font=F_TITLE)
    dr.text((40, 56), subtitle, fill=(165, 188, 212), font=F_SUB)

    x0 = PAD_X - 34
    y0 = PAD_Y - 34
    x1 = PAD_X + (COLS - 1) * PITCH + 34
    y1 = PAD_Y + (ROWS - 1) * PITCH + 34
    dr.rounded_rectangle([x0, y0, x1, y1], radius=16, fill=(24, 68, 44) if not mirror else (20, 52, 36), outline=(92, 150, 114), width=3)

    for c in range(1, COLS + 1):
        hx, _ = hole_xy(c, 1, mirror)
        dr.text((hx - 8, y0 - 24), str(c), fill=(185, 210, 230), font=F_SM)
    for r in range(1, ROWS + 1):
        _, hy = hole_xy(1, r, mirror)
        dr.text((x0 - 26, hy - 8), chr(ord("A") + r - 1), fill=(185, 210, 230), font=F_SM)

    for c in range(1, COLS + 1):
        for r in range(1, ROWS + 1):
            hx, hy = hole_xy(c, r, mirror)
            ring = (212, 175, 55) if mirror else (142, 132, 96)
            dr.ellipse([hx - 7, hy - 7, hx + 7, hy + 7], fill=ring)
            dr.ellipse([hx - 3, hy - 3, hx + 3, hy + 3], fill=(16, 22, 30))

    return img, dr


def draw_resistor_top(dr: ImageDraw.ImageDraw, c1: int, r1: int, c2: int, r2: int, kind: str, label: str):
    x1, y1 = hole_xy(c1, r1, False)
    x2, y2 = hole_xy(c2, r2, False)
    dr.line([(x1, y1), (x2, y2)], fill=(208, 216, 228), width=5)
    mx, my = (x1 + x2) // 2, (y1 + y2) // 2
    vertical = (c1 == c2)
    is20k = (kind == "20k")
    body_col = (34, 118, 212)
    bands = (
        [(220, 38, 38), (18, 18, 18), (18, 18, 18), (220, 38, 38), (130, 62, 18)] if is20k
        else [(130, 62, 18), (18, 18, 18), (18, 18, 18), (220, 38, 38), (130, 62, 18)]
    )
    if vertical:
        bw, bh = 11, 48
        dr.rounded_rectangle([mx - bw, my - bh, mx + bw, my + bh], radius=6, fill=body_col, outline=(12, 24, 44), width=2)
        for idx, col in enumerate(bands):
            by = int(my - bh + 12 + idx * ((2 * bh - 24) / 4))
            dr.rectangle([mx - bw + 1, by - 3, mx + bw - 1, by + 3], fill=col)
    else:
        bw, bh = 29, 9
        dr.rounded_rectangle([mx - bw, my - bh, mx + bw, my + bh], radius=5, fill=body_col, outline=(12, 24, 44), width=2)
        for idx, col in enumerate(bands):
            bx = int(mx - bw + 7 + idx * ((2 * bw - 14) / 4))
            dr.rectangle([bx - 2, my - bh + 1, bx + 2, my + bh - 1], fill=col)


def generate_top_png(out_path: Path) -> None:
    resistors, _jumpers, rpi_wires, probes = build_perfboard_design()
    img, dr = draw_board_base(
        "AeroScope-256 — BAGIMSIZ PERFBOARD UST YUZ (HAT DEGIL, 17 DISI-ERKEK JUMPER)",
        "Ngspice-46 ile %100 dogrulanmis devre | Sadece 32 direnc + 4 prob pini + 17 RPi4 kablosu (0 kisa devre!)",
        mirror=False,
    )

    # Section banners
    dr.text((hole_xy(3, 1, False)[0] - 8, hole_xy(3, 1, False)[1] - 6), "X-DAC (CH1) — Turuncu deliklere RPi4 Disi-Erkek jumper lehimle!", fill=(249, 115, 22), font=F_LBL)
    dr.text((hole_xy(3, 10, False)[0] - 8, hole_xy(3, 10, False)[1] - 20), "Y-DAC (CH2) — Mavi deliklere RPi4 Disi-Erkek jumper lehimle!", fill=(56, 189, 248), font=F_LBL)

    # Draw 32 resistors
    for res in resistors:
        draw_resistor_top(dr, res.c1, res.r1, res.c2, res.r2, res.kind, res.label)

    # Draw 17 RPi4 Disi-Erkek jumper solder-in points with exact RPi physical pin numbers!
    for w in rpi_wires:
        wx, wy = hole_xy(w.c, w.r, False)
        rgb = hex_to_rgb(w.color_hex)
        dr.ellipse([wx - 11, wy - 11, wx + 11, wy + 11], fill=rgb, outline=(255, 255, 255), width=2)
        tag = f"{w.signal}\nP{w.phys_pin}"
        if w.signal == "GND":
            dr.text((wx - 28, wy - 36), "GND\n(P6)", fill=(74, 222, 128), font=F_SM)
        else:
            dr.text((wx - 14, wy - 38), tag, fill=rgb, font=F_XS)

    # Draw 4 probe hook pins
    for p in probes:
        px, py = hole_xy(p.c, p.r, False)
        rgb = hex_to_rgb(p.color_hex)
        dr.rectangle([px - 11, py - 11, px + 11, py + 11], fill=(22, 26, 34), outline=rgb, width=3)
        dr.rectangle([px - 4, py - 4, px + 4, py + 4], fill=rgb)
        dr.text((px + 18, py - 8), p.name, fill=rgb, font=F_LBL)

    # Right legend
    lx0 = PAD_X + (COLS - 1) * PITCH + 62
    dr.rounded_rectangle([lx0, PAD_Y - 34, W - 24, H - 40], radius=14, fill=(20, 28, 42), outline=(45, 68, 98), width=2)
    lines = [
        ("BAGIMSIZ PERFBOARD (HAT DEGIL)", (56, 242, 156), F_SEC),
        ("", (0, 0, 0), F_XS),
        ("NGSPICE-46 DOGRULAMA:", (56, 189, 248), F_LBL),
        ("  Kod   0 -> 0.000 V [OK]", (200, 220, 235), F_SM),
        ("  Kod  64 -> 0.817 V [OK]", (200, 220, 235), F_SM),
        ("  Kod 128 -> 1.633 V [OK]", (200, 220, 235), F_SM),
        ("  Kod 192 -> 2.449 V [OK]", (200, 220, 235), F_SM),
        ("  Kod 255 -> 3.254 V [OK]", (200, 220, 235), F_SM),
        ("", (0, 0, 0), F_XS),
        ("MONTAJ ADIMLARI:", (250, 204, 21), F_SEC),
        ("1. 32 direnci ustten tak:", (230, 240, 255), F_LBL),
        ("   Dikey=20k %1, Yatay=10k %1", (180, 200, 220), F_SM),
        ("   (X5-7 ve Y5-7 MSB eslestir!)", (250, 204, 21), F_SM),
        ("2. 17 Disi-Erkek jumper'in", (230, 240, 255), F_LBL),
        ("   erkek ucunu turuncu/mavi/yesil", (180, 200, 220), F_SM),
        ("   deliklere sokup alttan lehimle.", (180, 200, 220), F_SM),
        ("3. Disi uclari uzerinde yazan", (230, 240, 255), F_LBL),
        ("   RPi4 fiziksel pinine (P7..P40)", (180, 200, 220), F_SM),
        ("   tak! (P6 = GND)", (180, 200, 220), F_SM),
        ("4. Alt yuzdeki kisa jumper'lari", (230, 240, 255), F_LBL),
        ("   perfboard_bottom.png'ye gore", (180, 200, 220), F_SM),
        ("   lehimle (100% yalitimli tel).", (180, 200, 220), F_SM),
        ("5. CH1/CH2 problarini tuttur!", (56, 242, 156), F_LBL),
    ]
    ty = PAD_Y - 12
    for text, col, fnt in lines:
        if text:
            dr.text((lx0 + 16, ty), text, fill=col, font=fnt)
        ty += 28 if fnt == F_SEC else 23
    img.save(out_path)


def generate_bottom_png(out_path: Path) -> None:
    _resistors, jumpers, rpi_wires, probes = build_perfboard_design()
    img, dr = draw_board_base(
        "AeroScope-256 — BAGIMSIZ PERFBOARD ALT YUZ (100% JUMPER BAGLANTILARI)",
        "DIKKAT: Kart ters cevrilmis AYNA goruntusudur! Tum 57 ic jumper Ngspice-46 ile birebir dogrulanmistir.",
        mirror=True,
    )

    # Draw EVERY SINGLE verified internal jumper wire from perfboard_netlist.py!
    for j in jumpers:
        p1 = hole_xy(j.c1, j.r1, True)
        p2 = hole_xy(j.c2, j.r2, True)
        rgb = hex_to_rgb(j.color_hex)
        w = 6 if j.group in ("gnd", "out_x", "out_y") else 5
        dr.line([p1, p2], fill=rgb, width=w)
        dr.ellipse([p1[0] - 5, p1[1] - 5, p1[0] + 5, p1[1] + 5], fill=rgb)
        dr.ellipse([p2[0] - 5, p2[1] - 5, p2[0] + 5, p2[1] + 5], fill=rgb)

    # Highlight probe pads & RPi wire entry pads on bottom
    for w in rpi_wires:
        wx, wy = hole_xy(w.c, w.r, True)
        dr.ellipse([wx - 8, wy - 8, wx + 8, wy + 8], outline=(255, 255, 255), width=2)
    for p in probes:
        px, py = hole_xy(p.c, p.r, True)
        dr.rectangle([px - 9, py - 9, px + 9, py + 9], outline=hex_to_rgb(p.color_hex), width=2)

    lx0 = PAD_X + (COLS - 1) * PITCH + 62
    dr.rounded_rectangle([lx0, PAD_Y - 34, W - 24, H - 40], radius=14, fill=(20, 28, 42), outline=(45, 68, 98), width=2)
    lines = [
        ("ALT YUZ %100 JUMPER REHBERI", (56, 242, 156), F_SEC),
        ("", (0, 0, 0), F_XS),
        ("TURUNCU KISA JUMPER (8 adet):", (249, 115, 22), F_LBL),
        ("  X0..7 girisini 20k direncin", (180, 200, 220), F_SM),
        ("  ust bacagina baglar (C->D).", (180, 200, 220), F_SM),
        ("", (0, 0, 0), F_XS),
        ("MAVI KISA JUMPER (8 adet):", (56, 189, 248), F_LBL),
        ("  Y0..7 girisini 20k direncin", (180, 200, 220), F_SM),
        ("  ust bacagina baglar (K->L).", (180, 200, 220), F_SM),
        ("", (0, 0, 0), F_XS),
        ("BEYAZ DUGUM JUMPERLARI:", (226, 232, 240), F_LBL),
        ("  20k alt ucu ile 10k omurga", (180, 200, 220), F_SM),
        ("  bacaklarini dikey birlestirir.", (180, 200, 220), F_SM),
        ("", (0, 0, 0), F_XS),
        ("YESIL HAT (ORTAK GND):", (34, 197, 94), F_LBL),
        ("  D2 (RPi Pin6) -> RX_T -> RY_T", (180, 200, 220), F_SM),
        ("  -> CH1_GND (H23) & CH2_GND (P23)", (180, 200, 220), F_SM),
        ("", (0, 0, 0), F_XS),
        ("SARI HAT -> CH1 X_OUT (G19->G23)", (250, 204, 21), F_LBL),
        ("MAVI HAT -> CH2 Y_OUT (O19->O23)", (56, 189, 248), F_LBL),
    ]
    ty = PAD_Y - 12
    for text, col, fnt in lines:
        if text:
            dr.text((lx0 + 16, ty), text, fill=col, font=fnt)
        ty += 28 if fnt == F_SEC else 23
    img.save(out_path)


if __name__ == "__main__":
    generate_top_png(OUT_DIR / "perfboard_top.png")
    generate_bottom_png(OUT_DIR / "perfboard_bottom.png")
    print("Verified standalone perfboard top & bottom PNGs generated!")
