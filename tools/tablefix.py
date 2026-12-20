"""表格规范化：按显示宽度重排，并**原样保住每一列的对齐标记**。

用法：`python tablefix.py [--write] [路径...]`。给了路径就只动这些路径；不给才扫
`docs/*.md`（预演，加 `--write` 落盘）。

分工（与 tablecheck.py 的口径差别是有意的，不是两套实现打架）：
- `tablecheck.py` 只量「同一表块内每行显示宽度相等」，用于快速回归，不改文件；
- `tablefix.py` 做归一化，会重排补白与分隔行，所以「tablecheck 报对齐、tablefix
  仍要重排」是正常的 —— 后者在修宽度与标记形状，不是在修对齐。

三条实测踩坑（都在这段代码里规避）：
- 对齐取自分隔行：`---:` 右对齐、`:---:` 居中、`---` 与 `:---` 左对齐，**右对齐补白
  加在左侧、居中两侧均分**，且重排后标记形状不变（居中列不会被改成左对齐）；
- 单元格里不能有换行 —— 那会把一行劈成两行、表格结构破掉，故按「以 `|` 收尾」把断行拼回；
- 同一块内每行显示宽度必须相等，CJK 记 2 列。
"""

from __future__ import annotations

import contextlib
import os
import sys
import tempfile
import unicodedata
from pathlib import Path

DOCS = Path(__file__).resolve().parents[1] / "docs"


def dw(text: str) -> int:
    return sum(2 if unicodedata.east_asian_width(c) in "WF" else 1 for c in text)


def atomic_write(path: Path, data: bytes) -> None:
    """同目录临时文件 + fsync + os.replace，避免写一半留下半截文件。"""
    fd, tmp = tempfile.mkstemp(prefix=f".{path.name}.", suffix=".tmp", dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as fh:
            fh.write(data)
            fh.flush()
            os.fsync(fh.fileno())
        os.chmod(tmp, path.stat().st_mode & 0o7777)
        os.replace(tmp, path)
    except BaseException:
        with contextlib.suppress(OSError):
            os.unlink(tmp)
        raise


def pad(text: str, width: int, align: str) -> str:
    gap = " " * max(width - dw(text), 0)
    if align == "right":
        return gap + text
    if align == "center":
        left = len(gap) // 2
        return " " * left + text + " " * (len(gap) - left)
    return text + gap


def marker(style: str, width: int) -> str:
    """Rebuild a separator cell in the style it already had; width is the full cell width."""
    if width < 3:
        return "-" * max(width, 1)
    if style == "center":
        return ":" + "-" * (width - 2) + ":"
    if style == "right":
        return "-" * (width - 1) + ":"
    if style == "left":
        return ":" + "-" * (width - 1)
    return "-" * width


def render(rows: list[list[str]]) -> list[str]:
    """rows[0] 表头，rows[1] 分隔行，其余数据行。分隔行的对齐标记原样保留。"""
    cols = len(rows[0])
    w = [max(dw(r[i]) for r in rows) for i in range(cols)]
    styles = []
    for cell in rows[1]:
        sep = cell.strip()
        if sep.startswith(":") and sep.endswith(":") and len(sep) > 2:
            styles.append("center")
        elif sep.endswith(":"):
            styles.append("right")
        elif sep.startswith(":"):
            styles.append("left")
        else:
            styles.append("none")
    out = []
    for idx, row in enumerate(rows):
        if idx == 1:
            cells = [marker(styles[i], w[i]) for i in range(cols)]
        else:
            cells = [pad(row[i], w[i], styles[i]) for i in range(cols)]
        out.append("| " + " | ".join(cells) + " |")
    return out


def split_row(line: str) -> list[str]:
    return [c.strip() for c in line.strip()[1:-1].split("|")]


def normalize(path: Path, *, write: bool) -> int:
    raw = path.read_bytes()
    eol = "\r\n" if b"\r\n" in raw and raw.count(b"\r\n") == raw.count(b"\n") else "\n"
    lines = raw.decode("utf-8").replace("\r\n", "\n").split("\n")
    out: list[str] = []
    changed = 0
    i = 0
    while i < len(lines):
        if not lines[i].startswith("|"):
            out.append(lines[i])
            i += 1
            continue
        row_lines: list[str] = []
        while i < len(lines) and lines[i].startswith("|"):
            cur = lines[i]
            while not cur.rstrip().endswith("|") and i + 1 < len(lines):
                i += 1
                cur = cur.rstrip() + " " + lines[i].strip()
            row_lines.append(cur)
            i += 1
        rows = [split_row(ln) for ln in row_lines]
        if len(rows) < 3 or len({len(r) for r in rows}) != 1:
            out.extend(row_lines)  # 不是规整表格，原样放过
            continue
        new = render(rows)
        if new != row_lines:
            changed += 1
            print(f"  {path.name} L{len(out) + 1}：{len(rows)} 行需重排")
        out.extend(new)
    if changed and write:
        # 行尾按原文件保留（本仓 LF / CRLF 混用，改了就会整份 diff）
        atomic_write(path, eol.join(out).encode("utf-8"))
    return changed


def main(argv: list[str]) -> int:
    write = "--write" in argv
    explicit = [a for a in argv if a != "--write"]
    paths = [Path(a) for a in explicit] if explicit else sorted(DOCS.glob("*.md"))
    total = 0
    for path in paths:
        if not path.is_file():
            print(f"{path}: 不存在 ✗", file=sys.stderr)
            return 1
        total += normalize(path, write=write)
    print(f"{'已重排' if write else '待重排'} {total} 个表块")
    if not write and total:
        print("（预演完毕；要落盘加 --write）")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
