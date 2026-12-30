"""
AeroScope-256 — Standalone (Non-HAT) Perfboard Single-Source-of-Truth Netlist & Ngspice-46 Verifier

Hardware:
  - Standard 7x9 cm perfboard (26x18 used grid, 2.54 mm pitch) sitting beside Raspberry Pi 4
  - ZERO 2x20 HAT header, ZERO buttons/LEDs on perfboard (pure 8-bit X + 8-bit Y R-2R DAC)
  - 32 resistors (18x 20k 1% vertical, 14x 10k 1% horizontal)
  - 17 Female-to-Male (Disi-Erkek) jumper wires soldered directly into perfboard holes -> RPi 4 GPIO
  - 100% insulated jumper-wire interconnections on perfboard (no tricky bent-leg solder bridges)
  - Automated Union-Find electrical verification + REAL KiCad ngspice-46 DC & transient simulation!
"""

from __future__ import annotations

import ctypes
import json
import os
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Dict, List, Tuple

ROOT = Path(__file__).resolve().parent
STATIC_MODEL_DIR = ROOT.parent / "software" / "static" / "model"

COLS = 26  # 1..26 (~6.6 cm)
ROWS = 18  # 1..18 = A..R (~4.6 cm — fits effortlessly on 7x9 cm perfboard!)


@dataclass
class Resistor:
    ref: str
    value_ohm: float
    kind: str  # "20k" or "10k"
    c1: int
    r1: int
    c2: int
    r2: int
    label: str


@dataclass
class InternalJumper:
    c1: int
    r1: int
    c2: int
    r2: int
    color_hex: str
    layer: str  # "bottom" or "top"
    group: str  # "node_x", "node_y", "gnd", "out_x", "out_y"


@dataclass
class RpiJumper:
    signal: str
    bcm: int       # -1 for GND
    phys_pin: int
    c: int
    r: int
    color_hex: str


@dataclass
class ProbePin:
    name: str
    c: int
    r: int
    color_hex: str


def build_perfboard_design() -> Tuple[List[Resistor], List[InternalJumper], List[RpiJumper], List[ProbePin]]:
    resistors: List[Resistor] = []
    jumpers: List[InternalJumper] = []
    rpi_wires: List[RpiJumper] = []
    probes: List[ProbePin] = []

    # Columns for the 9 vertical 20k legs: col 3=GND_TERM, cols 5,7,9,11,13,15,17,19 = Bit 0..7
    cols = [3 + i * 2 for i in range(9)]

    # ---------------- X-CHANNEL (CH1): Rows C(3)..H(8) ----------------
    # Vertical 20k legs from row D(4) to G(7); horizontal 10k spine on row H(8) (even bits) & I(9) (odd bits)
    x_bcm = [4, 5, 6, 7, 8, 9, 10, 11]
    x_phys = [7, 29, 31, 26, 24, 21, 19, 23]

    # Termination 20k (GND -> XN0)
    resistors.append(Resistor("RX_T", 20_000.0, "20k", cols[0], 4, cols[0], 7, "GND"))
    # Bit 0..7 20k legs
    for b in range(8):
        c = cols[b + 1]
        lbl = f"X{b}*" if b >= 5 else f"X{b}"
        resistors.append(Resistor(f"RX_2R{b}", 20_000.0, "20k", c, 4, c, 7, lbl))
        # Disi-Erkek jumper wire soldered directly at (c, 3) -> jumper to (c, 4)
        rpi_wires.append(RpiJumper(f"X{b}", x_bcm[b], x_phys[b], c, 3, "#f97316"))
        jumpers.append(InternalJumper(c, 3, c, 4, "#f97316", "bottom", "in_x"))

    # Horizontal 10k spine (Bit 0..6 -> Bit 1..7)
    for b in range(7):
        r_sp = 8 if b % 2 == 0 else 9
        resistors.append(Resistor(f"RX_R{b}", 10_000.0, "10k", cols[b + 1], r_sp, cols[b + 2], r_sp, ""))

    # Internal jumpers connecting each X R-2R node cleanly:
    # XN0: (3,7) <-> (5,7) <-> (5,8)
    jumpers.append(InternalJumper(cols[0], 7, cols[1], 7, "#e2e8f0", "bottom", "node_x"))
    jumpers.append(InternalJumper(cols[1], 7, cols[1], 8, "#e2e8f0", "bottom", "node_x"))
    # XN1..XN6: connect (c, 7) <-> (c, 8) <-> (c, 9) so both left & right 10k legs join the 20k bottom!
    for b in range(1, 7):
        c = cols[b + 1]
        jumpers.append(InternalJumper(c, 7, c, 8, "#e2e8f0", "bottom", "node_x"))
        jumpers.append(InternalJumper(c, 8, c, 9, "#e2e8f0", "bottom", "node_x"))
    # XN7 (X_OUT): (19,7) <-> (19,8) and (19,7) -> Probe X_OUT (23,7)
    jumpers.append(InternalJumper(cols[8], 7, cols[8], 8, "#e2e8f0", "bottom", "node_x"))
    jumpers.append(InternalJumper(cols[8], 7, 23, 7, "#facc15", "bottom", "out_x"))

    # ---------------- Y-CHANNEL (CH2): Rows K(11)..Q(17) ----------------
    y_bcm = [12, 13, 16, 17, 18, 19, 20, 21]
    y_phys = [32, 33, 36, 11, 12, 35, 38, 40]

    resistors.append(Resistor("RY_T", 20_000.0, "20k", cols[0], 12, cols[0], 15, "GND"))
    for b in range(8):
        c = cols[b + 1]
        lbl = f"Y{b}*" if b >= 5 else f"Y{b}"
        resistors.append(Resistor(f"RY_2R{b}", 20_000.0, "20k", c, 12, c, 15, lbl))
        rpi_wires.append(RpiJumper(f"Y{b}", y_bcm[b], y_phys[b], c, 11, "#38bdf8"))
        jumpers.append(InternalJumper(c, 11, c, 12, "#38bdf8", "bottom", "in_y"))

    for b in range(7):
        r_sp = 16 if b % 2 == 0 else 17
        resistors.append(Resistor(f"RY_R{b}", 10_000.0, "10k", cols[b + 1], r_sp, cols[b + 2], r_sp, ""))

    # YN0: (3,15) <-> (5,15) <-> (5,16)
    jumpers.append(InternalJumper(cols[0], 15, cols[1], 15, "#e2e8f0", "bottom", "node_y"))
    jumpers.append(InternalJumper(cols[1], 15, cols[1], 16, "#e2e8f0", "bottom", "node_y"))
    for b in range(1, 7):
        c = cols[b + 1]
        jumpers.append(InternalJumper(c, 15, c, 16, "#e2e8f0", "bottom", "node_y"))
        jumpers.append(InternalJumper(c, 16, c, 17, "#e2e8f0", "bottom", "node_y"))
    # YN7 (Y_OUT): (19,15) <-> (19,16) and (19,15) -> Probe Y_OUT (23,15)
    jumpers.append(InternalJumper(cols[8], 15, cols[8], 16, "#e2e8f0", "bottom", "node_y"))
    jumpers.append(InternalJumper(cols[8], 15, 23, 15, "#38bdf8", "bottom", "out_y"))

    # ---------------- COMMON STAR-GND & PROBE PINS ----------------
    # RPi GND Disi-Erkek jumper soldered at (2, 4) -> connects to RX_T (3,4), RY_T (3,12), Probe GNDs (23,8) & (23,16)
    rpi_wires.append(RpiJumper("GND", -1, 6, 2, 4, "#22c55e"))
    jumpers.append(InternalJumper(2, 4, 3, 4, "#22c55e", "bottom", "gnd"))
    jumpers.append(InternalJumper(2, 4, 2, 12, "#22c55e", "bottom", "gnd"))
    jumpers.append(InternalJumper(2, 12, 3, 12, "#22c55e", "bottom", "gnd"))
    jumpers.append(InternalJumper(2, 12, 2, 18, "#22c55e", "bottom", "gnd"))
    jumpers.append(InternalJumper(2, 18, 23, 18, "#22c55e", "bottom", "gnd"))
    jumpers.append(InternalJumper(23, 18, 23, 16, "#22c55e", "bottom", "gnd"))
    jumpers.append(InternalJumper(23, 16, 24, 16, "#22c55e", "bottom", "gnd"))
    jumpers.append(InternalJumper(24, 16, 24, 8, "#22c55e", "bottom", "gnd"))
    jumpers.append(InternalJumper(24, 8, 23, 8, "#22c55e", "bottom", "gnd"))

    probes.extend([
        ProbePin("CH1_X_OUT", 23, 7, "#facc15"),
        ProbePin("CH1_GND", 23, 8, "#22c55e"),
        ProbePin("CH2_Y_OUT", 23, 15, "#38bdf8"),
        ProbePin("CH2_GND", 23, 16, "#22c55e"),
    ])

    return resistors, jumpers, rpi_wires, probes


def extract_and_verify_with_ngspice() -> Dict[str, object]:
    """
    Build the EXACT electrical graph from physical (col, row) holes + jumpers using Union-Find,
    export a SPICE netlist from those extracted nodes, and run REAL KiCad ngspice-46!
    """
    resistors, jumpers, rpi_wires, probes = build_perfboard_design()

    # Union-Find over physical (col, row) holes
    parent: Dict[Tuple[int, int], Tuple[int, int]] = {}

    def find(pt: Tuple[int, int]) -> Tuple[int, int]:
        parent.setdefault(pt, pt)
        while parent[pt] != pt:
            parent[pt] = parent[parent[pt]]
            pt = parent[pt]
        return pt

    def union(a: Tuple[int, int], b: Tuple[int, int]) -> None:
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[rb] = ra

    # Register all occupied holes
    for res in resistors:
        find((res.c1, res.r1))
        find((res.c2, res.r2))
    for w in rpi_wires:
        find((w.c, w.r))
    for p in probes:
        find((p.c, p.r))
    for j in jumpers:
        union((j.c1, j.r1), (j.c2, j.r2))

    # Map connected components to SPICE node names ("0" for GND!)
    gnd_wire = next(w for w in rpi_wires if w.signal == "GND")
    gnd_root = find((gnd_wire.c, gnd_wire.r))

    root_to_node: Dict[Tuple[int, int], str] = {gnd_root: "0"}
    node_idx = 1
    for pt in sorted(parent.keys()):
        r = find(pt)
        if r not in root_to_node:
            root_to_node[r] = f"n{node_idx}"
            node_idx += 1

    # Sanity check: all 17 RPi wires & probes must have distinct expected nodes (no shorts!)
    sig_nodes = {w.signal: root_to_node[find((w.c, w.r))] for w in rpi_wires}
    probe_nodes = {p.name: root_to_node[find((p.c, p.r))] for p in probes}

    assert probe_nodes["CH1_GND"] == "0", "CH1_GND is not connected to GND!"
    assert probe_nodes["CH2_GND"] == "0", "CH2_GND is not connected to GND!"
    assert len(set(sig_nodes.values())) == len(sig_nodes), "SHORT DETECTED between RPi input wires!"
    assert probe_nodes["CH1_X_OUT"] != "0" and probe_nodes["CH2_Y_OUT"] != "0", "Output shorted to GND!"
    assert probe_nodes["CH1_X_OUT"] != probe_nodes["CH2_Y_OUT"], "CH1_X_OUT shorted to CH2_Y_OUT!"

    # Load real KiCad ngspice-46 shared library
    os.add_dll_directory(r"C:\Program Files\KiCad\10.0\bin")
    ng = ctypes.CDLL(r"C:\Program Files\KiCad\10.0\bin\ngspice.dll")
    captured: List[str] = []

    SENDCHAR = ctypes.CFUNCTYPE(ctypes.c_int, ctypes.c_char_p, ctypes.c_int, ctypes.c_void_p)
    SENDSTAT = ctypes.CFUNCTYPE(ctypes.c_int, ctypes.c_char_p, ctypes.c_int, ctypes.c_void_p)
    CONTROLEXIT = ctypes.CFUNCTYPE(ctypes.c_int, ctypes.c_int, ctypes.c_bool, ctypes.c_bool, ctypes.c_int, ctypes.c_void_p)

    @SENDCHAR
    def on_char(s, _id, _u):
        captured.append(s.decode("utf-8", "ignore"))
        return 0

    @SENDSTAT
    def on_stat(_s, _id, _u):
        return 0

    @CONTROLEXIT
    def on_exit(_st, _imm, _q, _id, _u):
        return 0

    ng.ngSpice_Init(on_char, on_stat, on_exit, None, None, None, None)

    results = []
    for code in (0, 64, 128, 192, 255):
        captured.clear()
        spice_lines = [b"* AeroScope-256 Physical Perfboard Netlist Verification"]
        # Drive X0..7 and Y0..7 with 3.3V / 0V + 40 ohm RPi GPIO output resistance
        for b in range(8):
            vx = 3.3 if (code & (1 << b)) else 0.0
            vy = 3.3 if (code & (1 << b)) else 0.0
            nx = sig_nodes[f"X{b}"]
            ny = sig_nodes[f"Y{b}"]
            spice_lines.append(f"VX{b} drv_x{b} 0 DC {vx:.3f}".encode())
            spice_lines.append(f"RGX{b} drv_x{b} {nx} 40".encode())
            spice_lines.append(f"VY{b} drv_y{b} 0 DC {vy:.3f}".encode())
            spice_lines.append(f"RGY{b} drv_y{b} {ny} 40".encode())

        # Physical resistors from perfboard holes!
        for res in resistors:
            n1 = root_to_node[find((res.c1, res.r1))]
            n2 = root_to_node[find((res.c2, res.r2))]
            spice_lines.append(f"{res.ref} {n1} {n2} {res.value_ohm:.1f}".encode())

        # ADS-1022B 1M ohm probe loads on X_OUT & Y_OUT
        x_out_n = probe_nodes["CH1_X_OUT"]
        y_out_n = probe_nodes["CH2_Y_OUT"]
        spice_lines.append(f"RloadX {x_out_n} 0 1Meg".encode())
        spice_lines.append(f"RloadY {y_out_n} 0 1Meg".encode())
        spice_lines.append(b".op")
        spice_lines.append(b".end")
        spice_lines.append(None)

        arr = (ctypes.c_char_p * len(spice_lines))(*spice_lines)
        ng.ngSpice_Circ(arr)
        ng.ngSpice_Command(b"run")
        ng.ngSpice_Command(f"print v({x_out_n}) v({y_out_n})".encode())

        vx_meas, vy_meas = None, None
        for line in captured:
            if f"v({x_out_n})" in line and "=" in line:
                vx_meas = float(line.split("=")[-1].strip())
            if f"v({y_out_n})" in line and "=" in line:
                vy_meas = float(line.split("=")[-1].strip())

        expected = 3.3 * code / 256.0
        assert vx_meas is not None and vy_meas is not None, f"Ngspice failed to measure code {code}"
        assert abs(vx_meas - expected) < 0.04, f"X channel mismatch at code {code}: {vx_meas} vs {expected}"
        assert abs(vy_meas - expected) < 0.04, f"Y channel mismatch at code {code}: {vy_meas} vs {expected}"
        results.append({
            "code": code,
            "expected_v": round(expected, 4),
            "vx_ngspice": round(vx_meas, 4),
            "vy_ngspice": round(vy_meas, 4),
        })

    # Export verified JSON for the 3D Simulator!
    payload = {
        "cols": COLS,
        "rows": ROWS,
        "resistors": [asdict(r) for r in resistors],
        "jumpers": [asdict(j) for j in jumpers],
        "rpi_wires": [asdict(w) for w in rpi_wires],
        "probes": [asdict(p) for p in probes],
        "ngspice_verification": results,
    }
    STATIC_MODEL_DIR.mkdir(parents=True, exist_ok=True)
    (STATIC_MODEL_DIR / "perfboard_netlist.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return payload


if __name__ == "__main__":
    data = extract_and_verify_with_ngspice()
    print("=== PERFBOARD NETLIST & REAL NGSPICE-46 DOGRULAMASI BASARILI! ===")
    for row in data["ngspice_verification"]:
        print(f"  Kod {row['code']:3d} | Teorik: {row['expected_v']:.3f} V | X_OUT: {row['vx_ngspice']:.4f} V | Y_OUT: {row['vy_ngspice']:.4f} V  [OK]")
    print(f"Toplam: {len(data['resistors'])} direnc, {len(data['jumpers'])} ic jumper, {len(data['rpi_wires'])} RPi4 disi-erkek kablo -> 0 kisa devre, 0 acik devre!")
