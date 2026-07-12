# Mongle image-to-3D POC — COMPARISON

**Date:** 2026-07-12 (updated after clipped-front failure archive)  
**Branch:** `feat/mongle-3d-poc`  
**Character:** 몽글이 (concept sheet design reference only; full sheet never used as a single 3D prompt)

> **ACTIVE GENERATION STOPPED.** Prior mini/mv meshes and clipped inputs are archived under  
> `baseline/failure/clipped-front-2026-07-12/` and are **not** current deliverables.  
> See `reports/STATUS.md` and that folder’s `FAILURE_REPORT.md`.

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

## Mesh integrity (critical)

Raw Hunyuan exports were **multi-component junk-heavy**. QC now uses `scripts/mesh_cleanup.py`:

1. Count connected components / floater face %
2. Fail raw QC if floater_face_pct > 5%
3. **Auto-strip to largest component** for primary `mongle_*.glb` / `.obj`
4. Preserve uncleaned sidecars as `*_raw.glb`
5. Texture (if any) only after cleaned QC pass

| Metric | Hunyuan mini (raw → clean) | Hunyuan multiview (raw → clean) | TripoSR |
| --- | ---: | ---: | ---: |
| Components | **377 759 → 1** | **667 153 → 1** | N/A |
| Floater face % | **47.58% → 0%** | **48.05% → 0%** | N/A |
| Watertight (raw / main) | false / **true** | false / **true** | N/A |
| Vertices (deliverable) | 208 120 | 360 630 | — |
| Faces (deliverable) | 416 240 | 721 264 | — |
| Primary files | cleaned `mongle_shape.glb` | cleaned `mongle_multiview.glb` | failed |

Evidence: `output/*/cleanup.json`, `output/*/generation.json` (`shape_qc.raw` / `shape_qc.cleaned`), tests in `scripts/test_mesh_cleanup.py`.

## Results table

| 항목 | Hunyuan mini | Hunyuan multiview | TripoSR |
| --- | ---: | ---: | ---: |
| 설치 성공 | Yes | Yes | Partial (clone OK; runtime deps fail) |
| 실행 시간 | **1401 s** (~23 min incl. download) | **422 s** shape | N/A (failed before mesh) |
| 최대 VRAM | **4.36 GiB** | **5.40 GiB** | N/A |
| 얼굴 유사도 | Front silhouette usable after clean | Better multi-angle candidate after clean | N/A |
| 실루엣 | Main body watertight after strip | Main body watertight after strip | N/A |
| 뒷면 품질 | Single-view estimate | Guided by back.png | N/A |
| 팔다리 분리 | Soft fusion possible; needs Blender check | Dense; needs Blender check | N/A |
| 텍스처 | Not run (shape-only stage) | **Failed** (`xatlas` missing) | N/A |
| Blender 수정 난이도 | Medium (UV/paint, limb polish) | Medium–High (dense main body) | N/A |
| 최종 추천 | Secondary baseline (cleaned) | **Primary shape candidate (cleaned)** | Not usable here |

### Deliverable paths

| Run | Cleaned (primary) | Raw sidecar |
| --- | --- | --- |
| mini | `output/hunyuan-mini/mongle_shape.{glb,obj}` | `mongle_shape_raw.glb` |
| multiview | `output/hunyuan-mv/mongle_multiview.{glb,obj}` | `mongle_multiview_raw.glb` |
| TripoSR | — | `output/triposr/generation.json` (error) |

### Failure notes

1. **Raw mesh integrity:** Both Hunyuan raw exports had ~48% floater faces across hundreds of thousands of components. **Uncleaned meshes must not be treated as QC-pass.** Primary deliverables are largest-component cleaned.
2. **Texture (Hunyuan Paint):** `xatlas` requires a C++/nmake build; not available on this Python 3.14 Windows env without MSVC toolset.
3. **TripoSR:** needs `torchmcubes` (native) and transformers≈4.35 DINO key layout; current env has transformers 5.x → state_dict key mismatch. Not forced to CPU thrash.
4. **Blender turntables:** Blender not installed → turntable MP4s skipped.

## Shape QC (after cleanup)

| Check | mini | multiview |
| --- | --- | --- |
| Single component | pass | pass |
| Floater face % | 0 | 0 |
| Main watertight | true | true |
| Raw floater % (documented) | 47.58 | 48.05 |
| Texture gate | shape-only | shape pass, texture blocked by xatlas |

Visual Blender inspection still recommended (no Blender on host): limbs, bag/scarf fusion, flipped normals.

## Verdict

**Blender 수정을 거치면 사용 가능**

Rationale: Hunyuan-2mini and Hunyuan-2mv both produce a **watertight main body** after mandatory largest-component cleanup (raw exports fail integrity QC due to ~48% floater faces). Multiview cleaned mesh is the preferred shape. Texture and TripoSR did not complete. Inputs remain concept-sheet crops (upscaled + mirrored left). For production: re-export ≥1024 orthos, Blender cleanup/UV, build `xatlas` or paint in Blender.

## Regen / cleanup commands

```powershell
$py = "art-tests/mongle-3d-poc/.venv/Scripts/python.exe"
$env:HF_HOME = "art-tests/mongle-3d-poc/hf-cache"
& $py art-tests/mongle-3d-poc/scripts/run_hunyuan_mini.py   # includes cleanup
& $py art-tests/mongle-3d-poc/scripts/run_hunyuan_mv.py     # includes cleanup
# post-hoc cleanup only:
& $py art-tests/mongle-3d-poc/scripts/mesh_cleanup.py output/hunyuan-mini/mongle_shape_raw.glb --out-glb ...
& $py art-tests/mongle-3d-poc/scripts/test_mesh_cleanup.py
```
