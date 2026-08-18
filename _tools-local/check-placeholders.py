#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""公開前ゲート: 未確定のプレースホルダが残っていないか検査する。

なぜ必要か（2026-08-18 ゲート1 C2）:
  stem-audit.sh の placeholder 検査は `placeId` にしか効かず、release.sh が止めるのも
  keywords / placeId の未宣言だけ。本文に「［要確認：代表者氏名］」が残ったままでも
  release を通過してしまう。人間が報告を読むことだけが防波堤という状態を避ける。

ゲート2 L-1〜L-3 の是正:
  - TODO の誤検出（"Todo list" のような英文）をやめ、コメント/属性内の TODO に限定
  - TBD / XXX / {{mustache}} / FIXME / 全角半角ゆらぎ を追加
  - 検査対象に stem.manifest.json を追加
  - **0ページ検査を成功と報告しない**（対象が見つからなければ異常として落とす）

使い方:
  python3 _tools-local/check-placeholders.py
  STEM_SITE_DIR=/path/to/site python3 _tools-local/check-placeholders.py
終了コード: 0=クリーン / 1=プレースホルダあり / 2=検査対象が見つからない
"""
import os, pathlib, re, sys

SITE = pathlib.Path(os.environ.get("STEM_SITE_DIR") or (pathlib.Path(__file__).parent.parent / "site")).resolve()

PATTERNS = [
    ("要確認マーカー",   re.compile(r'[\[［][^\]］]{0,40}要確認[^\]］]{0,40}[\]］]')),
    ("英語プレースホルダ", re.compile(r'\[\s*(?:To be confirmed|TBD|TODO|FIXME|PLACEHOLDER)[^\]]{0,60}\]', re.I)),
    ("テンプレート変数",  re.compile(r'\{\{\s*[A-Za-z_][\w.]*\s*\}\}')),
    ("XXX/TBD",         re.compile(r'(?<![A-Za-z])(?:XXX+|TBD)(?![A-Za-z])')),
    ("ダミー文",         re.compile(r'lorem\s+ipsum', re.I)),
    ("コメント内TODO",    re.compile(r'<!--[^>]{0,200}?\b(?:TODO|FIXME)\b', re.I | re.S)),
]
# Stem のテンプレート機構は <template data-stem-*> の中で {{slug}} 等を正規に使う。
# 器の中は誤検出になるので、<template> の開始〜終了を追って除外する（マーカーは
# 開始タグの行にしか無く、実際の {{...}} は次行以降に出るため、行単位の除外では効かない）。
TEMPLATE_OPEN = re.compile(r'<template\b[^>]*data-stem-')
TEMPLATE_CLOSE = re.compile(r'</template>')

targets = sorted(SITE.rglob("*.html"))
manifest = SITE / "stem.manifest.json"
if manifest.exists():
    targets.append(manifest)

if not targets:
    print(f"✗ 検査対象が1つも見つかりません: {SITE}")
    print("  パスが違う可能性があります（STEM_SITE_DIR で指定できます）。")
    sys.exit(2)

hits = []
for f in targets:
    in_template = 0
    for n, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
        if TEMPLATE_OPEN.search(line):
            in_template += 1
        if in_template:
            if TEMPLATE_CLOSE.search(line):
                in_template -= 1
            continue
        for label, pat in PATTERNS:
            for m in pat.finditer(line):
                hits.append((f.relative_to(SITE), n, label, m.group(0).strip()[:80]))

if hits:
    seen, uniq = set(), []
    for h in hits:
        k = (h[0], h[3])
        if k not in seen:
            seen.add(k); uniq.append(h)
    print(f"✗ 未確定のプレースホルダが {len(uniq)} 種類あります。release してはいけません。\n")
    for f, n, label, t in uniq:
        print(f"  {f}:{n}  [{label}]  {t}")
    print("\n→ 確定値に差し替えてから release してください。")
    sys.exit(1)

print(f"✓ プレースホルダなし（{len(targets)} ファイルを検査）")
