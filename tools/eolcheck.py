#!/usr/bin/env python3
"""Check that every text file keeps a single line-ending style and no bare CR.

Why this exists
---------------
Twice now a writer silently converted line endings: on Windows `write_text(s)`
without `newline=""` rewrites `\n` as `os.linesep`, so a pure-LF file comes back
pure-CRLF. Nothing in the content changes, so only the byte count and the diff
shape give it away. This script is the cheap check to run after any batch edit.

The fingerprint elsewhere
-------------------------
- `ruff format --diff` prints a whole-file replacement (`@@ -1,N +1,N @@`)
  instead of local hunks.
- `ruff format --check` flips from "N files already formatted" to
  "N files would be reformatted", and `git diff` shows every line as changed.

Usage
-----
    python tools/eolcheck.py                 # walk the repo
    python tools/eolcheck.py <path> [...]    # check only these

Exit status is 1 if any checked file is MIXED, has a bare CR, starts with a
UTF-8 BOM, or cannot be read at all; else 0.
Pure LF and pure CRLF are both fine -- this repo deliberately mixes them.
"""

from __future__ import annotations

import pathlib
import sys

SKIP_DIRS = {
    ".git",
    ".rumdl_cache",
    "__pycache__",
    ".ruff_cache",
    "node_modules",
    ".review-tmp",
}
CRLF = b"\r\n"
BOM = b"\xef\xbb\xbf"


def classify(path: pathlib.Path) -> tuple[str, int, int, int, bool] | None:
    """Return (kind, crlf, bare_lf, bare_cr, has_bom), or None if the file is binary."""
    raw = path.read_bytes()
    if b"\0" in raw:
        return None
    has_bom = raw.startswith(BOM)
    crlf = raw.count(CRLF)
    bare_lf = raw.count(b"\n") - crlf
    bare_cr = raw.count(b"\r") - crlf
    if crlf and bare_lf:
        kind = "MIXED"
    elif crlf:
        kind = "CRLF"
    elif bare_lf:
        kind = "LF"
    else:
        kind = "NONE"
    return kind, crlf, bare_lf, bare_cr, has_bom


def walk(repo: pathlib.Path) -> list[pathlib.Path]:
    out: list[pathlib.Path] = []
    for path in sorted(repo.rglob("*")):
        if not path.is_file():
            continue
        if SKIP_DIRS & set(path.parts):
            continue
        out.append(path)
    return out


def main(argv: list[str]) -> int:
    root = pathlib.Path(__file__).resolve().parents[1]
    targets = [pathlib.Path(a) for a in argv[1:]] or walk(root)

    bad: list[str] = []
    counts: dict[str, int] = {}
    unreadable = 0
    for path in targets:
        try:
            result = classify(path)
        except OSError as exc:
            unreadable += 1
            print(f"{path}: unreadable ({exc})")
            continue
        if result is None:
            continue
        kind, crlf, bare_lf, bare_cr, has_bom = result
        counts[kind] = counts.get(kind, 0) + 1
        if kind == "MIXED" or bare_cr or has_bom:
            rel = path.relative_to(root) if root in path.parents else path
            detail = f"kind={kind} CRLF={crlf} bare-LF={bare_lf} bare-CR={bare_cr}"
            if has_bom:
                detail += " BOM"
            bad.append(f"  {rel}  {detail}")

    summary = "  ".join(f"{k}={v}" for k, v in sorted(counts.items()))
    print(f"checked {sum(counts.values())} text files  ({summary})")
    if bad:
        print("problems:")
        print("\n".join(bad))
        return 1
    if unreadable:
        print(f"unreadable files: {unreadable} (listed above)")
        return 1
    print("全部纯净：无非纯行尾、无裸 CR、无 BOM ✓")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
