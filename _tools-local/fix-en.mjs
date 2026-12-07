/* build-en.mjs の出力に、本案件で必要な後処理をかける。
 *   node _tools-local/fix-en.mjs
 *
 * build-en.mjs は「可視テキストを data-en で差し替える」だけなので、
 * **head は日本語のまま残る**。直さないと英語ページの title / description が日本語になり、
 * 正典（SEO_AIO_STANDARD / 契約 02_SEO・AIO §5「英語/ロケール meta」）に反する。
 * 2026-08-17 の初回生成で実際にそうなった。
 *
 * 固有名詞の英語表記は公式サイト tokyoeyeclinic.com の表記に従う（推測で作らない）:
 *   クリニック名 … Grand Central Tower Tokyo Eye Clinic
 *   医師名       … Kazuo Ichikawa / Kei Ichikawa / Satoshi Gotoda / Sho Ichikawa
 *
 * 【2026-08-26 / isana_c】本サイトは **ICL 特化**。老視対応ICL・IPCL・EDOF・多焦点・白内障治療は
 * 全ページから除去済み。ここの META にそれらの語を戻すと、EN 再生成の瞬間に配信へ復活する。
 */
import { readFileSync, writeFileSync, existsSync } from 'node:fs';
import path from 'node:path';

const CLINIC = 'Grand Central Tower Tokyo Eye Clinic';

const META = {
  // 2026-12-07: the top page is the delivered ICL LP (see build-top.py). Keep in step with
  // EN_DESCRIPTION in fix-en-top.py (JSON-LD description).
  'index.html': {
    title: `ICL (Implantable Contact Lens) | ICL specialist clinic in Shinagawa, Minato-ku | ${CLINIC}`,
    description:
      'Vision correction with ICL (implantable contact lens). A surgical team led by an ICL Senior ' +
      'Expert Instructor, one of only two in Japan. A 3-minute walk from the Konan Exit of JR ' +
      'Shinagawa Station. ICL suitability screening and counseling are free.',
  },
  'column.html': {
    title: `Column | ${CLINIC}`,
    description:
      'Articles on ICL (implantable contact lens) ' +
      `from ${CLINIC} in Shinagawa, Tokyo.`,
  },
  // 2026-08-18 追加。プライバシーポリシー。
  'privacy.html': {
    title: `Privacy Policy | ${CLINIC}, Shinagawa`,
    description:
      `How ${CLINIC} in Minato-ku, Shinagawa, Tokyo handles personal information: ` +
      'what we obtain, why we use it, third parties, outsourcing, external services, ' +
      'and how to request disclosure or correction.',
  },
  // 2026-08-18 追加。登録しないと EN を再生成した瞬間に title/description が日本語へ戻る
  // （このファイル冒頭に記録した 2026-08-17 の事故と同じ轍）。
  'faq.html': {
    title: `FAQ \u2014 45 questions answered | ${CLINIC}, Shinagawa`,
    description:
      'Forty-five frequently asked questions about ICL (implantable contact lens), ' +
      'answered by our eye clinic in Minato-ku, Shinagawa, Tokyo \u2014 ' +
      'from screening and fees to surgery day and aftercare.',
  },
};

const esc = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');

const enDir = path.join(process.cwd(), 'site', 'en');
let changed = 0;
const unapplied = [];

for (const [f, m] of Object.entries(META)) {
  const p = path.join(enDir, f);
  if (!existsSync(p)) { unapplied.push(`${f}: en/ に存在しない（先に build-en.mjs を回す）`); continue; }
  let h = readFileSync(p, 'utf8');

  // 「置換が起きたか」ではなく「置換後の値が期待どおりか」で判定する。
  // 2026-08-18 修正（ゲート2 H-2）: 旧実装は h===before を失敗とみなしていたため、
  // **すでに正しい head を持つページで必ず誤検知**し exit 1 で落ちていた（＝冪等でない）。
  const want = (v) => esc(v);

  // title
  h = h.replace(/<title([^>]*)>[\s\S]*?<\/title>/i, `<title$1>${want(m.title)}</title>`);
  if (!h.includes(`<title`) || !h.includes(want(m.title))) unapplied.push(`${f}: <title> が期待値になっていない`);

  // meta 群（属性の順序を決め打ちにしない。content が先に来る書き方が実在する）
  const metas = [
    ['name="description"', m.description],
    ['property="og:title"', m.title],
    ['name="twitter:title"', m.title],
    ['property="og:description"', m.description],
    ['name="twitter:description"', m.description],
  ];
  for (const [sel, val] of metas) {
    h = h.replace(new RegExp(`<meta([^>]*)${sel}([^>]*)content="[^"]*"([^>]*)>`, 'i'),
                  `<meta$1${sel}$2content="${want(val)}"$3>`);
    h = h.replace(new RegExp(`<meta([^>]*)content="(?!${want(val).replace(/[.*+?^${}()|[\]\\]/g, '\\$&')}")[^"]*"([^>]*)${sel}([^>]*)>`, 'i'),
                  `<meta$1content="${want(val)}"$2${sel}$3>`);
    // 期待値を持つ meta が実在することを確認する（順序どちらでもよい）
    const ok = new RegExp(`<meta[^>]*${sel}[^>]*content="${want(val).replace(/[.*+?^${}()|[\]\\]/g, '\\$&')}"[^>]*>`, 'i').test(h)
            || new RegExp(`<meta[^>]*content="${want(val).replace(/[.*+?^${}()|[\]\\]/g, '\\$&')}"[^>]*${sel}[^>]*>`, 'i').test(h);
    if (!ok) unapplied.push(`${f}: ${sel} が期待値になっていない`);
  }

  // 言語切替ボタン（2026-08-18 追加）。
  // ボタンは「いま何語か」ではなく「押すと何語になるか」を出す。
  //   日本語ページ → EN ／ 英語ページ → JP
  // build-en.mjs は JA の DOM をそのまま複製するので、放っておくと英語ページにも
  // 「EN」が出て、英語を見ている人に英語への切替を勧める状態になる。
  const beforeLang = h;
  h = h.replace(/<span data-lang-ja=""(?: hidden="")?>JP<\/span><span data-lang-en=""(?: hidden="")?>EN<\/span>/,
                '<span data-lang-ja="">JP</span><span data-lang-en="" hidden="">EN</span>');
  if (h === beforeLang && !/<span data-lang-ja="">JP<\/span><span data-lang-en="" hidden="">EN<\/span>/.test(h)) {
    unapplied.push(`${f}: 言語切替ボタンを JP 表示にできなかった`);
  }
  // 英語ページの aria-label が日本語のままだと読み上げが日本語になる
  h = h.replace(/<button aria-label="言語切替" class="tec-lang"/, '<button aria-label="Switch language" class="tec-lang"');

  writeFileSync(p, h);
  changed++;
  console.log(`  ✓ en/${f} の head と言語切替ボタンを英語化`);
}

// **当たらなかった編集を黙って通さない。** build-en.mjs で同じ壊れ方をした（2026-08-17）。
if (unapplied.length) {
  console.log('\n⛔ 適用できなかった編集がある:');
  for (const u of unapplied) console.log('   - ' + u);
  process.exit(1);
}
console.log(`\n✅ ${changed}ページの head を英語化した。`);
