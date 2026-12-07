#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Shared helpers for the top page build (build-top.py / verify-icl-site.py).

The delivered LP (_vendor/icl-lp/index.html) is never edited by hand. It is split into
tags and text so that every byte of delivered markup is kept, and text that needs an
English version is located mechanically.
"""
import re

TOKEN = re.compile(r'(<!--.*?-->|<script\b.*?</script>|<style\b.*?</style>|<[^>]+>)', re.S)
# Text that must not survive on the English page: kana / kanji, plus full-width punctuation.
JA = re.compile(r'[ぁ-んァ-ヶ一-龠々ー・／〒※〜「」『』（）、。！？：]')
VOID = {'br', 'img', 'meta', 'link', 'input', 'hr', 'source', 'path', 'circle', 'ellipse',
        'line', 'rect', 'stop'}


def tokenize(html):
    toks = [t for t in TOKEN.split(html) if t != '']
    assert ''.join(toks) == html
    return toks


def tag_name(tok):
    m = re.match(r'<\s*(/?)\s*([a-zA-Z0-9-]+)', tok)
    return (m.group(2).lower(), bool(m.group(1))) if m else (None, False)


def is_tag(tok):
    return tok.startswith('<')


def translatable_nodes(toks):
    """Yield (index, core_text, sole_child, in_svg) for every body text node that needs English.

    sole_child: the text is the only content of its parent element, so `data-en` can sit on
    the parent. Otherwise the text has to be wrapped.
    Text inside an element that already carries data-en is skipped.
    """
    stack = []          # (name, has_data_en)
    in_body = False
    for i, t in enumerate(toks):
        if is_tag(t):
            if t.startswith('<!--') or t.startswith('<script') or t.startswith('<style') \
               or t.startswith('<!'):
                continue
            name, closing = tag_name(t)
            if name == 'body':
                in_body = not closing
                continue
            if closing:
                while stack and stack[-1][0] != name:
                    stack.pop()
                if stack:
                    stack.pop()
            elif name not in VOID and not t.rstrip().endswith('/>'):
                stack.append((name, 'data-en=' in t))
            continue
        if not in_body or not JA.search(t):
            continue
        if any(has for _, has in stack):
            continue
        core = t.strip()
        sole = (i > 0 and i + 1 < len(toks) and is_tag(toks[i - 1]) and is_tag(toks[i + 1])
                and not tag_name(toks[i - 1])[1] and tag_name(toks[i + 1])[1]
                and tag_name(toks[i - 1])[0] == tag_name(toks[i + 1])[0]
                and tag_name(toks[i - 1])[0] not in VOID)
        yield i, core, sole, any(n == 'svg' for n, _ in stack)


def esc_attr(s):
    return s.replace('&', '&amp;').replace('"', '&quot;').replace('<', '&lt;').replace('>', '&gt;')


def _text(fragment):
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', fragment)).strip()


def faq_from_html(html, hyperopia_note, marker):
    """Visible FAQ of the top page as [(question, answer)], the single source for FAQPage JSON-LD.

    The footnote marker (※9 / *9) cannot live in structured data, so the answer that carries
    it gets the footnote's own sentence appended instead: the disclosure is never dropped.
    """
    out = []
    for q, a in re.findall(r'<summary class="icl-faq__q"[^>]*>(.*?)</summary>\s*<p class="icl-faq__a"[^>]*>(.*?)</p>',
                           html, re.S):
        q = re.sub(r'^<span[^>]*>Q</span>', '', q.strip())
        a = re.sub(r'^<span[^>]*>A</span>', '', a.strip())
        noted = re.search(r'<sup[^>]*>%s</sup>' % re.escape(marker), a) is not None
        a = re.sub(r'<sup[^>]*>.*?</sup>', '', a)
        text = _text(a)
        if noted:
            text += hyperopia_note
        out.append((_text(q), text))
    return out


def align_org_with_lp(g):
    """LocalBusiness JSON-LD carried from v1.1 -> only what the client-checked LP states (2026-12-07).

    Dropped: lens-exchange services, insurance / online / night care, and the hyperopia service
    name that had no "not approved in Japan" notice. The ICL price is the LP's range.
    """
    g['knowsAbout'] = [k for k in g['knowsAbout'] if k not in ('保険診療', 'オンライン診療', '夜間診療')]
    items = []
    for it in g['hasOfferCatalog']['itemListElement']:
        name = it['itemOffered']['name']
        if name in ('眼内レンズ入れ替え手術', 'ICL（近視・乱視・遠視矯正）'):
            continue
        if name == 'ICL（眼内コンタクトレンズ）手術':
            it['price'] = '片眼 330,000〜440,000円、両眼 660,000〜880,000円（税込）'
        items.append(it)
    if len(items) != 3:
        raise SystemExit('⛔ align_org_with_lp: expected 3 services left, got %d' % len(items))
    g['hasOfferCatalog']['itemListElement'] = items
