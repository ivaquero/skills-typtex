#!/usr/bin/env python3
"""量「显示宽度超线」的正文行。

口径（与 docs/skill-review.md 附录一致）：
- 显示宽度按 `unicodedata.east_asian_width`，`W` / `F` 记 2 列，其余记 1 列。
- 排除：表格行（首个非空字符为 `|`）、围栏与代码块内部、YAML frontmatter。
- 默认线宽 120。

用法：
    python tools/linewidth.py                      # 扫描本仓全部包
    python tools/linewidth.py --width 80 PATH...   # 指定线宽与路径
    python tools/linewidth.py --summary            # 只打各包计数
"""

from __future__ import annotations

import argparse
import pathlib
import unicodedata

DEFAULT_WIDTH = 120
DEFAULT_GLOBS = (
    "*/SKILL.md",
    "*/references/*.md",
    "docs/*.md",
    "README.md",
)


def display_width(text: str) -> int:
    """按东亚宽度算显示列数：W / F 记 2 列，其余 1 列。"""
    return sum(
        2 if unicodedata.east_asian_width(ch) in ("W", "F") else 1 for ch in text
    )


def scan(path: pathlib.Path, width: int = DEFAULT_WIDTH) -> list[tuple[int, int, str]]:
    """返回 [(行号, 显示列, 原文)]，只含超线且不在表格 / 代码块 / frontmatter 里的行。"""
    text = path.read_bytes().decode("utf-8")
    lines = text.replace("\r\n", "\n").split("\n")

    in_fence = False
    in_frontmatter = False
    if lines and lines[0].strip() == "---":
        in_frontmatter = True

    out: list[tuple[int, int, str]] = []
    for i, line in enumerate(lines, 1):
        stripped = line.strip()
        if in_frontmatter:
            if i > 1 and stripped == "---":
                in_frontmatter = False
            continue
        if stripped.startswith(("```", "~~~")):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        if stripped.startswith("|"):
            continue
        if not stripped:
            continue
        w = display_width(line)
        if w > width:
            out.append((i, w, line))
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("paths", nargs="*", help="要扫的文件；缺省用内置 glob 集")
    ap.add_argument("--width", type=int, default=DEFAULT_WIDTH)
    ap.add_argument("--summary", action="store_true", help="只打每份文件的命中数")
    args = ap.parse_args()

    if args.paths:
        targets = [pathlib.Path(p) for p in args.paths]
    else:
        targets = sorted({q for g in DEFAULT_GLOBS for q in pathlib.Path(".").glob(g)})

    total = 0
    for path in targets:
        hits = scan(path, args.width)
        total += len(hits)
        print(f"{path!s:56s} {len(hits):3d} 行超 {args.width} 列")
        if not args.summary:
            for n, w, line in hits:
                print(f"    L{n:<4d} {w:>4d}  {line[:90]}")
    print(f"\n合计 {total} 行")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
