#!/usr/bin/env python
"""从系统 Noto Sans SC（可变字体，OFL）生成游戏所需的中文字体子集。

1. 收集 src/*.gd + project.godot 用到的所有字符
2. 将可变字体实例化为 Regular(wght=400)
3. 子集化到这些字符 + ASCII 可打印集 + 常用全角标点
4. 输出 assets/fonts/NotoSansSC-Regular.ttf 并写 .meta.json

用法: python scripts/subset_font.py
"""
import json
import os
from datetime import date

from fontTools.subset import Options, Subsetter
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC_FONT = r"C:/Windows/Fonts/NotoSansSC-VF.ttf"
OUT = os.path.join(ROOT, "assets", "fonts", "NotoSansSC-Regular.ttf")


def collect_chars() -> str:
    chars = set()
    for d in ("src",):
        dpath = os.path.join(ROOT, d)
        for fn in sorted(os.listdir(dpath)):
            if fn.endswith(".gd"):
                with open(os.path.join(dpath, fn), encoding="utf-8") as f:
                    chars.update(f.read())
    with open(os.path.join(ROOT, "project.godot"), encoding="utf-8") as f:
        chars.update(f.read())
    # 保证 ASCII 可打印 + 常用全角标点，避免漏字
    chars.update(chr(c) for c in range(32, 127))
    chars.update("，。：；！？（）【】《》—…·“”‘’、％")
    return "".join(sorted(chars))


def main() -> None:
    text = collect_chars()
    print(f"收集到 {len(set(text))} 个唯一字符")

    os.makedirs(os.path.dirname(OUT), exist_ok=True)

    font = TTFont(SRC_FONT)
    instantiateVariableFont(font, {"wght": 400}, inplace=True)

    opts = Options()
    opts.name_IDs = ["*"]
    opts.name_languages = ["*"]
    opts.notdef_outline = True
    opts.recalc_bounds = True
    opts.hinting = False
    opts.drop_tables += ["FFTM", "meta", "STAT", "avar", "fvar", "gvar",
                         "HVAR", "BASE", "vhea", "vmtx", "MATH"]
    sub = Subsetter(opts)
    sub.populate(text=text)
    sub.subset(font)
    font.save(OUT)
    print(f"输出: {OUT} ({os.path.getsize(OUT)} bytes)")

    meta = {
        "file": os.path.basename(OUT),
        "source": "Noto Sans SC (系统自带可变字体)",
        "license": "SIL Open Font License 1.1",
        "url": "https://github.com/notofonts/noto-cjk",
        "note": "子集化：仅含游戏字符 + ASCII；wght 实例化为 Regular(400)",
        "chars": len(set(text)),
        "date": str(date.today()),
    }
    with open(OUT + ".meta.json", "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=2)
    print("完成")


if __name__ == "__main__":
    main()
