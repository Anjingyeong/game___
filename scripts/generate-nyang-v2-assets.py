#!/usr/bin/env python3
"""Generate sticker/paper-doll PNG+SVG assets for 냥냥 야시장 사격장 V2."""
from __future__ import annotations

import math
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
V2 = ROOT / "art-tests" / "nyang-night-market-v2"
ASSETS = V2 / "assets"

# Limited paper-arcade palette
INK = (42, 28, 36, 255)
CREAM = (255, 232, 196, 255)
TABBY = (232, 176, 96, 255)
PINK_J = (255, 130, 170, 255)
BLUE_J = (110, 190, 255, 255)
GREEN_J = (120, 220, 150, 255)
PURPLE_J = (180, 130, 255, 255)
ORANGE = (255, 154, 60, 255)
GOLD = (255, 216, 90, 255)
CYAN = (61, 255, 240, 255)
PAPER = (255, 248, 236, 255)
NIGHT = (18, 16, 36, 255)
STALL = (48, 32, 58, 255)
WOOD = (92, 58, 42, 255)
WHITE = (255, 255, 255, 255)
RED = (230, 70, 90, 255)


def ensure_dirs() -> None:
    for sub in ("background", "cat", "slimes", "boss", "particles", "ui"):
        (ASSETS / sub).mkdir(parents=True, exist_ok=True)


def save_svg(path: Path, body: str, w: int, h: int) -> None:
    path.write_text(
        f'<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">\n'
        f"{body}\n</svg>\n",
        encoding="utf-8",
    )


def draw_star(draw: ImageDraw.ImageDraw, cx: int, cy: int, r: int, fill, outline=INK, width=4) -> None:
    pts = []
    for i in range(10):
        ang = math.radians(-90 + i * 36)
        rad = r if i % 2 == 0 else r * 0.45
        pts.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
    draw.polygon(pts, fill=fill, outline=outline)
    # thicken outline
    draw.line(pts + [pts[0]], fill=outline, width=width)


def rounded_blob(draw, box, fill, outline=INK, width=6) -> None:
    draw.ellipse(box, fill=fill, outline=outline, width=width)


def make_cat(pose: str, size: int = 420) -> Image.Image:
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cx, cy = size // 2, size // 2 + 20

    # body
    d.ellipse((cx - 90, cy - 20, cx + 90, cy + 140), fill=CREAM, outline=INK, width=7)
    # tabby stripes
    for dy in (-5, 25, 55):
        d.arc((cx - 70, cy + dy, cx + 70, cy + dy + 40), 200, 340, fill=TABBY, width=8)

    # head
    hx, hy = cx, cy - 90
    if pose == "headshake":
        hx -= 18
    d.ellipse((hx - 78, hy - 70, hx + 78, hy + 70), fill=CREAM, outline=INK, width=7)
    # ears
    ear_drop = 20 if pose == "flinch" else 0
    left_ear = [(hx - 70, hy - 20 + ear_drop), (hx - 95, hy - 95 + ear_drop // 2), (hx - 30, hy - 55)]
    right_ear = [(hx + 70, hy - 20 + ear_drop), (hx + 95, hy - 95 + ear_drop // 2), (hx + 30, hy - 55)]
    d.polygon(left_ear, fill=CREAM, outline=INK)
    d.polygon(right_ear, fill=CREAM, outline=INK)
    d.line(left_ear + [left_ear[0]], fill=INK, width=6)
    d.line(right_ear + [right_ear[0]], fill=INK, width=6)
    # inner ear
    d.polygon(
        [(hx - 62, hy - 28 + ear_drop), (hx - 80, hy - 75 + ear_drop // 2), (hx - 40, hy - 48)],
        fill=(255, 180, 190, 255),
    )
    d.polygon(
        [(hx + 62, hy - 28 + ear_drop), (hx + 80, hy - 75 + ear_drop // 2), (hx + 40, hy - 48)],
        fill=(255, 180, 190, 255),
    )
    # face stripes
    d.arc((hx - 50, hy - 40, hx + 10, hy + 10), 200, 330, fill=TABBY, width=7)
    d.arc((hx - 10, hy - 40, hx + 50, hy + 10), 210, 340, fill=TABBY, width=7)

    # eyes
    eye_y = hy - 5
    if pose == "flinch":
        d.arc((hx - 40, eye_y - 8, hx - 10, eye_y + 12), 200, 340, fill=INK, width=5)
        d.arc((hx + 10, eye_y - 8, hx + 40, eye_y + 12), 200, 340, fill=INK, width=5)
    elif pose == "headshake":
        d.ellipse((hx - 42, eye_y - 12, hx - 14, eye_y + 12), fill=WHITE, outline=INK, width=4)
        d.ellipse((hx + 10, eye_y - 12, hx + 38, eye_y + 12), fill=WHITE, outline=INK, width=4)
        d.ellipse((hx - 34, eye_y - 4, hx - 22, eye_y + 8), fill=INK)
        d.ellipse((hx + 18, eye_y - 4, hx + 30, eye_y + 8), fill=INK)
        # X for no
        d.line((hx - 55, hy + 25, hx - 35, hy + 45), fill=RED, width=6)
        d.line((hx - 55, hy + 45, hx - 35, hy + 25), fill=RED, width=6)
        d.line((hx + 35, hy + 25, hx + 55, hy + 45), fill=RED, width=6)
        d.line((hx + 35, hy + 45, hx + 55, hy + 25), fill=RED, width=6)
    else:
        d.ellipse((hx - 42, eye_y - 14, hx - 12, eye_y + 14), fill=WHITE, outline=INK, width=4)
        d.ellipse((hx + 12, eye_y - 14, hx + 42, eye_y + 14), fill=WHITE, outline=INK, width=4)
        d.ellipse((hx - 32, eye_y - 6, hx - 20, eye_y + 8), fill=(60, 120, 90, 255))
        d.ellipse((hx + 22, eye_y - 6, hx + 34, eye_y + 8), fill=(60, 120, 90, 255))
        d.ellipse((hx - 28, eye_y - 2, hx - 22, eye_y + 4), fill=INK)
        d.ellipse((hx + 26, eye_y - 2, hx + 32, eye_y + 4), fill=INK)

    # nose / mouth
    d.polygon([(hx, hy + 18), (hx - 10, hy + 30), (hx + 10, hy + 30)], fill=(255, 150, 160, 255), outline=INK)
    d.arc((hx - 22, hy + 28, hx + 22, hy + 52), 10, 170, fill=INK, width=4)

    # arms / pose
    if pose == "point_left":
        d.line((cx - 40, cy + 30, cx - 150, cy - 10), fill=CREAM, width=22)
        d.line((cx - 40, cy + 30, cx - 150, cy - 10), fill=INK, width=6)
        d.ellipse((cx - 170, cy - 28, cx - 130, cy + 12), fill=CREAM, outline=INK, width=5)
        # arrow-ish glove
        d.polygon([(cx - 175, cy - 8), (cx - 210, cy - 8), (cx - 185, cy - 35)], fill=ORANGE, outline=INK)
    elif pose == "point_right":
        d.line((cx + 40, cy + 30, cx + 150, cy - 10), fill=CREAM, width=22)
        d.line((cx + 40, cy + 30, cx + 150, cy - 10), fill=INK, width=6)
        d.ellipse((cx + 130, cy - 28, cx + 170, cy + 12), fill=CREAM, outline=INK, width=5)
        d.polygon([(cx + 175, cy - 8), (cx + 210, cy - 8), (cx + 185, cy - 35)], fill=ORANGE, outline=INK)
    elif pose == "success":
        # flag
        d.line((cx + 70, cy - 10, cx + 70, cy - 150), fill=WOOD, width=10)
        d.polygon([(cx + 70, cy - 150), (cx + 160, cy - 130), (cx + 70, cy - 100)], fill=GOLD, outline=INK)
        d.ellipse((cx + 55, cy - 30, cx + 95, cy + 10), fill=CREAM, outline=INK, width=5)
        # clap other paw
        d.ellipse((cx - 100, cy + 20, cx - 55, cy + 65), fill=CREAM, outline=INK, width=5)
    else:
        d.ellipse((cx - 110, cy + 40, cx - 60, cy + 90), fill=CREAM, outline=INK, width=5)
        d.ellipse((cx + 60, cy + 40, cx + 110, cy + 90), fill=CREAM, outline=INK, width=5)

    # feet
    d.ellipse((cx - 70, cy + 120, cx - 20, cy + 155), fill=CREAM, outline=INK, width=5)
    d.ellipse((cx + 20, cy + 120, cx + 70, cy + 155), fill=CREAM, outline=INK, width=5)
    # cheek blush
    d.ellipse((hx - 60, hy + 10, hx - 40, hy + 28), fill=(255, 170, 180, 120))
    d.ellipse((hx + 40, hy + 10, hx + 60, hy + 28), fill=(255, 170, 180, 120))
    return img


def make_slime(color, squash: float = 0.0, size: int = 320) -> Image.Image:
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cx, cy = size // 2, size // 2 + 10
    # squash: 0 idle, 1 flat
    h = int(140 * (1 - 0.72 * squash))
    w = int(130 * (1 + 0.85 * squash))
    top = cy - h // 2 + int(40 * squash)
    box = (cx - w // 2, top, cx + w // 2, top + h)
    rounded_blob(d, box, color, INK, 7)
    # face
    if squash < 0.85:
        ey = top + h // 3
        d.ellipse((cx - 40, ey - 12, cx - 12, ey + 16), fill=WHITE, outline=INK, width=4)
        d.ellipse((cx + 12, ey - 12, cx + 40, ey + 16), fill=WHITE, outline=INK, width=4)
        d.ellipse((cx - 30, ey - 2, cx - 18, ey + 10), fill=INK)
        d.ellipse((cx + 22, ey - 2, cx + 34, ey + 10), fill=INK)
        # mischievous brow
        d.line((cx - 42, ey - 18, cx - 14, ey - 10), fill=INK, width=5)
        d.line((cx + 14, ey - 10, cx + 42, ey - 18), fill=INK, width=5)
        d.arc((cx - 28, ey + 22, cx + 28, ey + 50), 200, 340, fill=INK, width=4)
    else:
        # peeled sticker look
        d.arc((cx - w // 3, top + h // 2, cx + w // 3, top + h - 4), 10, 170, fill=INK, width=5)
    # highlight
    if squash < 0.5:
        d.ellipse((cx - 50, top + 15, cx - 20, top + 45), fill=(255, 255, 255, 90))
    # snack crumb hat for identity
    d.ellipse((cx - 18, top - 18, cx + 18, top + 10), fill=GOLD, outline=INK, width=4)
    return img


def make_boss(stage: int = 0, size: int = 640) -> Image.Image:
    # stage 0 idle, 1-3 progressive squash
    squash = [0.0, 0.35, 0.65, 0.92][stage]
    base = make_slime(PURPLE_J, squash=squash, size=size)
    d = ImageDraw.Draw(base)
    # crown / boss mark
    if stage < 3:
        d.polygon([(size // 2 - 50, 80), (size // 2 - 30, 30), (size // 2, 70), (size // 2 + 30, 30), (size // 2 + 50, 80)], fill=GOLD, outline=INK)
        d.ellipse((size // 2 - 12, 55, size // 2 + 12, 80), fill=RED, outline=INK, width=3)
    return base


def make_particles(kind: str, size: int = 480) -> Image.Image:
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cx, cy = size // 2, size // 2
    if kind == "stars":
        for i, (dx, dy, r, c) in enumerate(
            [(-80, -40, 28, GOLD), (70, -60, 22, ORANGE), (0, 50, 30, GOLD), (-100, 60, 18, CYAN), (110, 40, 20, PINK_J)]
        ):
            draw_star(d, cx + dx, cy + dy, r, c)
    elif kind == "confetti_pink":
        cols = [PINK_J, GOLD, ORANGE, PAPER]
        for i in range(18):
            ang = i * 20
            rad = 40 + (i % 5) * 25
            x = cx + int(rad * math.cos(math.radians(ang)))
            y = cy + int(rad * math.sin(math.radians(ang)))
            d.rectangle((x, y, x + 16, y + 10), fill=cols[i % 4], outline=INK)
    elif kind == "confetti_blue":
        cols = [BLUE_J, CYAN, GOLD, PAPER]
        for i in range(18):
            ang = i * 20 + 10
            rad = 35 + (i % 5) * 28
            x = cx + int(rad * math.cos(math.radians(ang)))
            y = cy + int(rad * math.sin(math.radians(ang)))
            d.ellipse((x, y, x + 14, y + 14), fill=cols[i % 4], outline=INK)
    elif kind == "snacks":
        for dx, dy in [(-90, -30), (-40, 50), (20, -70), (80, 20), (-10, 10), (100, -40)]:
            d.ellipse((cx + dx, cy + dy, cx + dx + 36, cy + dy + 28), fill=GOLD, outline=INK, width=4)
            d.ellipse((cx + dx + 8, cy + dy + 6, cx + dx + 18, cy + dy + 14), fill=ORANGE)
        for dx, dy, r in [(-60, -80, 22), (50, 60, 26), (0, -20, 18)]:
            draw_star(d, cx + dx, cy + dy, r, GOLD)
    return img


def make_arrow(direction: str, size: int = 220) -> Image.Image:
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # sticker circle
    d.ellipse((10, 10, size - 10, size - 10), fill=PAPER, outline=INK, width=8)
    if direction == "left":
        d.polygon([(size - 50, 50), (40, size // 2), (size - 50, size - 50)], fill=ORANGE, outline=INK)
    else:
        d.polygon([(50, 50), (size - 40, size // 2), (50, size - 50)], fill=ORANGE, outline=INK)
    return img


def make_sign(size=(640, 200)) -> Image.Image:
    img = Image.new("RGBA", size, (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((8, 8, size[0] - 8, size[1] - 8), radius=28, fill=STALL, outline=INK, width=8)
    d.rounded_rectangle((28, 28, size[0] - 28, size[1] - 28), radius=18, fill=(70, 40, 80, 255), outline=GOLD, width=5)
    # lantern dots
    for x in (80, 160, 480, 560):
        d.ellipse((x, 18, x + 22, 40), fill=ORANGE, outline=INK, width=3)
    return img


def make_booth(size=(900, 700)) -> Image.Image:
    img = Image.new("RGBA", size, (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    w, h = size
    # roof
    d.polygon([(40, 160), (w // 2, 20), (w - 40, 160)], fill=RED, outline=INK)
    d.line([(40, 160), (w // 2, 20), (w - 40, 160), (40, 160)], fill=INK, width=8)
    # body
    d.rounded_rectangle((80, 150, w - 80, h - 40), radius=24, fill=WOOD, outline=INK, width=8)
    d.rounded_rectangle((120, 210, w - 120, h - 120), radius=16, fill=(30, 24, 48, 255), outline=CYAN, width=6)
    # counter
    d.rounded_rectangle((60, h - 160, w - 60, h - 50), radius=12, fill=(120, 78, 50, 255), outline=INK, width=7)
    # lanterns on roof
    for x in (180, w // 2, w - 200):
        d.line((x, 100, x, 150), fill=INK, width=4)
        d.ellipse((x - 22, 70, x + 22, 115), fill=ORANGE, outline=INK, width=4)
    return img


def make_equirect_background(w: int = 3840, h: int = 1920) -> Image.Image:
    img = Image.new("RGBA", (w, h), NIGHT)
    d = ImageDraw.Draw(img)
    # sky gradient bands
    for y in range(h // 2):
        t = y / (h // 2)
        col = (
            int(18 + 10 * t),
            int(16 + 8 * t),
            int(40 + 20 * t),
            255,
        )
        d.line([(0, y), (w, y)], fill=col)
    # ground
    for y in range(h // 2, h):
        t = (y - h // 2) / (h // 2)
        col = (int(28 + 20 * t), int(18 + 10 * t), int(30 + 8 * t), 255)
        d.line([(0, y), (w, y)], fill=col)
    # horizon paper strip (pitch ~0)
    hy = h // 2
    d.rectangle((0, hy - 6, w, hy + 6), fill=(255, 154, 60, 80))

    # decorative stalls around — denser in front arc (~ yaw -90..90), sparse rear
    def stall_at(yaw_deg: float, scale: float = 1.0, lit: bool = True):
        x = int((yaw_deg + 180) / 360 * w) % w
        y = hy + 40
        sw, sh = int(220 * scale), int(160 * scale)
        # draw with wrap
        for ox in (-w, 0, w):
            xx = x + ox - sw // 2
            d.rounded_rectangle((xx, y, xx + sw, y + sh), radius=12, fill=STALL, outline=INK, width=5)
            if lit:
                d.ellipse((xx + sw // 2 - 12, y - 30, xx + sw // 2 + 12, y - 4), fill=ORANGE, outline=INK, width=3)

    # front market decorations
    for yaw in (-80, -50, -20, 20, 50, 80):
        stall_at(yaw, 1.0, True)
    # rear decorative only
    for yaw in (150, 180, -150):
        stall_at(yaw, 0.75, False)

    # hanging lanterns upper band only (not gameplay)
    for yaw in range(-160, 180, 25):
        x = int((yaw + 180) / 360 * w) % w
        y = int(h * 0.18)
        for ox in (-w, 0, w):
            xx = x + ox
            d.line((xx, y - 40, xx, y), fill=INK, width=3)
            d.ellipse((xx - 14, y, xx + 14, y + 28), fill=ORANGE if abs(yaw) < 100 else (120, 80, 40, 255), outline=INK, width=3)

    # rear easter-egg small cat silhouette
    rx = int((180 + 180) / 360 * w) % w
    ry = hy + 80
    d.ellipse((rx - 30, ry - 20, rx + 30, ry + 40), fill=(60, 45, 55, 255), outline=INK, width=3)
    d.ellipse((rx - 22, ry - 45, rx + 22, ry - 5), fill=(60, 45, 55, 255), outline=INK, width=3)

    # paper stars faint in sky front
    for yaw, yy in [(-40, 0.22), (0, 0.15), (35, 0.25), (-70, 0.2)]:
        x = int((yaw + 180) / 360 * w)
        y = int(h * yy)
        draw_star(d, x, y, 16, (255, 216, 90, 140), outline=(42, 28, 36, 100), width=2)

    return img


def write_cat_svg(path: Path) -> None:
    body = """
  <ellipse cx="210" cy="250" rx="90" ry="110" fill="#FFE8C4" stroke="#2A1C24" stroke-width="7"/>
  <ellipse cx="210" cy="140" rx="78" ry="70" fill="#FFE8C4" stroke="#2A1C24" stroke-width="7"/>
  <polygon points="140,130 115,55 180,100" fill="#FFE8C4" stroke="#2A1C24" stroke-width="6"/>
  <polygon points="280,130 305,55 240,100" fill="#FFE8C4" stroke="#2A1C24" stroke-width="6"/>
  <ellipse cx="185" cy="135" rx="14" ry="16" fill="#fff" stroke="#2A1C24" stroke-width="4"/>
  <ellipse cx="235" cy="135" rx="14" ry="16" fill="#fff" stroke="#2A1C24" stroke-width="4"/>
  <circle cx="185" cy="136" r="5" fill="#2A1C24"/>
  <circle cx="235" cy="136" r="5" fill="#2A1C24"/>
  <polygon points="210,155 200,168 220,168" fill="#FF96A0" stroke="#2A1C24"/>
"""
    save_svg(path, body, 420, 420)


def generate_all() -> dict:
    ensure_dirs()
    out = {}

    poses = {
        "idle": "idle",
        "point_left": "point_left",
        "point_right": "point_right",
        "flinch": "flinch",
        "success": "success",
        "headshake": "headshake",
    }
    for name, pose in poses.items():
        p = ASSETS / "cat" / f"cat_{name}.png"
        make_cat(pose).save(p)
        out[f"cat_{name}"] = p
    write_cat_svg(ASSETS / "cat" / "cat_idle.svg")

    for key, col in [("pink", PINK_J), ("blue", BLUE_J), ("green", GREEN_J)]:
        # squash=0.72 keeps a readable flat body (full 1.0 collapses to a thin strip)
        for state, sq in [("idle", 0.0), ("squash", 0.72)]:
            p = ASSETS / "slimes" / f"slime_{key}_{state}.png"
            make_slime(col, squash=sq).save(p)
            out[f"slime_{key}_{state}"] = p
    save_svg(
        ASSETS / "slimes" / "slime_pink.svg",
        '<ellipse cx="160" cy="170" rx="110" ry="100" fill="#FF82AA" stroke="#2A1C24" stroke-width="7"/>'
        '<circle cx="130" cy="150" r="14" fill="#fff"/><circle cx="190" cy="150" r="14" fill="#fff"/>'
        '<circle cx="130" cy="152" r="6" fill="#2A1C24"/><circle cx="190" cy="152" r="6" fill="#2A1C24"/>',
        320,
        320,
    )

    for stage in range(4):
        p = ASSETS / "boss" / f"boss_stage{stage}.png"
        make_boss(stage).save(p)
        out[f"boss_stage{stage}"] = p

    for kind in ("stars", "confetti_pink", "confetti_blue", "snacks"):
        p = ASSETS / "particles" / f"{kind}.png"
        make_particles(kind).save(p)
        out[kind] = p

    for direction in ("left", "right"):
        p = ASSETS / "ui" / f"arrow_{direction}.png"
        make_arrow(direction).save(p)
        out[f"arrow_{direction}"] = p

    sign = ASSETS / "ui" / "sign_board.png"
    make_sign().save(sign)
    out["sign"] = sign
    booth = ASSETS / "background" / "booth.png"
    make_booth().save(booth)
    out["booth"] = booth

    # also mid-res bg template (full bg generated at render time for target res)
    bg_preview = ASSETS / "background" / "equirect_bg_ref.png"
    make_equirect_background(1920, 960).save(bg_preview)
    out["bg_ref"] = bg_preview
    return out


if __name__ == "__main__":
    paths = generate_all()
    print(f"Generated {len(paths)} asset entries under {ASSETS}")
    for k, v in sorted(paths.items()):
        print(f"  {k}: {v.name} ({v.stat().st_size} bytes)")
