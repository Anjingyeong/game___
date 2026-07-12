#!/usr/bin/env python3
"""Tests that drive the real mesh_cleanup module on real (or synthetic multi-component) meshes."""
from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

import numpy as np
import trimesh

# ensure scripts dir on path
SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS))
import mesh_cleanup  # noqa: E402

POC = Path(__file__).resolve().parents[1]


def _main_plus_floaters() -> trimesh.Trimesh:
    # icosphere has many faces; single box floaters are small
    a = trimesh.creation.icosphere(subdivisions=3, radius=1.0)
    b = trimesh.creation.box(extents=(0.1, 0.1, 0.1))
    b.apply_translation([5.0, 0, 0])  # separate floater
    return trimesh.util.concatenate([a, b])


def test_analyze_detects_floaters():
    m = _main_plus_floaters()
    stats = mesh_cleanup.analyze_components(m)
    assert stats["components"] >= 2, stats
    assert stats["floater_face_pct"] > 0, stats
    assert stats["main_faces"] > stats["floater_faces"], stats


def test_keep_largest_strips_floater():
    m = _main_plus_floaters()
    cleaned = mesh_cleanup.keep_largest_component(m)
    stats = mesh_cleanup.analyze_components(cleaned)
    assert stats["components"] == 1, stats
    assert stats["floater_face_pct"] == 0.0, stats
    assert stats["main_faces"] > 12, stats


def test_raw_qc_fails_high_floater_pct():
    # many equal-size floaters so floater_face_pct is high
    parts = [trimesh.creation.box(extents=(1, 1, 1))]
    for i in range(20):
        t = trimesh.creation.box(extents=(1, 1, 1))
        t.apply_translation([3 + i * 2.0, 0, 0])
        parts.append(t)
    m = trimesh.util.concatenate(parts)
    qc = mesh_cleanup.shape_qc(m, cleaned=False, max_floater_face_pct=5.0)
    assert qc["pass"] is False, qc
    assert any("floater_face_pct" in n for n in qc["notes"]), qc


def test_clean_and_export_on_synthetic(tmp_path: Path | None = None):
    if tmp_path is None:
        tmp_path = Path(tempfile.mkdtemp())
    m = _main_plus_floaters()
    raw_path = tmp_path / "raw.glb"
    m.export(str(raw_path))
    out_glb = tmp_path / "clean.glb"
    out_obj = tmp_path / "clean.obj"
    result = mesh_cleanup.clean_and_export(raw_path, out_glb, out_obj, raw_glb=tmp_path / "preserved_raw.glb")
    assert result["pass"] is True, result
    assert out_glb.exists() and out_glb.stat().st_size > 0
    assert out_obj.exists() and out_obj.stat().st_size > 0
    reloaded = trimesh.load(str(out_glb), force="mesh")
    stats = mesh_cleanup.analyze_components(reloaded)
    assert stats["components"] == 1, stats
    assert result["raw_qc"]["stats"]["components"] >= 2
    assert result["mesh"]["raw_floater_face_pct"] > 0


def test_shipped_glb_if_present():
    """Drive cleanup against real mini/mv deliverables when they exist (no hard-coded counts)."""
    mini = POC / "output" / "hunyuan-mini" / "mongle_shape.glb"
    if not mini.exists():
        print("SKIP shipped mini glb missing")
        return
    m = trimesh.load(str(mini), force="mesh")
    # After clean pass, primary should be single-component; if still multi, fail test
    stats = mesh_cleanup.analyze_components(m)
    # Accept either already-cleaned (1 component) or document raw junk for regenerate
    print("shipped mini components", stats["components"], "floater_pct", stats["floater_face_pct"])
    if stats["components"] > 1:
        # cleanup path must fix it
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "c.glb"
            r = mesh_cleanup.clean_and_export(m, out)
            assert r["pass"], r
            cstats = mesh_cleanup.analyze_components(trimesh.load(str(out), force="mesh"))
            assert cstats["components"] == 1, cstats
            assert cstats["floater_face_pct"] < 0.5, cstats


def main() -> int:
    test_analyze_detects_floaters()
    print("PASS test_analyze_detects_floaters")
    test_keep_largest_strips_floater()
    print("PASS test_keep_largest_strips_floater")
    test_raw_qc_fails_high_floater_pct()
    print("PASS test_raw_qc_fails_high_floater_pct")
    test_clean_and_export_on_synthetic()
    print("PASS test_clean_and_export_on_synthetic")
    test_shipped_glb_if_present()
    print("PASS test_shipped_glb_if_present")
    print("ALL TESTS PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
