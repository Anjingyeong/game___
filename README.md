# Interactive YouTube 360 Automation

Godot, Blender, Premiere 등에서 만든 **2:1 equirectangular MP4/MOV**를 YouTube가 360° 영상으로 인식하도록 준비하는 자동화 도구입니다.

자동으로 수행하는 일은 다음과 같습니다.

1. MP4/MOV 내부의 실제 video 트랙 크기를 읽어 2:1 비율인지 확인합니다.
2. Google Spatial Media Injector로 monoscopic equirectangular 360° 메타데이터를 주입합니다.
3. 결과 파일을 다시 검사해 `Spherical = true`와 `ProjectionType = equirectangular`가 확인될 때만 완료합니다.
4. 같은 위치에 검사 보고서를 저장합니다.

이 과정은 **게임 영상 렌더링 후의 업로드 준비 단계**입니다. 영상의 표적·공간 분기·연출은 Godot/Blender 등의 렌더러가 만들고, 이 도구가 YouTube 360° 형식으로 마무리합니다.

## 실행

PowerShell에서 프로젝트 폴더를 연 뒤, 다음처럼 실행합니다.

```powershell
.\Run-360-Automation.ps1 "C:\videos\nyang-equirectangular.mp4"
```

성공하면 같은 폴더에 아래 두 파일이 생성됩니다.

```text
nyang-equirectangular.youtube-360.mp4
nyang-equirectangular.youtube-360-report.txt
```

출력 경로를 직접 정하려면 두 번째 인자를 사용합니다.

```powershell
.\Run-360-Automation.ps1 "C:\videos\source.mp4" "C:\videos\nyang-youtube-ready.mp4"
```

## 업로드 전제

- 입력은 **모노 360° equirectangular 2:1** 영상이어야 합니다. 예: `3840x1920`, `4096x2048`, `1280x640`.
- 이 스크립트는 의도적으로 2:1이 아닌 입력을 거부합니다. 단순 평면 영상에 메타데이터만 붙여서는 올바른 360° 영상이 되지 않습니다.
- 테스트 목적으로만 비율 검사를 넘길 때에는 `-SkipAspectRatioCheck`를 덧붙일 수 있지만, 실제 YouTube 테스트에는 사용하지 마세요.

## 실제 YouTube 확인

1. 생성된 `*.youtube-360.mp4`를 **미등록**으로 업로드합니다.
2. YouTube의 360° 처리가 끝난 뒤 플레이어를 클릭합니다.
3. PC에서 `W/A/S/D`와 마우스 드래그로 yaw/pitch가 모두 움직이는지 확인합니다.
4. 모바일 YouTube 앱에서 드래그 또는 기기 방향으로 시점을 움직여 봅니다.

자동화 도구는 YouTube 채널에 업로드하지 않습니다. 업로드는 계정 권한이 필요한 마지막 한 단계라 사용자가 수행해야 합니다.

## 냥냥 야시장 사격장 — V1 (5초 기술 시안, 보존)

`art-tests/nyang-night-market-5s/` — 기존 5초 기술 디버그 시안. **삭제하지 않음.**

```powershell
.\scripts\render-nyang-night-market-5s.ps1
```

## 냥냥 야시장 사격장 — V2 (전방형 18초 아케이드)

`art-tests/nyang-night-market-v2/` — 종이 인형극/스티커 스타일, 전방 140°–180° L/C/R만 사용.

```powershell
py -3 .\scripts\render-nyang-night-market-v2.py --width 3840
```

생성 결과:

- `nyang_night_market_v2_preview.mp4` — 전방 미리보기 1280×720 (18s)
- `nyang_night_market_v2_equirect.mp4` — 3840×1920 2:1 equirectangular (18s)
- `nyang_night_market_v2_youtube360.mp4` — spherical 메타데이터 주입본
- `stills/` start · center-hit · left-hit · right-hit · cat-decoy · boss-hit · end
- `design/DESIGN.md`, `timeline.json`, `layout.json`, `reports/VERIFICATION.md`
- `comparison/v1-v2.png`

## 포함한 외부 도구

`vendor/spatial-media`에는 Google의 공개 [Spatial Media](https://github.com/google/spatial-media) 메타데이터 도구가 들어 있습니다. 이 도구가 MP4/MOV에 구면·equirectangular 메타데이터를 기록합니다.
