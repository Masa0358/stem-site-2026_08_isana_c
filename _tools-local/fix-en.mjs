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
 */
import { readFileSync, writeFileSync, existsSync } from 'node:fs';
import path from 'node:path';

const CLINIC = 'Grand Central Tower Tokyo Eye Clinic';

const META = {
  'index.html': {
    title: `ICL & Cataract Treatment in Shinagawa, Tokyo | ${CLINIC}`,
    description:
      'An appointment-only eye clinic in Minato-ku, directly connected to the Konan exit of Shinagawa Station. ' +
      'Home to one of only two ICL Senior Expert Instructors in Japan. ' +
      'ICL, presbyopia-correcting ICL, and multifocal / EDOF / LAL cataract treatment.',
  },
  'column.html': {
    title: `Column | ${CLINIC}`,
    description:
      'Articles on ICL, presbyopia-correcting ICL and cataract treatment ' +
      `from ${CLINIC} in Shinagawa, Tokyo.`,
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

  // title
  const beforeTitle = h;
  h = h.replace(/<title([^>]*)>[\s\S]*?<\/title>/i, `<title$1>${esc(m.title)}</title>`);
  if (h === beforeTitle) unapplied.push(`${f}: <title> を置換できなかった`);

  // description（属性の順序を決め打ちにしない。content が先に来る書き方が実在する）
  const beforeDesc = h;
  h = h.replace(/<meta([^>]*)name="description"([^>]*)content="[^"]*"([^>]*)>/i,
                `<meta$1name="description"$2content="${esc(m.description)}"$3>`);
  if (h === beforeDesc) {
    h = h.replace(/<meta([^>]*)content="[^"]*"([^>]*)name="description"([^>]*)>/i,
                  `<meta$1content="${esc(m.description)}"$2name="description"$3>`);
  }
  if (h === beforeDesc) unapplied.push(`${f}: meta description を置換できなかった`);

  writeFileSync(p, h);
  changed++;
  console.log(`  ✓ en/${f} の head を英語化`);
}

// **当たらなかった編集を黙って通さない。** build-en.mjs で同じ壊れ方をした（2026-08-17）。
if (unapplied.length) {
  console.log('\n⛔ 適用できなかった編集がある:');
  for (const u of unapplied) console.log('   - ' + u);
  process.exit(1);
}
console.log(`\n✅ ${changed}ページの head を英語化した。`);
