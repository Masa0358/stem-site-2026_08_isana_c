#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ローディング演出を TOP だけに限定する。

方針（2026-08-18 ユーザー指示）:
  読み込みアニメはサイトに入った最初の1回＝TOP だけで見せる。
  下層ページ（column / faq / privacy）へ移動するたびに再生されると、
  ページを行き来する確認作業や実利用で毎回待たされる。

外すもの（TOP 以外の全ページ・JA/EN 両方）:
  1. #tec-loader        … 自前のブランド演出。最低表示 1.6 秒・ハード解除 3.2 秒
  2. #stem-loader       … Stem 標準の白オーバーレイ。load 後 ~0.4 秒・ハード解除 1.8 秒
  いずれも本体 div ／ 専用 <style> ／ 専用 <script> をまとめて落とす。

安全性:
  どちらのローダーも「本文の上に敷くオーバーレイ」で、本文の可視性を握っていない
  （CSS を実読して確認済み。#tec-loader は position:fixed の重ね置き）。
  したがって外しても本文が出なくなることはない。むしろ CLAUDE.md が警告する
  「ローダー固着で永久に本文が見えない」事故のリスクがゼロになる。

注意:
  Stem から再エクスポートすると #stem-loader が戻ってくる可能性がある。
  そのときはこのスクリプトを流し直す（冪等）。

使い方:
  python3 _tools-local/strip-loaders.py            # site/ を処理
  python3 _tools-local/strip-loaders.py --check    # 落とさず現状を表示するだけ
  STEM_SITE_DIR=/path/to/site python3 _tools-local/strip-loaders.py
"""
import os
import pathlib
import re
import sys

SITE = pathlib.Path(os.environ.get("STEM_SITE_DIR") or (pathlib.Path(__file__).parent.parent / "site")).resolve()
KEEP = {"index.html", "en/index.html"}      # ここだけローダーを残す

PATTERNS = [
    ("#tec-loader の本体",   re.compile(r'<div aria-hidden="true" id="tec-loader">.*?</div></div>', re.S)),
    ("#tec-loader のJS",     re.compile(r'<script data-tec-loader-runtime[^>]*>.*?</script>\n?', re.S)),
    ("#stem-loader の本体",  re.compile(r'<div id="stem-loader"[^>]*>.*?</div></div>', re.S)),
    ("#stem-loader のCSS",   re.compile(r'<style data-stem-loader-runtime[^>]*>.*?</style>', re.S)),
    ("#stem-loader のJS",    re.compile(r'<script data-stem-loader-runtime[^>]*>.*?</script>\n?', re.S)),
    # 要素を消したあとに残る、対象の無い CSS（＝作業残骸）もまとめて落とす。
    # ブロックの先頭コメントから @media (prefers-reduced-motion) の閉じ括弧までが1かたまり。
    ("ローダーのCSS", re.compile(
        r'\n  /\* =+\n     ローディング\n.*?'
        r'@media \(prefers-reduced-motion: reduce\) \{\n    #tec-loader \{ display: none; \}\n  \}\n', re.S)),
]

check_only = "--check" in sys.argv
pages = sorted(SITE.rglob("*.html"))
if not pages:
    print(f"✗ 検査対象が見つかりません: {SITE}")
    sys.exit(2)

changed = 0
for p in pages:
    rel = p.relative_to(SITE).as_posix()
    h = p.read_text(encoding="utf-8")
    found = {label: len(pat.findall(h)) for label, pat in PATTERNS}
    total = sum(found.values())

    if rel in KEEP:
        print(f"  ● {rel:18} 残す（TOP）: " + " / ".join(f"{k}={v}" for k, v in found.items() if v))
        continue
    if total == 0:
        print(f"  ・ {rel:18} ローダーなし")
        continue
    if check_only:
        print(f"  ✗ {rel:18} 残っている: " + " / ".join(f"{k}={v}" for k, v in found.items() if v))
        changed += 1
        continue

    for _, pat in PATTERNS:
        h = pat.sub("", h)
    # 本文がローダーに依存していないことの最低限の確認
    if "<main" not in h and "<section" not in h:
        sys.exit(f"[FAIL] {rel}: 本文が見当たらない。撤去しすぎ")
    p.write_text(h, encoding="utf-8")
    print(f"  ✓ {rel:18} 撤去: " + " / ".join(f"{k}={v}" for k, v in found.items() if v))
    changed += 1

if check_only and changed:
    print(f"\n✗ {changed} ページに TOP 以外のローダーが残っています。")
    sys.exit(1)
print(f"\n✓ 完了（TOP {len(KEEP)} ページのみローダーを保持）")
