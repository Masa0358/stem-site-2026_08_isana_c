# -*- coding: utf-8 -*-
"""privacy.html / en/privacy.html を生成する（1データ源 → JA/EN）。
★正本はこのスクリプト。en/privacy.html を build-en.mjs で作り直さないこと
  （build-en.mjs は textContent 置換なので <strong> が消える）。
テンプレートは column.html / en/column.html（faq.html は50問専用CSSを抱えるので使わない = ゲート1 M6）。
可視の日本語 leaf には必ず data-en を付ける（build-en.mjs は漏れがあるとサイト全体の EN 生成を中止する = H1）。
"""
import html, json, os, re, sys, importlib.util, pathlib

SP = pathlib.Path(__file__).parent
SITE = pathlib.Path(os.environ.get("STEM_SITE_DIR") or (SP.parent / "site")).resolve()

def load(name):
    spec = importlib.util.spec_from_file_location(name.replace("-", "_"), SP / f"{name}.py")
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
D = load("privacy-data") if (SP / "privacy-data.py").exists() else load("privacy_data")

def attr(x): return html.escape(x, quote=True)
def text(x): return html.escape(x, quote=False)

def rich(t):
    """**強調** だけを <strong> にする（データ側をHTMLまみれにしないため）"""
    out, last = [], 0
    for m in re.finditer(r'\*\*(.+?)\*\*', t):
        out.append(text(t[last:m.start()])); out.append(f"<strong>{text(m.group(1))}</strong>"); last = m.end()
    out.append(text(t[last:]))
    return "".join(out)
def plain(t): return t.replace("**", "")

TITLE_JA = "プライバシーポリシー｜品川・港区の眼科 グランドセントラルタワー Tokyoアイクリニック"
TITLE_EN = "Privacy Policy | Grand Central Tower Tokyo Eye Clinic, Shinagawa"
DESC_JA = ("品川・港区の眼科クリニック グランドセントラルタワー Tokyoアイクリニックの"
           "個人情報の取扱いについて。取得する情報・利用目的・第三者提供・委託・外部サービス・"
           "開示等のご請求の手続をご案内します。")
DESC_EN = ("How Grand Central Tower Tokyo Eye Clinic in Minato-ku, Shinagawa, Tokyo handles personal information: "
           "what we obtain, why we use it, third parties, outsourcing, external services, and how to request "
           "disclosure or correction.")

def build_main(en):
    img = "../images/common/bg-ttl__gray.svg" if en else "images/common/bg-ttl__gray.svg"
    close = ">" if en else "/>"
    def el(ja, e, tag="span", extra=""):
        # 可視テキストは言語で入れ替え、data-en / data-ja の台帳は常に両方持つ
        if en:
            return f'<{tag}{extra} data-en="{attr(plain(e))}" data-ja="{attr(plain(ja))}">{rich(e)}</{tag}>'
        return f'<{tag}{extra} data-en="{attr(plain(e))}">{rich(ja)}</{tag}>'

    o = ['<main class="tec-legal" id="main">', '<div class="tec-legal__in">']
    o.append(f'<nav aria-label="{"Breadcrumb" if en else "パンくずリスト"}" class="tec-legal__crumbs">')
    o.append(el("ホーム", "Home", "a", ' href="index.html"'))
    o.append('<span aria-hidden="true">›</span>')
    o.append(el("プライバシーポリシー", "Privacy Policy", "span", ' aria-current="page"'))
    o.append('</nav>')

    o.append('<div class="tec-legal__head">')
    o.append('<p class="tec-legal__kicker">PRIVACY POLICY</p>')
    o.append('<h1 class="tec-legal__ttl">')
    o.append(f'<img alt="" aria-hidden="true" class="tec-legal__sun" height="81" loading="lazy" src="{img}" width="81"{close}')
    o.append(el("プライバシーポリシー", "Privacy Policy"))
    o.append('</h1>')
    o.append(el(D.LEAD_JA, D.LEAD_EN, "p", ' class="tec-legal__lead"'))
    o.append('</div>')

    o.append(f'<nav aria-label="{"Contents" if en else "目次"}" class="tec-legal__index"><ul>')
    for cid, ja, e, _ in D.SECTIONS:
        o.append(f'<li><a href="#pp-{cid}">{el(ja, e)}</a></li>')
    o.append('</ul></nav>')

    for cid, ja, e, blocks in D.SECTIONS:
        o.append(f'<section class="tec-legal__sec" data-scroll-section="privacy-{cid}" id="pp-{cid}">')
        o.append(el(ja, e, "h2", ' class="tec-legal__secttl"'))
        for b in blocks:
            if b[0] == "p":
                o.append(el(b[1], b[2], "p"))
            elif b[0] == "ul":
                o.append('<ul class="tec-legal__list">')
                for ja_i, en_i in b[1]:
                    o.append(el(ja_i, en_i, "li"))
                o.append('</ul>')
            elif b[0] == "dl":
                o.append('<dl class="tec-legal__dl">')
                for t_ja, t_en, d_ja, d_en in b[1]:
                    o.append(el(t_ja, t_en, "dt"))
                    o.append(el(d_ja, d_en, "dd"))
                o.append('</dl>')
        o.append('</section>')

    o.append('</div></main>')
    return "\n".join(o)

def build_css(en):
    return """
  /* =========================================================
     法務ページ（privacy.html）。読ませる文書なので装飾は最小限、
     行長と行間だけを整える。TOP の意匠（明朝・金・クリーム）は踏襲する。
     ========================================================= */
  .tec-legal { background: #faf8f3;
    padding: calc(var(--tec-head) + clamp(34px, 4.4vw, 70px)) clamp(18px, 4vw, 50px) clamp(50px, 6vw, 88px);
    font-family: "Shippori Mincho", "Noto Serif JP", serif; letter-spacing: .04em; color: #4a3d2a; }
  .tec-legal__in { max-width: 860px; margin: 0 auto; }
  .tec-legal__crumbs { display: flex; flex-wrap: wrap; align-items: center; gap: 8px;
    margin-bottom: clamp(18px, 2.2vw, 30px); color: #7b6a55; font-size: clamp(12.5px, 1.02vw, 15px); }
  .tec-legal__crumbs a { color: #744c00; }
  .tec-legal__crumbs a:hover { color: #b8863b; text-decoration: underline; }
  .tec-legal__head { text-align: center; margin-bottom: clamp(28px, 3.4vw, 52px); }
  .tec-legal__kicker { margin: 0 0 clamp(10px, 1.2vw, 16px); color: #b8863b; font-family: Marcellus, serif;
    font-size: clamp(12px, .98vw, 15px); letter-spacing: .32em; }
  .tec-legal__ttl { position: relative; display: inline-block; isolation: isolate; margin: 0; color: #744c00;
    font-size: clamp(23px, 2.5vw, 38px); font-weight: 700; line-height: 1.3; }
  .tec-legal__sun { position: absolute; top: 50%; left: 50%; width: clamp(60px, 5.4vw, 80px); height: auto;
    transform: translate(-50%, -50%); z-index: -1; }
  .tec-legal__lead { margin: clamp(14px, 1.6vw, 22px) auto 0; max-width: 44em;
    font-size: clamp(14.5px, 1.2vw, 17px); line-height: 2.05; text-align: left; }
  .tec-legal__index { margin-bottom: clamp(30px, 3.6vw, 54px); padding: clamp(18px, 2.2vw, 30px) clamp(16px, 2.2vw, 32px);
    background: #fff8ee; border: 1px solid #d8cbb6; }
  .tec-legal__index ul { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: clamp(6px, .8vw, 11px) clamp(16px, 2vw, 30px); margin: 0; padding: 0; list-style: none; }
  .tec-legal__index a { color: #744c00; font-size: clamp(13.5px, 1.1vw, 16px); line-height: 1.7; }
  .tec-legal__index a:hover { color: #b8863b; text-decoration: underline; }
  .tec-legal__sec { margin-bottom: clamp(30px, 3.6vw, 52px); }
  .tec-legal__sec:last-of-type { margin-bottom: 0; }
  .tec-legal__secttl { margin: 0 0 clamp(12px, 1.4vw, 18px); padding-bottom: clamp(8px, 1vw, 12px);
    border-bottom: 1px solid #d8cbb6; color: #744c00; font-size: clamp(17px, 1.5vw, 23px);
    font-weight: 700; line-height: 1.5; }
  .tec-legal__sec p { margin: 0 0 1em; font-size: clamp(14.5px, 1.18vw, 17px); line-height: 2.05; }
  .tec-legal__sec p:last-child { margin-bottom: 0; }
  .tec-legal__list { margin: 0 0 1em; padding: 0; list-style: none; }
  .tec-legal__list li { position: relative; padding-left: 1.4em; margin-bottom: .7em;
    font-size: clamp(14.5px, 1.18vw, 17px); line-height: 2.05; }
  .tec-legal__list li::before { content: ""; position: absolute; top: .85em; left: .25em;
    width: 6px; height: 6px; border-radius: 50%; background: #b8863b; }
  .tec-legal__dl { display: grid; grid-template-columns: minmax(7em, 12em) 1fr; gap: 0;
    margin: 0 0 1em; border-top: 1px solid #e3d9c8; }
  .tec-legal__dl dt, .tec-legal__dl dd { margin: 0; padding: clamp(10px, 1.2vw, 15px) clamp(4px, .8vw, 10px);
    border-bottom: 1px solid #e3d9c8; font-size: clamp(14px, 1.14vw, 16.5px); line-height: 1.95; }
  .tec-legal__dl dt { color: #744c00; font-weight: 700; }
  .tec-legal strong { font-weight: 700; color: #5c4a30; }
  @media (max-width: 640px) {
    .tec-legal__index ul { grid-template-columns: 1fr; }
    .tec-legal__dl { grid-template-columns: 1fr; }
    .tec-legal__dl dt { padding-bottom: 0; border-bottom: 0; }
  }
"""

def build_jsonld(en):
    return json.dumps({
        "@context": "https://schema.org", "@type": "WebPage", "dateModified": D.LAST_UPDATED,
        "name": "Privacy Policy" if en else "プライバシーポリシー",
        "description": DESC_EN if en else DESC_JA,
        "inLanguage": "en" if en else "ja",
        "isPartOf": {"@type": "WebSite",
                     "name": "Grand Central Tower Tokyo Eye Clinic" if en else "グランドセントラルタワー Tokyoアイクリニック"},
        "publisher": {"@type": "MedicalOrganization",
                      "name": D.CLINIC_EN if en else D.CLINIC_JA,
                      "address": D.ADDR_EN if en else D.ADDR_JA,
                      "telephone": D.TEL},
        # item（URL）はドメイン未確定のため出さない。相対URLは無視されるので、
        # 誤った絶対URLを焼くより name だけにする（可視パンくずと対で成立させる）。
        "breadcrumb": {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home" if en else "ホーム"},
            {"@type": "ListItem", "position": 2, "name": "Privacy Policy" if en else "プライバシーポリシー"}]},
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

def sub1(h, old, new, label):
    if h.count(old) != 1: sys.exit(f"[FAIL] {label}: 出現 {h.count(old)} 件")
    return h.replace(old, new)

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

def build_page(en):
    src = SITE / ("en/column.html" if en else "column.html")
    dst = SITE / ("en/privacy.html" if en else "privacy.html")
    h = src.read_text(encoding="utf-8")
    slash = "" if en else "/"
    ja_href, en_href = ("../privacy.html", "privacy.html") if en else ("privacy.html", "en/privacy.html")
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
    for prop in ('property="og:description"', 'name="twitter:description"'):
        h = set_meta(h, prop, desc, prop)

    if len(LD_RE.findall(h)) != 1: sys.exit("[FAIL] JSON-LD が1件でない")
    h = LD_RE.sub(lambda m: f'<script type="application/ld+json">{build_jsonld(en)}</script>', h, count=1)
    h = sub1(h, f'<a data-lang-href hidden href="{ja_col if en else en_col}"></a>',
             f'<a data-lang-href hidden href="{ja_href if en else en_href}"></a>', "data-lang-href")
    # テンプレート側が既に直っている場合もあるので、両方の状態を許容する
    if '<a class="sr-only" href="index.html#main"' in h:
        h = h.replace('<a class="sr-only" href="index.html#main"', '<a class="sr-only" href="#main"')
    elif '<a class="sr-only" href="#main"' not in h:
        sys.exit("[FAIL] skip link が見つからない")

    # コラム専用の死んだCSSを落とす
    n0 = len(h)
    h = re.sub(r'\n  /\* コラム一覧（記事は Stem が自動生成して流し込む） \*/\n.*?'
               r'\.tec-column__empty p \{[^}]*\}\n', "\n", h, count=1, flags=re.S)
    h = re.sub(r'<style>\s*/\* コラム本文のコードブロック横見切れ対策.*?</style>\n?', "", h, count=1, flags=re.S)
    if len(h) >= n0: sys.exit("[FAIL] コラム専用CSSの撤去が効いていない")

    i = h.find("\n</style>")
    if i < 0: sys.exit("[FAIL] </style> が無い")
    h = h[:i] + "\n" + build_css(en) + h[i:]

    if len(MAIN_RE.findall(h)) != 1: sys.exit('[FAIL] <main class="tec-column"> が1件でない')
    h = MAIN_RE.sub(lambda m: build_main(en), h, count=1)
    if ".tec-column" in h or "data-stem-column" in h: sys.exit("[FAIL] コラム由来の残骸がある")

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
