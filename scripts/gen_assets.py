#!/usr/bin/env python
"""程序化生成「俯视角 Roguelite 射击」2D 素材（无外部 API）。

输出 RGBA PNG 到 assets/ 下，并为每个文件生成同目录 .meta.json 记录来源。
用法: python scripts/gen_assets.py
"""
import json
import os
from datetime import date

from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, "assets")
SS = 4  # 超采样倍数（抗锯齿）

PALETTE = {
    "outline": (18, 20, 30, 255),
    "player": (58, 214, 224),       # 青
    "player_dark": (28, 130, 150),
    "grunt": (224, 85, 58),          # 橙红
    "shooter": (166, 76, 224),       # 紫
    "elite": (224, 168, 58),         # 金
    "boss": (192, 48, 64),           # 深红
    "floor": (42, 48, 64),
    "floor_speck": (58, 66, 86),
    "wall": (26, 32, 48),
    "wall_edge": (70, 84, 120),
    "shield": (80, 160, 240),
    "slow": (150, 100, 220),
    "double": (240, 120, 60),
    "trap": (200, 60, 60),
    "bullet": (255, 230, 120),
    "white": (255, 255, 255),
    "black": (0, 0, 0),
}


def canvas(size, ss=SS):
    return Image.new("RGBA", (size * ss, size * ss), (0, 0, 0, 0))


def finish(img, size):
    return img.resize((size, size), Image.LANCZOS)


def highlight_shadow(draw, bbox, hl=(255, 255, 255, 60), sh=(0, 0, 0, 70)):
    """给已填充的形状加高光(左上)和阴影(右下)以增强立体感。"""
    l, t, r, b = bbox
    w, h = r - l, b - t
    draw.ellipse((l, t, r - w * 0.55, b - h * 0.55), fill=hl)
    draw.ellipse((l + w * 0.55, t + h * 0.55, r, b), fill=sh)


def _outline(draw, fn, args, outline, width):
    """先按 outline 颜色+宽度画一圈，再画正常填充。fn(draw, **args)。"""
    for d in range(width, 0, -1):
        fn(draw, **{**args, "fill": outline, "outline": outline, "width": d})
    fn(draw, **args)


def save(img, rel, prompt, style):
    path = os.path.join(ASSETS, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    img.save(path)
    meta = {
        "file": os.path.basename(rel),
        "source": "procedural",
        "generator": "scripts/gen_assets.py",
        "note": "程序化生成，未使用外部素材管线（tripo3D/seedream/seedance）",
        "prompt": prompt,
        "style": style,
        "date": str(date.today()),
    }
    with open(path + ".meta.json", "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=2)
    print(f"  {rel}")


def draw_ellipse_outlined(draw, bbox, fill, outline, width=3):
    draw.ellipse(bbox, fill=outline, outline=outline, width=width)
    draw.ellipse(bbox, fill=fill)


# ---------------------------------------------------------------------------
# 角色 / 敌人
# ---------------------------------------------------------------------------
def make_player(size=48):
    im = canvas(size)
    d = ImageDraw.Draw(im)
    s = size * SS
    o = PALETTE["outline"]
    # 身体（俯视圆形）
    body = (0.12 * s, 0.12 * s, 0.88 * s, 0.88 * s)
    draw_ellipse_outlined(d, body, PALETTE["player"], o, width=int(0.05 * s))
    highlight_shadow(d, body)
    # 枪管（朝上，俯视角色右手持枪）
    gun = (0.40 * s, 0.02 * s, 0.60 * s, 0.34 * s)
    d.rounded_rectangle(gun, radius=int(0.08 * s), fill=PALETTE["player_dark"], outline=o, width=int(0.05 * s))
    # 头部高光点
    d.ellipse((0.30 * s, 0.30 * s, 0.44 * s, 0.44 * s), fill=(255, 255, 255, 90))
    return finish(im, size)


def make_grunt(size=40):
    im = canvas(size)
    d = ImageDraw.Draw(im)
    s = size * SS
    o = PALETTE["outline"]
    body = (0.14 * s, 0.14 * s, 0.86 * s, 0.86 * s)
    draw_ellipse_outlined(d, body, PALETTE["grunt"], o, width=int(0.06 * s))
    highlight_shadow(d, body)
    # 眼睛（两只愤怒小眼）
    for ex in (0.34, 0.62):
        d.ellipse((ex * s, 0.42 * s, (ex + 0.08) * s, 0.50 * s), fill=PALETTE["black"])
    d.ellipse((0.30 * s, 0.58 * s, 0.70 * s, 0.66 * s), fill=PALETTE["black"])  # 嘴
    return finish(im, size)


def make_shooter(size=40):
    im = canvas(size)
    d = ImageDraw.Draw(im)
    s = size * SS
    o = PALETTE["outline"]
    body = (0.14 * s, 0.14 * s, 0.86 * s, 0.86 * s)
    draw_ellipse_outlined(d, body, PALETTE["shooter"], o, width=int(0.06 * s))
    highlight_shadow(d, body)
    # 炮口（朝右）
    d.rounded_rectangle((0.62 * s, 0.40 * s, 0.96 * s, 0.60 * s), radius=int(0.08 * s),
                        fill=PALETTE["shooter"], outline=o, width=int(0.05 * s))
    d.ellipse((0.36 * s, 0.34 * s, 0.56 * s, 0.54 * s), fill=PALETTE["white"])  # 独眼
    d.ellipse((0.42 * s, 0.40 * s, 0.50 * s, 0.48 * s), fill=PALETTE["black"])
    return finish(im, size)


def make_elite(size=52):
    im = canvas(size)
    d = ImageDraw.Draw(im)
    s = size * SS
    o = PALETTE["outline"]
    # 六边形装甲
    pts = []
    import math
    cx, cy, r = 0.5 * s, 0.5 * s, 0.42 * s
    for k in range(6):
        a = math.pi / 3 * k + math.pi / 6
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    d.polygon(pts, fill=PALETTE["elite"], outline=o)
    # 中心核心
    d.ellipse((0.34 * s, 0.34 * s, 0.66 * s, 0.66 * s), fill=(120, 80, 20, 255), outline=o, width=int(0.04 * s))
    d.ellipse((0.42 * s, 0.42 * s, 0.58 * s, 0.58 * s), fill=PALETTE["white"])
    return finish(im, size)


def make_boss(size=120):
    im = canvas(size)
    d = ImageDraw.Draw(im)
    s = size * SS
    o = PALETTE["outline"]
    body = (0.10 * s, 0.10 * s, 0.90 * s, 0.90 * s)
    draw_ellipse_outlined(d, body, PALETTE["boss"], o, width=int(0.05 * s))
    highlight_shadow(d, body)
    # 角（两根）
    for sx in (-1, 1):
        d.polygon([(0.5 * s + sx * 0.06 * s, 0.18 * s),
                   (0.5 * s + sx * 0.34 * s, 0.02 * s),
                   (0.5 * s + sx * 0.22 * s, 0.22 * s)], fill=PALETTE["elite"], outline=o)
    # 眼睛
    for ex in (0.30, 0.58):
        d.ellipse((ex * s, 0.38 * s, (ex + 0.12) * s, 0.50 * s), fill=PALETTE["black"])
        d.ellipse((ex * s + 0.02 * s, 0.40 * s, (ex + 0.06) * s, 0.44 * s), fill=PALETTE["white"])
    # 嘴（锯齿）
    for k in range(6):
        x0 = (0.30 + k * 0.07) * s
        d.polygon([(x0, 0.66 * s), (x0 + 0.05 * s, 0.60 * s), (x0 + 0.07 * s, 0.66 * s)], fill=PALETTE["white"])
    return finish(im, size)


# ---------------------------------------------------------------------------
# 背景
# ---------------------------------------------------------------------------
def make_dungeon_floor(width=960, height=540, tile=60):
    """整屏地牢地面：暗色石板 + 立体砖缝 + 裂纹 + 污渍 + 暗角。"""
    import math
    import random
    rnd = random.Random(20261210)
    base = (40, 44, 58)
    img = Image.new("RGB", (width, height), base)
    d = ImageDraw.Draw(img)

    def clamp(v):
        return max(0, min(255, v))

    # 每块石板：色差 + 左上高光/右下阴影（立体感）+ 颗粒
    for ty in range(0, height, tile):
        for tx in range(0, width, tile):
            dv = rnd.randint(-9, 9)
            c = tuple(clamp(base[i] + dv) for i in range(3))
            d.rectangle((tx, ty, tx + tile - 1, ty + tile - 1), fill=c)
            hi = tuple(clamp(v + 14) for v in c)
            sh = tuple(clamp(v - 16) for v in c)
            d.line((tx + 1, ty + 1, tx + tile - 2, ty + 1), fill=hi)
            d.line((tx + 1, ty + 1, tx + 1, ty + tile - 2), fill=hi)
            d.line((tx + tile - 2, ty + 2, tx + tile - 2, ty + tile - 2), fill=sh)
            d.line((tx + 2, ty + tile - 2, tx + tile - 2, ty + tile - 2), fill=sh)
            for _ in range(rnd.randint(5, 12)):
                x = tx + rnd.randint(6, tile - 7)
                y = ty + rnd.randint(6, tile - 7)
                r = rnd.randint(1, 2)
                sp = tuple(clamp(v + 11) for v in c)
                d.ellipse((x - r, y - r, x + r, y + r), fill=sp)

    # 砖缝网格
    grout = (21, 23, 31)
    for x in range(0, width + 1, tile):
        d.line((x, 0, x, height), fill=grout, width=2)
    for y in range(0, height + 1, tile):
        d.line((0, y, width, y), fill=grout, width=2)

    # 裂纹
    for _ in range(16):
        x = rnd.randint(0, width)
        y = rnd.randint(0, height)
        pts = [(x, y)]
        for _ in range(rnd.randint(3, 6)):
            x += rnd.randint(-36, 36)
            y += rnd.randint(-28, 28)
            pts.append((x, y))
        d.line(pts, fill=(16, 18, 25), width=1)

    # 污渍（暗色斑块）
    for _ in range(9):
        x = rnd.randint(0, width)
        y = rnd.randint(0, height)
        r = rnd.randint(28, 80)
        d.ellipse((x - r, y - r, x + r, y + r), fill=(26, 28, 37))

    # 暗角（径向变暗）
    S = 256
    mask = Image.new("L", (S, S), 0)
    md = ImageDraw.Draw(mask)
    cx = cy = S / 2.0
    maxd = math.hypot(cx, cy)
    for y in range(S):
        for x in range(S):
            dist = math.hypot(x - cx, y - cy) / maxd
            t = max(0.0, (dist - 0.5) / 0.5)
            mask.putpixel((x, y), int(t * 70))
    mask = mask.resize((width, height), Image.LANCZOS)
    black = Image.new("RGB", (width, height), (0, 0, 0))
    return Image.composite(black, img, mask)


def make_wall(size=64):
    im = canvas(size)
    d = ImageDraw.Draw(im)
    s = size * SS
    d.rectangle((0, 0, s, s), fill=PALETTE["wall"])
    # 砖纹
    import random
    rnd = random.Random(11)
    for row in range(4):
        y = row * s / 4
        d.rectangle((0, y, s, y + 0.06 * s), fill=PALETTE["wall_edge"] + (150,))
    d.rectangle((0, 0, s, s), outline=PALETTE["wall_edge"], width=int(0.08 * s))
    return finish(im, size)


def make_crate(size=48):
    """木箱障碍物：棕木板 + 十字加固条。"""
    im = canvas(size)
    d = ImageDraw.Draw(im)
    s = size * SS
    o = PALETTE["outline"]
    wood = (150, 104, 58)
    wood_dark = (108, 72, 38)
    d.rounded_rectangle((0.04 * s, 0.04 * s, 0.96 * s, 0.96 * s), radius=int(0.06 * s),
                        fill=wood, outline=o, width=int(0.05 * s))
    # 木板横纹
    for row in range(3):
        y = (0.22 + row * 0.28) * s
        d.line((0.08 * s, y, 0.92 * s, y), fill=wood_dark, width=int(0.035 * s))
    # 对角加固条（十字）
    d.line((0.14 * s, 0.14 * s, 0.86 * s, 0.86 * s), fill=wood_dark, width=int(0.06 * s))
    d.line((0.14 * s, 0.86 * s, 0.86 * s, 0.14 * s), fill=wood_dark, width=int(0.06 * s))
    # 左上高光
    d.line((0.10 * s, 0.10 * s, 0.30 * s, 0.10 * s), fill=(200, 160, 100), width=int(0.05 * s))
    return finish(im, size)


# ---------------------------------------------------------------------------
# 道具 / UI
# ---------------------------------------------------------------------------
def _icon_base(size, color, shape_fn):
    im = canvas(size)
    d = ImageDraw.Draw(im)
    s = size * SS
    o = PALETTE["outline"]
    shape_fn(d, s, color, o)
    return finish(im, size)


def make_pickup_shield(size=32):
    def fn(d, s, c, o):
        draw_ellipse_outlined(d, (0.08 * s, 0.08 * s, 0.92 * s, 0.92 * s), c, o, width=int(0.07 * s))
        d.polygon([(0.5 * s, 0.22 * s), (0.70 * s, 0.34 * s), (0.70 * s, 0.58 * s),
                   (0.5 * s, 0.78 * s), (0.30 * s, 0.58 * s), (0.30 * s, 0.34 * s)], fill=PALETTE["white"])
    return _icon_base(size, PALETTE["shield"], fn)


def make_pickup_slow(size=32):
    def fn(d, s, c, o):
        draw_ellipse_outlined(d, (0.08 * s, 0.08 * s, 0.92 * s, 0.92 * s), c, o, width=int(0.07 * s))
        # 雪花
        for k in range(6):
            import math
            a = math.pi / 3 * k
            x0, y0 = 0.5 * s + 0.26 * s * math.cos(a), 0.5 * s + 0.26 * s * math.sin(a)
            d.line((0.5 * s, 0.5 * s, x0, y0), fill=PALETTE["white"], width=int(0.06 * s))
    return _icon_base(size, PALETTE["slow"], fn)


def make_pickup_double(size=32):
    def fn(d, s, c, o):
        draw_ellipse_outlined(d, (0.08 * s, 0.08 * s, 0.92 * s, 0.92 * s), c, o, width=int(0.07 * s))
        d.polygon([(0.5 * s, 0.18 * s), (0.74 * s, 0.50 * s), (0.5 * s, 0.82 * s), (0.26 * s, 0.50 * s)],
                  fill=PALETTE["white"], outline=o)
    return _icon_base(size, PALETTE["double"], fn)


def make_pickup_bomb(size=32):
    def fn(d, s, c, o):
        d.ellipse((0.16 * s, 0.20 * s, 0.84 * s, 0.88 * s), fill=(38, 40, 48), outline=o, width=int(0.07 * s))
        d.rectangle((0.60 * s, 0.04 * s, 0.72 * s, 0.26 * s), fill=(120, 90, 50), outline=o, width=int(0.05 * s))
        d.line((0.68 * s, 0.04 * s, 0.78 * s, -0.04 * s), fill=PALETTE["bullet"], width=int(0.05 * s))
        d.ellipse((0.40 * s, 0.42 * s, 0.60 * s, 0.62 * s), fill=(200, 200, 210))
    return _icon_base(size, PALETTE["trap"], fn)


def make_shield_ring(size=64):
    """护盾光环：半透明发光圆环。"""
    im = canvas(size)
    d = ImageDraw.Draw(im)
    s = size * SS
    c = (90, 190, 255)
    d.ellipse((0.06 * s, 0.06 * s, 0.94 * s, 0.94 * s), outline=c, width=int(0.08 * s))
    d.ellipse((0.18 * s, 0.18 * s, 0.82 * s, 0.82 * s), outline=(c[0], c[1], c[2], 140), width=int(0.04 * s))
    return finish(im, size)


def make_pickup_trap(size=32):
    def fn(d, s, c, o):
        draw_ellipse_outlined(d, (0.08 * s, 0.08 * s, 0.92 * s, 0.92 * s), c, o, width=int(0.07 * s))
        for k in range(8):
            import math
            a = math.pi / 4 * k
            x0, y0 = 0.5 * s + 0.30 * s * math.cos(a), 0.5 * s + 0.30 * s * math.sin(a)
            d.line((0.5 * s + 0.08 * s * math.cos(a), 0.5 * s + 0.08 * s * math.sin(a), x0, y0),
                   fill=PALETTE["white"], width=int(0.05 * s))
    return _icon_base(size, PALETTE["trap"], fn)


# ---------------------------------------------------------------------------
# 特效
# ---------------------------------------------------------------------------
def make_bullet(size=16):
    im = canvas(size)
    d = ImageDraw.Draw(im)
    s = size * SS
    d.ellipse((0.1 * s, 0.3 * s, 0.9 * s, 0.7 * s), fill=PALETTE["bullet"], outline=PALETTE["outline"], width=int(0.08 * s))
    d.ellipse((0.25 * s, 0.38 * s, 0.45 * s, 0.62 * s), fill=PALETTE["white"])
    return finish(im, size)


def make_muzzle_flash(size=32):
    im = canvas(size)
    d = ImageDraw.Draw(im)
    s = size * SS
    import math
    pts = []
    cx, cy = 0.5 * s, 0.5 * s
    for k in range(12):
        r = (0.48 if k % 2 == 0 else 0.22) * s
        a = math.pi / 6 * k
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    d.polygon(pts, fill=PALETTE["bullet"], outline=PALETTE["outline"])
    d.ellipse((0.34 * s, 0.34 * s, 0.66 * s, 0.66 * s), fill=PALETTE["white"])
    return finish(im, size)


def make_explosion(size=64):
    im = canvas(size)
    d = ImageDraw.Draw(im)
    s = size * SS
    import math
    pts = []
    cx, cy = 0.5 * s, 0.5 * s
    for k in range(16):
        r = (0.50 if k % 2 == 0 else 0.30) * s
        a = math.pi / 8 * k
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    d.polygon(pts, fill=(255, 150, 60, 255), outline=PALETTE["outline"])
    d.ellipse((0.28 * s, 0.28 * s, 0.72 * s, 0.72 * s), fill=(255, 230, 150, 255))
    d.ellipse((0.40 * s, 0.40 * s, 0.60 * s, 0.60 * s), fill=PALETTE["white"])
    return finish(im, size)


def main():
    print("生成程序化素材 ->", ASSETS)
    style = "top-down cartoon dungeon, neon accents"
    # 角色/敌人 sprite 已改用 Kenney(CC0)，见 scripts/integrate_kenney.py，不再由本脚本生成
    save(make_dungeon_floor(), "backgrounds/floor.png", "地牢地面：暗色石板砖 + 砖缝 + 裂纹 + 污渍 + 暗角", style)
    save(make_wall(64), "backgrounds/wall_tile.png", "地牢墙壁：暗色 + 砖纹 + 亮边框", style)
    save(make_crate(48), "backgrounds/crate.png", "障碍物：木箱 + 十字加固条", style)
    save(make_pickup_shield(32), "ui/pickup_shield.png", "道具：护盾图标", style)
    save(make_pickup_slow(32), "ui/pickup_slow.png", "道具：减速雪花图标", style)
    save(make_pickup_double(32), "ui/pickup_double.png", "道具：双倍伤害菱形图标", style)
    save(make_pickup_bomb(32), "ui/pickup_bomb.png", "道具：清屏炸弹图标", style)
    save(make_pickup_trap(32), "ui/pickup_trap.png", "陷阱：尖刺图标", style)
    save(make_shield_ring(64), "effects/shield_ring.png", "护盾光环：半透明发光圆环", style)
    save(make_bullet(16), "effects/bullet.png", "子弹：黄亮小弹", style)
    save(make_muzzle_flash(32), "effects/muzzle_flash.png", "枪口焰：放射星形闪光", style)
    save(make_explosion(64), "effects/explosion.png", "爆炸：放射星形 + 亮心", style)
    print("完成，共 12 个素材 + 对应 .meta.json（角色/敌人由 integrate_kenney.py 提供）")


if __name__ == "__main__":
    main()
