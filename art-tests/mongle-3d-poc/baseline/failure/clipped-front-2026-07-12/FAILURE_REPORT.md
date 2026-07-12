# Failure baseline — clipped front → flat cut mesh

**Archive path:** `baseline/failure/clipped-front-2026-07-12/`  
**Date:** 2026-07-12  
**Status:** NOT a usable deliverable. Do not open these meshes as “current Mongle” or try to fix them in Blender.

## What was archived

| Kind | Path under this folder |
|------|-------------------------|
| Clipped multiview inputs | `input/front.png`, `left.png`, `right.png`, `back.png`, raw crops |
| Hunyuan mini shape | `output/hunyuan-mini/mongle_shape.glb` (+ obj, raw, generation.json) |
| Hunyuan multiview shape | `output/hunyuan-mv/mongle_multiview.glb` (+ obj, raw, generation.json) |
| Logs / prior notes | `reports/` |

## Root cause (matches observed failure)

1. **`front.png` (and turnaround crops) clipped the character** — right torso and bottom of the body were cut by the crop / frame edge.
2. Image-to-3D treated that **vertical crop edge as a real silhouette**, so the mesh grew a **flat cut face** instead of a full rounded body.
3. The run was **shape-only** (no texture). Missing texture on that result is **normal**, not a separate bug.
4. Even with left/right/back files present, those crops came from the same low-res turnaround strip and **could not guarantee side/back quality**; a **single reliable front** was never available.
5. **Do not salvage** the cut mesh in Blender (no forced hole-fill / sculpt “as if” the body existed).
6. **Do not upscale** or **inpaint** the clipped images to invent missing pixels.

## Policy going forward

- **3D generation is stopped** until full-body front / left / right / back inputs pass `scripts/validate_inputs.py`.
- First model: **no bag, pudding, cart**; scarf **simple band or omitted**.
- When valid multiview exists: **Hunyuan3D-2mv shape-only first**; texture only after front/side/back shape looks acceptable; then F/L/B/R screenshots for comparison.

## How to resume

1. Export complete orthographic views from the design tool (native ≥1024 preferred).
2. Drop into `art-tests/mongle-3d-poc/input/{front,left,right,back}.png`.
3. Run `validate_inputs.py` (must exit 0).
4. Run `run_hunyuan_mv.py` (shape-only gate inside).
