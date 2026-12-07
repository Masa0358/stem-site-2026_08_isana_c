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
# 2026-12-07: the top page is the delivered ICL LP (build-top.py). Section order follows it.
WANT = ["hero","worry","about-icl","benefit","reasons","surgeon","cost","flow","faq","access","reserve"]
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
         'Laser cataract surgery', 'Cataract and Refractive Surgery', '白内障手術・白内障手術執刀医',
         # 2026-12-07 delivered LP: risk disclosure, the surgeon's book list and a journal name.
         # These are facts / mandatory disclosure, not promotion of cataract treatment.
         '（白内障）ことがあります', 'may become cloudy (cataract)', 'J Cataract Refract Surg',
         '（視力矯正・白内障など）', '(vision correction, cataract and more)')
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

# ── ⑧ Top page = delivered LP + Stem hooks (2026-12-07, plan docs/plans/2026-12-07-icl-lp-replace-top.md)
import subprocess, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from toplib import faq_from_html, JA as JA_RX
TOP = {'site/index.html': ('', '（遠視を矯正するICLは、国内未承認の医療機器です。）', '※9'),
       'site/en/index.html': ('../', ' (ICL for hyperopia is a medical device not approved in Japan.)', '*9')}
VENDOR = open('_vendor/icl-lp/index.html', encoding='utf-8').read()
BLOCKS = json.load(open('_tools-local/top-stem-blocks.json', encoding='utf-8'))

# ⑧-1 Stem hooks: exact counts, both languages
HOOKS = {'data-stem-ab-group="hero"': 1, 'data-stem-ab="hero.headline"': 1, 'data-stem-ab="hero.cta"': 1,
         'data-stem-ab="hero.bg"': 1, 'data-stem-nap="phone"': 3, 'data-stem-nap="address"': 1,
         '<a data-lang-href hidden': 1, 'data-lang-toggle=""': 1, '<div id="stem-loader"': 1,
         'html #stem-loader { opacity: 0 !important; visibility: hidden !important; }': 1,
         '<script type="application/ld+json">': 1, 'hreflang="x-default"': 1, 'hreflang="ja"': 1, 'hreflang="en"': 1,
         'data-scroll-section="hero" data-stem-ab-group="hero"': 1}
CV = ['side-web-reserve', 'hero-cta', 'reasons-web-reserve', 'cost-web-reserve', 'final-web-reserve',
      'fixed-web-reserve', 'side-line-reserve', 'final-line-reserve', 'fixed-line-reserve',
      'side-tel', 'access-tel', 'final-tel']
for p in TOP:
    h = SRC[p]
    for hook, want in HOOKS.items():
        if h.count(hook) != want: ng(f"{p}: {hook} が {h.count(hook)} 個（{want} 個であるべき）")
    got = re.findall(r'data-stem-cv="([^"]+)"', h)
    if sorted(got) != sorted(CV): ng(f"{p}: data-stem-cv が想定と違う {sorted(set(got) ^ set(CV))}")
    # Stem runtime blocks must be byte-identical to the last release (not for the EN-normalised DOM: JA only)
    if p == 'site/index.html':
        for k in ('i18n_runtime', 'reveal_runtime', 'loader_script', 'loader_style', 'loader_div', 'hreflang', 'robots'):
            if BLOCKS[k] not in h: ng(f"{p}: Stem ブロック {k} が逐語で入っていない")
    # every booking / LINE / phone link carries a CV name
    for a in re.findall(r'<a [^>]*href="(?:https://wakumy|https://line\.me|tel:)[^>]*>', h):
        if 'data-stem-cv=' not in a: ng(f"{p}: CV 名の無い予約/LINE/電話リンク {a[:80]}")
    # ⑧-2 outbound links are exactly the delivered ones
    ext = lambda x: sorted(set(re.findall(r'href="((?:https?:|tel:)[^"]+)"', x[x.index('<body'):])))
    if ext(h) != ext(VENDOR): ng(f"{p}: 外部リンクが納品と違う {set(ext(h)) ^ set(ext(VENDOR))}")
    # ⑧-3 visible FAQ == FAQPage JSON-LD
    _, note, marker = TOP[p]
    vis = faq_from_html(h, note, marker)
    ld = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', h, re.S).group(1))
    faqld = [(q['name'], q['acceptedAnswer']['text']) for g in ld['@graph'] if g['@type'] == 'FAQPage' for q in g['mainEntity']]
    if not vis or vis != faqld: ng(f"{p}: 可視FAQ({len(vis)}) と JSON-LD FAQ({len(faqld)}) が一致しない")
    sun = [o for g in ld['@graph'] if g['@type'] == 'LocalBusiness' for o in g['openingHoursSpecification'] if o['dayOfWeek'].endswith('Sunday')]
    if not sun or sun[0]['closes'] != '13:00': ng(f"{p}: 日曜の閉院時刻が 13:00 でない")
    # ⑧-4 Stem scans only the first 256KB of a page for markers
    if len(h.encode('utf-8')) > 250 * 1024: ng(f"{p}: {len(h.encode('utf-8'))//1024}KB（256KB のマーカー走査上限に近い）")
    # ⑧-5 the delivered stylesheet / script are linked, not copied into the page
    if f'href="{TOP[p][0]}assets/css/style.css"' not in h or f'src="{TOP[p][0]}assets/js/main.js"' not in h:
        ng(f"{p}: assets/css/style.css / assets/js/main.js を参照していない")

# ⑧-6 JA/EN prices agree (every ¥N,NNN figure; 万円 figures are converted in fix-en-top.py)
yen = lambda x: sorted(re.findall(r'(?<![\d,])\d{1,3}(?:,\d{3})+(?![\d,])', re.sub(r'<[^>]+>', ' ', re.sub(r'<(script|style)\b.*?</\1>', '', x[x.index('<body'):], flags=re.S))))
# Japanese writes three amounts in 万円 (約30万円 / 66万円 / 両眼66万円) that English writes in full.
from collections import Counter
_extra = Counter(yen(SRC['site/en/index.html'])) - Counter(yen(SRC['site/index.html']))
_missing = Counter(yen(SRC['site/index.html'])) - Counter(yen(SRC['site/en/index.html']))
if _missing or _extra != Counter({'660,000': 2, '300,000': 1}):
    ng(f"index: JA と EN で金額が一致しない（EN に無い {dict(_missing)} / EN だけ {dict(_extra)}）")

# ⑧-7 no Japanese left on the English top page (text and attributes; data-ja / JSON-LD names excluded)
en = SRC['site/en/index.html']; enb = re.sub(r'<script\b.*?</script>', '', en[en.index('<body'):], flags=re.S)
enb = re.sub(r'\sdata-ja="[^"]*"', '', enb)
for m in list(JA_RX.finditer(enb))[:5]:
    ng(f"site/en/index.html: 日本語が残っている … {enb[max(0, m.start()-30):m.start()+30]!r}")

# ⑧-8 links into the top page from every page resolve (old ids are kept as aliases)
for p, h in SRC.items():
    top = SRC['site/en/index.html' if p.startswith('site/en/') else 'site/index.html']
    ids = set(re.findall(r'\sid="([^"]+)"', top))
    for a in sorted(set(re.findall(r'href="index\.html#([^"]+)"', h))):
        if a not in ids: ng(f"{p}: index.html#{a} の飛び先が TOP に無い")

# ⑧-9 every local asset reference resolves, and nothing under site/images, site/assets is orphaned
used = set()
for p, h in SRC.items():
    base = os.path.dirname(p)
    for ref in re.findall(r'(?:src|href|content|poster)="((?:\.\./)?(?:images|assets)/[^"?#]+)', h) + \
               [u for ss in re.findall(r'srcset="([^"]+)"', h) for u in re.findall(r'((?:\.\./)?(?:images|assets)/[^\s,"]+)', ss)] + \
               re.findall(r'url\(["\']?((?:\.\./)?(?:images|assets)/[^"\')?#]+)', h):
        f = os.path.normpath(os.path.join(base, ref))
        used.add(f)
        if not os.path.isfile(f): ng(f"{p}: 参照先が無い {ref}")
for root in ('site/images', 'site/assets'):
    for d, _, fs in os.walk(root):
        for f in fs:
            fp = os.path.join(d, f)
            if f != '.DS_Store' and fp not in used: ng(f"未参照のファイル {fp}")

# ⑧-10 site/index.html is what build-top.py produces (no hand edits).
r = subprocess.run([sys.executable, '_tools-local/build-top.py', '--pristine', os.devnull], capture_output=True, text=True)
if r.returncode != 0: ng(f"build-top.py が納品 HTML に適用できない: {r.stderr.strip()[:160]}")
sys.path.insert(0, '_tools-local')
import importlib.util
_sp = importlib.util.spec_from_file_location('build_top', '_tools-local/build-top.py'); bt = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(bt)
_built = bt.annotate(bt.structure(VENDOR), json.load(open('_tools-local/top-en.json', encoding='utf-8')))
if _built != SRC['site/index.html']: ng("site/index.html が build-top.py の出力と違う（手編集された / 再ビルドしていない）")

# ── ⑨ Gate 2 additions (2026-12-07): the English top page, translation table, FAQ pages, shipped files
import html as _html, hashlib
JA_TOP, EN_TOP = SRC['site/index.html'], SRC['site/en/index.html']
_body = lambda x: x[x.index('<body'):]

# ⑨-1 EN is built from the current JA: same data-en values in the same order, and each one is the text shown
ja_vals = re.findall(r'\sdata-en="([^"]*)"', _body(JA_TOP))
en_leaf = re.findall(r'<(\w+)\b[^>]*\sdata-en="([^"]*)"[^>]*>([^<]*)</\1>', _body(EN_TOP))
if [v for _, v, _ in en_leaf] != ja_vals or len(en_leaf) != len(re.findall(r'\sdata-en="', _body(EN_TOP))):
    ng("site/en/index.html: data-en の並びが JA と違う（build-top-en.sh で作り直していない）")
for _, v, t in en_leaf:
    if _html.unescape(t) != _html.unescape(v):
        ng(f"site/en/index.html: 表示文と data-en が違う {t[:50]!r} / {v[:50]!r}"); break

CV_ORDER = ['side-web-reserve', 'side-line-reserve', 'side-tel', 'hero-cta', 'reasons-web-reserve', 'cost-web-reserve', 'access-tel', 'final-web-reserve', 'final-line-reserve', 'final-tel', 'fixed-web-reserve', 'fixed-line-reserve']   # document order
# ⑨-2 every outbound link, one by one and in order (a booking button must not point at LINE)
_links = lambda x: re.findall(r'href="((?:https?:|tel:)[^"]+)"', _body(x))
if _links(EN_TOP) != _links(JA_TOP) or _links(JA_TOP) != _links(VENDOR):
    ng("index: 外部リンクの並びが 納品 / JA / EN で一致しない")
_cvhref = lambda x: re.findall(r'<a [^>]*href="([^"]+)"[^>]*data-stem-cv="([^"]+)"|<a [^>]*data-stem-cv="([^"]+)"[^>]*href="([^"]+)"', x)
_cvseq = re.findall(r'data-stem-cv="([^"]+)"', JA_TOP)
if _cvseq != CV_ORDER: ng(f"index: data-stem-cv の順番が想定と違う {_cvseq}")
if _cvhref(EN_TOP) != _cvhref(JA_TOP) or len(_cvhref(JA_TOP)) != len(CV):
    ng("index: data-stem-cv と href の組が JA と EN で違う")
for a, b, c2, d2 in _cvhref(JA_TOP):
    href, name = (a or d2), (b or c2)
    want = 'tel:' if name.endswith('-tel') else 'https://line.me' if 'line' in name else 'https://wakumy'
    if not href.startswith(want): ng(f"index: {name} の飛び先が {href[:40]}（{want} であるべき）")

# ⑨-3 Stem runtime scripts on EN are the JA ones (JA is pinned to the last release in ⑧-1)
for k in ('data-stem-i18n-runtime', 'data-stem-reveal-runtime', 'data-stem-loader-runtime'):
    a = re.findall(r'<script[^>]*%s[^>]*>(.*?)</script>' % k, JA_TOP, re.S)
    b = re.findall(r'<script[^>]*%s[^>]*>(.*?)</script>' % k, EN_TOP, re.S)
    if len(a) != 1 or a != b: ng(f"site/en/index.html: {k} が JA と違う / 無い")

# ⑨-3b EN comes from the same build as JA: styles, content date, language, hreflang targets
_styles = lambda x: re.findall(r'<style\b[^>]*>(.*?)</style>', x, re.S)
if [t.replace('../', '') for t in _styles(EN_TOP)] != [t.replace('../', '') for t in _styles(JA_TOP)]:
    ng("site/en/index.html: <style> が JA と違う（build-top-en.sh で作り直していない）")
_mod = open('_tools-local/top-modified.txt', encoding='utf-8').read().strip()
if not re.fullmatch(r'\d{4}-\d{2}-\d{2}', _mod): ng(f"top-modified.txt: 日付が YYYY-MM-DD でない {_mod!r}")
for p, h in (('site/index.html', JA_TOP), ('site/en/index.html', EN_TOP)):
    if re.findall(r'"dateModified": "([^"]*)"', h) != [_mod]: ng(f"{p}: dateModified が top-modified.txt と違う")
if '<html lang="en"' not in EN_TOP or '<html lang="ja"' not in JA_TOP: ng("index: <html lang> が違う")
_hl = lambda x: sorted(re.findall(r'hreflang="([^"]+)"', t)[0] + '=' + re.findall(r'href="([^"]+)"', t)[0] for t in re.findall(r'<link[^>]*hreflang=[^>]*>', x))
# relative on purpose (Stem rewrites them); the two pages must point at the same three files
if _hl(JA_TOP) != ['en=en/index.html', 'ja=index.html', 'x-default=index.html'] or \
   _hl(EN_TOP) != ['en=index.html', 'ja=../index.html', 'x-default=../index.html']:
    ng(f"index: hreflang の飛び先が想定と違う {_hl(JA_TOP)} / {_hl(EN_TOP)}")
if not re.search(r'<title>[^<]{10,}</title>', EN_TOP): ng("site/en/index.html: <title> が空")

# ⑨-4 no Japanese in the EN head (title, description, og); JSON-LD keeps the legal Japanese name
_enhead = re.sub(r'<(script|style)\b.*?</\1>', '', EN_TOP[:EN_TOP.index('<body')], flags=re.S)
for m in list(JA_RX.finditer(_enhead))[:3]:
    ng(f"site/en/index.html: head に日本語 … {_enhead[max(0, m.start()-30):m.start()+30]!r}")

# ⑨-5 amounts written in 万円 in Japanese: the figure on each page (fix-en-top.py AMOUNTS)
for ja_b, en_b in (('<b>240</b>', '<b>2.4</b>'), ('<b>150</b>', '<b>1.5</b>'), ('<b>66</b>', '<b>¥660</b>'),
                   ('<b>11</b>', '<b>110</b>'), ('<b>5.6</b>', '<b>56</b>')):
    if JA_TOP.count(ja_b) != 1 or EN_TOP.count(en_b) != 1 or EN_TOP.count(ja_b) != 0:
        ng(f"index: 万円表記の金額 {ja_b} → {en_b} が想定どおりでない")

# ⑨-6 translation table: an empty English or different figures only where it was confirmed by hand
_Z = str.maketrans('０１２３４５６７８９', '0123456789')
_digs = lambda x: sorted(re.findall(r'\d+(?:[.,]\d+)*', x.translate(_Z)))
_pairs = json.load(open('_tools-local/top-en.json', encoding='utf-8'))
_ok = [tuple(x) for x in json.load(open('_tools-local/top-en-reviewed.json', encoding='utf-8'))]
for ja_t, en_t in _pairs:
    if (not en_t.strip(' \t\n\u00a0\u200b') or _digs(ja_t) != _digs(en_t)) and (ja_t, en_t) not in _ok:
        ng(f"top-en.json: 英訳が空 / 数字が日本語と違う（確認済みなら top-en-reviewed.json へ）: {ja_t[:40]!r} → {en_t[:40]!r}")
for x in _ok:
    if list(x) not in _pairs: ng(f"top-en-reviewed.json: 対応する行が top-en.json に無い {x[0][:40]!r}")

# ⑨-7 FAQ pages: visible Q&A == JSON-LD Q&A, pair by pair and in order
for p in ('site/faq.html', 'site/en/faq.html'):
    h = SRC[p]
    _txt = lambda x: re.sub(r'\s+', ' ', _html.unescape(re.sub(r'<[^>]+>', '', x))).strip()
    vis = [(_txt(q), _txt(a)) for q, a in re.findall(
        r'<details>\s*<summary>\s*<span[^>]*class="q"[^>]*>[^<]*</span>(.*?)<span[^>]*class="btn"[^>]*></span>\s*</summary>(.*?)</details>', h, re.S)]
    ld = [(_txt(q['name']), _txt(q['acceptedAnswer']['text']))
          for blk in re.findall(r'<script type="application/ld\+json">(.*?)</script>', h, re.S)
          for g in (lambda j: j.get('@graph', [j]))(json.loads(blk)) if g.get('@type') == 'FAQPage' for q in g['mainEntity']]
    if len(ld) != n or vis != ld or any(not q or not a for q, a in ld):
        k = next((i for i, (x, y) in enumerate(zip(vis, ld)) if x != y), min(len(vis), len(ld)))
        ng(f"{p}: 可視FAQ({len(vis)}) と JSON-LD({len(ld)}) が一致しない（{k + 1} 問目）")

# ⑨-8 delivered assets are shipped byte for byte
_want = dict(reversed(l.split('  ', 1)) for l in open('_vendor/icl-lp/assets.sha256', encoding='utf-8').read().splitlines() if l)
_have = {os.path.relpath(os.path.join(d, f), 'site'): hashlib.sha256(open(os.path.join(d, f), 'rb').read()).hexdigest()
         for d, _, fs in os.walk('site/assets') for f in fs if f != '.DS_Store'}
if _want != _have: ng(f"site/assets が納品と違う {sorted(k for k in set(_want) | set(_have) if _want.get(k) != _have.get(k))[:5]}")

# ⑨-9 manifest: identity pinned, sections = the page's sections
_mf = json.load(open('site/stem.manifest.json', encoding='utf-8'))
if _mf.get('siteId') != 'isana-cataractt': ng(f"stem.manifest.json: siteId が {_mf.get('siteId')!r}")
if _mf.get('sections') != WANT: ng("stem.manifest.json: sections が TOP の並びと違う")

# ⑨-10 nothing but the site in site/ (it is zipped as is)
_extok = {'.html', '.json', '.css', '.js', '.svg', '.jpg', '.png', '.webp', '.txt', '.xml', '.ico', '.woff2'}
for d, _, fs in os.walk('site'):
    for f in fs:
        if f == '.DS_Store': continue
        if os.path.splitext(f)[1] not in _extok or re.search(r'(?i)readme|\.bak|\.orig|~$', f):
            ng(f"site/ に配信物でないファイル {os.path.join(d, f)}")

# ── ⑩ The client-checked LP is the source of facts (2026-12-07): nothing older may contradict it
for p, h in SRC.items():
    for w in ('眼内レンズ入れ替え手術', '夜間診療', 'オンライン診療"', '"保険診療"', 'ICL（近視・乱視・遠視矯正）', '要相談',
              '数週間程度かかるのが一般的', 'カウンセリングを含めて数時間程度', 'allow several hours including counselling', 'takes several weeks from examination', '現金、各種クレジットカード', 'We accept cash'):
        if w in h: ng(f"{p}: 新 LP と食い違う旧記載が残っている 「{w}」")
# the favicon is the TEC mark only (17 shapes), not the wide wordmark
_fav = open('site/images/lp-favicon.svg', encoding='utf-8').read()
_d = lambda x: re.findall(r'<path[^>]*\sd="([^"]+)"', x)
if _d(_fav) != _d(open('site/assets/img/logo.svg', encoding='utf-8').read())[44:]:
    ng("lp-favicon.svg: ロゴの TEC マーク（45〜61 番目の図形）と一致しない")
for p, h in SRC.items():
    if len(re.findall(r'<link rel="icon"[^>]*href="(?:\.\./)?images/lp-favicon\.svg"', h)) != 1: ng(f"{p}: favicon が lp-favicon.svg でない")

print(f"検査対象 {len(PAGES)} ページ / FAQ {n} 問")
if BAD:
    print(f"\n✗ {len(BAD)} 件の問題\n")
    for x in BAD[:80]: print("  -", x)
    sys.exit(1)
print("✓ すべて合格")
