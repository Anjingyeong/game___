# Mongle 3D POC — generation status

**Generation: STOPPED** until full-body multiview inputs pass the gate.

| Item | Location / note |
|------|------------------|
| Failure archive | `baseline/failure/clipped-front-2026-07-12/` |
| Failure report | `baseline/failure/clipped-front-2026-07-12/FAILURE_REPORT.md` |
| Active inputs | `input/` — empty of PNGs; see `input/README.md` |
| Active “success” meshes | **none** (moved out of `output/hunyuan-*`) |
| Input gate | `scripts/validate_inputs.py` |
| Gate config | `scripts/input_gate_config.json` |

## Causes (clipped baseline)

- Front (and related crops) cut the **right torso and bottom**.
- The model treated the crop edge as the character outline → **flat cut mesh**.
- Shape-only (no texture) was expected for that experiment.
- Single front cannot guarantee side/back quality.

## Bans

- No Blender salvage of cut meshes.
- No upscale / inpaint “repair” of clipped crops.
- No Hunyuan run until the gate passes.

## First-model input rules

- Full body in frame; **10–15% margin** on all silhouette sides.
- No bag / pudding / cart.
- Scarf: simple band or omit.
