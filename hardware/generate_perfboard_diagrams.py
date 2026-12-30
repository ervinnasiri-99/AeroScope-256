"""
AeroScope-256 — Beginner-Friendly 7x9 cm Perfboard Visual Wiring Diagram Generator
Generates two crisp high-resolution PNG guides:
  1. hardware/perfboard_top.png    — Component side (exact hole grid A..V x 1..28, color-coded resistors)
  2. hardware/perfboard_bottom.png — Solder side (mirrored 1:1 view when you flip the board over!)
"""

from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Tuple

from PIL import Image, ImageDraw, ImageFont

OUT_DIR = Path(__file__).resolve().parent

COLS = 28  # 28 holes wide (~7.1 cm)
ROWS = 22  # 22 holes tall (~5.6 cm — fits easily on standard 7x9 cm perfboard!)
PITCH = 42
PAD_X = 110
PAD_Y = 148
W = PAD_X * 2 + (COLS - 1) * PITCH + 380  # extra right-side legend panel
H = PAD_Y * 2 + (ROWS - 1) * PITCH + 40


def _font(size: int, bold: bool = False):
    candidates = [
        "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
        "C:/Windows/Fonts/segoeui.ttf",
    ]
    for p in candidates:
        if Path(p).exists():
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return ImageFont.load_default()


F_TITLE = _font(28, True)
F_SUB = _font(17, False)
F_SEC = _font(18, True)
F_LBL = _font(14, True)
F_SM = _font(12, True)
F_XS = _font(11, False)


def hole_xy(col: int, row: int, mirror: bool = False) -> Tuple[int, int]:
    """col: 1..COLS, row: 1..ROWS (1=A). If mirror=True, flips left-right for bottom solder view."""
    c = (COLS + 1 - col) if mirror else col
    return PAD_X + (c - 1) * PITCH, PAD_Y + (row - 1) * PITCH


def draw_board_base(title: str, subtitle: str, mirror: bool) -> Tuple[Image.Image, ImageDraw.ImageDraw]:
    img = Image.new("RGB", (W, H), (14, 19, 28))
    dr = ImageDraw.Draw(img)

    # Header
    dr.text((40, 22), title, fill=(56, 242, 156), font=F_TITLE)
    dr.text((40, 58), subtitle, fill=(160, 182, 208), font=F_SUB)

    # Perfboard phenolic/FR4 body
    x0 = PAD_X - 34
    y0 = PAD_Y - 34
    x1 = PAD_X + (COLS - 1) * PITCH + 34
    y1 = PAD_Y + (ROWS - 1) * PITCH + 34
    board_col = (26, 72, 46) if not mirror else (22, 56, 38)
    dr.rounded_rectangle([x0, y0, x1, y1], radius=16, fill=board_col, outline=(90, 145, 110), width=3)

    # Grid labels (1..28 and A..V)
    for c in range(1, COLS + 1):
        hx, _ = hole_xy(c, 1, mirror)
        dr.text((hx - 8, y0 - 24), str(c), fill=(180, 205, 225), font=F_SM)
    for r in range(1, ROWS + 1):
        _, hy = hole_xy(1, r, mirror)
        letter = chr(ord("A") + r - 1)
        dr.text((x0 - 26, hy - 8), letter, fill=(180, 205, 225), font=F_SM)

    # Perfboard holes (copper rings on bottom, dark holes on top)
    for c in range(1, COLS + 1):
        for r in range(1, ROWS + 1):
            hx, hy = hole_xy(c, r, mirror)
            ring = (212, 175, 55) if mirror else (140, 130, 95)
            dr.ellipse([hx - 7, hy - 7, hx + 7, hy + 7], fill=ring)
            dr.ellipse([hx - 3, hy - 3, hx + 3, hy + 3], fill=(16, 22, 30))

    return img, dr


def draw_resistor_top(dr: ImageDraw.ImageDraw, c1: int, r1: int, c2: int, r2: int, kind: str, label: str = ""):
    x1, y1 = hole_xy(c1, r1, False)
    x2, y2 = hole_xy(c2, r2, False)
    # Silver leads
    dr.line([(x1, y1), (x2, y2)], fill=(205, 212, 222), width=5)

    mx, my = (x1 + x2) // 2, (y1 + y2) // 2
    vertical = (c1 == c2)
    is20k = (kind == "20k")
    is330 = (kind == "330")
    body_col = (215, 180, 125) if is330 else (35, 118, 210)
    bands = (
        [(220, 38, 38), (18, 18, 18), (18, 18, 18), (220, 38, 38), (130, 62, 18)] if is20k
        else [(245, 125, 20), (245, 125, 20), (130, 62, 18), (225, 185, 45)] if is330
        else [(130, 62, 18), (18, 18, 18), (18, 18, 18), (220, 38, 38), (130, 62, 18)]
    )

    if vertical:
        bw, bh = 11, 46
        dr.rounded_rectangle([mx - bw, my - bh, mx + bw, my + bh], radius=6, fill=body_col, outline=(12, 25, 45), width=2)
        for idx, col in enumerate(bands):
            by = int(my - bh + 12 + idx * ((2 * bh - 24) / max(1, len(bands) - 1)))
            dr.rectangle([mx - bw + 1, by - 3, mx + bw - 1, by + 3], fill=col)
    else:
        bw, bh = 28, 9
        dr.rounded_rectangle([mx - bw, my - bh, mx + bw, my + bh], radius=5, fill=body_col, outline=(12, 25, 45), width=2)
        for idx, col in enumerate(bands):
            bx = int(mx - bw + 7 + idx * ((2 * bw - 14) / max(1, len(bands) - 1)))
            dr.rectangle([bx - 2, my - bh + 1, bx + 2, my + bh - 1], fill=col)

    if label:
        dr.text((x1 - 12, y1 - 24), label, fill=(250, 250, 250), font=F_SM)


def generate_top_png(out_path: Path) -> None:
    img, dr = draw_board_base(
        "AeroScope-256 — PERFBOARD UST YUZ (ELEMAN YERLESTIRME HARITASI)",
        "7x9 cm Delikli Pertinaks | Delik koordinatlari: Sutun 1..28, Satir A..V | Direnc renk kodlari gercektir!",
        mirror=False,
    )

    # 1. J1: 2x20 RPi Header along rows B (even) & C (odd), cols 3..22 (NOTE: mounted on BOTTOM!)
    x1, y1 = hole_xy(3, 2, False)
    x2, y2 = hole_xy(22, 3, False)
    dr.rounded_rectangle([x1 - 18, y1 - 18, x2 + 18, y2 + 18], radius=6, fill=(28, 32, 40), outline=(245, 158, 11), width=3)
    for col in range(20):
        px, py_e = hole_xy(3 + col, 2, False)
        _, py_o = hole_xy(3 + col, 3, False)
        odd_p = col * 2 + 1
        even_p = col * 2 + 2
        if odd_p == 1:
            dr.rectangle([px - 9, py_o - 9, px + 9, py_o + 9], fill=(239, 68, 68), outline=(255, 255, 255), width=2)
        else:
            dr.ellipse([px - 6, py_o - 6, px + 6, py_o + 6], fill=(234, 179, 8))
        dr.ellipse([px - 6, py_e - 6, px + 6, py_e + 6], fill=(234, 179, 8))
    dr.text((x1 - 10, y2 + 22), "PIN1 (Kirmizi Kare)  |  J1: 2x20 DISI HEADER ALT YUZDEN TAKILIR (RPi4'e oturur!)", fill=(250, 204, 21), font=F_LBL)

    # 2. X-Channel 8-bit R-2R Ladder (cols 2,4,6,8,10,12,14,16,18; vertical 20k from row F(6) to I(9))
    x_cols = [2 + i * 2 for i in range(9)]
    x_lbls = ["GND", "X0", "X1", "X2", "X3", "X4", "X5*", "X6*", "X7*"]
    for i, c in enumerate(x_cols):
        draw_resistor_top(dr, c, 6, c, 9, "20k", x_lbls[i])
    for i in range(7):
        r_sp = 10 if i % 2 == 0 else 11
        draw_resistor_top(dr, x_cols[i + 1], r_sp, x_cols[i + 2], r_sp, "10k")
    dr.text((hole_xy(2, 5, False)[0] - 10, hole_xy(2, 5, False)[1] - 10), "X-DAC (CH1) — Dikey: 20k %1 | Yatay: 10k %1 (*MSB eslestir!)", fill=(56, 242, 156), font=F_LBL)

    # 3. Y-Channel 8-bit R-2R Ladder (cols 2,4,6,8,10,12,14,16,18; vertical 20k from row N(14) to Q(17))
    y_lbls = ["GND", "Y0", "Y1", "Y2", "Y3", "Y4", "Y5*", "Y6*", "Y7*"]
    for i, c in enumerate(x_cols):
        draw_resistor_top(dr, c, 14, c, 17, "20k", y_lbls[i])
    for i in range(7):
        r_sp = 18 if i % 2 == 0 else 19
        draw_resistor_top(dr, x_cols[i + 1], r_sp, x_cols[i + 2], r_sp, "10k")
    dr.text((hole_xy(2, 13, False)[0] - 10, hole_xy(2, 13, False)[1] - 10), "Y-DAC (CH2) — Dikey: 20k %1 | Yatay: 10k %1 (*MSB eslestir!)", fill=(56, 189, 248), font=F_LBL)

    # 4. Optional 100pF Caps (CX1 at col 21, rows 9-10; CY1 at col 21, rows 17-18)
    for name, r0 in [("CX1 100pF\n(OPT)", 9), ("CY1 100pF\n(OPT)", 17)]:
        cx, cy1 = hole_xy(21, r0, False)
        _, cy2 = hole_xy(21, r0 + 1, False)
        my = (cy1 + cy2) // 2
        dr.ellipse([cx - 12, my - 16, cx + 12, my + 16], fill=(234, 118, 22), outline=(90, 40, 5), width=2)
        dr.text((cx - 18, cy1 - 36), name, fill=(251, 191, 36), font=F_SM)

    # 5. CH1 & CH2 Probe Headers (col 24, rows 9-10 and 17-18)
    for ch, col_box, r0, sig in [("CH1 PROB\n(SARI)", (250, 204, 21), 9, "X_OUT"), ("CH2 PROB\n(MAVI)", (56, 189, 248), 17, "Y_OUT")]:
        px, py1 = hole_xy(24, r0, False)
        _, py2 = hole_xy(24, r0 + 1, False)
        dr.rounded_rectangle([px - 14, py1 - 14, px + 14, py2 + 14], radius=5, fill=(25, 28, 35), outline=col_box, width=3)
        dr.rectangle([px - 5, py1 - 5, px + 5, py1 + 5], fill=(250, 204, 21))
        dr.ellipse([px - 5, py2 - 5, px + 5, py2 + 5], fill=(200, 210, 220))
        dr.text((px + 20, py1 - 8), sig, fill=col_box, font=F_LBL)
        dr.text((px + 20, py2 - 8), "GND", fill=(200, 210, 220), font=F_LBL)
        dr.text((px - 18, py1 - 40), ch, fill=col_box, font=F_SM)

    # 6. Buttons SW1, SW2, SW3 (row U=21, cols 4-5, 9-10, 14-15)
    for lbl, c0 in [("SW1:MOD", 4), ("SW2:PLAY", 9), ("SW3:CAL", 14)]:
        bx1, by = hole_xy(c0, 21, False)
        bx2, _ = hole_xy(c0 + 2, 21, False)
        mx = (bx1 + bx2) // 2
        dr.rounded_rectangle([mx - 24, by - 22, mx + 24, by + 22], radius=6, fill=(45, 52, 65), outline=(220, 230, 245), width=2)
        dr.ellipse([mx - 12, by - 12, mx + 12, by + 12], fill=(226, 232, 240))
        dr.text((mx - 30, by + 25), lbl, fill=(235, 245, 255), font=F_SM)

    # 7. LEDs D1, D2 + 330R resistors (cols 20..26, rows 20-21)
    draw_resistor_top(dr, 20, 20, 22, 20, "330")
    draw_resistor_top(dr, 24, 20, 26, 20, "330")
    for lbl, rgb, c0 in [("D1(-/+)", (239, 68, 68), 21), ("D2(-/+)", (59, 130, 246), 25)]:
        lx, ly = hole_xy(c0, 21, False)
        dr.ellipse([lx - 14, ly - 14, lx + 14, ly + 14], fill=rgb, outline=(255, 255, 255), width=2)
        dr.text((lx - 22, ly + 18), lbl, fill=rgb, font=F_SM)

    # Right-side Beginner Legend Panel
    lx0 = PAD_X + (COLS - 1) * PITCH + 62
    dr.rounded_rectangle([lx0, PAD_Y - 34, W - 26, H - 50], radius=14, fill=(20, 28, 42), outline=(45, 68, 98), width=2)
    lines = [
        ("LEHIMLEME SIRASI (7 ADIM)", (56, 242, 156), F_SEC),
        ("", (0, 0, 0), F_XS),
        ("1. Direncleri olc: X5-7 ve Y5-7", (230, 240, 255), F_LBL),
        ("   icin 10.00k & 20.00k sec!", (180, 200, 220), F_SM),
        ("2. Once tum 20k (dikey) ve", (230, 240, 255), F_LBL),
        ("   10k (yatay) direncleri tak.", (180, 200, 220), F_SM),
        ("3. 330R direncleri ve LED'leri", (230, 240, 255), F_LBL),
        ("   tak (Uzun bacak = + Anot).", (180, 200, 220), F_SM),
        ("4. SW1, SW2, SW3 butonlari ve", (230, 240, 255), F_LBL),
        ("   CH1/CH2 prob pinlerini tak.", (180, 200, 220), F_SM),
        ("5. J1 2x20 header'i ALT YUZDEN", (250, 204, 21), F_LBL),
        ("   takip USTTEN lehimle!", (250, 204, 21), F_SM),
        ("6. Alt yuzde tum baglantilari", (230, 240, 255), F_LBL),
        ("   yalitimli jumper kablolarla", (180, 200, 220), F_SM),
        ("   yap (bkz. bottom.png).", (180, 200, 220), F_SM),
        ("7. RPi4 pinlerini jumper telle", (230, 240, 255), F_LBL),
        ("   X0..7 ve Y0..7'ye cek!", (180, 200, 220), F_SM),
        ("", (0, 0, 0), F_XS),
        ("RENK KODLARI (%1 METAL FILM)", (56, 189, 248), F_SEC),
        ("20k %1: Kir-Siy-Siy-Kir-Kah", (245, 160, 160), F_SM),
        ("10k %1: Kah-Siy-Siy-Kir-Kah", (180, 220, 255), F_SM),
        ("330R:   Tur-Tur-Kah-Altin", (250, 215, 140), F_SM),
        ("", (0, 0, 0), F_XS),
        ("NOT: CX1 ve CY1 (100pF) ilk", (251, 191, 36), F_SM),
        ("testte BOS birakilabilir!", (251, 191, 36), F_SM),
    ]
    ty = PAD_Y - 12
    for text, col, fnt in lines:
        if text:
            dr.text((lx0 + 16, ty), text, fill=col, font=fnt)
        ty += 28 if fnt == F_SEC else 23

    img.save(out_path)


def generate_bottom_png(out_path: Path) -> None:
    img, dr = draw_board_base(
        "AeroScope-256 — PERFBOARD ALT YUZ (LEHIM & TEL KOPRU HARITASI)",
        "DIKKAT: Kart ters cevrilmis AYNA goruntusudur! Lehimlerken karti bu yonde tutup birebir kopyalayin.",
        mirror=True,
    )

    def wire(c1: int, r1: int, c2: int, r2: int, col: Tuple[int, int, int], w: int = 5):
        p1 = hole_xy(c1, r1, True)
        p2 = hole_xy(c2, r2, True)
        dr.line([p1, p2], fill=col, width=w)
        dr.ellipse([p1[0] - 5, p1[1] - 5, p1[0] + 5, p1[1] + 5], fill=col)
        dr.ellipse([p2[0] - 5, p2[1] - 5, p2[0] + 5, p2[1] + 5], fill=col)

    # 1. R-2R Solder Bridges (bent resistor legs on bottom side!)
    x_cols = [2 + i * 2 for i in range(9)]
    SOLDER = (210, 225, 240)
    # X-DAC node bridges: connect bottom of 20k (row 9) to 10k spine (row 10/11) + term to XN0
    wire(x_cols[0], 9, x_cols[1], 9, SOLDER, 6)
    for i in range(8):
        c = x_cols[i + 1]
        wire(c, 9, c, 11, SOLDER, 6)
    # X_OUT (col 18, row 9) -> CX1 (21,9) -> CH1 X_OUT (24,9)
    wire(18, 9, 24, 9, (250, 204, 21), 6)

    # Y-DAC node bridges: row 17 to 18/19
    wire(x_cols[0], 17, x_cols[1], 17, SOLDER, 6)
    for i in range(8):
        c = x_cols[i + 1]
        wire(c, 17, c, 19, SOLDER, 6)
    # Y_OUT (col 18, row 17) -> CY1 (21,17) -> CH2 Y_OUT (24,17)
    wire(18, 17, 24, 17, (56, 189, 248), 6)

    # 2. Star-GND Bus (Bold Green rail on left edge col 1 + bottom row 22 + probe GNDs)
    GND_C = (34, 197, 94)
    wire(1, 3, 1, 22, GND_C, 7)
    wire(1, 6, 2, 6, GND_C, 6)   # RX_T GND
    wire(1, 14, 2, 14, GND_C, 6) # RY_T GND
    wire(1, 22, 26, 22, GND_C, 7)
    wire(26, 22, 26, 10, GND_C, 6)
    wire(21, 10, 26, 10, GND_C, 6) # CX1 + CH1 GND
    wire(21, 18, 26, 18, GND_C, 6) # CY1 + CH2 GND
    wire(1, 3, 5, 2, GND_C, 6)     # J1 Pin 6 GND
    for c_sw in (6, 11, 16):
        wire(c_sw, 21, c_sw, 22, GND_C, 5)
    for c_led in (21, 25):
        wire(c_led, 21, c_led, 22, GND_C, 5)

    # 3. Color-coded Jumper Wire Bundles from J1 to X0..X7 (Orange) and Y0..Y7 (Cyan)
    # Show clean labeled bus arrows so the diagram stays 100% readable!
    x_pins_j1 = [(6, 3), (17, 3), (18, 3), (15, 2), (14, 2), (13, 3), (12, 3), (14, 3)]  # J1 cols for X0..X7
    for idx, (jc, jr) in enumerate(x_pins_j1):
        wire(jc, jr, x_cols[idx + 1], 6, (249, 115, 22), 3)

    y_pins_j1 = [(18, 2), (19, 3), (20, 2), (8, 3), (8, 2), (20, 3), (21, 2), (22, 2)]  # J1 cols for Y0..Y7
    for idx, (jc, jr) in enumerate(y_pins_j1):
        wire(jc, jr, x_cols[idx + 1], 14, (56, 189, 248), 2)

    # Right-side Legend
    lx0 = PAD_X + (COLS - 1) * PITCH + 62
    dr.rounded_rectangle([lx0, PAD_Y - 34, W - 26, H - 50], radius=14, fill=(20, 28, 42), outline=(45, 68, 98), width=2)
    lines = [
        ("ALT YUZ JUMPER REHBERI", (56, 242, 156), F_SEC),
        ("", (0, 0, 0), F_XS),
        ("BEYAZ/GUMUS JUMPERLAR:", (210, 225, 240), F_LBL),
        ("  Kisa yalitimli jumper tellerle", (180, 200, 220), F_SM),
        ("  R-2R dugumlerini birlestirin!", (180, 200, 220), F_SM),
        ("", (0, 0, 0), F_XS),
        ("YESIL JUMPER HAT (GND):", (34, 197, 94), F_LBL),
        ("  Tum GND noktalarini yesil/siyah", (180, 200, 220), F_SM),
        ("  jumper kablolarla birlestirin.", (180, 200, 220), F_SM),
        ("", (0, 0, 0), F_XS),
        ("TURUNCU TELLER (X0..X7):", (249, 115, 22), F_LBL),
        ("  J1 Pin 7,29,31,26,24,21,19,23", (180, 200, 220), F_SM),
        ("  -> F4,F6,F8,F10,F12,F14,F16,F18", (180, 200, 220), F_SM),
        ("", (0, 0, 0), F_XS),
        ("MAVI TELLER (Y0..Y7):", (56, 189, 248), F_LBL),
        ("  J1 Pin 32,33,36,11,12,35,38,40", (180, 200, 220), F_SM),
        ("  -> N4,N6,N8,N10,N12,N14,N16,N18", (180, 200, 220), F_SM),
        ("", (0, 0, 0), F_XS),
        ("SARI HAT -> CH1 X_OUT (I24)", (250, 204, 21), F_LBL),
        ("MAVI HAT -> CH2 Y_OUT (Q24)", (56, 189, 248), F_LBL),
        ("", (0, 0, 0), F_XS),
        ("ALTIN KURAL:", (245, 158, 11), F_SEC),
        ("Gucu vermeden once multimetre", (230, 240, 255), F_SM),
        ("BIP (kisa devre) modunda 5V/3V3", (230, 240, 255), F_SM),
        ("ile GND arasini mutlaka olc!", (230, 240, 255), F_SM),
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
    print("Perfboard top & bottom PNG diagrams generated!")
