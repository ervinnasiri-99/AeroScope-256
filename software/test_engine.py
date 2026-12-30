"""Automated verification suite for AeroScope-256."""

from __future__ import annotations

import zipfile
from pathlib import Path

import numpy as np

from media_converter import frame_gray_to_xy
from vector_engine import (
    render_3d_jet_frame,
    render_calibration_frame,
    render_text_frame,
)
from web_app import create_app


def test_vector_text_turkish():
    xs, ys = render_text_frame("AKSU UÇAK\nBAKIM MTAL\nAEROSCOPE-256")
    assert xs.dtype == np.uint8 and ys.dtype == np.uint8
    assert len(xs) == len(ys) and len(xs) > 200
    assert int(xs.min()) >= 0 and int(xs.max()) <= 255
    assert int(ys.min()) >= 0 and int(ys.max()) <= 255


def test_3d_jet_and_calibration():
    jx, jy = render_3d_jet_frame(0.75)
    assert len(jx) > 150 and len(jx) == len(jy)
    cx, cy = render_calibration_frame()
    assert len(cx) > 200 and len(cx) == len(cy)


def test_image_edge_extraction():
    img = np.zeros((128, 128), dtype=np.uint8)
    img[32:96, 32:96] = 255
    xs, ys = frame_gray_to_xy(img, max_points=600)
    assert len(xs) > 50 and len(xs) <= 600
    assert xs.dtype == np.uint8 and ys.dtype == np.uint8


def test_flask_web_api():
    app = create_app()
    client = app.test_client()

    r = client.get("/")
    assert r.status_code == 200
    assert b"AeroScope-256" in r.data

    assert client.post("/api/text", json={"text": "AKSU MTAL"}).status_code == 200
    assert client.post("/api/mode", json={"mode": "jet3d"}).status_code == 200
    rm = client.post("/api/multimeter", json={"x": 128, "y": 255})
    assert rm.status_code == 200
    data = rm.get_json()
    assert abs(data["expected_vx"] - 1.656) < 0.02
    assert abs(data["expected_vy"] - 3.30) < 0.02

    rf = client.get("/api/frame")
    assert rf.status_code == 200
    fjson = rf.get_json()
    assert fjson["count"] >= 1
    app.config["ENGINE"].shutdown()


def test_kicad_and_gerber_deliverables():
    root = Path(__file__).resolve().parent.parent / "hardware"
    pcb = root / "kicad" / "AeroScope256_HAT.kicad_pcb"
    gz = root / "gerbers" / "AeroScope256_HAT_Gerbers.zip"
    assert pcb.exists() and pcb.stat().st_size > 2000
    assert gz.exists() and gz.stat().st_size > 1000

    with zipfile.ZipFile(gz, "r") as zf:
        names = set(zf.namelist())
    expected = {
        "AeroScope256_HAT-F_Cu.gtl",
        "AeroScope256_HAT-B_Cu.gbl",
        "AeroScope256_HAT-F_Mask.gts",
        "AeroScope256_HAT-B_Mask.gbs",
        "AeroScope256_HAT-F_Silkscreen.gto",
        "AeroScope256_HAT-Edge_Cuts.gm1",
        "AeroScope256_HAT.drl",
    }
    assert expected.issubset(names)
