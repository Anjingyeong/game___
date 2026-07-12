# Active multiview inputs

**Status: BLOCKED — no valid full-body multiview set.**

Previous **clipped** crops and Hunyuan meshes were archived to:

`baseline/failure/clipped-front-2026-07-12/`

Do **not** put incomplete or edge-clipped character frames here.

## Requirements (first model)

1. Full body visible in **front / left / right / back**
2. Every silhouette edge ≥ **10–15%** margin from the image border
3. **No** bag, pudding, or cart
4. Scarf: **simple band** only, or **omit** for the first shape
5. **No** upscale-only or inpaint repair of clipped art
6. Prefer native ≥1024 with the character fully inside the safe margin

When ready, place:

- `front.png`
- `left.png`
- `right.png`
- `back.png`

Then:

```powershell
py -3 art-tests/mongle-3d-poc/scripts/validate_inputs.py
# only if the gate prints OK / exit 0:
py -3 art-tests/mongle-3d-poc/scripts/run_hunyuan_mv.py
```
