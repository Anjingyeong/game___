#!/usr/bin/env python3
"""Crop Mongle multiview inputs from concept sheet (design reference only)."""
from __future__ import annotations

import json
import shutil
from pathlib import Path

from PIL import Image, ImageOps

POC = Path(__file__).resolve().parents[1]
REPO = POC.parents[1]


def fit(im: Image.Image, target: int = 1024, fill: float = 0.90):
    sw, sh = im.size
    scale = (target * fill) / max(sw, sh)
    nw, nh = max(1, int(sw * scale)), max(1, int(sh * scale))
    resized = im.resize((nw, nh), Image.Resampling.LANCZOS)
    canvas = Image.new("RGB", (target, target), (255, 255, 255))
    canvas.paste(resized, ((target - nw) // 2, (target - nh) // 2))
    return canvas, {
        "native_crop_px": [sw, sh],
        "scale_factor": round(scale, 3),
        "upscaled_from_concept_crop": scale > 1.01,
    }


def main() -> None:
    sheet_src = REPO / "mongle.png"
    ref = POC / "reference" / "mongle_concept_sheet.png"
    ref.parent.mkdir(parents=True, exist_ok=True)
    if sheet_src.exists() and not ref.exists():
        shutil.copy2(sheet_src, ref)
    src = Image.open(ref).convert("RGB")
    (POC / "input").mkdir(parents=True, exist_ok=True)

    # TURNAROUND row on 1402x1122 concept sheet
    crops = {
        "front": (720, 115, 900, 355),
        "right": (955, 115, 1130, 355),
        "back": (1185, 115, 1360, 355),
    }
    meta = {
        "concept_sheet": str(ref.as_posix()),
        "concept_sheet_NOT_used_as_single_3d_input": True,
        "bg_method": "pad_white_keep_crop_pixels",
        "quality_caveats": [
            "Native turnaround panels ~180-220px; Lanczos upscale to fill 1024 for model input.",
            "Re-export orthographic views at native >=1024 for production.",
            "left.png is mirrored from side panel.",
        ],
    }
    for name, box in crops.items():
        raw = src.crop(box)
        raw.save(POC / "input" / f"_raw_{name}.png")
        out, info = fit(raw)
        out.save(POC / "input" / f"{name}.png")
        meta[name] = {**info, "box_xyxy": list(box), "path": f"input/{name}.png", "mirror_flag": False}

    left_raw = ImageOps.mirror(src.crop(crops["right"]))
    left_out, li = fit(left_raw)
    left_out.save(POC / "input" / "left.png")
    meta["left"] = {
        **li,
        "path": "input/left.png",
        "mirror_flag": True,
        "mirrored_from": "right",
        "mirror_note": "TRUE_MIRROR: left orthographic not on concept sheet.",
    }
    (POC / "reports").mkdir(parents=True, exist_ok=True)
    (POC / "reports" / "input_prep.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(meta, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
