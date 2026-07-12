#!/usr/bin/env python3
"""Gate Mongle multiview inputs before any Hunyuan/TripoSR run.

Checks:
- required front/left/right/back files exist
- non-background content (silhouette proxy) stays ≥ min_margin from image edges
- optional prop-policy metadata file if present
- refuses generation when active set is missing or clipped

Does NOT upscale/inpaint. Does NOT invent pixels.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

POC = Path(__file__).resolve().parents[1]
INPUT = POC / "input"
CONFIG_PATH = Path(__file__).resolve().parent / "input_gate_config.json"


def load_config() -> dict:
    return json.loads(CONFIG_PATH.read_text(encoding="utf-8"))


def content_bbox(im: Image.Image, bg_thresh: int = 248) -> tuple[int, int, int, int] | None:
    """Axis-aligned bbox of non-near-white pixels (content proxy)."""
    rgb = np.asarray(im.convert("RGB"), dtype=np.uint8)
    # near-white / cream sheet treated as background
    mask = ~((rgb[:, :, 0] >= bg_thresh) & (rgb[:, :, 1] >= bg_thresh - 5) & (rgb[:, :, 2] >= bg_thresh - 15))
    ys, xs = np.where(mask)
    if len(xs) == 0:
        return None
    return int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())


def margin_fractions(im: Image.Image) -> dict:
    w, h = im.size
    bb = content_bbox(im)
    if bb is None:
        return {
            "ok": False,
            "error": "no non-background content detected",
            "left": 0.0,
            "right": 0.0,
            "top": 0.0,
            "bottom": 0.0,
            "bbox": None,
        }
    x0, y0, x1, y1 = bb
    left = x0 / w
    right = (w - 1 - x1) / w
    top = y0 / h
    bottom = (h - 1 - y1) / h
    return {
        "ok": True,
        "left": round(left, 4),
        "right": round(right, 4),
        "top": round(top, 4),
        "bottom": round(bottom, 4),
        "min_margin": round(min(left, right, top, bottom), 4),
        "bbox_xyxy": [x0, y0, x1, y1],
        "size": [w, h],
    }


def edge_touch_clip(margins: dict, touch_eps: float = 0.02) -> list[str]:
    """Flag views where content hugs an edge (classic crop-cut failure mode)."""
    issues = []
    if not margins.get("ok"):
        return [margins.get("error", "invalid")]
    for side in ("left", "right", "top", "bottom"):
        if margins[side] < touch_eps:
            issues.append(f"content near {side} edge (margin={margins[side]})")
    return issues


def validate_view(path: Path, min_margin: float) -> dict:
    if not path.exists():
        return {"path": str(path), "exists": False, "pass": False, "errors": ["missing file"]}
    im = Image.open(path)
    w, h = im.size
    m = margin_fractions(im)
    errors = []
    if w < 512 or h < 512:
        errors.append(f"image too small {w}x{h} (min 512; prefer 1024+ native full-body)")
    if not m.get("ok"):
        errors.append(m.get("error", "content detect failed"))
    else:
        if m["min_margin"] < min_margin:
            errors.append(
                f"min margin {m['min_margin']} < required {min_margin} "
                f"(need ≥10–15% on all sides; full body inside safe zone)"
            )
        errors.extend(edge_touch_clip(m))
    return {
        "path": str(path),
        "exists": True,
        "pass": len(errors) == 0,
        "margins": m,
        "errors": errors,
    }


def validate_prop_policy(cfg: dict, meta_path: Path | None = None) -> dict:
    """Machine-checkable prop policy.

    If input/props_declared.json exists, enforce disallowed props are false/absent.
    If missing, gate still passes with a warning that human must follow first-model rules.
    """
    disallow = list(cfg.get("first_model_props", {}).get("disallow", []))
    result = {
        "pass": True,
        "warnings": [],
        "errors": [],
        "disallow": disallow,
        "scarf_policy": cfg.get("first_model_props", {}).get("scarf_policy"),
    }
    meta_path = meta_path or (INPUT / "props_declared.json")
    if not meta_path.exists():
        result["warnings"].append(
            "props_declared.json missing — ensure no bag/pudding/cart; scarf simple or omit"
        )
        return result
    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    for name in disallow:
        # treat truthy keys as present
        if meta.get(name) is True or meta.get(name) == "present":
            result["pass"] = False
            result["errors"].append(f"disallowed prop declared present: {name}")
    scarf = meta.get("scarf", "omit")
    if scarf not in ("omit", "simple_band", "none", False, None):
        if scarf in ("complex", "full", "bow_complex"):
            result["pass"] = False
            result["errors"].append(f"scarf policy violated: {scarf} (use simple_band or omit)")
    return result


def validate_input_dir(input_dir: Path | None = None, cfg: dict | None = None) -> dict:
    cfg = cfg or load_config()
    input_dir = Path(input_dir or INPUT)
    min_margin = float(cfg.get("min_margin_fraction", 0.10))
    views = {}
    all_pass = True
    errors: list[str] = []

    required = cfg.get("required_views", ["front", "left", "right", "back"])
    for name in required:
        path = input_dir / f"{name}.png"
        v = validate_view(path, min_margin=min_margin)
        views[name] = v
        if not v["pass"]:
            all_pass = False
            for e in v["errors"]:
                errors.append(f"{name}: {e}")

    props = validate_prop_policy(cfg, input_dir / "props_declared.json")
    if not props["pass"]:
        all_pass = False
        errors.extend(props["errors"])

    # Explicit block if no views at all
    if not any(views[n]["exists"] for n in required):
        all_pass = False
        errors.insert(
            0,
            "blocked: needs full-body multiview inputs "
            "(front/left/right/back) meeting 10–15% margin; "
            "generation stopped (see baseline/failure)",
        )

    return {
        "pass": all_pass,
        "blocked": not all_pass,
        "message": (
            "OK — inputs pass gate; Hunyuan3D-2mv shape-only may run"
            if all_pass
            else "BLOCKED — do not run 3D generation"
        ),
        "min_margin_fraction": min_margin,
        "views": views,
        "props": props,
        "errors": errors,
        "policy": {
            "no_upscale_inpaint_repair": True,
            "no_blender_salvage_of_cut_meshes": True,
            "shape_only_first": True,
            "texture_only_after_shape_ok": True,
        },
    }


def main(argv: list[str] | None = None) -> int:
    argv = argv if argv is not None else sys.argv[1:]
    input_dir = Path(argv[0]) if argv else INPUT
    result = validate_input_dir(input_dir)
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0 if result["pass"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
