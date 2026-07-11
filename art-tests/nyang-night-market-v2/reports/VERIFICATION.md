# V2 Verification — 냥냥 야시장 사격장 (front-focused 360 arcade)

**Branch:** `art/nyang-night-market-5s`  
**PR:** https://github.com/Anjingyeong/game___/pull/1  
**Renderer:** `scripts/render-nyang-night-market-v2.py`  
**Assets:** `scripts/generate-nyang-v2-assets.py`  
**Inject:** `Run-360-Automation.ps1` → Spatial Media

## Deliverables

| File | Status | Notes |
|------|--------|-------|
| `nyang_night_market_v2_preview.mp4` | PASS | 1280×720, ~18s, H.264 yuv420p, AAC, faststart |
| `nyang_night_market_v2_equirect.mp4` | PASS | **3840×1920** exact 2:1, 18.0s, H.264 yuv420p, AAC, faststart |
| `nyang_night_market_v2_youtube360.mp4` | PASS | same video + spherical metadata |
| `stills/start.png` | PASS | non-black front band |
| `stills/center-hit.png` | PASS | center squash + particles |
| `stills/left-hit.png` | PASS | left zone hit |
| `stills/right-hit.png` | PASS | right zone hit |
| `stills/cat-decoy.png` | PASS | ally cat + side jelly |
| `stills/boss-hit.png` | PASS | multi-stage boss |
| `stills/end.png` | PASS | short end copy only |
| `comparison/v1-v2.png` | PASS | V1 tech vs V2 paper arcade |
| `design/DESIGN.md` | PASS | |
| `design/timeline.json` | PASS | 18s beats |
| `design/layout.json` | PASS | yaw/pitch policy |
| V1 tree preserved | PASS | `art-tests/nyang-night-market-5s/` intact |

## ffprobe (summary)

| File | Duration | Resolution | Video | Pix | Audio |
|------|----------|------------|-------|-----|-------|
| preview | 18.005 s | 1280×720 | h264 | yuv420p | aac |
| equirect | 18.000 s | 3840×1920 | h264 | yuv420p | aac |
| youtube360 | 18.000 s | 3840×1920 | h264 | yuv420p | aac |

Exact 2:1 on equirect/youtube: **3840/1920 = 2.0**.  
`moov` before `mdat` (faststart): verified on all three MP4s.

## Spherical metadata

From `nyang_night_market_v2_youtube360.youtube-360-report.txt`:

```text
Dimensions: 3840x1920
Equirectangular 2:1 verified: True
Spherical = true
ProjectionType = equirectangular
```

## Front-focused layout

| Zone | Yaw | Role |
|------|-----|------|
| Center | 0° | Tutorial + boss |
| Left | −55° (−65°…−45°) | Left events |
| Right | +55° (+45°…+65°) | Right events |
| Rear | ~±150°…180° | Decorative entrance / easter egg only |
| Pitch core | −8°…+8° | All hit targets |
| Controls | A/D, horizontal drag | No W/S premise |

Playable forward FOV ≈ **140°–180°**. No required targets above/below core band or rear.

## Design vs V1

| V1 (kept) | V2 |
|-----------|-----|
| 5s tech debug boxes | 18s paper-doll sticker arcade |
| `CAT L` / `HIT!` / `ART TEST` labels | No debug HUD / no subtitle reticle |
| Full-sphere test targets | Front L/C/R only |
| drawbox primary art | SVG/PNG sticker characters |

## Assets

- Cat poses: idle, point_left, point_right, flinch, success, headshake (cream cheese-tabby, **never a hit target**)
- Slimes: pink / blue / green idle+squash
- Boss: stages 0–3 (~2× scale)
- Particles: stars, confetti_pink/blue, snacks
- Code-generated vectors via Pillow; SVG sources for cat/slime

## Audio / timing

Procedural WAV bed with **pre-fire sine ticks** and **hit noise bursts** at tutorial/left/right/decoy/boss beats. No subtitle HUD, no per-user score.

## Local 360 player

Not required for harness pass. Optional local player open skipped if unavailable.

## YouTube unlisted upload smoke-check (manual)

After uploading `nyang_night_market_v2_youtube360.mp4` as **unlisted**:

1. Confirm YouTube processes as **360°** (drag / phone gyro works).
2. Stay mostly forward; verify left/center/right events readable without looking up/down.
3. Confirm rear has no required targets.
4. Confirm cat is never “hit”; only jellies/boss squash.
5. Confirm end cards show only short copy (`몇 마리 잡았나요?` / `다시 도전!`).
6. Confirm no subtitle reticle/gun/score overlays were expected.

## Reproduce

```powershell
$env:PATH = "C:\Users\user\AppData\Local\Programs\Python\Python314;C:\msys64\ucrt64\bin;" + $env:PATH
py -3 .\scripts\render-nyang-night-market-v2.py --width 3840
# fallback: --width 2560
```

## Center-hit occlusion fix (post-review)

- Guide cat no longer stacks at yaw 0 during 2.0–4.5s center tutorial.
- Cat offset to ~+32° (non-target reactor); pink jelly owns yaw 0 and is fully visible on `stills/center-hit.png`.
- Particles drawn behind hit stickers; squash body kept readable (squash factor 0.72, larger center scale).
