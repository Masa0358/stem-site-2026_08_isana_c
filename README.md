# Stem 最新クリーンソース（isana_c / ICL特化サイト）

> **複製元: stem-site-2026_08_isana_a v1.15**（2026-08-26 に site/ を複製。老視・IPCL・EDOF・多焦点・白内障の訴求を全ページから除去し、ICL 特化サイトへ再構成）

> **siteId: `isana-cataractt`**（2026-08-26 確定）

- 基づいた版(取込タグ): (不明・ZIP取込のみ)
- 次の推奨タグ: (前回タグ不明。新しい vX.Y を付ける)

## TOP page = delivered ICL LP (2026-12-07)

`site/index.html` and `site/en/index.html` are **generated**. Do not edit them by hand
(`verify-icl-site.py` fails when `site/index.html` differs from the build output).

| What | Where |
|---|---|
| Delivered page, untouched | `_vendor/icl-lp/index.html` |
| Delivered CSS / JS / images, untouched | `site/assets/` (= `icl-lp/assets/`) |
| Stem hooks, head, footer links, site CSS | `_tools-local/build-top.py` |
| English text, in document order | `_tools-local/top-en.json` |
| English-only CSS | `_tools-local/top-en.css` |
| English attributes, amounts, JSON-LD | `_tools-local/fix-en-top.py`, head in `fix-en.mjs` |
| Stem runtime blocks (byte-for-byte from v1.1) | `_tools-local/top-stem-blocks.json` |

```bash
bash _tools-local/build-top-en.sh        # rebuilds site/index.html and site/en/index.html
python3 _tools-local/verify-icl-site.py  # acceptance check (also runs in CI)
```

When a new delivery arrives: replace `_vendor/icl-lp/index.html` and `site/assets/`, run
`python3 _tools-local/build-top.py --dump`, fix `top-en.json` where the build reports a mismatch,
then run the two commands above. **Never run `build-en.mjs` directly on `site/`**: it regenerates the
hand-kept `en/column.html`, `en/faq.html`, `en/privacy.html`. `build-top-en.sh` runs it on a copy.

Three small hand-kept files go with the build:

- `_tools-local/top-modified.txt` — the page's `dateModified` (YYYY-MM-DD). Bump it when the content changes.
- `_tools-local/top-en-reviewed.json` — pairs whose English is empty or has different figures than the Japanese,
  each confirmed by a person. Add a pair here only after checking it.
- `_vendor/icl-lp/assets.sha256` — hashes of the **delivered** assets. Make it from the delivery, not from `site/`:
  `(cd <delivery>/icl-lp && find assets -type f ! -name .DS_Store | sort | xargs shasum -a 256) > _vendor/icl-lp/assets.sha256`

Plan and review record: `docs/plans/2026-12-07-icl-lp-replace-top.md`.

## 使い方 (コンフリクトを起こさない正規フロー)
1. この ZIP を making repo (stem-site-...) の**ルートに展開**して `site/` を上書き
   （`STEM_VERSION.json` も repo ルートに置かれる＝版の基底を記録）
2. `git add -A && git commit`
3. `_tools/release.sh <名前> vX.Y` で再リリース → webhook が Stem に自動取込

※ 逆同期(確定してrepoに反映)は廃止。書き込みは「DL→編集→再リリース」に一本化。
※ 必ず Stem の最新を DL してから編集すること(最新は Stem 側が正)。

## 同梱の1次情報

- `1次情報/事業者情報.md` … NAP・強み・サービス・**参考にするサイト（ベンチマーク）**・代表者
- `1次情報/site-settings.json` … 構造化された全データ
- `1次情報/fact-dossier.json` … 事実ブリーフ（あれば）

## 同梱のルール（必読）

- `ルール/01_コンテンツ契約（必読）.md` … マーカー・i18n・ZIP衛生。**取込ゲートがこれで判定する**
- `ルール/02_SEO・AIO契約.md` … JSON-LD と可視コンテンツの両層原則、保持必須フック
- `ルール/03_サイト仕様.md` … Stem で運用できるサイトの構造要件
- `ルール/stem-contract.schema.json` … マーカー契約の機械可読版（stem-audit が読む）

> 書き出し時点の正本のコピーです。ここにあるものを見て作れば版ズレは起きません。
