# isana_c を「ICL特化サイト」に再構成する

- 日付: 2026-08-26
- 対象リポ: stem-site-2026_08_isana_c（作る側 / making 配下の案件リポ）
- 土台: stem-site-2026_08_isana_a の **v1.15**（最新）。**指示により A を土台とする**
  - 2026-08-26 に v1.12 相当のコピーから `origin/main`(81ec45d) へ早送り済み。v1.13〜v1.15 は
    data-stem-cv 付与 / JA の data-en と EN 可視の食い違い修正 / 執刀医英語表記統一 /
    EN の JSON-LD 和文残り / og:site_name — いずれも C に必要な修正

---

## 1. 目的 / 完了条件

isana_a（老視・白内障まで含む総合訴求）のコピーである isana_c を、**ICL に一本化した特化サイト**へ組み替える。
年齢訴求はしない（isana_b が担当）。老視／IPCL／EDOF／多焦点／白内障への言及を落とし、
ICL の独自性（角膜を削らない・対応幅・可逆性）を語る新設3セクションを追加する。

**完了条件**
1. 構成案19行のうち【新設】3件が JA/EN 両方に実装されている
2. 老視 / IPCL / EDOF / 多焦点 / 白内障 の言及が対象ページから除去されている（可視要素と JSON-LD の**両層**）
3. セクション順が構成案どおり（特に `#reservation` が `#access` の後）
4. `pre-release-gate.yml` が緑（プレースホルダ無し・JSON-LD 整形式・JA/EN の `data-en` 個数一致）
5. リンク切れなし（削除したアンカーを指す `href="#..."` が残っていない）
6. `stem.manifest.json` の `siteId` / `keywords` / `sections` が C の実体と一致

## 2. 要件の解釈（ここのズレが最も致命的）

- 「ICL特化」＝ **老視・白内障を扱わないサイトとして自己完結**させる。TOP から POINT を消すだけで
  FAQ に老視Q&Aが残る状態は「サイトが自分と矛盾している」ので不可とみなす。
- 構成案の「削除済み」表記は **isana_b の状態を書いたもので、A（＝現在のC）には適用されていない**。
  よって A 土台では「削除済み」の行も**実作業として全部やる**（2026-08-26 実測で確認）。
- 構成案の行8〜11「POINT01〜04」は4つの独立セクションではなく、
  既存 `#appeal-point` 1セクション内の4項目とみなす（isana_b も同じ形）。
- 行17「予約セクション」は内容変更なし。ただし**位置が現在の4番目から `#access` の後へ移動**する。
- 新設セクションの本文は指示された文言をそのまま使う（要約・改変しない）。

## 2.5 既存調査（2026-08-26 実測。すべてコマンドで裏を取った値）

### 現在のセクション構成（`site/index.html`・11セクション）
`(mv/.topmv)` → `#free-exam` → `#appeal-point`(5つの魅力) → `#reservation` → `#icl` →
`#surgeon` → `#flow` → `#cost` → `#faq` → `#access` → `#cta`

構成案19行との対応: 新設3件は**どれも存在しない**。`#reservation` は現在4番目（構成案は17番目）。

### 既存の再利用先（重複実装を作らないための調査）
- **`#reasons` / `#relief` は isana_b に実装済み**。C の新設4・7は同じスロット。
  - isana_b の `#relief` 本文は、今回指示された §7 の文言と**逐語一致**。末尾の
    「だから、若いうちに始めるのがいい。」だけが年齢訴求で、C では落とす行。
  - isana_b の `#reasons` は 01/02/03 の3項目レイアウト。C の§4も3項目なので**構造をそのまま流用できる**。
  - → **CSS を新規に書かない**。`.tec-*` の既存クラスを使う。正本を増やさない。
- 構成案の「削除済み」表記は **isana_b の状態**であり A には未適用（実測で確認）。
  - A: 老視POINT あり / 5つの魅力 / `#reservation` は4番目 / IPCL価格行あり / フッターに老視・白内障
  - B: いずれも処理済み。ただし **FAQ だけは B でも未処理**（B の `#faq` は A と同一、
    `faq.html` は 老視9・白内障14 が残存）。よって FAQ はどちらの土台でも実作業。

### 除去対象の実測（v1.15 土台）
```
           老視  白内障  EDOF  IPCL  多焦点
index       11    14     5     3     7
column       4     5     1     0     1
faq         10    15     6     2     5
privacy      1     1     1     0     1   ← フッター1文のみ
en/index     9    12     5     3     6
en/column    2     3     1     0     1
en/faq       8    13     6     2     4
en/privacy   1     1     1     0     1
```
フッターの「・老視対応ICLから多焦点／EDOF／LAL白内障治療まで」は **8ページ全部**に存在（`grep -c` で各1件）。

### アンカーの実測
`href="#..."` の一覧: `#access`3 `#appeal-point`4 `#cost`3 `#cta`2 `#faq`2 `#flow`3
`#free-exam`1 `#icl`3 `#main`1 **`#presbyopia`1** `#surgeon`3
- **`#presbyopia` は `site/index.html:1237` の `<div class="tec-point__text" id="presbyopia">`**
  ＝ `#appeal-point` 内の POINT03「老視対応も可能」。
- その唯一の参照元が `site/index.html:1140` の
  `<li><a href="#presbyopia"><span class="n">SURGERY</span><span class="t" data-en="Presbyopia surgery available">老視手術対応</span></a></li>`
  ＝ MV の `.topmv-rail` バッジ。**構成案 行2（バッジ削除）と 行10（POINT削除）は同じ一対**。
- **`#reservation` を指すリンクは存在しない** → セクション移動でアンカーは壊れない。

### `#appeal-point` の中身
h3 は 5件: 国内外で活躍する医師と医療チーム / 精密な術前検査と丁寧なカウンセリング /
**老視対応も可能** / 高度な医療機器と先進の手術環境 / 術後のアフターケア
→ 3番目を抜くと 医師・検査・機器・アフターケア の4件になり、構成案 行8〜11 と一致する。

### JSON-LD
`site/index.html` の JSON-LD ブロックに 老視・白内障・EDOF・IPCL・多焦点 がすべて含まれる
（`Service`「老視対応ICL／IPCL（遠近両用眼内コンタクトレンズ）」、`Offer`「老視用ICL手術」、
FAQPage の answer「ICL・老視対応ICL・白内障治療などの手術は自費診療」）。
`faq.html` にも「白内障とはどのような病気ですか。ICLとどう違いますか？」
「白内障手術は日帰りできますか？」の2問が `name` として存在。
→ 契約の**両層ルール**により、可視要素と JSON-LD を必ず対で処理する。

### 触ってはいけないもの（実測）
- **A-10 フック**: `data-stem-ab-group="hero"` / `hero.headline` / `hero.cta`＋`data-stem-cv` /
  `hero.bg`＋`data-stem-ab-type="image"`。`data-stem-ab|data-stem-cv` は index に **19個**。
- **執刀医の著書名**に「白内障」が入る（『「一生よく見える目」を手に入れる 白内障手術 改訂版』）。
  経歴・著書は除去対象外。**一括置換禁止**。
- 予約URL `wakumy.lyd.inc/clinic/hg09214/...`（36箇所）・`gbp.placeId`・NAP は同一クリニックのため据え置き。

### 作業前の `data-en` 基準値（CI の関所）
**属性の出現数**（CI は `count("data-en=")` で数える。行数ではない — ゲート1 M-1 で訂正）:
index 326/326 ・ column 43/43 ・ faq 166/166 ・ privacy 146/146（JA/EN）
※ §2.5 の除去対象表の数字は `grep -c`＝**行数**。実出現数はより多い（index の白内障は28）。

### リポジトリの状態
`81ec45d`（A の v1.15）へ早送り済み / `origin` は isana_c / 継承タグ削除済み / 残置ZIP削除済み。

## 3. 影響ファイル一覧

### 変更
| ファイル | 内容 |
|---|---|
| `site/index.html` | MVコピー＋バッジ削除 / 新設3セクション / POINT 5→4 / 執刀医並べ替え / 費用行削除 / FAQ節 / フッター / `#reservation` 移動 / JSON-LD |
| `site/en/index.html` | 上記すべてのENミラー（`data-en` 個数を JA と一致させる） |
| `site/faq.html` | 老視・白内障・EDOF・IPCL・多焦点のQ&A除去（可視＋JSON-LD）／フッター |
| `site/en/faq.html` | 同上のENミラー |
| `site/column.html` | 老視4・白内障5・EDOF1・多焦点1 の記事を除去（**ユーザー指示により対象**） |
| `site/en/column.html` | 同上のENミラー |
| `site/privacy.html` | フッター1文のみ |
| `site/en/privacy.html` | 同上 |
| `site/stem.manifest.json` | `siteId` / `keywords` / `sections`（reasons・suited・relief を追加） |
| `STEM_VERSION.json` | `siteId` / `exportedAt` |
| `1次情報/site-settings.json` | `site_id` |
| `README.md` | 見出しを C の siteId に。複製元（isana_a v1.12）を明記 |


### 削除
| ファイル | 理由 |
|---|---|
| `docs/plans/2026-08-12-fv-tec-clone.md` ほか A のプラン3件 | 複製元の作業記録。C の履歴を汚す |
| `docs/2026-08-17-英語ページが生成されていない件.md` | 同上（唯一 `isana_a` 文字列が残る箇所） |
| `_tools-local/__pycache__/` | ビルド残骸 |

## 4. 実装順序（論理単位・各単位でコミット）

**S0. 配線**（内容に触れない）
- `git remote set-url origin` を isana_c へ。継承タグの扱いはユーザー判断待ち。

**S1. 老視・白内障の除去（引き算を先に）**
1. `#appeal-point` の POINT03「老視対応も可能」ブロック（`id="presbyopia"` の div）を削除 → 見出し「5つの魅力」→「4つの魅力」、POINT番号 04/05 → 03/04 に振り直し
2. MV の `.topmv-rail` から `<li><a href="#presbyopia">SURGERY 老視手術対応</a></li>` を削除（**①で消すアンカーの参照元。同時に消さないとリンク切れ**）
3. `#cost` の「ICL／IPCL（老視対応）」価格行と「※老視対応のICLはシニアエキスパートインストラクターの執刀」注記を削除
4. `#faq` 節と `faq.html` の該当Q&Aを削除（可視要素と FAQPage JSON-LD の**両方**）
5. フッターの「・老視対応ICLから多焦点／EDOF／LAL白内障治療まで」を修正（**8ページ全部**）
6. `<meta name="description">` / JSON-LD の `Service` / `Offer`（老視対応ICL／IPCL、老視用ICL手術）を除去

**S2. 並べ替え**
7. `#reservation` セクションを `#access` の直後へ移動（nav に `#reservation` へのリンクは無いのでアンカー影響なし＝実測確認済み）
8. `#surgeon` の著書順を ICL 関連が先頭に来るよう入れ替え、ラベル「手術執刀医 ICL」→「ICL手術執刀医」

**S3. 追加（新設3セクション）**
9. `#reasons`「なぜ、ICLが選ばれるのか」を `#free-exam` の直後に挿入（01/02/03 の3項目）
10. `#suited`「こんな方に、ICLが向いています」を `#icl` の直後に挿入（✓5項目＋まとめ）
11. `#relief`「こんな不安、ありませんか？」を `#suited` の直後に挿入

**S4. MV コピー差し替え**
12. h1 / リード文を新コピーへ（**`data-stem-ab="hero.headline"` `hero.cta` `hero.bg` `data-stem-ab-group="hero"` `data-stem-cv` は絶対に剥がさない**＝A-10 標準装備）

**S5. メタ**
13. `stem.manifest.json` の keywords から 老視ICL・EDOF・IPCL・多焦点眼内レンズ・白内障日帰り手術・シニアエキスパートインストラクター を外し、ICL特化のKWへ。`sections` に reasons/suited/relief を追加
14. siteId 3ファイル、README、docs 掃除

**S6. 検証**（§6）

## 5. 前提・非目標（やらないこと）

- **デザイン・CSS・画像は原則変更しない。** 新設セクションは既存の `.tec-*` クラスを流用する
  - **例外（ゲート1 C-3）**: 要素の個数に依存するセレクタは、要素を削ったら必ず追随させる。
    `.topmv-rail` の li を4→3にするため `index.html:143 repeat(4,1fr)` / `:208 repeat(2,1fr)` /
    `:1040 li:nth-child(-n+3)` を修正する。**未修正だと SP でレールが丸ごと消える**
  （`#reasons` は isana_b の3項目レイアウト、`#relief` は同 `#relief` の構造を参考にするが、**コピーはCの文言**）
- 予約URL（`wakumy.lyd.inc/clinic/hg09214`）・`gbp.placeId`・NAP は**同一クリニックのため据え置き**
- ヘッダー / `#free-exam` / `#icl` / `#flow` / `#access` / `#cta` の本文は触らない
- git 履歴の作り直しはしない（禁止コマンドのため）。継承タグ v1.0〜v1.15 は削除済み（2026-08-26）
- 新設セクションの文言は指示どおり。EN は JA の意味を保った訳とし、意訳で情報を足さない

## 6. 検証方法

1. `python3 _tools-local/check-placeholders.py`（プレースホルダ検査）
2. JA/EN の `data-en` 個数一致（現状 index 293/293。**増減は必ず両側同数**）
3. 全 `<script type="application/ld+json">` が `json.loads` を通ること
4. 残存検査: `grep -c '老視\|IPCL\|EDOF\|多焦点\|白内障\|presbyopia\|cataract'` が対象ページで 0
5. アンカー健全性: `href="#x"` の x がすべて実在すること（特に `#presbyopia`）
6. `bash ~/Documents/stem-making-core/_tools/stem-audit.sh`（release 前の関所）
7. `/clone-check`（複製残骸 + JA/EN ミラー）
8. ブラウザ目視（UI変更のため CLAUDE.md「確認モード」= ユーザー目視確認が必要）

## 7. リスク・不確実点

| # | リスク | 対処 |
|---|---|---|
| R1 | **siteId 未定**。3ファイルが `isana-icl`（A のもの）のまま。この状態で取り込むと **A のプロジェクトを C の中身で上書きする** | ユーザー判断により **release 直前に確定**。それまで S5-14 は保留し、**siteId を入れずに release しない**ことを関所とする |
| R2 | JA/EN の `data-en` 個数がずれて CI が落ちる | 新設セクションは JA と EN を同時に書く（ユーザー選択済み） |
| R3 | `#presbyopia` 削除でリンク切れ | S1-1 と S1-2 を同一コミットで実施 |
| R4 | JSON-LD だけ直して可視要素が残る（またはその逆）＝契約の「両層が絶対」違反 | S1-4/6 で必ず対で修正し、§6-4 の grep で確認 |
| R5 | MV 書き換えで A-10（FV部品A/B）フックを剥がす | S4-12 で属性を明示的に保持。変更後に `grep -c 'data-stem-ab'` で個数確認 |
| R6 | column の記事削除で本文が痩せる／内部リンク切れ | 削除後に記事数と `href` の実在を確認（§6-5） |
| R7 | 白内障は執刀医の**著書名**にも出る（『白内障手術 改訂版』）。機械置換すると経歴を毀損する | 著書名・経歴は除去対象外として明示的に残す |

---

## MV コピー（S4-12・**案A で確定**）

現行: h1「グランドセントラルタワー Tokyoアイクリニック」／リード「あなたの目の状態とライフスタイルに合った視力をご提案いたします。」

- **【採用】案A（可逆性・独自性を前面／新設4と地続き）**
  h1「角膜を、削らない視力矯正。」 リード「ICLという選択が、あります。」
- **案B（体験価値）**
  h1「裸眼で、生きる。」 リード「メガネもコンタクトも要らない毎日へ。ICLという選択。」
- **案C（現行の構造を保ちコピーだけ更新／SEO の安全側）**
  h1 はクリニック名のまま、リードを「角膜を削らない視力矯正、ICL。東京・品川で。」に差し替え

※ 案A/B は h1 からクリニック名が消える（isana_b と同じ判断）。案C は h1 の固有名詞を維持する。

## 決定事項（2026-08-26 ユーザー回答）
1. **siteId** — release 直前に受け取る。それまで `isana-icl` のまま据え置き（R1 の関所を維持）
2. **MV コピー** — 案A「角膜を、削らない視力矯正。／ ICLという選択が、あります。」
3. **column.html** — 対象に含める
4. **継承タグ** — 削除済み
5. **土台** — A の最新 v1.15

## 残る関所
- ゲート1（実装前プランレビュー・独立サブエージェント）が未実施


---

# ゲート1結果（2026-08-26・独立サブエージェントによる敵対的レビュー）

判定: **要修正（ブロッカー5件）**。指摘はメイン側でコマンドを再実行して裏を取った。
**検証した指摘はすべて事実だった**（下表の「再測定」列）。

## 採用（ブロッカー）

| # | 指摘 | 再測定 | 対処 |
|---|---|---|---|
| C-1 | `#icl` の位置移動が計画に無く、構成案の順序が実現しない | ✔ `#appeal-point`=1179 / `#icl`=1417。**icl が points の後**。構成案は icl が先 | **S2 に「`#icl` を `#appeal-point` の前へ移動」を追加**。完了条件3を DOM 出現順の機械照合に変更 |
| C-2 | `#faq-presby` のリンク切れ（アンカー調査が index 限定） | ✔ `faq.html`/`en/faq.html` に `href="#faq-presby"`×1・`id="faq-presby"`×1 | S1-4 のスコープに目次リンク＋見出しを追加。**同一コミット**で処理 |
| C-3 | rail の li 個数依存 CSS を §5 が修正禁止にしており SP でレール消失 | ✔ li は4個。`:1040 li:nth-child(-n+3){display:none}` → 3個になると**全部消える**。B は `-n+2` | §5 に例外を明記（上記反映済み）。S1-2 に CSS 3行の修正を含める |
| C-4 | siteId の関所が実在しない | ✔ `grep -c siteId release.sh` = **0**。keywords は止めるが siteId は見ない | **siteId を `［要確認：siteId］` に置換**し `check-placeholders.py`（rc=1）で CI を赤に固定。`STEM_VERSION.json` と `1次情報/site-settings.json` は checker 対象外なので S5 のチェックリストに明記 |
| C-5 | 「grep 0」が実行不能な受入条件 | ✔ 執刀医タグ「レーザー白内障手術・白内障手術執刀医」「日帰り白内障手術執刀医」は**実在の資格**で、**B も消していない** | 完了条件2を書き直し（反映済み）。§6-4 の grep は許可リスト付きに |

## 採用（HIGH / MEDIUM）

| # | 指摘 | 再測定 | 対処 |
|---|---|---|---|
| H-2 | column.html に「記事」は無い。§3・R6 の記述が事実と異なる | ✔ アンカーは `#main` のみ、本文は「コラムは順次公開してまいります。」 | §3 を「meta / JSON-LD / リード文 / 本文1文 / フッターの**5箇所**」に訂正。R6 を削除 |
| H-3 | EN 再生成でメタが復活（生成元スクリプトが影響一覧に無い） | ✔ `fix-en.mjs:24,29,45` に presbyopia / EDOF / cataract / "Fifty questions" が焼き込み。`faq-data.py` 老視5・白内障6 ほか | **`_tools-local/fix-en.mjs` を影響ファイルに追加**。`faq-data.py`/`gen-faq.py`/`faq-existing15.json` は冒頭に「C では未使用」と明記して封印 |
| H-4 | FAQ の「50問」表記が未対応 | ✔ JA `50問`×6 / EN `50 questions`×6 | S1-4 に件数整合を追加（削除後の実数へ） |
| H-5 | 新設3節が既存 `#icl` と内容重複（正本が2つ） | ✔ `#icl` に「角膜を温存」「強度近視や乱視にも対応」「可逆性…レンズを取り出す」「ドライアイのリスクが低い」「見え方の質」が既出 | **`#icl` は定義＋リスクに絞り、メリット箇条書きは新設節へ寄せる**。§5 の「#icl は触らない」を撤回 |
| H-6 | 著書名が JA可視 と JSON-LD で食い違う | ✔ index に『知られざる**白内障**の真実』×1（JSON-LD）と『知られざる**色覚異常**の真実』×2（可視）。**B は3箇所とも色覚異常** | 削除でも保持でもなく **JSON-LD を『色覚異常』へ訂正**。作業項目化 |
| M-1 | data-en 基準値が行数で、CI の数え方と違う | ✔ index 行293 / 実数**326** | 基準値を訂正（反映済み） |
| M-4 | OGP が `医療・クリニック — LP型` のまま | ✔ ×2（og:description / twitter:description）。B は実文に差し替え済み | S1-6 に追加 |
| M-6 | A-10 フック検証が `grep -c`（行数）で喪失を見逃す | ✔ 行19 / 実数21（hero CTA に ab と cv が同居） | 属性別に個別確認する検査へ変更 |
| M-2 / M-3 / M-7 / M-9 / M-10 | manifest.sections の並べ替え・title/OGP・clone-check の用途限定・nav 非追加の明文化・「Qを残しAを書き換える」手順 | — | いずれも採用。該当ステップに反映 |

## ユーザー判断（2026-08-26 回答済み）

- **H-1「世界での実績」→ 3点で確定。** 渡された ①②③ のみで `#reasons` を作る。構成案の4点目は実装しない。
  **本文を捏造しない**（実績の数値は医療広告上も危険）。
- **H-7 リスク併記 → 本文は1字も変えず、各新設節の末尾に `#icl`（既存のリスク・デメリット記載）への導線を添える。**
  新しい注記文は書かない。既存の正本へ寄せることで、リスク記載の正本を増やさない。
- **C-4 → siteId を `［要確認：siteId］` に置換する。** release 直前に実値を受け取るまで CI は赤のままにする。

## 不採用・保留（記録）

- **M-5（`#reservation` と `#cta` の予約ブロック重複）** — 指摘は事実だが、**B が同じ状態で出荷済み**。
  今回のスコープ（構成案19行）に含まれず、行17・18 は「共通・変更なし」。**今回は現状維持**とし、別途の改善課題として残す。
- **L-3（MV の「日本で2人しかいない」最上級表現）** — A から継承した既存事項で、本プランが新規に持ち込むものではない。
  H-7 と併せてユーザー判断に委ねる。今回のスコープ外。
- **M-8（`isana_a` 文字列の残存箇所が1つでなく2つ）** — 削除対象に両方入っているので結果は変わらない。指摘は正しく、記述のみ訂正。

## §6 の格上げ（関所化）

レビュアーの判定「8項目中、真に自動で落ちるのは2つだけ」を受け入れる。以下を追加する。

1. **DOM 出現順の機械照合**（構成案順と一致しなければ rc≠0）
2. **アンカー健全性**: 全ページの `href="#x"` の x が同ページに実在すること（rc≠0）
3. **A-10 フック**: `hero.headline` / `hero.cta` / `hero.bg` / `data-stem-ab-group` の存在を個別確認
4. **i18n 内容突合**: JA の `data-en` 値 == EN 可視 / EN の `data-ja` 値 == JA 可視（個数一致だけでは不十分）
5. **`design-qa.mjs` 320〜1920px の7段**（C-3 のレール破綻は 320px でしか出ない）
6. 除去の残存 grep は**許可リスト付き**（著書名・執刀医タグを除外）で 0 判定

---

# 実装記録（2026-08-26）

## 完了したステップ

| | 内容 | 検証 |
|---|---|---|
| S0 | siteId を `［要確認：siteId］` に。`origin` を isana_c へ。継承タグ削除。土台を **A の v1.15** へ早送り | `check-placeholders.py` rc=1（意図した赤） |
| S1 | POINT03「老視対応も可能」＋老視4方式比較を削除／MV レールの老視バッジ削除／個数依存 CSS 3行を追随／IPCL 価格行と注記を削除／FAQ 5問とカテゴリ・目次を削除／設問数 50→45／フッター8ページ／title・meta・OGP・JSON-LD／column 5箇所 | 訴求語 残存0（許可リスト除く） |
| S2 | `#icl` を `#appeal-point` の前へ（C-1）／`#reservation` を `#access` の後へ／執刀医の資格・著書を ICL 優先で並べ替え | DOM 順が構成案と一致 |
| S3 | `#reasons` `#suited` `#relief` を JA/EN 同時生成して挿入 | data-en 300/300、data-ja 300 |
| S4 | MV を案Aへ。`main-catch__en` を h1 の上へ移し、h1＝「角膜を、削らない視力矯正。」／リード＝「ICLという選択が、あります。」 | A-10 フック5種すべて 1個ずつ健在 |
| S5 | manifest の `sections` を DOM 順に、`keywords` を ICL 特化15語に。README・STEM_VERSION.json・site-settings.json を C の実体へ | manifest JSON 妥当 |
| S6 | `_tools-local/verify-icl-site.py` を新設（§6 の関所化）。`fix-en.mjs` を更新し FAQ 生成元2本を封印 | **rc=0 で全合格** |

## 実装中に下した判断（プランからの逸脱・要記録）

### 1. `#icl` は痩せさせなかった（ゲート1 H-5 の対処を取り下げ）
ゲート1結果では「`#icl` を定義＋リスクに絞り、メリット箇条書きを新設節へ寄せる」と書いたが、**構成案 行5 は
「共通・既存のまま」と明記**している。ユーザー指示に反するため実施しない。
結果として `#reasons`/`#suited`/`#relief` と `#icl` は 可逆性・ドライアイ・見え方の質 で内容が重なる。
ただし H-7 の対処で新設3節すべてから `#icl` へ導線を張ったので、**重複ではなく「詳細への参照」として機能する**。
重複の解消が必要なら別タスクとする。

### 2. CSS の新規追加は避けられなかった（§5 の例外・2件目）
§5 は「CSS は原則変更しない／既存 `.tec-*` を流用」としていたが、**C には `.tec-reasons` / `.tec-relief` /
`.tec-suited` の CSS が1行も無い**（実測: C=0 / B=13,17,0）。さらに **B は青系（`#3b75b8`/`#143760`）、
C は金茶系（`#b8863b`/`#744c00`/`#fff8ee`）** で、B の CSS をそのまま持ち込むと配色が破綻する。
→ **B の実績あるレイアウト骨格（clamp 値・グリッド・余白リズム）を踏襲し、配色のみ C のパレットへ置換**した。
新規デザイン言語は作っていない。追加は約50行（`.tec-reasons` / `.tec-reason` / `.tec-suited` / `.tec-relief` / `.tec-xlink`）。

### 3. MV から日本語のクリニック名が h1 から外れた
案A採用により h1＝キャッチコピーになり、クリニック名は `main-catch__en`（ローマ字）＋ヘッダーロゴ＋
`<title>`＋JSON-LD が担う。**isana_b と同じ判断**（b も h1 を「見える自由を、今はじめる。」にしている）。

### 4. 未実施（ユーザー確認待ち）
- `docs/plans/` の A のプラン3件と `docs/2026-08-17-…md`、`_tools-local/__pycache__/` の削除。
  CLAUDE.md「ファイルの削除は確認必須」に従い保留。

## 検証結果（2026-08-26）

- `verify-icl-site.py`: **✓ 全合格 (rc=0)** — セクション順／アンカー健全性／訴求語残存／A-10 フック／
  JSON-LD 整形式／JA-EN 内容突合／設問数整合
- CI `html-sanity` 相当: ✓ 8ページ健全
- CI `placeholders`: **✗ rc=1（siteId 未確定＝意図した関所）**
- data-en パリティ: index 300/300・column 43/43・faq 154/154・privacy 146/146（data-ja も同数）
- ヘッドレス計算スタイル検証（320/768/1280px）: レールは 320px で ACCESS のみ表示（他2件 `display:none`）、
  768/1280px は3等分。新設3節はいずれも高さ>0 で CSS が効いている。

## release 前に必ずやること
1. **siteId を実値に差し替える**（`site/stem.manifest.json` / `STEM_VERSION.json` / `1次情報/site-settings.json` の3ファイル）
2. `python3 _tools-local/check-placeholders.py` が rc=0 になることを確認
3. `python3 _tools-local/verify-icl-site.py` が rc=0 であることを確認
4. ブラウザ目視（CLAUDE.md「確認モード」＝UI変更のためユーザー確認が必要）
