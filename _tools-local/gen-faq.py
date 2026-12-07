# ⚠ 【2026-08-26 / isana_c】このスクリプトは **isana_a 時代の FAQ 生成物** で、C では使用しない。
#   C は ICL 特化サイトであり、老視対応ICL・IPCL・EDOF・多焦点・白内障治療の設問は
#   site/faq.html から除去済み（45問）。ここを実行すると除去した設問が復活する。
#   FAQ を作り直す場合は、まず下記データから老視・白内障の設問を削ってから使うこと。
#   参照データ: faq-existing15.json も同様に白内障の設問を含む（未修正）。
# -*- coding: utf-8 -*-
"""faq.html / en/faq.html を生成する。
1データ源（faq_data.py + fixed3.py）から JA/EN 両方を生成する＝取り違い防止。
テンプレートは column.html / en/column.html（header/footer/共有CSS をそのまま継承）。
ゲート1レビュー反映済み: head 全差し替え / #tec-loader 撤去 / 監修者(両層) / 自費診療の注記 /
カテゴリーごとの data-scroll-section / skip link 修正 / EN の JSON-LD は英語。
"""
import html, json, os, re, sys, importlib.util, pathlib

SP = pathlib.Path(__file__).parent
# スクリプト自身の位置から解決する（絶対パスのベタ書きは機体を変えると全滅する。CLAUDE.md 2026-08-01）
SITE = pathlib.Path(os.environ.get("STEM_SITE_DIR") or (SP.parent / "site")).resolve()

def load(name):
    spec = importlib.util.spec_from_file_location(name.replace("-", "_"), SP / f"{name}.py")
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m

D, F = load("faq-data"), load("faq-fixed3")
EX = json.loads((SP / "faq-existing15.json").read_text(encoding="utf-8"))

def unesc(s):
    return html.unescape(s).replace("&amp;", "&")   # 既存の二重エスケープ（&amp;amp;）を直す
def attr(s): return html.escape(s, quote=True)
def text(s): return html.escape(s, quote=False)

# ---- 50問を (cat, q_ja, q_en, a_ja, a_en) に正規化 -------------------------
ITEMS = []
for cat, key, q_ja, q_en, a_ja, a_en in D.ITEMS:
    if key:
        if key in F.FIXED:                      # ゲート1 C1: 実態に合わせて書き直した3問
            f = F.FIXED[key]
            q_ja, q_en, a_ja, a_en = f["q_ja"], f["q_en"], f["a_ja"], f["a_en"]
        else:
            e = EX[int(key[1:]) - 1]
            q_ja, q_en, a_ja, a_en = unesc(e["q_ja"]), unesc(e["q_en"]), unesc(e["a_ja"]), unesc(e["a_en"])
    ITEMS.append((cat, q_ja, q_en, a_ja, a_en))
assert len(ITEMS) == 50, len(ITEMS)

CATS = D.CATEGORIES
BY_CAT = {c[0]: [i for i in ITEMS if i[0] == c[0]] for c in CATS}
assert sum(len(v) for v in BY_CAT.values()) == 50

LEAD_JA = ("ICL・老視対応ICL、白内障治療について、患者さまから多くいただくご質問50問にお答えします。"
           "ここに載っていないご質問も、無料の適応検査・カウンセリングでお気軽にお尋ねください。")
LEAD_EN = ("Answers to the 50 questions we are asked most often about ICL, presbyopia-correcting ICL and cataract treatment. "
           "If your question is not here, please ask us at your free screening and counselling session.")
FOOT_JA = ("お探しの答えが見つからなかった場合は、無料の適応検査・カウンセリングで直接お尋ねください。"
           "目の状態を確認したうえで、専門医が一つひとつお答えします。")
FOOT_EN = ("If you could not find the answer you were looking for, please ask us directly at your free screening and "
           "counselling session. Our specialists will answer each of your questions after examining your eyes.")
LINK_JA, LINK_EN = "無料の適応検査について", "About the free screening"

def build_main(en):
    img = "../images/common/bg-ttl.svg" if en else "images/common/bg-ttl.svg"
    close = ">" if en else "/>"
    def sp(ja, e, tag="span", extra=""):
        if en:
            return f'<{tag}{extra} data-en="{attr(e)}" data-ja="{attr(ja)}">{text(e)}</{tag}>'
        return f'<{tag}{extra} data-en="{attr(e)}">{text(ja)}</{tag}>'

    o = ['<main class="tec-faqpage" id="main">', '<div class="tec-faqpage__in">']
    o.append(f'<nav aria-label="{"Breadcrumb" if en else "パンくずリスト"}" class="tec-faqpage__crumbs">')
    o.append(sp("ホーム", "Home", "a", ' href="index.html"'))
    o.append('<span aria-hidden="true">›</span>')
    o.append(sp("よくある質問", "FAQ", "span", ' aria-current="page"'))
    o.append('</nav>')

    o.append('<div class="tec-faqpage__head">')
    o.append('<p class="tec-faqpage__kicker">FAQ</p>')
    o.append('<h1 class="tec-faqpage__ttl">')
    o.append(f'<img alt="" aria-hidden="true" class="tec-faqpage__sun" height="81" loading="lazy" src="{img}" width="81"{close}')
    o.append(sp("よくある質問", "Frequently asked questions"))
    o.append('</h1>')
    o.append(sp(LEAD_JA, LEAD_EN, "p", ' class="tec-faqpage__lead"'))
    # 自費診療・医療機器についての中立な注記（ゲート1 H1）
    o.append(sp(F.NOTE_JA, F.NOTE_EN, "p", ' class="tec-faqpage__note"'))
    # 監修者（EEAT の可視層。JSON-LD の reviewedBy と対で置く）
    o.append('<p class="tec-faqpage__sup">')
    o.append(sp(F.SUP_LABEL_JA, F.SUP_LABEL_EN, "span", ' class="l"'))
    o.append(sp(F.SUP_NAME_JA, F.SUP_NAME_EN, "a", ' class="n" href="index.html#surgeon"'))
    o.append(sp(F.SUP_TITLE_JA, F.SUP_TITLE_EN, "span", ' class="t"'))
    o.append(sp(F.SUP_NOTE_JA, F.SUP_NOTE_EN, "span", ' class="d"'))
    o.append('</p>')
    o.append('</div>')

    o.append(f'<nav aria-label="{"Categories" if en else "カテゴリー"}" class="tec-faqpage__index">')
    o.append('<ul>')
    for cid, cja, cen in CATS:
        o.append(f'<li><a href="#faq-{cid}">{sp(cja, cen)}'
                 f'<span aria-hidden="true" class="n">{len(BY_CAT[cid])}</span></a></li>')
    o.append('</ul></nav>')

    for cid, cja, cen in CATS:
        o.append(f'<section class="tec-faqpage__cat" data-scroll-section="faq-{cid}" id="faq-{cid}">')
        o.append(sp(cja, cen, "h2", ' class="tec-faqpage__catttl"'))
        o.append('<div class="tec-faq"><div class="tec-faq__in">')
        for _, q_ja, q_en, a_ja, a_en in BY_CAT[cid]:
            o.append('<details>')
            o.append('<summary><span aria-hidden="true" class="q">Q.</span>'
                     + sp(q_ja, q_en) + '<span aria-hidden="true" class="btn"></span></summary>')
            o.append(sp(a_ja, a_en, "p", ' class="a"'))
            o.append('</details>')
        o.append('</div></div>')
        o.append('</section>')

    o.append('<div class="tec-faqpage__foot">')
    o.append(sp(FOOT_JA, FOOT_EN, "p"))
    o.append(sp(LINK_JA, LINK_EN, "a", ' class="tec-faqpage__backlink" href="index.html#free-exam"'))
    o.append('</div>')
    o.append('</div></main>')
    return "\n".join(o)

def build_css(en):
    p = "../images" if en else "images"
    return f"""
  /* =========================================================
     FAQ 専用ページ（faq.html）
     TOP の .tec-faq の意匠をそのまま使い回す。背景と余白はページ側で持つので、
     入れ子の .tec-faq からは打ち消し、罫線と +/× ボタンだけを継承する。
     ========================================================= */
  .tec-faqpage {{ background: url("{p}/top/bg-faq.webp") no-repeat center / cover; background-attachment: fixed;
    padding: calc(var(--tec-head) + clamp(34px, 4.4vw, 70px)) clamp(18px, 4vw, 50px) clamp(50px, 6vw, 88px);
    font-family: "Shippori Mincho", "Noto Serif JP", serif; letter-spacing: .04em; color: #302326; }}
  .tec-faqpage__in {{ max-width: 1000px; margin: 0 auto; }}
  .tec-faqpage .tec-faq {{ background: none; padding: 0; }}
  .tec-faqpage .tec-faq__in {{ max-width: none; }}
  .tec-faqpage__crumbs {{ display: flex; flex-wrap: wrap; align-items: center; gap: 8px;
    margin-bottom: clamp(18px, 2.2vw, 30px); color: #7b6a55; font-size: clamp(12.5px, 1.02vw, 15px); }}
  .tec-faqpage__crumbs a {{ color: #744c00; }}
  .tec-faqpage__crumbs a:hover {{ color: #b8863b; text-decoration: underline; }}
  .tec-faqpage__head {{ text-align: center; margin-bottom: clamp(28px, 3.4vw, 52px); }}
  .tec-faqpage__kicker {{ margin: 0 0 clamp(10px, 1.2vw, 16px); color: #b8863b; font-family: Marcellus, serif;
    font-size: clamp(12px, .98vw, 15px); letter-spacing: .32em; }}
  .tec-faqpage__ttl {{ position: relative; display: inline-block; isolation: isolate; margin: 0; color: #302326;
    font-size: clamp(25px, 2.85vw, 43px); font-weight: 700; line-height: 1.3; }}
  .tec-faqpage__sun {{ position: absolute; top: 50%; left: 50%; width: clamp(60px, 5.4vw, 80px); height: auto;
    transform: translate(-50%, -50%); z-index: -1; }}
  .tec-faqpage__lead {{ margin: clamp(14px, 1.6vw, 22px) auto 0; max-width: 42em;
    font-size: clamp(15px, 1.28vw, 19px); line-height: 2.05; }}
  .tec-faqpage__note {{ margin: clamp(12px, 1.4vw, 18px) auto 0; max-width: 46em; color: #6d5c46;
    font-size: clamp(12.5px, 1.02vw, 15px); line-height: 1.9; text-align: left; }}
  /* 監修者（EEAT）。JSON-LD の reviewedBy と対で置く＝器だけにしない */
  .tec-faqpage__sup {{ display: flex; flex-wrap: wrap; align-items: baseline; justify-content: center; gap: 6px 12px;
    margin: clamp(16px, 1.9vw, 24px) auto 0; padding-top: clamp(14px, 1.6vw, 20px); max-width: 46em;
    border-top: 1px solid #d8cbb6; font-size: clamp(13px, 1.06vw, 16px); line-height: 1.8; }}
  .tec-faqpage__sup .l {{ color: #b8863b; font-family: Marcellus, serif; letter-spacing: .18em; }}
  .tec-faqpage__sup .n {{ color: #744c00; font-weight: 700; }}
  .tec-faqpage__sup .n:hover {{ color: #b8863b; text-decoration: underline; }}
  .tec-faqpage__sup .t, .tec-faqpage__sup .d {{ color: #6d5c46; font-size: clamp(12.5px, 1.02vw, 15px); }}
  /* カテゴリー目次（50問あるので、読みたい塊へ直接飛べるようにする） */
  .tec-faqpage__index {{ margin-bottom: clamp(30px, 3.6vw, 54px); padding: clamp(18px, 2.2vw, 30px) clamp(16px, 2.2vw, 32px);
    background: rgba(255, 253, 248, .82); border: 1px solid #d8cbb6; }}
  .tec-faqpage__index ul {{ display: grid; grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: clamp(8px, 1vw, 14px) clamp(16px, 2vw, 30px); margin: 0; padding: 0; list-style: none; }}
  .tec-faqpage__index a {{ display: flex; align-items: baseline; gap: 8px; color: #744c00;
    font-size: clamp(14.5px, 1.2vw, 18px); font-weight: 700; line-height: 1.6; }}
  .tec-faqpage__index a:hover {{ color: #b8863b; text-decoration: underline; }}
  .tec-faqpage__index .n {{ flex: none; color: #8a7a5e; font-family: Marcellus, serif; font-weight: 400;
    font-size: clamp(12px, .98vw, 14px); }}
  .tec-faqpage__cat {{ margin-bottom: clamp(34px, 4vw, 60px); }}
  .tec-faqpage__cat:last-of-type {{ margin-bottom: 0; }}
  .tec-faqpage__catttl {{ margin: 0 0 clamp(14px, 1.6vw, 22px); padding-left: clamp(2px, 1.6vw, 25px);
    color: #744c00; font-size: clamp(18px, 1.7vw, 26px); font-weight: 700; line-height: 1.5; }}
  .tec-faqpage__foot {{ margin-top: clamp(40px, 4.6vw, 70px); padding: clamp(24px, 3vw, 44px);
    background: rgba(255, 248, 238, .9); border: 1px solid #d8cbb6; text-align: center; }}
  .tec-faqpage__foot p {{ margin: 0 0 clamp(14px, 1.6vw, 20px); font-size: clamp(15px, 1.28vw, 19px); line-height: 2; }}
  .tec-faqpage__backlink {{ display: inline-flex; align-items: center; gap: 10px;
    padding: clamp(12px, 1.3vw, 16px) clamp(26px, 3vw, 40px); border: 1px solid #b8863b; border-radius: 9999px;
    color: #744c00; font-size: clamp(14px, 1.15vw, 17px); font-weight: 700; letter-spacing: .08em; line-height: 1;
    transition: background-color .4s, color .4s; }}
  .tec-faqpage__backlink:hover {{ background-color: #b8863b; color: #fff; }}
  @media (max-width: 767px) {{
    .tec-faqpage {{ background-image: url("{p}/top/bg-faq__sp.webp"); background-attachment: scroll; }}
    .tec-faqpage__index ul {{ grid-template-columns: 1fr; }}
  }}
"""

def build_jsonld(en):
    return json.dumps({
        "@context": "https://schema.org", "@type": "FAQPage", "dateModified": "2026-12-07",
        "name": "Frequently asked questions" if en else "よくある質問",
        "description": LEAD_EN if en else LEAD_JA,
        "inLanguage": "en" if en else "ja",
        "isPartOf": {"@type": "WebSite",
                     "name": "Grand Central Tower Tokyo Eye Clinic" if en else "グランドセントラルタワー Tokyoアイクリニック"},
        "reviewedBy": {"@type": "Person",
                       "name": F.SUP_NAME_EN if en else F.SUP_NAME_JA,
                       "jobTitle": F.SUP_TITLE_EN if en else F.SUP_TITLE_JA,
                       "description": F.SUP_NOTE_EN if en else F.SUP_NOTE_JA},
        # item（URL）はドメイン未確定のため出さない（相対URLは Google に無視される）
        "breadcrumb": {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": ("Home" if en else "ホーム")},
            {"@type": "ListItem", "position": 2,
             "name": ("Frequently asked questions" if en else "よくある質問")}]},
        "mainEntity": [{"@type": "Question", "name": (q_en if en else q_ja),
                        "acceptedAnswer": {"@type": "Answer", "text": (a_en if en else a_ja)}}
                       for _, q_ja, q_en, a_ja, a_en in ITEMS],
    }, ensure_ascii=False)

def set_meta(h, sel, value, label):
    """meta の content を、現在値に関係なくセレクタ（property=/name=）で狙って書き換える。
    現在値を決め打ちにすると、テンプレート側が別ツール（fix-en.mjs）で更新された瞬間に壊れる。
    2026-08-18 ゲート2 の是正。"""
    pats = [re.compile(r'(<meta[^>]*\b' + re.escape(sel) + r'[^>]*\bcontent=")[^"]*(")'),
            re.compile(r'(<meta[^>]*\bcontent=")[^"]*("[^>]*\b' + re.escape(sel) + r')')]
    for pat in pats:
        if len(pat.findall(h)) == 1:
            return pat.sub(lambda m: m.group(1) + attr(value) + m.group(2), h, count=1)
    n = sum(len(p.findall(h)) for p in pats)
    sys.exit(f"[FAIL] {label}: {sel} の meta が {n} 件（1件でない）")

def sub1(s, old, new, label):
    if s.count(old) != 1:
        sys.exit(f"[FAIL] {label}: 出現 {s.count(old)} 件（1件でない）\n  {old[:140]}")
    return s.replace(old, new)

MAIN_RE = re.compile(r'<main class="tec-column" id="main">.*?</main>', re.S)
LD_RE = re.compile(r'<script type="application/ld\+json">.*?</script>', re.S)
FAQRT_RE = re.compile(r'<script data-tec-faq-runtime[^>]*>.*?</script>\n?', re.S)
# ローディング演出は TOP だけに置く（_tools-local/strip-loaders.py と同じ定義）
LOADER_PATTERNS = [
    re.compile(r'<div aria-hidden="true" id="tec-loader">.*?</div></div>', re.S),
    re.compile(r'<script data-tec-loader-runtime[^>]*>.*?</script>\n?', re.S),
    re.compile(r'<div id="stem-loader"[^>]*>.*?</div></div>', re.S),
    re.compile(r'<style data-stem-loader-runtime[^>]*>.*?</style>', re.S),
    re.compile(r'<script data-stem-loader-runtime[^>]*>.*?</script>\n?', re.S),
    re.compile(r'\n  /\* =+\n     ローディング\n.*?'
               r'@media \(prefers-reduced-motion: reduce\) \{\n    #tec-loader \{ display: none; \}\n  \}\n', re.S),
]

TITLE_JA = "よくある質問（FAQ）50問｜品川・港区の眼科 グランドセントラルタワー Tokyoアイクリニック"
TITLE_EN = "FAQ — 50 questions answered | Grand Central Tower Tokyo Eye Clinic, Shinagawa"
DESC_JA = ("品川・港区の眼科クリニックが、ICL・老視対応ICL・白内障治療についてよくいただくご質問50問にお答えします。"
           "適応検査・費用・手術当日・術後の過ごし方まで。")
DESC_EN = ("Fifty frequently asked questions about ICL, presbyopia-correcting ICL and cataract treatment, answered by our "
           "eye clinic in Minato-ku, Shinagawa, Tokyo — from screening and fees to surgery day and aftercare.")

def build_page(en):
    src = SITE / ("en/column.html" if en else "column.html")
    dst = SITE / ("en/faq.html" if en else "faq.html")
    h = src.read_text(encoding="utf-8")
    slash = "" if en else "/"
    ja_href, en_href = ("../faq.html", "faq.html") if en else ("faq.html", "en/faq.html")
    ja_col, en_col = ("../column.html", "column.html") if en else ("column.html", "en/column.html")
    title, desc = (TITLE_EN, DESC_EN) if en else (TITLE_JA, DESC_JA)

    old_t = ('<title>' + ("Column | Grand Central Tower Tokyo Eye Clinic" if en else "コラム｜グランドセントラルタワー Tokyoアイクリニック") + '</title>'
             f'<link rel="alternate" hreflang="ja" href="{ja_col}"/>'
             f'<link rel="alternate" hreflang="en" href="{en_col}"/>'
             f'<link rel="alternate" hreflang="x-default" href="{ja_col}"/>')
    h = sub1(h, old_t, f'<title>{text(title)}</title>'
                       f'<link rel="alternate" hreflang="ja" href="{ja_href}"/>'
                       f'<link rel="alternate" hreflang="en" href="{en_href}"/>'
                       f'<link rel="alternate" hreflang="x-default" href="{ja_href}"/>', "title/hreflang")

    h = set_meta(h, 'name="description"', desc, "description")
    for prop in ('property="og:title"', 'name="twitter:title"'):
        h = set_meta(h, prop, title, prop)
    # og:description / twitter:description は元テンプレが汎用文（医療・クリニック — LP型）のまま。
    # 新規ページなので、このページの説明文に差し替える。
    for prop in ('property="og:description"', 'name="twitter:description"'):
        h = set_meta(h, prop, desc, prop)

    if len(LD_RE.findall(h)) != 1: sys.exit("[FAIL] JSON-LD が1件でない")
    h = LD_RE.sub(lambda m: f'<script type="application/ld+json">{build_jsonld(en)}</script>', h, count=1)

    h = sub1(h, f'<a data-lang-href hidden href="{ja_col if en else en_col}"></a>',
             f'<a data-lang-href hidden href="{ja_href if en else en_href}"></a>', "data-lang-href")

    # skip link（column.html の href="index.html#main" は既存バグ。新規ページでは自ページ内へ）
    # テンプレート側が既に直っている場合もあるので、両方の状態を許容する
    if '<a class="sr-only" href="index.html#main"' in h:
        h = h.replace('<a class="sr-only" href="index.html#main"', '<a class="sr-only" href="#main"')
    elif '<a class="sr-only" href="#main"' not in h:
        sys.exit("[FAIL] skip link が見つからない")

    # gnav / ドロワーの FAQ はサブページでは faq.html を指す（M4）
    faq_li_old = ('<li><a data-en="FAQ" href="index.html#faq" data-ja="FAQ">FAQ</a></li>' if en
                  else '<li><a data-en="FAQ" href="index.html#faq">FAQ</a></li>')
    faq_li_new = ('<li><a data-en="FAQ" href="faq.html" data-ja="FAQ">FAQ</a></li>' if en
                  else '<li><a data-en="FAQ" href="faq.html">FAQ</a></li>')
    # テンプレ（column.html）側が既に faq.html を指している場合もあるので、両方の状態を許容する
    if h.count(faq_li_old) == 2:
        h = h.replace(faq_li_old, faq_li_new)
    elif h.count(faq_li_new) != 2:
        sys.exit(f"[FAIL] gnav/drawer の FAQ が旧{h.count(faq_li_old)}件・新{h.count(faq_li_new)}件（各2件でない）")

    # column から継承した「コラム専用」の死んだ CSS を落とす（FAQ ページでは1行も使わない）
    n0 = len(h)
    h = re.sub(r'\n  /\* コラム一覧（記事は Stem が自動生成して流し込む） \*/\n.*?'
               r'\.tec-column__empty p \{[^}]*\}\n', '\n', h, count=1, flags=re.S)
    h = re.sub(r'<style>\s*/\* コラム本文のコードブロック横見切れ対策.*?</style>\n?', '', h, count=1, flags=re.S)
    if len(h) >= n0: sys.exit('[FAIL] コラム専用CSSの撤去が効いていない')

    i = h.find("\n</style>")
    if i < 0: sys.exit("[FAIL] </style> が見つからない")
    h = h[:i] + "\n" + build_css(en) + h[i:]

    if len(MAIN_RE.findall(h)) != 1: sys.exit('[FAIL] <main class="tec-column"> が1件でない')
    h = MAIN_RE.sub(lambda m: build_main(en), h, count=1)
    if '.tec-column' in h or 'data-stem-column' in h:
        sys.exit('[FAIL] コラム由来の残骸がまだある')

    h = FAQRT_RE.sub("", h)
    # ローディング演出は TOP だけ。テンプレート(column)側から既に消えている場合もあるので
    # 「1件あること」を前提にせず、あれば落とす（strip-loaders.py と同じ方針）。
    for pat in LOADER_PATTERNS:
        h = pat.sub("", h)
    if 'id="tec-loader"' in h or 'id="stem-loader"' in h:
        sys.exit("[FAIL] ローダーを落としきれていない")

    dst.write_text(h, encoding="utf-8")
    print(f"[ok] {dst.relative_to(SITE.parent)}  {len(h):,} bytes")

build_page(False)
build_page(True)
