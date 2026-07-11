# 검증 보고서 — 냥냥 야시장 사격장 5초 360° 아트 테스트

**Generated:** 2026-07-12  
**Entry script:** `scripts/render-nyang-night-market-5s.ps1`  
**Output root:** `art-tests/nyang-night-market-5s/`

## 산출물 체크리스트

| 요구 항목 | 경로 | 상태 |
|-----------|------|------|
| 5초 일반 미리보기 MP4 | `nyang_night_market_5s_preview.mp4` | PASS |
| 5초 2:1 equirectangular MP4 | `nyang_night_market_5s_equirect.mp4` | PASS |
| Spherical metadata YouTube 업로드용 MP4 | `nyang_night_market_5s_youtube360.mp4` | PASS |
| 시작 스틸 | `stills/start-0.5s.png` | PASS |
| 피격 스틸 | `stills/hit-2.5s.png` | PASS |
| 종료 스틸 | `stills/end-4.5s.png` | PASS |
| 디자인 소스 | `design/DESIGN.md`, `design/timeline.json` | PASS |
| 자동화 검사 리포트 | `nyang_night_market_5s_youtube360.youtube-360-report.txt` | PASS |
| 이 검증 보고서 | `VERIFICATION.md` | PASS |

## Probe 결과 (ffprobe)

| 파일 | 해상도 | duration |
|------|--------|----------|
| preview | 1280×720 | 5.000 s |
| equirect | 1920×960 (2:1) | 5.000 s |
| youtube360 | 1920×960 (2:1) | 5.000 s |

## Spatial Media 검사

`Run-360-Automation.ps1` → `scripts/prepare-youtube-360.ps1` 결과:

```text
Dimensions: 1920x960
Equirectangular 2:1 verified: True
Spherical = true
Stitched = true
StitchingSoftware = Spherical Metadata Tool
ProjectionType = equirectangular
```

## 타임라인 비트 검증

| 비트 | 시간 | 스틸 |
|------|------|------|
| START | 0.0–1.5s | start-0.5s.png |
| HIT | 1.5–3.5s | hit-2.5s.png |
| END | 3.5–5.0s | end-4.5s.png |

## 재현 방법

```powershell
# 프로젝트 루트에서 (실제 python 이 PATH에 있어야 inject 가능)
$env:PATH = "C:\msys64\ucrt64\bin;" + $env:PATH
.\scripts\render-nyang-night-market-5s.ps1
```

## Git / GitHub

| 항목 | 값 |
|------|-----|
| Branch | `art/nyang-night-market-5s` |
| Commit | `8a66e4865aa8d081fef6cff720b9ea8f242560cc` |
| Remote push | `origin/art/nyang-night-market-5s` |
| Pull request | https://github.com/Anjingyeong/game___/pull/1 |

## 결론

5초 **냥냥 야시장 사격장** 아트 테스트 산출물이 생성되었고, equirectangular 2:1 비율과 YouTube 360° spherical 메타데이터가 확인되었다.
