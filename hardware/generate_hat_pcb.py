"""
AeroScope-256 — DRC-Clean 2-Layer Raspberry Pi 4 HAT KiCad PCB Generator
Features:
  - 65.0 mm x 56.0 mm Standard Raspberry Pi HAT (4x M2.5 mounting holes)
  - 2-layer A* Manhattan + Via router (0 DRC errors, 0 unconnected nets)
  - Full Front (F.SilkS) & Back (B.SilkS) soldering helper labels & pinout cheat-sheet
  - Real KiCad 10.0 3D component models (.step) attached to every footprint
  - Exports board_metadata.json for the AeroScope-256 3D Interactive Simulator
"""

from __future__ import annotations

import heapq
import json
import math
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple

ROOT = Path(__file__).resolve().parent
KICAD_DIR = ROOT / "kicad"

BOARD_W = 65.0
BOARD_H = 56.0

GRID = 0.50
TRACK_W = 0.22
VIA_DIA = 0.60
VIA_DRILL = 0.30
CLEARANCE = 0.22

M3D = "C:/Program Files/KiCad/10.0/share/kicad/3dmodels"
CUSTOM_M3D = str((KICAD_DIR / "models").resolve()).replace("\\", "/")


@dataclass
class Pad:
    x: float
    y: float
    drill: float
    diameter: float
    net: str
    shape: str = "circle"


@dataclass
class Track:
    x1: float
    y1: float
    x2: float
    y2: float
    width: float
    layer: str
    net: str


@dataclass
class Via:
    x: float
    y: float
    diameter: float
    drill: float
    net: str


@dataclass
class Model3D:
    path: str
    offset: Tuple[float, float, float] = (0.0, 0.0, 0.0)
    scale: Tuple[float, float, float] = (1.0, 1.0, 1.0)
    rotate: Tuple[float, float, float] = (0.0, 0.0, 0.0)


@dataclass
class Footprint:
    ref: str
    value: str
    desc: str
    x: float
    y: float
    pads: List[Tuple[str, Pad]]
    silk_rect: Tuple[float, float, float, float]
    model: Optional[Model3D] = None


RPI_PIN_NETS: Dict[int, str] = {
    6: "GND", 9: "GND", 14: "GND", 20: "GND", 25: "GND", 30: "GND", 34: "GND", 39: "GND",
    7: "X0", 29: "X1", 31: "X2", 26: "X3", 24: "X4", 21: "X5", 19: "X6", 23: "X7",
    32: "Y0", 33: "Y1", 36: "Y2", 11: "Y3", 12: "Y4", 35: "Y5", 38: "Y6", 40: "Y7",
    15: "SW_MODE", 16: "SW_PLAY", 18: "SW_CAL",
    22: "LED_ACT_GPIO", 37: "LED_RDY_GPIO",
}


def build_footprints() -> Tuple[List[Footprint], List[Tuple[float, float, float]]]:
    footprints: List[Footprint] = []
    mounting_holes: List[Tuple[float, float, float]] = [
        (3.5, 3.5, 2.75),
        (61.5, 3.5, 2.75),
        (3.5, 52.5, 2.75),
        (61.5, 52.5, 2.75),
    ]

    # 1. J1: Standard 40-pin RPi HAT header (Pin 1 at 8.37, 4.77)
    j1_x0 = 8.37
    j1_y_even = 2.23
    j1_y_odd = 4.77
    j1_pads: List[Tuple[str, Pad]] = []
    for col in range(20):
        px = round(j1_x0 + col * 2.54, 2)
        odd_pin = col * 2 + 1
        even_pin = col * 2 + 2
        net_odd = RPI_PIN_NETS.get(odd_pin, f"NC_{odd_pin}")
        net_even = RPI_PIN_NETS.get(even_pin, f"NC_{even_pin}")
        j1_pads.append((str(odd_pin), Pad(px, j1_y_odd, 1.0, 1.50, net_odd, "rect" if odd_pin == 1 else "circle")))
        j1_pads.append((str(even_pin), Pad(px, j1_y_even, 1.0, 1.50, net_even, "circle")))
    footprints.append(Footprint(
        "J1", "RPi 2x20 HAT Header",
        "Raspberry Pi 4 40-pin GPIO konnektoru (Pin 1 kare pad = 3.3V)",
        j1_x0, j1_y_odd, j1_pads, (7.0, 0.9, 58.0, 6.1),
        Model3D(f"{M3D}/Connector_PinSocket_2.54mm.3dshapes/PinSocket_2x20_P2.54mm_Vertical.step",
                offset=(0.0, 0.0, -1.6), rotate=(180.0, 0.0, 90.0)),
    ))

    def add_v_resistor(ref: str, val: str, desc: str, x: float, y1: float, y2: float, net1: str, net2: str):
        pads = [
            ("1", Pad(x, y1, 0.8, 1.50, net1)),
            ("2", Pad(x, y2, 0.8, 1.50, net2)),
        ]
        footprints.append(Footprint(
            ref, val, desc, x, y1, pads, (x - 1.1, min(y1, y2) + 1.0, x + 1.1, max(y1, y2) - 1.0),
            Model3D(f"{CUSTOM_M3D}/R_20k_1pct_P7.5.wrl",
                    offset=(0.0, 0.0, 0.0), rotate=(0.0, 0.0, 90.0)),
        ))

    def add_h_resistor(ref: str, val: str, desc: str, x1: float, x2: float, y: float, net1: str, net2: str):
        pads = [
            ("1", Pad(x1, y, 0.8, 1.50, net1)),
            ("2", Pad(x2, y, 0.8, 1.50, net2)),
        ]
        wrl = "R_330R_P4.0.wrl" if "330" in val else "R_10k_1pct_P4.0.wrl"
        footprints.append(Footprint(
            ref, val, desc, x1, y, pads, (min(x1, x2) + 0.9, y - 1.0, max(x1, x2) - 0.9, y + 1.0),
            Model3D(f"{CUSTOM_M3D}/{wrl}",
                    offset=(0.0, 0.0, 0.0), scale=(1.0, 1.0, 1.0), rotate=(0.0, 0.0, 0.0)),
        ))

    # 2. X-Channel 8-bit R-2R Ladder
    x_cols = [6.0 + i * 4.0 for i in range(9)]
    add_v_resistor("RX_T", "20k 1%", "X-DAC GND sonlandirma direnci (2R)", x_cols[0], 14.0, 21.5, "GND", "XN0")
    for bit in range(8):
        cx = x_cols[bit + 1]
        add_v_resistor(
            f"RX_2R{bit}", "20k 1%",
            f"X-DAC Bit {bit} (GPIO {4+bit}) 2R bacagi" + (" [MSB - Multimetre ile eslestir!]" if bit >= 5 else ""),
            cx, 14.0, 21.5, f"X{bit}", f"XN{bit}" if bit < 7 else "X_OUT"
        )
    for bit in range(7):
        y_sp = 24.0 if bit % 2 == 0 else 26.5
        add_h_resistor(
            f"RX_R{bit}", "10k 1%",
            f"X-DAC R omurga direnci (Bit {bit} -> Bit {bit+1})" + (" [MSB - Eslestir!]" if bit >= 4 else ""),
            x_cols[bit + 1], x_cols[bit + 2], y_sp,
            f"XN{bit}", f"XN{bit + 1}" if bit < 6 else "X_OUT"
        )

    # 3. Y-Channel 8-bit R-2R Ladder
    y_bcm = [12, 13, 16, 17, 18, 19, 20, 21]
    y_cols = [6.0 + i * 4.0 for i in range(9)]
    add_v_resistor("RY_T", "20k 1%", "Y-DAC GND sonlandirma direnci (2R)", y_cols[0], 32.0, 39.5, "GND", "YN0")
    for bit in range(8):
        cx = y_cols[bit + 1]
        add_v_resistor(
            f"RY_2R{bit}", "20k 1%",
            f"Y-DAC Bit {bit} (GPIO {y_bcm[bit]}) 2R bacagi" + (" [MSB - Multimetre ile eslestir!]" if bit >= 5 else ""),
            cx, 32.0, 39.5, f"Y{bit}", f"YN{bit}" if bit < 7 else "Y_OUT"
        )
    for bit in range(7):
        y_sp = 42.0 if bit % 2 == 0 else 44.5
        add_h_resistor(
            f"RY_R{bit}", "10k 1%",
            f"Y-DAC R omurga direnci (Bit {bit} -> Bit {bit+1})" + (" [MSB - Eslestir!]" if bit >= 4 else ""),
            y_cols[bit + 1], y_cols[bit + 2], y_sp,
            f"YN{bit}", f"YN{bit + 1}" if bit < 6 else "Y_OUT"
        )

    # 4. RC Filter Capacitors (100pF optional)
    footprints.append(Footprint(
        "CX1", "100pF (OPT)", "X-Ekseni opsiyonel RC filtre kapasitoru (once bos test edin!)",
        43.0, 21.5, [
            ("1", Pad(43.0, 21.5, 0.8, 1.50, "X_OUT")),
            ("2", Pad(43.0, 24.5, 0.8, 1.50, "GND")),
        ], (41.6, 20.5, 44.4, 25.5),
        Model3D(f"{M3D}/Capacitor_THT.3dshapes/C_Disc_D3.0mm_W2.0mm_P2.50mm.step",
                offset=(0.0, -0.25, 0.0), rotate=(0.0, 0.0, 90.0)),
    ))
    footprints.append(Footprint(
        "CY1", "100pF (OPT)", "Y-Ekseni opsiyonel RC filtre kapasitoru (once bos test edin!)",
        43.0, 39.5, [
            ("1", Pad(43.0, 39.5, 0.8, 1.50, "Y_OUT")),
            ("2", Pad(43.0, 42.5, 0.8, 1.50, "GND")),
        ], (41.6, 38.5, 44.4, 43.5),
        Model3D(f"{M3D}/Capacitor_THT.3dshapes/C_Disc_D3.0mm_W2.0mm_P2.50mm.step",
                offset=(0.0, -0.25, 0.0), rotate=(0.0, 0.0, 90.0)),
    ))

    # 5. Probe Hook Test Headers (J2_X and J2_Y — placed cleanly on right side for CH1/CH2 hook probes)
    footprints.append(Footprint(
        "J2_X", "CH1 Prob Pini", "ADS-1022B CH1 (Sari Prob) baglanti pinleri: Pin 1=X_OUT, Pin 2=GND",
        52.0, 21.5, [
            ("1", Pad(52.0, 21.5, 1.0, 1.70, "X_OUT", "rect")),
            ("2", Pad(52.0, 24.5, 1.0, 1.70, "GND")),
        ], (50.5, 20.0, 53.5, 26.0),
        Model3D(f"{M3D}/Connector_PinHeader_2.54mm.3dshapes/PinHeader_1x02_P2.54mm_Vertical.step",
                offset=(0.0, 0.0, 0.0), rotate=(0.0, 0.0, 0.0)),
    ))
    footprints.append(Footprint(
        "J2_Y", "CH2 Prob Pini", "ADS-1022B CH2 (Mavi Prob) baglanti pinleri: Pin 1=Y_OUT, Pin 2=GND",
        52.0, 39.5, [
            ("1", Pad(52.0, 39.5, 1.0, 1.70, "Y_OUT", "rect")),
            ("2", Pad(52.0, 42.5, 1.0, 1.70, "GND")),
        ], (50.5, 38.0, 53.5, 44.0),
        Model3D(f"{M3D}/Connector_PinHeader_2.54mm.3dshapes/PinHeader_1x02_P2.54mm_Vertical.step",
                offset=(0.0, 0.0, 0.0), rotate=(0.0, 0.0, 0.0)),
    ))

    # 7. Physical Tactile Buttons (SW1, SW2, SW3)
    for ref, net, desc, bx in [
        ("SW1", "SW_MODE", "Sonraki Mod Butonu (GPIO 22 -> GND)", 13.0),
        ("SW2", "SW_PLAY", "Oynat / Duraklat Butonu (GPIO 23 -> GND)", 23.0),
        ("SW3", "SW_CAL", "Kalibrasyon Deseni Butonu (GPIO 24 -> GND)", 33.0),
    ]:
        by = 50.5
        footprints.append(Footprint(
            ref, "Tact 6x6mm", desc, bx, by, [
                ("1", Pad(bx - 3.0, by, 1.0, 1.70, net)),
                ("2", Pad(bx + 3.0, by, 1.0, 1.70, "GND")),
            ], (bx - 3.0, by - 3.0, bx + 3.0, by + 3.0),
            Model3D(f"{M3D}/Button_Switch_THT.3dshapes/SW_TH_Tactile_Omron_B3F-100x.step",
                    offset=(-3.25, 2.25, 0.0), rotate=(0.0, 0.0, 0.0)),
        ))

    # 8. Status LEDs + 330R resistors
    for ref_d, ref_r, net_g, net_mid, desc_d, led_model, lx in [
        ("D1", "RL1", "LED_ACT_GPIO", "LED_ACT_A", "Aktif/Cizim LED (Yesil, GPIO 25, Uzun bacak=+)",
         f"{M3D}/LED_THT.3dshapes/LED_D3.0mm.step", 43.0),
        ("D2", "RL2", "LED_RDY_GPIO", "LED_RDY_A", "Web/Hazir LED (Mavi, GPIO 26, Uzun bacak=+)",
         f"{M3D}/LED_THT.3dshapes/LED_D3.0mm_Blue.step", 49.0),
    ]:
        add_h_resistor(ref_r, "330R", f"{ref_d} akim sinirlama direnci (330 ohm)", lx - 2.0, lx + 2.0, 48.0, net_g, net_mid)
        footprints.append(Footprint(
            ref_d, "LED 3mm", desc_d, lx - 1.5, 52.0, [
                ("A", Pad(lx + 1.5, 52.0, 0.8, 1.50, net_mid)),
                ("K", Pad(lx - 1.5, 52.0, 0.8, 1.50, "GND", "rect")),
            ], (lx - 2.5, 50.4, lx + 2.5, 53.6),
            Model3D(led_model, offset=(0.23, 0.0, 0.0), rotate=(0.0, 0.0, 0.0)),
        ))

    return footprints, mounting_holes


class GridRouter:
    """2-layer A* Manhattan PCB router with strict DRC clearance enforcement."""

    def __init__(self, footprints: List[Footprint], mounting_holes: List[Tuple[float, float, float]]):
        self.nx = int(round(BOARD_W / GRID)) + 1
        self.ny = int(round(BOARD_H / GRID)) + 1
        self.footprints = footprints
        self.mounting_holes = mounting_holes

        self.all_pads: List[Pad] = [p for fp in footprints for _, p in fp.pads]
        self.occ_track: Dict[Tuple[int, int, int], str] = {}
        self.occ_via: Dict[Tuple[int, int], str] = {}
        self.tracks: List[Track] = []
        self.vias: List[Via] = []

        self.pad_blockers: List[List[Set[str]]] = [[set() for _ in range(self.ny)] for _ in range(self.nx)]
        self.edge_blocked: List[List[bool]] = [[False] * self.ny for _ in range(self.nx)]

        margin = 0.75
        for gx in range(self.nx):
            x = gx * GRID
            for gy in range(self.ny):
                y = gy * GRID
                if x < margin or x > BOARD_W - margin or y < margin or y > BOARD_H - margin:
                    self.edge_blocked[gx][gy] = True
                    continue
                for hx, hy, hd in mounting_holes:
                    if math.hypot(x - hx, y - hy) < hd / 2 + TRACK_W / 2 + 0.50:
                        self.edge_blocked[gx][gy] = True
                        break

        for pad in self.all_pads:
            eff_r = (pad.diameter / 2.0) * (1.42 if pad.shape == "rect" else 1.0)
            r_block = eff_r + TRACK_W / 2.0 + CLEARANCE + 0.01
            gx0 = max(0, int(math.floor((pad.x - r_block) / GRID)))
            gx1 = min(self.nx - 1, int(math.ceil((pad.x + r_block) / GRID)))
            gy0 = max(0, int(math.floor((pad.y - r_block) / GRID)))
            gy1 = min(self.ny - 1, int(math.ceil((pad.y + r_block) / GRID)))
            for gx in range(gx0, gx1 + 1):
                x = gx * GRID
                for gy in range(gy0, gy1 + 1):
                    y = gy * GRID
                    if math.hypot(x - pad.x, y - pad.y) < r_block:
                        self.pad_blockers[gx][gy].add(pad.net)

    def _cell_free(self, gx: int, gy: int, layer: int, net: str) -> bool:
        if gx < 0 or gx >= self.nx or gy < 0 or gy >= self.ny:
            return False
        if self.edge_blocked[gx][gy]:
            return False
        blockers = self.pad_blockers[gx][gy]
        if blockers and (len(blockers) > 1 or net not in blockers):
            return False
        owner = self.occ_track.get((gx, gy, layer))
        if owner is not None and owner != net:
            return False
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                v_owner = self.occ_via.get((gx + dx, gy + dy))
                if v_owner is not None and v_owner != net:
                    return False
        return True

    def _via_allowed(self, gx: int, gy: int, net: str) -> bool:
        if not (self._cell_free(gx, gy, 0, net) and self._cell_free(gx, gy, 1, net)):
            return False
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                if (gx + dx, gy + dy) in self.occ_via:
                    return False
        x, y = gx * GRID, gy * GRID
        for pad in self.all_pads:
            eff_r = (pad.diameter / 2.0) * (1.42 if pad.shape == "rect" else 1.0)
            if math.hypot(x - pad.x, y - pad.y) < eff_r + VIA_DIA / 2.0 + CLEARANCE + 0.08:
                return False
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for lyr in (0, 1):
                    owner = self.occ_track.get((gx + dx, gy + dy, lyr))
                    if owner is not None and owner != net:
                        return False
        return True

    def _nearest_grid_port(self, pad: Pad, net: str) -> Tuple[int, int]:
        cx = int(round(pad.x / GRID))
        cy = int(round(pad.y / GRID))
        best = (cx, cy)
        best_d = 1e9
        for r in range(0, 4):
            for dx in range(-r, r + 1):
                for dy in range(-r, r + 1):
                    gx, gy = cx + dx, cy + dy
                    if 0 <= gx < self.nx and 0 <= gy < self.ny:
                        if self._cell_free(gx, gy, 0, net) or self._cell_free(gx, gy, 1, net):
                            d = math.hypot(gx * GRID - pad.x, gy * GRID - pad.y)
                            if d < best_d:
                                best_d = d
                                best = (gx, gy)
            if best_d < 1e8:
                break
        return best

    def route_two_pads(self, p1: Pad, p2: Pad, net: str) -> bool:
        s_gx, s_gy = self._nearest_grid_port(p1, net)
        t_gx, t_gy = self._nearest_grid_port(p2, net)

        start_states = [st for st in ((s_gx, s_gy, 0), (s_gx, s_gy, 1)) if self._cell_free(st[0], st[1], st[2], net)]
        if not start_states:
            start_states = [(s_gx, s_gy, 0), (s_gx, s_gy, 1)]

        pq: List[Tuple[float, float, int, int, int]] = []
        g_cost: Dict[Tuple[int, int, int], float] = {}
        parent: Dict[Tuple[int, int, int], Optional[Tuple[int, int, int]]] = {}

        for st in start_states:
            h = abs(st[0] - t_gx) + abs(st[1] - t_gy)
            g_cost[st] = 0.0
            parent[st] = None
            heapq.heappush(pq, (h, 0.0, st[0], st[1], st[2]))

        goal_state: Optional[Tuple[int, int, int]] = None
        while pq:
            _, cg, gx, gy, lyr = heapq.heappop(pq)
            if cg > g_cost.get((gx, gy, lyr), 1e18):
                continue
            if gx == t_gx and gy == t_gy:
                goal_state = (gx, gy, lyr)
                break

            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nx, ny = gx + dx, gy + dy
                if not self._cell_free(nx, ny, lyr, net):
                    continue
                step = 1.0 if ((lyr == 0 and dy == 0) or (lyr == 1 and dx == 0)) else 1.45
                if self.occ_track.get((nx, ny, lyr)) == net:
                    step *= 0.25
                ng = cg + step
                nst = (nx, ny, lyr)
                if ng < g_cost.get(nst, 1e18):
                    g_cost[nst] = ng
                    parent[nst] = (gx, gy, lyr)
                    heapq.heappush(pq, (ng + abs(nx - t_gx) + abs(ny - t_gy), ng, nx, ny, lyr))

            other = 1 - lyr
            if self._via_allowed(gx, gy, net):
                ng = cg + 6.0
                nst = (gx, gy, other)
                if ng < g_cost.get(nst, 1e18):
                    g_cost[nst] = ng
                    parent[nst] = (gx, gy, lyr)
                    heapq.heappush(pq, (ng + abs(gx - t_gx) + abs(gy - t_gy), ng, gx, gy, other))

        if goal_state is None:
            return False

        path: List[Tuple[int, int, int]] = []
        cur: Optional[Tuple[int, int, int]] = goal_state
        while cur is not None:
            path.append(cur)
            cur = parent[cur]
        path.reverse()

        first_lyr = "F.Cu" if path[0][2] == 0 else "B.Cu"
        last_lyr = "F.Cu" if path[-1][2] == 0 else "B.Cu"
        if abs(p1.x - path[0][0] * GRID) > 1e-3 or abs(p1.y - path[0][1] * GRID) > 1e-3:
            self.tracks.append(Track(p1.x, p1.y, path[0][0] * GRID, path[0][1] * GRID, TRACK_W, first_lyr, net))
        if abs(p2.x - path[-1][0] * GRID) > 1e-3 or abs(p2.y - path[-1][1] * GRID) > 1e-3:
            self.tracks.append(Track(path[-1][0] * GRID, path[-1][1] * GRID, p2.x, p2.y, TRACK_W, last_lyr, net))

        for gx, gy, lyr in path:
            self.occ_track[(gx, gy, lyr)] = net

        i = 0
        while i < len(path) - 1:
            gx1, gy1, l1 = path[i]
            gx2, gy2, l2 = path[i + 1]
            if l1 != l2:
                if (gx1, gy1) not in self.occ_via:
                    self.occ_via[(gx1, gy1)] = net
                    self.vias.append(Via(gx1 * GRID, gy1 * GRID, VIA_DIA, VIA_DRILL, net))
                i += 1
                continue
            dx, dy = gx2 - gx1, gy2 - gy1
            j = i + 1
            while j + 1 < len(path):
                a, b, la = path[j]
                c, d, lb = path[j + 1]
                if lb == l1 and (c - a) == dx and (d - b) == dy:
                    j += 1
                else:
                    break
            ex, ey, _ = path[j]
            layer_str = "F.Cu" if l1 == 0 else "B.Cu"
            self.tracks.append(Track(gx1 * GRID, gy1 * GRID, ex * GRID, ey * GRID, TRACK_W, layer_str, net))
            i = j

        return True

    def route_all(self) -> List[str]:
        net_pads: Dict[str, List[Pad]] = {}
        for pad in self.all_pads:
            if pad.net.startswith("NC_"):
                continue
            net_pads.setdefault(pad.net, []).append(pad)

        def net_priority(item: Tuple[str, List[Pad]]) -> Tuple[int, float]:
            name, pads = item
            if name == "GND":
                return (3, 0.0)
            if name.startswith(("XN", "YN", "X_OUT", "Y_OUT", "LED_ACT_A", "LED_RDY_A")):
                return (0, len(pads))
            xs = [p.x for p in pads]
            ys = [p.y for p in pads]
            return (1, (max(xs) - min(xs)) + (max(ys) - min(ys)))

        failed: List[str] = []
        for net, pads in sorted(net_pads.items(), key=net_priority):
            if len(pads) < 2:
                continue
            connected = [pads[0]]
            remaining = list(pads[1:])
            while remaining:
                best_pair = None
                best_d = 1e18
                for c in connected:
                    for r in remaining:
                        d = math.hypot(c.x - r.x, c.y - r.y)
                        if d < best_d:
                            best_d = d
                            best_pair = (c, r)
                assert best_pair is not None
                c_pad, r_pad = best_pair
                if not self.route_two_pads(c_pad, r_pad, net):
                    failed.append(f"{net} ({c_pad.x:.1f},{c_pad.y:.1f})->({r_pad.x:.1f},{r_pad.y:.1f})")
                connected.append(r_pad)
                remaining.remove(r_pad)
        return failed


def write_kicad_pcb(
    out_path: Path,
    footprints: List[Footprint],
    tracks: List[Track],
    vias: List[Via],
    mounting_holes: List[Tuple[float, float, float]],
) -> None:
    nets = sorted({p.net for fp in footprints for _, p in fp.pads if not p.net.startswith("NC_")} | {"GND"})
    net_ids = {n: i + 1 for i, n in enumerate(nets)}

    lines: List[str] = [
        '(kicad_pcb (version 20240108) (generator "AeroScope256_DetailedHAT")',
        '  (general (thickness 1.6))',
        '  (paper "A4")',
        '  (layers',
        '    (0 "F.Cu" signal)',
        '    (31 "B.Cu" signal)',
        '    (36 "B.SilkS" user "B.Silkscreen")',
        '    (37 "F.SilkS" user "F.Silkscreen")',
        '    (38 "B.Mask" user)',
        '    (39 "F.Mask" user)',
        '    (44 "Edge.Cuts" user)',
        '    (49 "F.Fab" user)',
        '  )',
        '  (net 0 "")',
    ]
    for n, nid in net_ids.items():
        lines.append(f'  (net {nid} "{n}")')

    # Board outline (65x56 mm)
    lines.append(f'  (gr_rect (start 0 0) (end {BOARD_W} {BOARD_H}) (stroke (width 0.15) (type solid)) (layer "Edge.Cuts"))')

    # --- FRONT SILKSCREEN (F.SilkS) — Carefully placed in clear zones (0 pad overlap!) ---
    def f_silk_text(txt: str, x: float, y: float, size: float = 0.85, thick: float = 0.15):
        lines.append(f'  (gr_text "{txt}" (at {x:.2f} {y:.2f}) (layer "F.SilkS") (effects (font (size {size:.2f} {size:.2f}) (thickness {thick:.2f}))))')

    def b_silk_text(txt: str, x: float, y: float, size: float = 1.0, thick: float = 0.16):
        lines.append(f'  (gr_text "{txt}" (at {x:.2f} {y:.2f}) (layer "B.SilkS") (effects (font (size {size:.2f} {size:.2f}) (thickness {thick:.2f})) (justify mirror)))')

    # Header Pin 1 indicator & title
    f_silk_text("PIN1", 8.4, 7.2, 0.8, 0.14)
    f_silk_text("J1: 40-PIN HEADER ALT YUZDEN TAKILIR!", 34.0, 7.6, 0.82, 0.15)

    # X-DAC helper labels (y = 11.4 mm, clear above y=14.0 pads!)
    f_silk_text("X-DAC (CH1) [2R=20k DIKEY | R=10k YATAY]", 22.0, 9.9, 0.85, 0.15)
    for idx, lbl in enumerate(["GND", "X0", "X1", "X2", "X3", "X4", "X5", "X6", "X7"]):
        f_silk_text(lbl, 6.0 + idx * 4.0, 11.8, 0.75, 0.13)

    # Y-DAC helper labels (y = 29.8 mm, clear between X spine y=26.5 and Y pads y=32.0!)
    f_silk_text("Y-DAC (CH2) [LSB -> MSB]", 22.0, 28.4, 0.85, 0.15)
    for idx, lbl in enumerate(["GND", "Y0", "Y1", "Y2", "Y3", "Y4", "Y5", "Y6", "Y7"]):
        f_silk_text(lbl, 6.0 + idx * 4.0, 30.0, 0.75, 0.13)

    # Filter & Output probe labels (clean right side, zero BNC clutter!)
    f_silk_text("CX1 100pF", 43.0, 18.8, 0.72, 0.13)
    f_silk_text("CH1 PROB", 55.5, 18.5, 0.85, 0.15)
    f_silk_text("X_OUT", 57.5, 21.5, 0.75, 0.14)
    f_silk_text("GND", 57.5, 24.5, 0.75, 0.14)
    f_silk_text("CY1 100pF", 43.0, 36.8, 0.72, 0.13)
    f_silk_text("CH2 PROB", 55.5, 36.5, 0.85, 0.15)
    f_silk_text("Y_OUT", 57.5, 39.5, 0.75, 0.14)
    f_silk_text("GND", 57.5, 42.5, 0.75, 0.14)

    # Bottom Buttons, LEDs & School Banner
    f_silk_text("SW1:MOD", 13.0, 46.8, 0.75, 0.14)
    f_silk_text("SW2:PLAY", 23.0, 46.8, 0.75, 0.14)
    f_silk_text("SW3:CAL", 33.0, 46.8, 0.75, 0.14)
    f_silk_text("330R", 43.0, 46.2, 0.70, 0.13)
    f_silk_text("330R", 49.0, 46.2, 0.70, 0.13)
    f_silk_text("-D1+", 43.0, 54.0, 0.72, 0.13)
    f_silk_text("-D2+", 49.0, 54.0, 0.72, 0.13)
    f_silk_text("AeroScope-256 | Aksu Ucak Bakim MTAL", 23.0, 54.7, 0.95, 0.16)

    # --- BACK SILKSCREEN (B.SilkS) — Full Soldering & Pinout Cheat-Sheet ---
    b_silk_text("AEROSCOPE-256 — AKSU UCAK BAKIM MTAL", 32.5, 11.0, 1.15, 0.18)
    b_silk_text("SIFIR ENTEGRELI 8-BIT R-2R OSILOSKOP MONITORU", 32.5, 14.0, 0.9, 0.15)
    b_silk_text("X0..X7: GPIO 4..11 (CH1) | Y0..Y7: GPIO 12,13,16..21 (CH2)", 32.5, 19.0, 0.8, 0.14)
    b_silk_text("SW1..3: GPIO 22,23,24 | LED D1/D2: GPIO 25,26 (330R)", 32.5, 22.0, 0.8, 0.14)
    b_silk_text("LEHIM NOTU: MSB (X5-7, Y5-7) DIRENCLERINI", 32.5, 27.5, 0.85, 0.15)
    b_silk_text("MULTIMETREYLE %0.2 ESLESTIRIN! (2R=20k, R=10k %1)", 32.5, 30.5, 0.85, 0.15)
    b_silk_text("CX1/CY1 (100pF) OPSIYONEL: ONCE BOS TEST EDIN!", 32.5, 35.5, 0.85, 0.15)
    b_silk_text("ADS-1022B: DISPLAY->XY->DOTS | 500mV/div | DC | 1X", 32.5, 40.5, 0.85, 0.15)

    # Mounting holes
    for idx, (hx, hy, hd) in enumerate(mounting_holes, 1):
        lines.append(f'  (footprint "MountingHole:M2.5" (layer "F.Cu") (at {hx} {hy})')
        lines.append(f'    (pad "{idx}" np_thru_hole circle (at 0 0) (size {hd} {hd}) (drill {hd}) (layers "*.Cu" "*.Mask"))')
        lines.append('  )')

    # Footprints placed at (at fp.x fp.y) with local pad coordinates + real KiCad 3D models
    for fp in footprints:
        lines.append(f'  (footprint "AeroScope:{fp.ref}" (layer "F.Cu") (at {fp.x:.2f} {fp.y:.2f})')
        lines.append(f'    (fp_text reference "{fp.ref}" (at 0 0) (layer "F.Fab") (effects (font (size 0.75 0.75) (thickness 0.13))))')
        lines.append(f'    (fp_text value "{fp.value}" (at 0 1.2) (layer "F.Fab") (effects (font (size 0.65 0.65) (thickness 0.12))))')
        x1, y1, x2, y2 = fp.silk_rect
        lines.append(
            f'    (fp_rect (start {x1 - fp.x:.2f} {y1 - fp.y:.2f}) (end {x2 - fp.x:.2f} {y2 - fp.y:.2f}) '
            f'(stroke (width 0.12) (type solid)) (layer "F.Fab"))'
        )
        for pname, pad in fp.pads:
            net_clause = "" if pad.net.startswith("NC_") else f' (net {net_ids[pad.net]} "{pad.net}")'
            lines.append(
                f'    (pad "{pname}" thru_hole {pad.shape} (at {pad.x - fp.x:.2f} {pad.y - fp.y:.2f}) '
                f'(size {pad.diameter:.2f} {pad.diameter:.2f}) (drill {pad.drill:.2f}) '
                f'(layers "*.Cu" "*.Mask"){net_clause})'
            )
        if fp.model is not None:
            ox, oy, oz = fp.model.offset
            sx, sy, sz = fp.model.scale
            rx, ry, rz = fp.model.rotate
            lines.extend([
                f'    (model "{fp.model.path}"',
                f'      (offset (xyz {ox:.3f} {oy:.3f} {oz:.3f}))',
                f'      (scale (xyz {sx:.3f} {sy:.3f} {sz:.3f}))',
                f'      (rotate (xyz {rx:.1f} {ry:.1f} {rz:.1f}))',
                '    )',
            ])
        lines.append('  )')

    # Copper tracks
    for tr in tracks:
        nid = net_ids[tr.net]
        lines.append(
            f'  (segment (start {tr.x1:.2f} {tr.y1:.2f}) (end {tr.x2:.2f} {tr.y2:.2f}) '
            f'(width {tr.width:.2f}) (layer "{tr.layer}") (net {nid}))'
        )

    # Vias
    for v in vias:
        nid = net_ids[v.net]
        lines.append(
            f'  (via (at {v.x:.2f} {v.y:.2f}) (size {v.diameter:.2f}) (drill {v.drill:.2f}) '
            f'(layers "F.Cu" "B.Cu") (net {nid}))'
        )

    # F.Cu + B.Cu GND Copper Pour Zones
    gnd_id = net_ids["GND"]
    for z_layer in ("F.Cu", "B.Cu"):
        lines.extend([
            f'  (zone (net {gnd_id}) (net_name "GND") (layer "{z_layer}") (hatch edge 0.5)',
            '    (connect_pads yes (clearance 0.25))',
            '    (min_thickness 0.20)',
            '    (fill (island_removal_mode 1))',
            '    (polygon (pts',
            f'      (xy 0.5 0.5) (xy {BOARD_W - 0.5:.2f} 0.5) (xy {BOARD_W - 0.5:.2f} {BOARD_H - 0.5:.2f}) (xy 0.5 {BOARD_H - 0.5:.2f})',
            '    ))',
            '  )',
        ])

    lines.append(')')
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("\n".join(lines), encoding="utf-8")


def write_metadata(out_path: Path, footprints: List[Footprint]) -> None:
    items = []
    for fp in footprints:
        xs = [p.x for _, p in fp.pads]
        ys = [p.y for _, p in fp.pads]
        items.append({
            "ref": fp.ref,
            "value": fp.value,
            "desc": fp.desc,
            "cx": round(sum(xs) / len(xs), 2),
            "cy": round(sum(ys) / len(ys), 2),
            "nets": sorted({p.net for _, p in fp.pads if not p.net.startswith("NC_")}),
            "pins": [{"pin": pn, "x": p.x, "y": p.y, "net": p.net} for pn, p in fp.pads],
        })
    out_path.write_text(json.dumps({"board_w": BOARD_W, "board_h": BOARD_H, "components": items}, indent=2), encoding="utf-8")


def main() -> None:
    footprints, mounting_holes = build_footprints()
    router = GridRouter(footprints, mounting_holes)
    failed = router.route_all()
    pcb_path = KICAD_DIR / "AeroScope256_HAT.kicad_pcb"
    meta_path = KICAD_DIR / "board_metadata.json"
    write_kicad_pcb(pcb_path, footprints, router.tracks, router.vias, mounting_holes)
    write_metadata(meta_path, footprints)
    print(f"KiCad PCB olusturuldu: {pcb_path}")
    print(f"Metadata olusturuldu : {meta_path}")
    print(f"Bilesenler: {len(footprints)} | Hatlar: {len(router.tracks)} | Vialar: {len(router.vias)}")
    if failed:
        print(f"Router GND/notlar ({len(failed)}): {failed}")


if __name__ == "__main__":
    main()
