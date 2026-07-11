#!/usr/bin/env python3
"""Render 냥냥 야시장 사격장 V2 — front-focused 18s 360 arcade video."""
from __future__ import annotations

import json
import math
import shutil
import subprocess
import sys
import wave
from array import array
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageStat

ROOT = Path(__file__).resolve().parents[1]
V2 = ROOT / "art-tests" / "nyang-night-market-v2"
ASSETS = V2 / "assets"
PLATES = V2 / "plates"
STILLS = V2 / "stills"
COMPARISON = V2 / "comparison"
OUTPUT = V2 / "output"
REPORTS = V2 / "reports"
V1 = ROOT / "art-tests" / "nyang-night-market-5s"
SCRATCH = Path(r"C:\Users\user\AppData\Local\Temp\grok-goal-b8791c370321\implementer")

DURATION = 18.0
FPS = 30
# Prefer 3840x1920; caller may pass --width 2560
DEFAULT_W, DEFAULT_H = 3840, 1920

# Front layout (yaw degrees, 0 = center booth)
YAW_CENTER = 0.0
YAW_LEFT = -55.0
YAW_RIGHT = 55.0
PITCH_CORE = 0.0


def yaw_pitch_to_xy(yaw: float, pitch: float, w: int, h: int, sprite_w: int, sprite_h: int) -> tuple[int, int]:
    """Map yaw/pitch to equirect top-left for centered sprite. yaw 0 at image center."""
    x = int(w / 2 + (yaw / 360.0) * w - sprite_w / 2)
    y = int(h / 2 - (pitch / 180.0) * h - sprite_h / 2)
    return x, y


def paste_wrap(base: Image.Image, sprite: Image.Image, x: int, y: int) -> None:
    """Paste with horizontal wrap; allows partial off-canvas sprites."""
    w, h = base.size
    for ox in (-w, 0, w):
        layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        layer.paste(sprite, (x + ox, y), sprite)
        base.alpha_composite(layer)


def load(path: Path) -> Image.Image:
    return Image.open(path).convert("RGBA")


def scale_to(img: Image.Image, max_h: int) -> Image.Image:
    if img.height <= max_h:
        return img
    ratio = max_h / img.height
    return img.resize((max(1, int(img.width * ratio)), max_h), Image.Resampling.LANCZOS)


def try_font(size: int):
    for p in (
        r"C:\Windows\Fonts\malgun.ttf",
        r"C:\Windows\Fonts\malgunbd.ttf",
        r"C:\Windows\Fonts\arial.ttf",
    ):
        try:
            return ImageFont.truetype(p, size)
        except OSError:
            continue
    return ImageFont.load_default()


def draw_text_banner(img: Image.Image, text: str, xy: tuple[int, int], size: int = 64, fill=(255, 242, 168, 255)):
    d = ImageDraw.Draw(img)
    font = try_font(size)
    # shadow box
    bbox = d.textbbox(xy, text, font=font)
    pad = 16
    d.rounded_rectangle(
        (bbox[0] - pad, bbox[1] - pad, bbox[2] + pad, bbox[3] + pad),
        radius=14,
        fill=(26, 10, 32, 210),
        outline=(42, 28, 36, 255),
        width=4,
    )
    d.text(xy, text, font=font, fill=fill)


def _load_asset_module():
    import importlib.util

    path = ROOT / "scripts" / "generate-nyang-v2-assets.py"
    spec = importlib.util.spec_from_file_location("nyang_v2_assets", path)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(mod)
    return mod


def build_background(w: int, h: int) -> Image.Image:
    assets_mod = _load_asset_module()
    bg = assets_mod.make_equirect_background(w, h)
    booth = assets_mod.make_booth()
    # scale booth for resolution
    booth_h = int(h * 0.42)
    booth = scale_to(booth, booth_h)
    bx, by = yaw_pitch_to_xy(YAW_CENTER, -2.0, w, h, booth.width, booth.height)
    paste_wrap(bg, booth, bx, by)
    # sign above booth
    sign = load(ASSETS / "ui" / "sign_board.png")
    sign = scale_to(sign, int(h * 0.09))
    sx, sy = yaw_pitch_to_xy(YAW_CENTER, 12.0, w, h, sign.width, sign.height)
    paste_wrap(bg, sign, sx, sy)
    return bg


def compose_plate(
    bg: Image.Image,
    *,
    cat_pose: str | None = None,
    cat_yaw: float = YAW_CENTER,
    slime: tuple[str, str, float] | None = None,  # color, state, yaw
    boss_stage: int | None = None,
    particles: str | None = None,
    particle_yaw: float = YAW_CENTER,
    arrows: bool = False,
    left_light: bool = False,
    right_light: bool = False,
    end_text: bool = False,
    w: int,
    h: int,
) -> Image.Image:
    img = bg.copy()
    d = ImageDraw.Draw(img)

    # zone lights (horizontal only)
    if left_light:
        x = int(w / 2 + (YAW_LEFT / 360.0) * w)
        d.ellipse((x - 120, h // 2 - 180, x + 120, h // 2 + 180), fill=(255, 200, 80, 50))
    if right_light:
        x = int(w / 2 + (YAW_RIGHT / 360.0) * w)
        d.ellipse((x - 120, h // 2 - 180, x + 120, h // 2 + 180), fill=(100, 220, 255, 50))

    if arrows:
        al = scale_to(load(ASSETS / "ui" / "arrow_left.png"), int(h * 0.12))
        ar = scale_to(load(ASSETS / "ui" / "arrow_right.png"), int(h * 0.12))
        lx, ly = yaw_pitch_to_xy(YAW_LEFT, 8.0, w, h, al.width, al.height)
        rx, ry = yaw_pitch_to_xy(YAW_RIGHT, 8.0, w, h, ar.width, ar.height)
        paste_wrap(img, al, lx, ly)
        paste_wrap(img, ar, rx, ry)

    # Particles behind hit targets so jelly/boss body stays readable
    if particles:
        pp = scale_to(load(ASSETS / "particles" / f"{particles}.png"), int(h * 0.24))
        px, py = yaw_pitch_to_xy(particle_yaw, 12.0, w, h, pp.width, pp.height)
        paste_wrap(img, pp, px, py)

    if slime is not None:
        color, state, yaw = slime
        # Center tutorial targets need a larger readable sticker; side hits slightly smaller
        scale = 0.34 if abs(yaw) < 12 else 0.26
        sp = scale_to(load(ASSETS / "slimes" / f"slime_{color}_{state}.png"), int(h * scale))
        sx, sy = yaw_pitch_to_xy(yaw, PITCH_CORE, w, h, sp.width, sp.height)
        paste_wrap(img, sp, sx, sy)

    if boss_stage is not None:
        bp = scale_to(load(ASSETS / "boss" / f"boss_stage{boss_stage}.png"), int(h * 0.40))
        bx, by = yaw_pitch_to_xy(YAW_CENTER, PITCH_CORE, w, h, bp.width, bp.height)
        paste_wrap(img, bp, bx, by)

    if cat_pose:
        # cat is never a hit target; slightly lower + smaller when offset from center hits
        cat_scale = 0.22 if abs(cat_yaw) > 15 else 0.26
        cp = scale_to(load(ASSETS / "cat" / f"cat_{cat_pose}.png"), int(h * cat_scale))
        cx, cy = yaw_pitch_to_xy(cat_yaw, -6.0, w, h, cp.width, cp.height)
        paste_wrap(img, cp, cx, cy)

    if end_text:
        # short end copy only — no debug/ART TEST
        font_big = try_font(max(48, h // 28))
        draw_text_banner(img, "몇 마리 잡았나요?", (w // 2 - 280, int(h * 0.58)), size=max(48, h // 28))
        draw_text_banner(img, "다시 도전!", (w // 2 - 160, int(h * 0.68)), size=max(44, h // 32), fill=(255, 216, 90, 255))

    return img


def plate_schedule() -> list[tuple[float, float, dict]]:
    """(start, end, compose kwargs) for discrete plates covering 0..18s.

    Guide cat must not stack on top of hit targets. During center tutorial the
    pink jelly owns yaw 0; cat stands off to the side (~+28°) as a non-target
    reactor so the squash reads clearly.
    """
    L, C, R = YAW_LEFT, YAW_CENTER, YAW_RIGHT
    # Side guide position for center-target beats (keep inside front play FOV)
    GUIDE = C + 32.0  # clear of center jelly footprint at 0.32*h scale
    return [
        # 0-2 start hook — cat alone at booth is fine
        (0.0, 1.0, dict(cat_pose="idle", cat_yaw=C, arrows=False)),
        (1.0, 2.0, dict(cat_pose="idle", cat_yaw=C, arrows=True)),
        # 2-4.5 center tutorial — jelly fully visible at yaw 0; cat guide offset
        (2.0, 3.2, dict(cat_pose="idle", cat_yaw=GUIDE, slime=("pink", "idle", C))),
        # particles at slightly higher pitch so they ring the hit without burying the body
        (3.2, 3.6, dict(cat_pose="flinch", cat_yaw=GUIDE, slime=("pink", "squash", C), particles="stars", particle_yaw=C)),
        (3.6, 4.5, dict(cat_pose="idle", cat_yaw=GUIDE, slime=("pink", "squash", C), particles="confetti_pink", particle_yaw=C)),
        # 4.5-7 left — cat at center pointing left; jelly at L (no occlude)
        (4.5, 5.3, dict(cat_pose="point_left", cat_yaw=C, left_light=True)),
        (5.3, 6.3, dict(cat_pose="point_left", cat_yaw=C, left_light=True, slime=("blue", "idle", L))),
        (6.3, 7.0, dict(cat_pose="flinch", cat_yaw=C, left_light=True, slime=("blue", "squash", L), particles="confetti_blue", particle_yaw=L)),
        # 7-9.5 right — cat at center pointing right; jelly at R
        (7.0, 7.8, dict(cat_pose="point_right", cat_yaw=C, right_light=True)),
        (7.8, 8.8, dict(cat_pose="point_right", cat_yaw=C, right_light=True, slime=("green", "idle", R))),
        (8.8, 9.5, dict(cat_pose="flinch", cat_yaw=C, right_light=True, slime=("green", "squash", R), particles="confetti_pink", particle_yaw=R)),
        # 9.5-12.5 cat decoy — cat center ally (intentional); jelly only on left
        (9.5, 11.0, dict(cat_pose="headshake", cat_yaw=C, slime=("pink", "idle", L), left_light=True)),
        (11.0, 12.5, dict(cat_pose="headshake", cat_yaw=C, slime=("pink", "squash", L), particles="stars", particle_yaw=L, left_light=True)),
        # 12.5-16 boss — cat offset so boss at center is fully visible
        (12.5, 13.8, dict(cat_pose="idle", cat_yaw=C - 28, boss_stage=0)),
        (13.8, 14.6, dict(cat_pose="flinch", cat_yaw=C - 28, boss_stage=1, particles="stars", particle_yaw=C)),
        (14.6, 15.4, dict(cat_pose="flinch", cat_yaw=C - 28, boss_stage=2, particles="confetti_pink", particle_yaw=C)),
        (15.4, 16.0, dict(cat_pose="flinch", cat_yaw=C - 28, boss_stage=3, particles="snacks", particle_yaw=C)),
        # 16-18 end
        (16.0, 18.0, dict(cat_pose="success", cat_yaw=C, end_text=True, particles="stars", particle_yaw=C)),
    ]


def still_map() -> dict[str, float]:
    return {
        "start.png": 1.2,
        "center-hit.png": 3.4,
        "left-hit.png": 6.5,
        "right-hit.png": 9.0,
        "cat-decoy.png": 10.2,
        "boss-hit.png": 15.0,
        "end.png": 17.0,
    }


def make_audio(path: Path, duration: float = DURATION, sr: int = 48000) -> None:
    """Simple procedural SFX bed: pre-fire ticks + hits + end jingle (no speech)."""
    n = int(sr * duration)
    samples = array("h", [0] * n)

    def tone(t0, t1, freq, amp=0.25, kind="sine"):
        i0, i1 = int(t0 * sr), min(n, int(t1 * sr))
        for i in range(i0, i1):
            t = (i - i0) / sr
            env = min(1.0, t * 40) * max(0.0, 1.0 - (t / max(1e-6, t1 - t0)) ** 1.5)
            if kind == "noise":
                # cheap pseudo-noise
                val = amp * env * (((i * 1103515245 + 12345) & 0x7FFF) / 0x7FFF * 2 - 1)
            else:
                val = amp * env * math.sin(2 * math.pi * freq * t)
            v = int(samples[i] + val * 32767)
            samples[i] = max(-32767, min(32767, v))

    # soft market bed
    tone(0, duration, 110, 0.04)
    tone(0, duration, 165, 0.03)

    # pre-fire + hit moments (simultaneous multi-zone philosophy: one cue serves all dirs)
    events = [
        (3.0, 3.15, 880, 0.35, "sine"),  # pre-fire center
        (3.2, 3.55, 220, 0.4, "noise"),  # hit
        (6.1, 6.25, 880, 0.35, "sine"),
        (6.3, 6.65, 200, 0.4, "noise"),
        (8.6, 8.75, 988, 0.35, "sine"),
        (8.8, 9.15, 240, 0.4, "noise"),
        (10.8, 10.95, 880, 0.3, "sine"),
        (11.0, 11.4, 210, 0.35, "noise"),
        (13.5, 13.75, 660, 0.45, "sine"),  # boss pre stronger
        (13.8, 14.2, 160, 0.5, "noise"),
        (14.6, 15.0, 150, 0.45, "noise"),
        (15.4, 15.9, 140, 0.55, "noise"),
        (16.2, 17.5, 523.25, 0.2, "sine"),
        (16.4, 17.5, 659.25, 0.15, "sine"),
    ]
    for t0, t1, f, a, k in events:
        tone(t0, t1, f, a, k)

    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "w") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(samples.tobytes())


def which(cmd: str) -> str | None:
    return shutil.which(cmd)


def run(cmd: list[str], log_f) -> None:
    log_f.write("\n$ " + " ".join(cmd) + "\n")
    log_f.flush()
    p = subprocess.run(cmd, capture_output=True)
    def _dec(b: bytes | None) -> str:
        if not b:
            return ""
        return b.decode("utf-8", errors="replace")
    log_f.write(_dec(p.stdout))
    log_f.write(_dec(p.stderr))
    log_f.write(f"\nexit={p.returncode}\n")
    log_f.flush()
    if p.returncode != 0:
        raise RuntimeError(f"Command failed ({p.returncode}): {cmd[0]}")


def mean_luma(path: Path) -> float:
    im = Image.open(path).convert("L")
    # sample center band (front gameplay)
    w, h = im.size
    crop = im.crop((int(w * 0.25), int(h * 0.35), int(w * 0.75), int(h * 0.65)))
    return float(ImageStat.Stat(crop).mean[0])


def render(width: int = DEFAULT_W, height: int | None = None) -> dict:
    if height is None:
        height = width // 2
    assert width == 2 * height, "exact 2:1 required"
    SCRATCH.mkdir(parents=True, exist_ok=True)
    for d in (PLATES, STILLS, COMPARISON, OUTPUT, REPORTS, V2):
        d.mkdir(parents=True, exist_ok=True)

    log_path = SCRATCH / "v2-render.log"
    log_f = open(log_path, "a", encoding="utf-8")
    log_f.write(f"\n=== render start w={width} h={height} ===\n")

    # ensure assets
    gen = ROOT / "scripts" / "generate-nyang-v2-assets.py"
    run([sys.executable, str(gen)], log_f)

    bg = build_background(width, height)
    bg_path = OUTPUT / f"bg_{width}x{height}.png"
    bg.save(bg_path)

    schedule = plate_schedule()
    plate_files: list[tuple[Path, float]] = []  # path, duration
    for i, (t0, t1, kwargs) in enumerate(schedule):
        plate = compose_plate(bg, w=width, h=height, **kwargs)
        p = PLATES / f"plate_{i:02d}_{t0:.1f}-{t1:.1f}.png"
        plate.save(p)
        plate_files.append((p, t1 - t0))
        log_f.write(f"plate {p.name} dur={t1-t0:.2f}\n")

    # stills from schedule times
    for name, t in still_map().items():
        kwargs = None
        for t0, t1, kw in schedule:
            if t0 <= t < t1 or (abs(t - t1) < 1e-6 and t1 == DURATION):
                kwargs = kw
                break
        if kwargs is None:
            # last plate fallback
            kwargs = schedule[-1][2]
        plate = compose_plate(bg, w=width, h=height, **kwargs)
        still_path = STILLS / name
        plate.save(still_path)
        log_f.write(f"still {name} t={t} luma={mean_luma(still_path):.1f}\n")

    audio_wav = OUTPUT / "sfx_bed.wav"
    make_audio(audio_wav)

    # concat plates via ffmpeg
    concat_list = OUTPUT / "concat.txt"
    # encode each plate segment then concat, or use loop filter
    # Approach: create short clips per plate then concat demuxer
    clips = []
    for i, (pp, dur) in enumerate(plate_files):
        clip = OUTPUT / f"clip_{i:02d}.mp4"
        cmd = [
            which("ffmpeg") or "ffmpeg",
            "-y",
            "-loop",
            "1",
            "-i",
            str(pp),
            "-f",
            "lavfi",
            "-i",
            f"anullsrc=r=48000:cl=mono",
            "-t",
            f"{dur:.3f}",
            "-r",
            str(FPS),
            "-c:v",
            "libx264",
            "-pix_fmt",
            "yuv420p",
            "-profile:v",
            "high",
            "-crf",
            "18",
            "-preset",
            "veryfast",
            "-c:a",
            "aac",
            "-b:a",
            "128k",
            "-shortest",
            str(clip),
        ]
        run(cmd, log_f)
        clips.append(clip)

    with concat_list.open("w", encoding="utf-8") as f:
        for c in clips:
            # ffmpeg concat needs escaped paths on Windows
            p = c.resolve().as_posix().replace("'", "'\\''")
            f.write(f"file '{p}'\n")

    equirect_tmp = OUTPUT / "equirect_noaudio.mp4"
    run(
        [
            which("ffmpeg") or "ffmpeg",
            "-y",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            str(concat_list),
            "-c",
            "copy",
            str(equirect_tmp),
        ],
        log_f,
    )

    equirect = V2 / "nyang_night_market_v2_equirect.mp4"
    run(
        [
            which("ffmpeg") or "ffmpeg",
            "-y",
            "-i",
            str(equirect_tmp),
            "-i",
            str(audio_wav),
            "-map",
            "0:v:0",
            "-map",
            "1:a:0",
            "-c:v",
            "libx264",
            "-pix_fmt",
            "yuv420p",
            "-profile:v",
            "high",
            "-level:v",
            "5.1",
            "-crf",
            "18",
            "-preset",
            "medium",
            "-r",
            str(FPS),
            "-g",
            "60",
            "-c:a",
            "aac",
            "-b:a",
            "160k",
            "-shortest",
            "-movflags",
            "+faststart",
            str(equirect),
        ],
        log_f,
    )

    # preview: crop front ~90° horizontal FOV from equirect (center third-ish)
    preview = V2 / "nyang_night_market_v2_preview.mp4"
    # front 180° of equirect is middle half? For 360 width, 90° FOV is w/4. Use w/3 for ~120° preview.
    crop_w = width // 3
    crop_x = (width - crop_w) // 2
    crop_h = int(crop_w * 9 / 16)
    crop_y = (height - crop_h) // 2
    run(
        [
            which("ffmpeg") or "ffmpeg",
            "-y",
            "-i",
            str(equirect),
            "-filter:v",
            f"crop={crop_w}:{crop_h}:{crop_x}:{crop_y},scale=1280:720",
            "-c:v",
            "libx264",
            "-pix_fmt",
            "yuv420p",
            "-c:a",
            "aac",
            "-b:a",
            "128k",
            "-movflags",
            "+faststart",
            str(preview),
        ],
        log_f,
    )

    # comparison v1-v2
    v1_still = V1 / "stills" / "start-0.5s.png"
    v2_still = STILLS / "start.png"
    if v1_still.exists() and v2_still.exists():
        a = Image.open(v1_still).convert("RGBA").resize((960, 480), Image.Resampling.LANCZOS)
        b = Image.open(v2_still).convert("RGBA").resize((960, 480), Image.Resampling.LANCZOS)
        canvas = Image.new("RGBA", (1920, 540), (20, 18, 30, 255))
        canvas.paste(a, (0, 40))
        canvas.paste(b, (960, 40))
        d = ImageDraw.Draw(canvas)
        font = try_font(36)
        d.text((40, 5), "V1 tech debug", font=font, fill=(200, 200, 200, 255))
        d.text((1000, 5), "V2 paper arcade", font=font, fill=(255, 216, 90, 255))
        canvas.save(COMPARISON / "v1-v2.png")

    # spherical inject via existing automation
    youtube = V2 / "nyang_night_market_v2_youtube360.mp4"
    ps = ROOT / "Run-360-Automation.ps1"
    # Prefer real python on PATH for inject
    env_prefix = r"$env:PATH = 'C:\Users\user\AppData\Local\Programs\Python\Python314;C:\msys64\ucrt64\bin;' + $env:PATH; "
    cmd_ps = [
        "powershell.exe",
        "-NoProfile",
        "-ExecutionPolicy",
        "Bypass",
        "-Command",
        env_prefix
        + f"& '{ps}' -InputVideo '{equirect}' -OutputVideo '{youtube}'",
    ]
    run(cmd_ps, log_f)

    log_f.write("=== render complete ===\n")
    log_f.close()
    return {
        "width": width,
        "height": height,
        "equirect": equirect,
        "preview": preview,
        "youtube": youtube,
        "log": log_path,
    }


def main(argv: list[str]) -> int:
    width = DEFAULT_W
    if "--width" in argv:
        width = int(argv[argv.index("--width") + 1])
    try:
        info = render(width=width)
        print(json.dumps({k: str(v) for k, v in info.items()}, indent=2))
        return 0
    except Exception as e:
        print(f"RENDER_FAIL width={width}: {e}", file=sys.stderr)
        # write failure note
        SCRATCH.mkdir(parents=True, exist_ok=True)
        (SCRATCH / "v2-render-fail.txt").write_text(f"width={width}\nerror={e}\n", encoding="utf-8")
        if width > 2560:
            print("Retrying at 2560x1280...", file=sys.stderr)
            try:
                info = render(width=2560)
                print(json.dumps({k: str(v) for k, v in info.items()}, indent=2))
                return 0
            except Exception as e2:
                print(f"RENDER_FAIL fallback: {e2}", file=sys.stderr)
                (SCRATCH / "v2-render-fail.txt").write_text(
                    f"width=3840 error={e}\nwidth=2560 error={e2}\n", encoding="utf-8"
                )
                return 1
        return 1


if __name__ == "__main__":
    # fix import name: module file uses hyphens... load assets via path exec instead
    sys.exit(main(sys.argv))
