# Mongle image-to-3D POC — COMPARISON

**Date:** 2026-07-12  
**Branch:** `feat/mongle-3d-poc`  
**Character:** 몽글이 (concept sheet design reference only; full sheet never used as a single 3D prompt)

## Inputs

| File | Source | Notes |
|------|--------|-------|
| `input/front.png` | Concept TURNAROUND front crop | 1024², Lanczos upscale from ~180×240 native |
| `input/right.png` | TURNAROUND side | same |
| `input/back.png` | TURNAROUND back | same |
| `input/left.png` | **MIRRORED** from side/right | true left ortho not on sheet |
| `reference/mongle_concept_sheet.png` | `mongle.png` copy | design only |

**Quality caveats:** native turnaround panels are low-res (~200px). Production should re-export orthographic views at native ≥1024 without upscale. Mirror left is flagged in `reports/input_prep.json`.

## Environment (summary)

See `reports/environment.md`.

- Windows 11, Python 3.14.2, torch 2.11.0+cu128
- GPU: **NVIDIA GeForce RTX 5060**, ~8 GiB VRAM (CUDA available)
- Blender: **not installed**
- Tools: `tools/Hunyuan3D-2` (hy3dgen 2.0.2), `tools/TripoSR` (clone; run blocked)

## Results table

| 항목 | Hunyuan mini | Hunyuan multiview | TripoSR |
| --- | ---: | ---: | ---: |
| 설치 성공 | Yes | Yes | Partial (clone OK; runtime deps fail) |
| 실행 시간 | **1401 s** (~23 min incl. download) | **422 s** shape | N/A (failed before mesh) |
| 최대 VRAM | **4.36 GiB** | **5.40 GiB** | N/A |
| 얼굴 유사도 | Good silhouette front (shape-only) | Better multi-angle consistency expected | N/A |
| 실루엣 | Usable chubby-cat mass | Higher poly; extents ~1.3×2.0×1.7 | N/A |
| 뒷면 품질 | Single-view estimate | Guided by back.png | N/A |
| 팔다리 분리 | Soft fused limbs typical of mini | Improved vs mini (needs Blender check) | N/A |
| 텍스처 | Not run (shape-only stage) | **Failed** (`No module named 'xatlas'`; native build blocked on this host) | N/A |
| Blender 수정 난이도 | Medium (cleanup + UV/paint) | Medium–High (dense mesh 360k verts) | N/A |
| 최종 추천 | Secondary baseline | **Primary shape candidate** | Not usable here |

### Mesh stats

| Run | Vertices | Faces | Outputs |
| --- | ---: | ---: | --- |
| mini | 208 160 | 794 072 | `output/hunyuan-mini/mongle_shape.{glb,obj}` |
| multiview | 360 630 | 1 388 416 | `output/hunyuan-mv/mongle_multiview.{glb,obj}` |
| TripoSR | — | — | failed — see `output/triposr/generation.json` |

### Failure notes

1. **Texture (Hunyuan Paint):** `xatlas` requires a C++/nmake build; not available on this Python 3.14 Windows env without MSVC toolset. Shape QC passed but textured GLB not produced.
2. **TripoSR:** needs `torchmcubes` (native) and transformers≈4.35 DINO key layout; current env has transformers 5.x → state_dict key mismatch. Not forced to CPU thrash.
3. **Blender turntables:** Blender not installed → `previews/*-turntable.mp4` skipped; documented.

## Shape QC (multiview)

- Closed mass with non-degenerate bounds: **pass** (logged in `generation.json`)
- Visual Blender inspection pending (no Blender on host)
- Recommend manual check for double-face, floor junk, bag/scarf fusion after download

## Verdict

**Blender 수정을 거치면 사용 가능**

Rationale: Hunyuan-2mini and Hunyuan-2mv both produced real meshes within 8 GiB VRAM using low-vram turbo settings. Multiview is the better shape candidate. Texture pipeline and TripoSR baseline did not complete in this environment; inputs are concept-sheet crops (upscaled + mirrored left). For production character lock: re-export clean ≥1024 orthos, install Blender for cleanup, and either build `xatlas` or paint UVs in Blender.

## Regen commands

```powershell
$py = "art-tests/mongle-3d-poc/.venv/Scripts/python.exe"
$env:HF_HOME = "art-tests/mongle-3d-poc/hf-cache"
& $py art-tests/mongle-3d-poc/scripts/run_hunyuan_mini.py
& $py art-tests/mongle-3d-poc/scripts/run_hunyuan_mv.py
# optional after MSVC + xatlas / transformers pin:
# & $py art-tests/mongle-3d-poc/scripts/run_triposr.py
# & $py art-tests/mongle-3d-poc/scripts/run_blender_turntables.py
```
