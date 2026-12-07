#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build site/index.html from the delivered LP.

    python3 _tools-local/build-top.py            # writes site/index.html
    python3 _tools-local/build-top.py --dump     # lists the text fragments that need English
    python3 _tools-local/build-top.py --pristine OUT.html
        # same page without the visible additions (footer links, address leaf) and without
        # the translation table; used only for the pixel comparison against the delivery

Inputs
  _vendor/icl-lp/index.html         the delivered page, never edited by hand
  _tools-local/top-stem-blocks.json Stem runtime blocks, copied byte-for-byte from the last release
  _tools-local/top-en.json          [[japanese fragment, english], ...] in document order

Every edit is an exact-match replacement that aborts when the delivered markup no longer
contains what it expects, so a new delivery cannot be half-applied silently.
When the vendor copy changes: replace _vendor/icl-lp/index.html and site/assets/, run --dump,
update top-en.json where the build reports a mismatch, then run build-top-en.sh.
"""
import json, os, re, sys, pathlib

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from toplib import tokenize, translatable_nodes, esc_attr, faq_from_html, align_org_with_lp  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
VENDOR = ROOT / '_vendor/icl-lp/index.html'
BLOCKS = json.loads((ROOT / '_tools-local/top-stem-blocks.json').read_text(encoding='utf-8'))
OUT = ROOT / 'site/index.html'
WRAP = os.environ.get('TOP_WRAP', 'bdi')

BOOKING = 'href="https://wakumy.lyd.inc/clinic/hg09214/booking/select-booking-menu?medicalDepartmentId=4ff034e6-f6d7-4d1a-bb45-3a8f9471ddf5"'
LINE = 'href="https://line.me/R/ti/p/@687ordlz"'
TEL = '<a href="tel:0120-210-109">'

# delivered section id -> Stem section name (names of the previous top page are reused where the
# section is the same thing)
SECTIONS = [('top', 'hero'), ('worry', 'worry'), ('about-icl', 'about-icl'), ('benefit', 'benefit'),
            ('reason', 'reasons'), ('surgeons', 'surgeon'), ('price', 'cost'), ('flow', 'flow'),
            ('faq', 'faq'), ('access', 'access'), ('reserve', 'reserve')]
# Order of appearance in the delivered page.
CV_BOOKING = ['side-web-reserve', 'hero-cta', 'reasons-web-reserve', 'cost-web-reserve',
              'final-web-reserve', 'fixed-web-reserve']
CV_LINE = ['side-line-reserve', 'final-line-reserve', 'fixed-line-reserve']
CV_TEL = ['side-tel', 'access-tel', 'final-tel']
# Old ids that column / faq / privacy still link to -> where they land in the new page.
ALIAS = [('about-icl', '<div class="icl-sec-head">', 'icl'),
         ('surgeons', '<div class="icl-sec-head">', 'surgeon'),
         ('price', '<div class="icl-sec-head">', 'cost'),
         ('reason', '<div class="icl-reason__head">', 'appeal-point'),
         ('reserve', '<div class="icl-sec-head">', 'free-exam'),
         ('reserve', '<div class="icl-cta icl-final__cta">', 'cta')]
# Delivered <img> without width/height (layout shift). Intrinsic sizes measured with sips.
IMG_SIZE = {'img-book.webp': (481, 452), 'access-map.webp': (900, 900),
            'facility-reception.webp': (688, 426), 'facility-waiting.webp': (688, 426),
            'facility-counseling.webp': (688, 426), 'facility-exam.webp': (800, 451),
            'facility-ope.webp': (800, 566), 'facility-recovery.webp': (800, 451)}

SITE_CSS = """
  /* Site-specific rules. The delivered stylesheet (assets/css/style.css) is shipped unchanged. */
  /* Stem injects #stem-loader; it is kept but made invisible, as on the previous top page. */
  html #stem-loader { opacity: 0 !important; visibility: hidden !important; }
  /* <bdi data-en> only marks a text run for the English build. `display: contents` gives it no
     box of its own, so the delivered layout (flex bubbles, kerning) is exactly as delivered. */
  .icl-lp bdi[data-en] { display: contents; }
  .stem-foot-nav { display: flex; flex-wrap: wrap; justify-content: center; align-items: center;
    gap: 0 14px; margin: 0 0 8px; font-size: 11px; }
  .stem-foot-nav a { display: inline-block; padding: 13px 4px; color: inherit; text-decoration: underline; text-underline-offset: 3px; opacity: .9; }
  .stem-foot-lang { min-width: 44px; min-height: 44px; padding: 0 12px; border: 1px solid rgba(255,255,255,.5); border-radius: 9999px;
    background: transparent; color: inherit; font: inherit; font-size: 10px; letter-spacing: .12em; cursor: pointer; }
__EN_CSS__"""

FOOT_NAV = ('<nav class="stem-foot-nav" aria-label="関連ページ">'
            '<a href="column.html" data-en="Column">コラム</a>'
            '<a href="faq.html" data-en="FAQ">よくある質問</a>'
            '<a href="privacy.html" data-en="Privacy Policy">プライバシーポリシー</a>'
            '<button aria-label="言語切替" class="stem-foot-lang" data-lang-toggle="" type="button">'
            '<span data-lang-ja="" hidden="">JP</span><span data-lang-en="">EN</span></button></nav>\n    ')

ADDRESS_OLD = '<dd>〒108-0075 東京都港区港南2-16-4<br>品川グランドセントラルタワー16階</dd>'
ADDRESS_NEW = ('<dd><bdi data-en="">〒108-0075</bdi> <span data-stem-nap="address" '
               'data-en="16F Shinagawa Grand Central Tower, 2-16-4 Konan, Minato-ku, Tokyo 108-0075">'
               '東京都港区港南2-16-4 品川グランドセントラルタワー16階</span></dd>')

HYPEROPIA_NOTE_JA = '（遠視を矯正するICLは、国内未承認の医療機器です。）'


class Page:
    def __init__(self, html):
        self.h = html

    def sub(self, old, new, count=1):
        n = self.h.count(old)
        if n != count:
            sys.exit(f'⛔ build-top: expected {count} × {old[:70]!r}, found {n}. The delivery changed.')
        self.h = self.h.replace(old, new)

    def sub_seq(self, old, news):
        """Replace the k-th occurrence of `old` with news[k]."""
        parts = self.h.split(old)
        if len(parts) - 1 != len(news):
            sys.exit(f'⛔ build-top: expected {len(news)} × {old[:70]!r}, found {len(parts) - 1}.')
        out = parts[0]
        for new, rest in zip(news, parts[1:]):
            out += new + rest
        self.h = out

    def sub_in_section(self, sec_id, old, new):
        m = re.search(r'<section class="[^"]*" id="%s"' % re.escape(sec_id), self.h)
        if not m:
            sys.exit(f'⛔ build-top: section #{sec_id} not found.')
        end = self.h.index('</section>', m.start())
        body = self.h[m.start():end]
        if body.count(old) < 1:
            sys.exit(f'⛔ build-top: {old!r} not found in #{sec_id}.')
        self.h = self.h[:m.start()] + body.replace(old, new, 1) + self.h[end:]


def meta_value(html, rx):
    m = re.search(rx, html, re.S)
    if not m:
        sys.exit(f'⛔ build-top: {rx} not found in the delivered head.')
    return m.group(1)


def jsonld(title_desc, faq, today):
    j = json.loads(BLOCKS['jsonld_ja'])
    g = {x['@type']: x for x in j['@graph']}
    g['LocalBusiness']['description'] = title_desc
    for part in ('片眼 330,000〜440,000円', '両眼 660,000〜880,000円', '金額はすべて税込'):
        if part not in VENDOR.read_text(encoding='utf-8'):
            sys.exit(f'⛔ build-top: the delivered page no longer says {part!r}; update align_org_with_lp in toplib.py.')
    align_org_with_lp(g['LocalBusiness'])
    for spec in g['LocalBusiness']['openingHoursSpecification']:
        if spec['dayOfWeek'].endswith('/Sunday'):
            spec['closes'] = '13:00'      # the page and the openingHours string both say 10:00-13:00
    g['FAQPage']['mainEntity'] = [
        {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in faq]
    g['WebPage']['dateModified'] = today
    return json.dumps(j, ensure_ascii=False)


def build_head(vendor, faq, en_css):
    title = meta_value(vendor, r'<title>(.*?)</title>')
    desc = meta_value(vendor, r'<meta name="description" content="([^"]*)">')
    fonts = meta_value(vendor, r'(  <link rel="preconnect" href="https://fonts.googleapis.com">.*?rel="stylesheet">\n)')
    today = (ROOT / '_tools-local/top-modified.txt').read_text().strip()   # content date, bumped by hand when the page changes
    if not re.fullmatch(r'\d{4}-\d{2}-\d{2}', today):
        sys.exit(f'⛔ build-top: top-modified.txt must hold YYYY-MM-DD, got {today!r}')
    return f'''<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title}</title>{BLOCKS['hreflang']}
  <meta name="description" content="{desc}">
  {BLOCKS['robots']}<meta content="{title}" property="og:title"/><meta content="{desc}" property="og:description"/><meta content="website" property="og:type"/>{BLOCKS['og_site_name']}<meta content="ja_JP" property="og:locale"/><meta content="summary_large_image" name="twitter:card"/><meta content="{title}" name="twitter:title"/><meta content="{desc}" name="twitter:description"/>
  <link rel="icon" type="image/svg+xml" href="images/lp-favicon.svg"/>
  <meta property="og:image" content="images/lp-ogp.jpg"/><meta property="og:image:width" content="1200"/><meta property="og:image:height" content="630"/>
{fonts}  <link rel="preload" as="image" fetchpriority="high" href="assets/img/fv-model.webp">
  <link rel="stylesheet" href="assets/css/style.css">
  <style data-site-top>{SITE_CSS.replace('__EN_CSS__', en_css)}</style>
  <script type="application/ld+json">{jsonld(desc, faq, today)}</script>{BLOCKS['loader_style']}
</head>'''


def structure(vendor, pristine=False):
    en_css_path = ROOT / '_tools-local/top-en.css'
    en_css = en_css_path.read_text(encoding='utf-8') if en_css_path.exists() else ''
    faq = faq_from_html(vendor, HYPEROPIA_NOTE_JA, '※9')
    if len(faq) < 5:
        sys.exit('⛔ build-top: FAQ not found in the delivery.')
    p = Page(vendor)
    head = re.search(r'<head>.*?</head>', p.h, re.S).group(0)
    p.sub(head, build_head(vendor, faq, en_css))
    p.sub('<body class="icl-lp">\n', '<body class="icl-lp">' + BLOCKS['lang_href'] + BLOCKS['loader_div'] + '\n')

    p.h = re.sub(r'(assets/[A-Za-z0-9_./-]+)\?v=[A-Za-z0-9]+"', r'\1"', p.h)
    for sid, name in SECTIONS:
        extra = ' data-stem-ab-group="hero"' if name == 'hero' else ''
        old = re.search(r'<section class="[^"]*" id="%s"' % re.escape(sid), p.h)
        if not old:
            sys.exit(f'⛔ build-top: section #{sid} not found.')
        p.sub(old.group(0), f'{old.group(0)} data-scroll-section="{name}"{extra}')
    if len(re.findall(r'<section\b', p.h)) != len(SECTIONS):
        sys.exit('⛔ build-top: the delivery has a section that is not in SECTIONS.')

    p.sub('<h2 class="icl-fv__headline">', '<h2 class="icl-fv__headline" data-stem-ab="hero.headline">')
    p.sub('<img src="assets/img/fv-model.webp"',
          '<img data-stem-ab="hero.bg" data-stem-ab-type="image" fetchpriority="high" src="assets/img/fv-model.webp"')
    p.sub_seq(BOOKING, [(f'data-stem-ab="hero.cta" ' if cv == 'hero-cta' else '') + f'data-stem-cv="{cv}" ' + BOOKING
                        for cv in CV_BOOKING])
    p.sub_seq(LINE, [f'data-stem-cv="{cv}" ' + LINE for cv in CV_LINE])
    p.sub_seq(TEL, [f'<a data-stem-cv="{cv}" data-stem-nap="phone" href="tel:0120-210-109">' for cv in CV_TEL])
    for sid, old, alias in ALIAS:
        p.sub_in_section(sid, old, old[:-1] + f' id="{alias}">')
    for name, (w, hgt) in IMG_SIZE.items():
        tags = re.findall(r'<img [^>]*src="assets/img/%s"[^>]*>' % re.escape(name), p.h)
        for tag in set(tags):
            if 'width=' not in tag:
                p.h = p.h.replace(tag, tag[:-1] + f' width="{w}" height="{hgt}">')
    left = [t for t in re.findall(r'<img [^>]*>', p.h) if 'width=' not in t]
    if left:
        sys.exit(f'⛔ build-top: <img> without width/height that IMG_SIZE does not cover: {left[0][:90]}')

    if not pristine:
        p.sub(ADDRESS_OLD, ADDRESS_NEW)
        p.sub('<p class="icl-footer__name">', FOOT_NAV + '<p class="icl-footer__name">')
    p.sub('<script src="assets/js/main.js" defer></script>',
          '<script src="assets/js/main.js" defer></script>\n'
          + BLOCKS['i18n_runtime'] + BLOCKS['reveal_runtime'] + BLOCKS['loader_script'])
    return p.h


def annotate(html, pairs):
    """Give every Japanese text fragment an English version (data-en).

    A fragment that is the whole content of its element gets `data-en` on that element.
    A fragment that sits next to inline tags is wrapped in <bdi data-en>; <bdi> is used because
    the delivered stylesheet has many `span` selectors and none for `bdi`.
    """
    toks = tokenize(html)
    nodes = list(translatable_nodes(toks))
    if pairs is not None and len(nodes) != len(pairs):
        sys.exit(f'⛔ build-top: {len(nodes)} fragments in the page, {len(pairs)} in top-en.json. Run --dump.')
    for k, (i, core, sole, svg) in enumerate(nodes):
        en = ''
        if pairs is not None:
            ja, en = pairs[k]
            if ja != core:
                sys.exit(f'⛔ build-top: fragment {k + 1} differs.\n   page : {core}\n   table: {ja}')
        if sole:
            toks[i - 1] = toks[i - 1][:-1] + f' data-en="{esc_attr(en)}">'
        else:
            if svg:
                sys.exit(f'⛔ build-top: mixed text inside <svg> cannot be wrapped: {core}')
            t = toks[i]
            lead = t[:len(t) - len(t.lstrip())]
            trail = t[len(t.rstrip()):]
            toks[i] = f'{lead}<{WRAP} data-en="{esc_attr(en)}">{core}</{WRAP}>{trail}'
    return ''.join(toks)


def main():
    vendor = VENDOR.read_text(encoding='utf-8')
    if '--dump' in sys.argv:
        toks = tokenize(structure(vendor))
        for k, (i, core, sole, svg) in enumerate(translatable_nodes(toks), 1):
            print(f'{k}\t{core}')
        return
    if '--pristine' in sys.argv:
        out = pathlib.Path(sys.argv[sys.argv.index('--pristine') + 1])
        out.write_text(annotate(structure(vendor, pristine=True), None), encoding='utf-8')
        print(f'wrote {out} (pristine variant)')
        return
    pairs = json.loads((ROOT / '_tools-local/top-en.json').read_text(encoding='utf-8'))
    html = annotate(structure(vendor), pairs)
    # --out PATH: write somewhere else (build-top-en.sh builds in a scratch copy, then copies both pages)
    out = pathlib.Path(sys.argv[sys.argv.index('--out') + 1]) if '--out' in sys.argv else OUT
    out.write_text(html, encoding='utf-8')
    print(f'✓ built {out.name} ({len(html.encode("utf-8")) // 1024} KB, {len(pairs)} fragments)')


if __name__ == '__main__':
    main()
