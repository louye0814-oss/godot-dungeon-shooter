#!/usr/bin/env python
"""把 Kenney "Top-down Shooter"（CC0）的角色 sprite 集成进游戏。

流程：裁掉透明边 -> 旋转到"朝上"（Godot 里 rotation=0 时枪口朝上）-> 等比缩放 -> 写入 assets/ 并生成 .meta.json。
来源: https://kenney.nl/assets/top-down-shooter  (Creative Commons Zero / CC0)
用法: python scripts/integrate_kenney.py
"""
import json
import math
import os
from datetime import date

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "tools", "downloads", "kenney_sprites")
DST = os.path.join(ROOT, "assets")

# (源文件, 目标相对路径, 目标最长边px, 说明)
JOBS = [
    ("survivor.png", "characters/player.png", 48, "玩家：幸存者 Survivor 持枪（青色系英雄）"),
    ("zombie.png",   "enemies/grunt.png",     40, "杂兵：僵尸 Zombie 追击怪"),
    ("manblue.png",  "enemies/shooter.png",   40, "射手：蓝衣枪手 Man Blue"),
    ("manbrown.png", "enemies/elite.png",     52, "精英：褐衣枪手 Man Brown"),
    ("robot.png",    "enemies/boss.png",     100, "Boss：大型机器人 Robot"),
]

LICENSE_URL = "https://kenney.nl/assets/top-down-shooter"


def forward_angle(img) -> float:
    """返回 sprite 的"朝向前方"角度（度，0=右，90=下）。用主轴方向+枪端判定。"""
    a = img.load()
    w, h = img.size
    xs, ys = [], []
    for y in range(h):
        for x in range(w):
            if a[x, y][3] > 40:
                xs.append(x)
                ys.append(y)
    n = len(xs)
    cx = sum(xs) / n
    cy = sum(ys) / n
    sxx = sum((x - cx) ** 2 for x in xs) / n
    syy = sum((y - cy) ** 2 for y in ys) / n
    sxy = sum((x - cx) * (y - cy) for x, y in zip(xs, ys)) / n
    theta = 0.5 * math.atan2(2 * sxy, sxx - syy)
    vx, vy = math.cos(theta), math.sin(theta)
    ppos = max((x - cx) * vx + (y - cy) * vy for x, y in zip(xs, ys))
    pneg = max(-((x - cx) * vx + (y - cy) * vy) for x, y in zip(xs, ys))
    if pneg > ppos:
        vx, vy = -vx, -vy
    return math.degrees(math.atan2(vy, vx))


def content_bbox(img):
    a = img.load()
    w, h = img.size
    x0, y0, x1, y1 = w, h, 0, 0
    for y in range(h):
        for x in range(w):
            if a[x, y][3] > 40:
                if x < x0:
                    x0 = x
                if x > x1:
                    x1 = x
                if y < y0:
                    y0 = y
                if y > y1:
                    y1 = y
    return (x0, y0, x1 + 1, y1 + 1)


def main() -> None:
    print("集成 Kenney sprite ->", DST)
    for src, rel, size, note in JOBS:
        im = Image.open(os.path.join(SRC, src)).convert("RGBA")
        ang = forward_angle(im)
        # 转到"朝上"(-90 度)。PIL rotate 正角会让前方向角减小（实测），故用 +(ang+90)。
        im = im.rotate(ang + 90.0, resample=Image.BICUBIC, expand=True)
        im = im.crop(content_bbox(im))
        w, h = im.size
        scale = size / max(w, h)
        im = im.resize((max(1, round(w * scale)), max(1, round(h * scale))), Image.LANCZOS)

        out = os.path.join(DST, rel)
        os.makedirs(os.path.dirname(out), exist_ok=True)
        im.save(out)

        meta = {
            "file": os.path.basename(rel),
            "source": "kenney.nl Top-down Shooter",
            "license": "CC0",
            "url": LICENSE_URL,
            "note": note,
            "processed": "crop -> rotate to face up -> resize",
            "date": str(date.today()),
        }
        with open(out + ".meta.json", "w", encoding="utf-8") as f:
            json.dump(meta, f, ensure_ascii=False, indent=2)

        fw = forward_angle(im)
        flag = "OK" if abs(fw + 90.0) < 12 else "CHECK"
        print(f"  {rel}: {src} ang={ang:+.0f} -> {im.size[0]}x{im.size[1]} (forward={fw:+.0f}) [{flag}]")
    print("完成")


if __name__ == "__main__":
    main()
