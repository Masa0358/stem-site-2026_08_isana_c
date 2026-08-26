#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ICL特化サイトの受入検査（2026-08-26 ゲート1 §6 の関所化）。
人が目で見る前提の検査は関所にならないので、rc≠0 で落ちる形にした。
  python3 _tools-local/verify-icl-site.py
"""
import json, re, sys, glob, pathlib

BAD = []
def ng(m): BAD.append(m)

PAGES = sorted(glob.glob('site/*.html') + glob.glob('site/en/*.html'))
SRC = {p: open(p, encoding='utf-8').read() for p in PAGES}

# ── ① 構成案どおりのセクション順（ゲート1 C-1）
WANT = ["hero","offer","reasons","about-icl","suited","relief","points",
        "surgeon","flow","cost","faq","access","reserve","cta"]
for p in ('site/index.html','site/en/index.html'):
    got = re.findall(r'<section[^>]*data-scroll-section="([^"]+)"', SRC[p])
    if got != WANT:
        ng(f"{p}: セクション順が構成案と違う\n      期待 {WANT}\n      実際 {got}")

# ── ② アンカー健全性（ゲート1 C-2）
for p, h in SRC.items():
    ids = set(re.findall(r'id="([^"]+)"', h))
    for a in sorted(set(re.findall(r'href="#([^"]+)"', h))):
        if a and a not in ids:
            ng(f"{p}: リンク切れ #{a}")

# ── ③ 訴求語の残存（許可リスト付き / ゲート1 C-5）
#    著書名・執刀医の資格・学会名は**実在の経歴**なので除去対象外。
ALLOW = ('白内障手術 改訂版', '白内障治療』', 'レーザー白内障手術', '日帰り白内障手術執刀医',
         '白内障屈折矯正手術学会', 'cataract surgery / cataract surgeon', 'Day-surgery cataract surgeon',
         'Laser cataract surgery', 'Cataract and Refractive Surgery', '白内障手術・白内障手術執刀医')
WORDS = ('老視', 'IPCL', 'EDOF', '多焦点', '白内障', 'presbyopia', 'cataract')
for p, h in SRC.items():
    for w in WORDS:
        for m in re.finditer(re.escape(w), h, re.I):
            ctx = h[max(0, m.start()-60):m.start()+60]
            if any(a in ctx for a in ALLOW): continue
            ng(f"{p}: 訴求語が残存 「{w}」 … {ctx[40:100].strip()}")

# ── ④ A-10（FV部品A/B）フックの存在（属性別 / ゲート1 M-6）
for a in ('data-stem-ab-group="hero"','data-stem-ab="hero.headline"',
          'data-stem-ab="hero.cta"','data-stem-ab="hero.bg"','data-stem-ab-type="image"'):
    for p in ('site/index.html','site/en/index.html'):
        if SRC[p].count(a) != 1:
            ng(f"{p}: A-10 フック {a} が {SRC[p].count(a)} 個（1個であるべき）")

# ── ⑤ JSON-LD が整形式 + 可視要素との両層（契約）
for p, h in SRC.items():
    for b in re.findall(r'<script type="application/ld\+json">(.*?)</script>', h, re.S):
        try: json.loads(b)
        except Exception as e: ng(f"{p}: JSON-LD が壊れている {e}")

# ── ⑥ JA/EN の対応: 個数だけでなく**中身**を突合（ゲート1 H-8）
for ja in sorted(glob.glob('site/*.html')):
    en = 'site/en/' + pathlib.Path(ja).name
    if en not in SRC: ng(f"{ja}: 対応する EN が無い"); continue
    a, b = SRC[ja].count('data-en='), SRC[en].count('data-en=')
    if a != b: ng(f"{pathlib.Path(ja).name}: data-en 個数 JA={a} / EN={b}")
    # EN 側の data-ja 値が JA 側の可視テキストとして実在するか（対訳のズレ検出）
    javis = re.sub(r'\s+', '', re.sub(r'<[^>]+>', '', SRC[ja]))
    # data-ja にエスケープ済みマークアップを持つ既存要素は対象外（isana_a/b にも存在する既存仕様）
    miss = [v for v in set(re.findall(r'data-ja="([^"]{6,})"', SRC[en]))
            if '&lt;' not in v
            and re.sub(r'\s+', '', v.replace('&quot;','"').replace('&amp;','&')) not in javis]
    for v in miss[:5]:
        ng(f"{en}: data-ja「{v[:34]}…」に対応する JA 可視テキストが無い")

# ── ⑦ 設問数の表記が実数と一致（ゲート1 H-4）
n = SRC['site/faq.html'].count('"@type": "Question"')
def strip_comments(h):
    """設問数の表記検査から CSS/HTML コメントを除く（経緯を書いた注釈が誤検出になる）"""
    h = re.sub(r'/\*.*?\*/', '', h, flags=re.S)
    return re.sub(r'<!--.*?-->', '', h, flags=re.S)
for p in ('site/faq.html','site/en/faq.html'):
    for m in re.findall(r'(\d+)\s*問|(\d+) questions', strip_comments(SRC[p])):
        v = m[0] or m[1]
        if v and int(v) != n: ng(f"{p}: 設問数の表記 {v} が実数 {n} と不一致")

print(f"検査対象 {len(PAGES)} ページ / FAQ {n} 問")
if BAD:
    print(f"\n✗ {len(BAD)} 件の問題\n")
    for x in BAD[:40]: print("  -", x)
    sys.exit(1)
print("✓ すべて合格")
