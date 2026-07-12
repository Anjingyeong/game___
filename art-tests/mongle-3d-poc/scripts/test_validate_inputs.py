#!/usr/bin/env python3
"""Unit tests for validate_inputs gate — drives real margin / prop checks (no always-pass)."""
from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS))
import validate_inputs  # noqa: E402

POC = Path(__file__).resolve().parents[1]


def _draw_char(path: Path, size: int = 512, margin_frac: float = 0.15) -> None:
    """Draw a simple dark blob inset by margin_frac on white."""
    im = Image.new("RGB", (size, size), (255, 255, 255))
    d = ImageDraw.Draw(im)
    m = int(size * margin_frac)
    d.ellipse((m, m, size - m - 1, size - m - 1), fill=(40, 40, 40))
    im.save(path)


def _draw_clipped(path: Path, size: int = 512) -> None:
    """Content touches right and bottom edges (failure mode)."""
    im = Image.new("RGB", (size, size), (255, 255, 255))
    d = ImageDraw.Draw(im)
    d.ellipse((80, 40, size - 1, size - 1), fill=(40, 40, 40))
    im.save(path)


def test_margin_ok():
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        for name in ("front", "left", "right", "back"):
            _draw_char(td / f"{name}.png", margin_frac=0.15)
        r = validate_inputs.validate_input_dir(td)
        assert r["pass"] is True, r
        for name in ("front", "left", "right", "back"):
            assert r["views"][name]["margins"]["min_margin"] >= 0.10, r["views"][name]


def test_margin_fail_clipped():
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        for name in ("front", "left", "right", "back"):
            _draw_clipped(td / f"{name}.png")
        r = validate_inputs.validate_input_dir(td)
        assert r["pass"] is False, r
        assert r["blocked"] is True
        assert any("margin" in e or "edge" in e for e in r["errors"]), r["errors"]


def test_missing_views_blocked():
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        r = validate_inputs.validate_input_dir(td)
        assert r["pass"] is False, r
        assert any("blocked" in e.lower() or "missing" in e.lower() for e in r["errors"]), r


def test_disallowed_prop_declared():
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        for name in ("front", "left", "right", "back"):
            _draw_char(td / f"{name}.png", margin_frac=0.15)
        (td / "props_declared.json").write_text(
            json.dumps({"bag": True, "scarf": "omit"}), encoding="utf-8"
        )
        r = validate_inputs.validate_input_dir(td)
        assert r["pass"] is False, r
        assert any("bag" in e for e in r["errors"]), r


def test_active_poc_input_is_blocked():
    """Real active input/ after archive should refuse generation."""
    r = validate_inputs.validate_input_dir(POC / "input")
    assert r["pass"] is False, r
    assert r["blocked"] is True, r
    print("active input gate:", r["message"], "errors=", r["errors"][:3])


def main() -> int:
    test_margin_ok()
    print("PASS test_margin_ok")
    test_margin_fail_clipped()
    print("PASS test_margin_fail_clipped")
    test_missing_views_blocked()
    print("PASS test_missing_views_blocked")
    test_disallowed_prop_declared()
    print("PASS test_disallowed_prop_declared")
    test_active_poc_input_is_blocked()
    print("PASS test_active_poc_input_is_blocked")
    print("ALL_GATE_TESTS_PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
