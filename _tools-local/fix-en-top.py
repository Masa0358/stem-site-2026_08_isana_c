#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Post-process en/index.html after build-en.mjs + fix-en.mjs (called by build-top-en.sh).

    python3 _tools-local/fix-en-top.py <path to en/index.html>

build-en.mjs only swaps the text of [data-en] elements. This script handles the rest of the
English top page: attributes, amounts written in 万円, og:site_name and the JSON-LD block.
Every edit aborts when it does not apply, so nothing stays Japanese silently.
"""
import json, re, sys, pathlib

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from toplib import faq_from_html, JA, align_org_with_lp  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
BLOCKS = json.loads((ROOT / '_tools-local/top-stem-blocks.json').read_text(encoding='utf-8'))
EN_DESCRIPTION = ('Vision correction with ICL (implantable contact lens). A surgical team led by an ICL Senior '
                  'Expert Instructor, one of only two in Japan. A 3-minute walk from the Konan Exit of JR '
                  'Shinagawa Station. ICL suitability screening and counseling are free.')
HYPEROPIA_NOTE_EN = ' (ICL for hyperopia is a medical device not approved in Japan.)'

ATTRS = {
    'ご予約': 'Booking',
    'グランドセントラルタワー Tokyoアイクリニック': 'Grand Central Tower Tokyo Eye Clinic',
    'ページ内メニュー': 'On this page',
    'ファーストビュー': 'Introduction',
    'メガネを外して笑顔を見せる女性': 'A woman smiling after taking off her glasses',
    '主任執刀医 市川一夫医師': 'Chief surgeon Dr. Kazuo Ichikawa',
    'メガネをかけて悩んでいる女性': 'A woman in glasses looking troubled',
    '目の断面図。角膜の内側、虹彩と水晶体の間にICLを入れる':
        'Cross-section of the eye: the ICL is placed behind the cornea, between the iris and the natural lens',
    '【Q&amp;A】ICL手術でよくある質問10選': 'Q&amp;A: 10 common questions about ICL surgery',
    '動画を再生：ICL手術でよくある質問10選（市川一夫医師が回答）':
        'Play video: 10 common questions about ICL surgery, answered by Dr. Kazuo Ichikawa (in Japanese)',
    '窓辺で外の光を見てほほえむ女性': 'A woman smiling at the light by a window',
    'オフィスでパソコンに向かう女性': 'A woman working at a computer in an office',
    '街でほほえむ女性': 'A woman smiling in town',
    'ソファで眠ってしまった女性': 'A woman who has fallen asleep on a sofa',
    'ICL手術の資格の段階。下から認定医（ICLの執刀ができる）、インストラクター（ほかの医師の手術に立ち会い・判断ができる）、'
    'エキスパートインストラクター（インストラクターの上位。国内で12名）、最上位がシニアエキスパートインストラクター（国内で2名）':
        'Levels of ICL surgical qualification, from the bottom: Certified Surgeon (can perform ICL surgery), '
        'Instructor (can attend and advise on other doctors\' surgeries), Expert Instructor (above Instructor; '
        '12 in Japan), and at the top Senior Expert Instructor (2 in Japan)',
    '術前検査の様子': 'Pre-op testing',
    '検査機器が並ぶ検査室': 'Testing room lined with instruments',
    '3D映像の設備を備えた手術室': 'Operating room equipped with 3D imaging',
    '広々とした受付': 'Spacious reception',
    '木の仕切りがある待合室': 'Waiting area with wooden partitions',
    '個室のカウンセリングルーム': 'Private counseling room',
    '市川一夫医師の著書': 'Books by Dr. Kazuo Ichikawa',
    '院長 市川翔医師': 'Director Dr. Sho Ichikawa',
    '執刀医 後藤田哲史医師': 'Surgeon Dr. Satoshi Gotoda',
    '品川駅港南口から屋根付きの通路を通って品川グランドセントラルタワー16階までの地図':
        'Map from the Konan Exit of Shinagawa Station along the covered walkway to the 16th floor of '
        'Shinagawa Grand Central Tower',
    '受付': 'Reception', '待合室': 'Waiting area', 'カウンセリングルーム': 'Counseling room',
    '検査室': 'Testing room', '手術室': 'Operating room', 'リカバリールーム': 'Recovery room',
    '治療内容・費用・主なリスクと副作用': 'Treatment, fees, and main risks and side effects',
    '関連ページ': 'Related pages',
    '言語切替': 'Switch language',
}
# Amounts written as <b>N</b>万円 in Japanese. The number sits in its own element, so the unit
# words come from top-en.json and the figure is converted here: (japanese figure, english figure).
AMOUNTS = [('<b>240</b>', '<b>2.4</b>'),      # 約240万円      -> approx. ¥2.4M
           ('<b>150</b>', '<b>1.5</b>'),      # 約150万円      -> approx. ¥1.5M
           ('<b>66</b>', '<b>¥660</b>'),      # 66万円〜       -> ¥660K+
           ('<b>11</b>', '<b>110</b>'),       # 約11万円       -> approx. ¥110K
           ('<b>5.6</b>', '<b>56</b>')]       # 約5.6万円      -> approx. ¥56K


def die(msg):
    sys.exit('⛔ fix-en-top: ' + msg)


def main():
    path = pathlib.Path(sys.argv[1])
    h = path.read_text(encoding='utf-8')

    def attr_sub(m):
        name, val = m.group(1), m.group(2)
        if name in ('data-ja', 'content') or not JA.search(val):
            return m.group(0)
        if val not in ATTRS:
            die(f'no English for {name}="{val[:60]}". Add it to ATTRS.')
        return f' {name}="{ATTRS[val]}"'
    head_end = h.index('<body')
    h = h[:head_end] + re.sub(r'\s(alt|aria-label|title|placeholder|data-video-title)="([^"]*)"', attr_sub, h[head_end:])

    for ja, en in AMOUNTS:
        if en in h and ja not in h:
            continue                      # already converted (re-run)
        if h.count(ja) != 1:
            die(f'expected exactly one {ja}, found {h.count(ja)}.')
        h = h.replace(ja, en)

    n = len(re.findall(r'<meta content="[^"]*" property="og:site_name"/?>', h))
    if n != 1:
        die(f'og:site_name: {n} matches.')
    h = re.sub(r'<meta content="[^"]*" property="og:site_name"/?>', BLOCKS['og_site_name_en'], h)

    faq = faq_from_html(h, HYPEROPIA_NOTE_EN, '*9')
    if len(faq) < 5:
        die('FAQ not found.')
    j = json.loads(BLOCKS['jsonld_en'])
    g = {x['@type']: x for x in j['@graph']}
    g['LocalBusiness']['description'] = EN_DESCRIPTION
    align_org_with_lp(g['LocalBusiness'])
    for spec in g['LocalBusiness']['openingHoursSpecification']:
        if spec['dayOfWeek'].endswith('/Sunday'):
            spec['closes'] = '13:00'
    g['FAQPage']['mainEntity'] = [
        {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in faq]
    g['WebPage']['dateModified'] = (ROOT / '_tools-local/top-modified.txt').read_text().strip()
    blocks = re.findall(r'<script type="application/ld\+json">.*?</script>', h, re.S)
    if len(blocks) != 1:
        die(f'JSON-LD: {len(blocks)} blocks.')
    h = h.replace(blocks[0], '<script type="application/ld+json">' + json.dumps(j, ensure_ascii=False) + '</script>')

    path.write_text(h, encoding='utf-8')
    print(f'  ✓ {path.name}: attributes, amounts, og:site_name and JSON-LD set for English')


if __name__ == '__main__':
    main()
