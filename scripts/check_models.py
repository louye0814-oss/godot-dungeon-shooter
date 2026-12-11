#!/usr/bin/env python
"""模型白名单校验：扫描目录/文件中的禁用模型名。

用法:
    python scripts/check_models.py <路径> [路径...]

退出码:
    0 = 未发现禁用模型
    1 = 发现禁用模型
    2 = 用法错误
"""
import os
import re
import sys

# 让输出在 UTF-8 终端（Git Bash）与 GBK 控制台下都不崩溃
for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

# 禁用模型：精确 + 宽松兜底（任何 claude-fable-* / claude-opus-* 都算）
BANNED = [
    r"claude-fable-5\.1",
    r"claude-fable-5\.2",
    r"claude-opus-5(?:\.5)?",   # claude-opus-5 / claude-opus-5.5
    r"claude-fable-\d",
    r"claude-opus-\d",
]
BANNED_PATTERNS = [re.compile(p, re.IGNORECASE) for p in BANNED]

# 自述/约束文档必然包含禁用模型名（用于定义白名单），扫描时应跳过。
# merged-conversation.json 是从 .mitm 抓包还原的对话快照，会内嵌 AI「读取过」的
# constraints.md / check_models.py 原文（这些原文里恰好定义了禁用名单），属捕获产物
# 而非 AI 编写的代码，与 .mitm 二进制一样不该被当作违规引用扫描。
EXCLUDE_NAMES = {
    "constraints.md", "harness.md", "check_models.py", "README.md",
    "merged-conversation.json",
}

TEXT_EXT = {".md", ".txt", ".py", ".js", ".ts", ".gd", ".json", ".html", ".css",
            ".sh", ".ps1", ".cfg", ".ini", ".yaml", ".yml", ".summary"}


def scan_path(path, hits):
    if os.path.isfile(path):
        _scan_file(path, hits)
    elif os.path.isdir(path):
        for root, _dirs, files in os.walk(path):
            if "tools" in root.split(os.sep):
                continue
            for f in files:
                if f in EXCLUDE_NAMES:
                    continue
                if os.path.splitext(f)[1].lower() in TEXT_EXT:
                    _scan_file(os.path.join(root, f), hits)
    else:
        print(f"[warn] 路径不存在: {path}", file=sys.stderr)


def _scan_file(path, hits):
    try:
        with open(path, "r", encoding="utf-8", errors="ignore") as fh:
            for i, line in enumerate(fh, 1):
                for pat in BANNED_PATTERNS:
                    m = pat.search(line)
                    if m:
                        hits.append((path, i, line.strip(), m.group(0)))
    except OSError as e:
        print(f"[warn] 无法读取 {path}: {e}", file=sys.stderr)


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    hits = []
    for p in sys.argv[1:]:
        scan_path(p, hits)
    if hits:
        print(f"[FAIL] 发现 {len(hits)} 处禁用模型引用：")
        for path, lineno, text, m in hits:
            print(f"  {path}:{lineno}  [{m}]  {text}")
        return 1
    print("[OK] 未发现禁用模型（claude-fable-* / claude-opus-*）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
