# 냥냥 야시장 사격장 — 5초 360° 아트 테스트

## 목적

YouTube 360° 업로드 파이프라인과 야간 시장·사격장 비주얼 톤을 **5초 단위**로 검증하는 아트 테스트다.  
기존 15초 기술 검증(`nyang_360_*`)과 분리된 **테마 씬** 산출물이다.

## 컨셉

- **장소:** 밤의 고양이 야시장 (등불·노점·네온)
- **플레이 공간:** 중앙 사격 부스 (FRONT / yaw 0)
- **표적:** 좌·우 고양이 표적 → 자동 피격 연출
- **톤:** 따뜻한 주황 등불 + 청록 네온 대비, 2:1 equirectangular

## 5초 타임라인

| 구간 | 시간 | 비트 | 화면 |
|------|------|------|------|
| START | 0.0 – 1.5s | 도입 | 야시장 배경, 타이틀, 좌·우 표적 idle |
| HIT | 1.5 – 3.5s | 피격 | 표적 히트 플래시, HIT 라벨, 점수 연출 |
| END | 3.5 – 5.0s | 종료 | CLEAR / 360 TEST 완료 배너 |

스틸 추출 기준:

- **start** ≈ 0.5s  
- **hit** ≈ 2.5s  
- **end** ≈ 4.5s  

## 해상도·포맷

| 산출물 | 규격 |
|--------|------|
| 일반 미리보기 | 1280×720, 30fps, 5s, H.264+AAC |
| 2:1 equirect | 1920×960, 30fps, 5s, H.264+AAC |
| YouTube 360 | 동일 해상도 + Spatial Media 메타데이터 (`Spherical=true`, `ProjectionType=equirectangular`) |

## 360 레이아웃 (equirect 1920×960)

```
x≈0 / 1920  ── REAR (야시장 간판 띠)
x≈480       ── LEFT 표적 구역
x≈960       ── FRONT 사격 부스 (yaw 0)
x≈1440      ── RIGHT 표적 구역
y≈0         ── 밤하늘 / 등줄
y≈640       ── 지평선 가이드
y≈960       ── 바닥 노점 라인
```

## 컬러

| 역할 | Hex |
|------|-----|
| 밤 배경 | `#0A0B1A` |
| 등불 주황 | `#FF9A3C` |
| 네온 핑크 | `#FF4FC3` |
| 네온 시안 | `#3DFFF0` |
| 히트 플래시 | `#FF7300` |
| 표적 골드 | `#FFD85A` |
| UI 박스 | `#1A0A20` @ 75% |

## 디자인 소스 파일

| 파일 | 역할 |
|------|------|
| `design/DESIGN.md` | 이 문서 (컨셉·타임라인·레이아웃) |
| `design/timeline.json` | 머신 판독용 비트·스틸 타임코드 |
| `scripts/render-nyang-night-market-5s.ps1` | 렌더·스틸·메타데이터 주입 엔트리 |
| `scripts/nyang-night-market-5s-equirect.filter` | FFmpeg equirect 필터 그래프 (렌더 시 생성) |
| `scripts/nyang-night-market-5s-preview.filter` | FFmpeg 16:9 미리보기 필터 (렌더 시 생성) |

## 비범위

- 실제 플레이어블 게임 / Godot 씬
- YouTube 채널 업로드
- 15초 전체 기술 검증 시퀀스 재현
