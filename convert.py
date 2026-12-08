#!/usr/bin/env python3
"""Convert Hey-sayiwanna/Surge-Modules (.sgmodule) to Shadowrocket modules (.srmodule).

Shadowrocket's module format is largely Surge-compatible. The conversions here
handle the known incompatibilities (verified against the Shadowrocket manual):

1. DEST-PORT -> DST-PORT (Shadowrocket's logic-rule sub-type is named DST-PORT)
2. {{arg}} -> {{{arg}}} (Shadowrocket's #!arguments substitution uses triple braces;
   TencentVideoAdBlock.sgmodule upstream uses Loon-style double braces)
3. #!category=Surge去广告 -> #!category=小火箭去广告 (cosmetic)

Everything else (REJECT-NO-DROP, pre-matching, extended-matching, Map Local,
binary-body-mode, engine=, AND/NOT/OR logic rules, %APPEND% MITM) is natively
supported by Shadowrocket and is left untouched.

Usage:
    python3 convert.py --upstream <upstream-repo-dir> [--out Shadowrocket] [--sha <upstream-sha>]
"""

import argparse
import re
import sys
from pathlib import Path


def convert(content: str, upstream_sha: str) -> str:
    # Collect argument names from #!arguments=name:default, name2:default2, ...
    args = set()
    m = re.search(r"^#!arguments=(.+)$", content, re.M)
    if m:
        for item in m.group(1).split(","):
            name = item.split(":", 1)[0].strip()
            if name:
                args.add(name)

    # 1. DEST-PORT -> DST-PORT (inside logic rules)
    content = content.replace("DEST-PORT", "DST-PORT")

    # 2. {{arg}} -> {{{arg}}} for known args, skipping already-triple braces
    for name in sorted(args, key=len, reverse=True):
        content = re.sub(
            r"(?<!\{)\{\{" + re.escape(name) + r"\}\}(?!\})",
            "{{{" + name + "}}}",
            content,
        )

    # 3. category cosmetic fix
    content = content.replace("#!category=Surge去广告", "#!category=小火箭去广告")

    # 4. stamp header: insert generated-from note after the #!name line
    note = (
        "# 本文件由 CI 自动转换，勿手动编辑 | 源: Hey-sayiwanna/Surge-Modules @"
        f" {upstream_sha[:12] if upstream_sha else 'unknown'} | 目标: Shadowrocket"
    )
    content = re.sub(r"(^#!name=.*$)", r"\1\n" + note, content, count=1, flags=re.M)
    return content


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--upstream", required=True, help="path to Surge-Modules checkout")
    ap.add_argument("--out", default="Shadowrocket", help="output directory")
    ap.add_argument("--sha", default="", help="upstream commit sha for the stamp")
    opts = ap.parse_args()

    upstream = Path(opts.upstream)
    out = Path(opts.out)
    out.mkdir(parents=True, exist_ok=True)

    modules = sorted(upstream.rglob("*.sgmodule"))
    if not modules:
        print("no .sgmodule found upstream", file=sys.stderr)
        return 1

    for src in modules:
        text = src.read_text(encoding="utf-8")
        result = convert(text, opts.sha)
        dst = out / (src.stem + ".srmodule")
        dst.write_text(result, encoding="utf-8")
        print(f"converted {src.relative_to(upstream)} -> {dst}")

    print(f"done: {len(modules)} modules")
    return 0


if __name__ == "__main__":
    sys.exit(main())
