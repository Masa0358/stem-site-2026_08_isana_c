# Stem サイト SEO/AIO ＋ ランタイムフック 契約（パイプライン契約）

> **これは Source of Truth。** Stem で運用する全サイトが満たすべき SEO/AIO と
> ランタイムフックの条件を、ビルド経路（自動生成 / 手作り清書）非依存で定義する。
> Stem-making 側 `POLICY.md` はこの契約を参照する（SoT を二重化しない）。

## 0. なぜ契約が要るか（パイプライン）

```
Stem（一次生成）        → Stem-making（清書）          → Stem（運用/CMS）
 自動生成ドラフト           人+Claudeで可視品質をTP超えへ      設定/コラム/JSON-LD動的注入で運用
 ★フック/両層の器を仕込む    ★フックを壊さず引き上げる          ★フックに乗せて配信
```

サイト制作は「作って終わり」ではなく **一次生成 → 清書 → 運用** の 1 本のパイプライン。
**どこかの段でフックが欠落/破壊されると、運用がいくら構造化データを流しても可視要素に乗らず＝死蔵**する。
よって本契約は各段の責務を縛る。

## 0.5 制作キックオフ（新規サイト着手時にまず読む）

**新しいサイトの制作を始める前に、このセクションと §5 チェックリストに目を通す。** 過去サイト（rezen / 道南 / ミナミ / kawabe / 松戸）で実際に出た過不足を繰り返さないための起点。

着手時に頭に入れる5点：
1. **両層が絶対（§1）**：JSON-LD を置くなら必ず対応する可視要素を一緒に作る。器だけ＝死蔵。
2. **保持必須フックを最初から仕込む（§2）**：`(site)/layout.tsx` の JSON-LD 注入点・コラム `[slug]`・`data-speakable`・`data-stem-*`。後工程で剥がさない。
3. **Tailwind は「制作中=Play CDN可 / 公開前=safelistビルド必須」（§3 ビルド/性能）**：公開版に Play CDN を残さない（Core Web Vitals＝最上位ゲートに直撃）。
4. **AIO ファイルは自サイトの内容で（§5 AIOファイル）**：robots.txt の Sitemap 行・llms.txt の業態説明を**他サイトから流用しない**（コピー残りが頻出事故）。
5. **EEAT(著者)を制作側で焼く（§4）**：TOP に `Person`(著者) JSON-LD ＋ 可視の著者情報を入れておく。Stem が取込時に `site_settings.author_*` へ反映し、運用画面で調整できる。
6. **公開＝push → 取込 dry-run → 422を直す → 本取込（§7 結び直しフロー）**：何を直すべきかは推測でなく **Stem の取込ゲートに判定させる**。

> 詳細条件は本契約の各章。Stem-making 側はここを起点に参照する（SoT 二重化しない）。

## 1. 大原則：可視＋構造化の「両層」

- **JSON-LD だけのポン置きは禁止。** 構造化データは必ず**対応する可視コンテンツ**を伴う。
- 例: `FAQPage` を出すなら可視 FAQ セクションが要る。`Article` を出すなら可視記事本文が要る。
- 可視と乖離した構造化データは Google/AI に無視されるどころか不利になる（=死蔵・有害）。
- **可視本文がクライアント描画（making 構造のコラムは配信 SSR をスキップ、§8「コラム描画」）でも両層は満たせる**: 本文全文を **Article JSON-LD の `articleBody`** に載せて AI/検索へ届ける。可視本文はクライアント描画で必ず存在する（＝構造化データと乖離しない・クローキングでない・死蔵でない）。JS を実行しない AI クローラ（GPTBot / ClaudeBot 等）へ本文を届ける、両層充足の手段の一つ。

## 2. 一次生成（Stem）が必ず出力するフック ＝ 保持必須

生成サイト（stem-base 正本テンプレ + 注入）は以下を**最初から備える**。これらは「保持必須フック」。

| フック | 実体 | 役割 |
|---|---|---|
| JSON-LD 注入点 | `src/app/(site)/layout.tsx` の `<script type="application/ld+json">` | 運用が `buildSiteJsonLd` 出力を注入する先 |
| コラム `[slug]` 構造 | `src/app/(site)/column/[slug]/page.tsx` ＋ `/column` 一覧 | コラム=AIO記事エンジンの受け皿（Article/Breadcrumb 両層） |
| `data-speakable` | 可視 h1 / リード文に付与 | 音声・AI 抽出のヒント（WebSite/Article の speakable と対応） |
| `data-stem-*` マーカー | 画像/IG 等の差し替えスロット | 運用が CDN URL / コンテンツを差し込む先 |
| 可視 FAQ 枠 | （follow-up）`site_settings.faq` を描画する FAQ セクション | `FAQPage` JSON-LD の可視対応物 |
| robots / llms / sitemap | `app/robots.ts` `app/llms.txt/route.ts` `app/sitemap.ts` | AIクローラ Allow・LLM 向け要約・インデックス |

## 3. 清書（Stem-making）の規約

清書は**可視品質を引き上げる工程**であり、**フックを保持する工程**でもある。

1. **保持必須（剥がし禁止）**: §2 の全フック。特に
   - `(site)/layout.tsx` の JSON-LD `<script>` 注入点
   - `column/[slug]` の Article/BreadcrumbList JSON-LD ＋ `data-speakable` ＋ prose 構造
   - `data-stem-*` 属性、`data-speakable` 属性
2. **引き上げ目標**: 可視 AIO 品質を **TP 超え**へ（見出し階層・E-E-A-T・内部リンク・読みやすい prose）。
3. **ビルド/性能（Tailwind）**:
   - **制作中（マークアップ流動）**: Tailwind Play CDN（`cdn.tailwindcss.com`）で可。CMS/配信で動的注入されるクラスを取りこぼさない利点。
   - **公開前（必須）**: Play CDN を撤去し、**`safelist` 付きでビルドした CSS** に切替（`tailwind.config` の `content` に注入元・`safelist` に動的クラス → `npx tailwindcss -o --minify`）。理由: Play CDN はランタイム生成で **LCP を落とし Core Web Vitals（最上位ゲート）に直撃**。本番に残さない。
4. **日英は必ず別ページ（i18n）**: 全サイトで **JA と EN を別ページとして設計する**（1枚HTMLのJS client 切替には依存しない）。構成は `/`(ja) と `/en/` 配下のミラー（`index.html` ↔ `en/index.html`、`faq.html` ↔ `en/faq.html`）。各ページに自言語の `lang`・`hreflang`(ja↔en 相互)・自言語の canonical を持たせる。
5. **清書後の自己検査**: 下記チェックリストの「フック残存」を必ず確認してから Stem へ戻す。CSS をビルド差し替えした場合は**フックが消えていないか再確認**（差し替えで JSON-LD/`data-*` が落ちる事故）。

## 4. 運用（Stem）の注入点

- `GET /api/public/{siteId}/settings`（NAP/著者/OGP 等）
- `GET /api/public/{siteId}/columns`（コラム本文・keywords）
- **EEAT 取込**: 取込時に TOP の `Person`(著者) JSON-LD を parse → `site_settings.author_*` へ反映（既に著者名があれば上書きしない）。making 側で焼いた著者情報が Stem に読み込まれ、コラムページの「著者情報(E-E-A-T)」で調整できる。
- `buildSiteJsonLd`（`src/lib/seo/site-jsonld.ts`）= 決定論 JSON-LD を `(site)/layout.tsx` へ注入
  - 出力: Organization/業種 LocalBusiness 系・Person(著者)・WebSite(speakable)・Menu
  - **knowsAbout**（業種 + service_items + features + column_keywords）
  - **areaServed**（service_areas + `meo_areas`）

## 5. チェックリスト（ビルド経路非依存・公開前ゲート）

### 構造化データ
- [ ] `(site)/layout.tsx` に JSON-LD 注入点があり、Organization/業種型・WebSite・(著者なら)Person が出る
- [ ] `business.knowsAbout` が事業の専門領域を宣言している
- [ ] `business.areaServed` に MEO 監視エリアが含まれる（ローカル紐付け）
- [ ] WebSite/Article の `speakable` cssSelector が**実在する** h1 / `[data-speakable]` を指す
- [ ] コラム詳細に Article + BreadcrumbList、一覧に CollectionPage/ItemList
- [ ] `Faq` を出す場合は**可視 FAQ セクションが存在**する（無ければ FAQPage を出さない）

### metadata
- [ ] title/description/canonical/OGP(locale ja_JP)/twitter
- [ ] `robots: index,follow` ＋ googleBot(max-image-preview:large, max-snippet:-1)
- [ ] 所有権確認 verification（env 投入時のみ）
- [ ] AIO 補助メタ `ai-content-license: citation-allowed`（＋ `ai-summary`）

### AIO ファイル
- [ ] robots.txt が主要 AI クローラを Allow、Sitemap 行が**自サイト URL**
- [ ] llms.txt / llms-full.txt が業態を正しく説明（他サイトの説明を流用しない）
- [ ] sitemap にコラム URL が lastmod 付きで載る
  - **`<lastmod>`**: `columns.refreshed_at ?? created_at`。`refreshed_at` は現状どこからも書かれないので実質 `created_at`。
    NULL を渡すと `<lastmod>` ごと出ない（嘘の日付を送らないため）。
  - **`/index` 正規化**: sitemap が送る URL と配信 canonical は**同じ関数**（`src/lib/seo/canonical-path.ts` の `stripIndexSuffix`）を通す。
    片方だけ直すと `/en/index` と `/en` がズレ、GSC が「代替ページ（適切な canonical タグあり）」として除外する（2026-08-02〜08-13 に9サイトで発生）。

### フック残存（清書後に必須）
- [ ] JSON-LD `<script>` 注入点が残っている
- [ ] `data-speakable` / `data-stem-*` が残っている
- [ ] コラム `[slug]` ルートが生きている

### ビルド/性能（公開前）
- [ ] Tailwind **Play CDN を撤去**し safelist 付きビルド CSS に切替済み（§3）
- [ ] ビルド差し替え後も JSON-LD / `data-*` フックが残存（CSS差し替えで落ちていない）
- [ ] Core Web Vitals 目安（LCP < 2.5s）を満たす

### 共通過不足（過去サイトで実際に出た指摘 ＝ 着手時に潰す）
- [ ] **AIO ファイルの流用残り**: robots.txt の Sitemap 行・llms.txt の業態説明が**自サイトの内容**（他案件のコピーが残っていない）
- [ ] **英語/ロケール meta**: en ページの title/description/canonical/OG locale が en 用になっている
- [ ] **canonical**: 各ページに正しい自サイト canonical（テンプレ既定URLのままになっていない）
- [ ] **WebSite/Organization JSON-LD**: TOP に出ている（欠落しがち）
- [ ] **ai-meta / ai-content-license**: メタが入っている
- [ ] **作業残骸の掃除**: `.bak` / 旧ファイル / 他案件由来の固有名詞・ドメインが残っていない
- [ ] **FAQ 両層**: 可視 FAQ と FAQPage が一致（片方だけになっていない）

## 6. テンプレ正本と同期（運用ルール）

- **生成サイトの正本は GitHub `Masa0358/stem-base-template`**（`/generate` で clone）。
- `studio/templates/stem-base/` は**編集元スナップショット**。**編集したら必ず同期**して正本へ反映:
  ```bash
  bash scripts/sync-template.sh stembase --check   # 正本との差分(突合)を確認
  bash scripts/sync-template.sh stembase           # vendored → GitHub正本 へ push
  ```
- 同期を怠ると vendored と正本が無検知で diverge し、改善が生成サイトに届かない。

## 7. 取込時フック検証ゲート（Stem が実行・自動で突き返す）

清書した静的 HTML を Stem に取り込む際（GitHub Release / 手動 ZIP）、**運用が依存するフックが
効くかを機械検証し、効かない構成は取込を突き返す**（HTTP 422）。これにより「箱だけあって
中身が乗らない＝死蔵」を取込段階で止める。

### 実体
- 検証: `src/lib/site-hook-validator.ts` の `validateSiteHooks(pages)`
- 実行点: `src/lib/site-import.ts` `importSiteFromZip()` 内（保存の前）
- 入口: `POST /api/admin/projects/{siteId}/import-from-release`（GitHub Release）/ 手動 ZIP 取込
- **公開前セルフチェック(dry-run)**: 同エンドポイントに body `{ "dryRun": true }`
  → 取込まず `{ ok, errors[], warnings[] }` を返す（OK=200 / NG=422）。build/清書側はこれで事前検証する。
- 緊急回避: LH 管理者のみ body `{ "force": true }`（不備を承知で強制取込）

### 何を読むか
取込 ZIP 内の各 HTML ページ（TOP=index/home/top/ja、その他=ファイル名 slug）。
DOM パーサは使わず regex/文字列で判定（取込経路の依存ゼロ方針）。

### 何を突合するか

**強度の原則（2026-07-22 確定）**: **機能が破綻するもの（箱はあるのに入れ子欠落＝ランタイム no-op）だけを error（422突き返し）**にする。**AIO"品質"（構造化データ/speakable/FAQ両層＝機能は動くが AIO で不利）は warning**（取込は通し、後段 `/seo` 監査で改善）。
理由: AIO品質を error で弾くと**正常サイトまで 422 で公開が止まる**。2026-06(`d5b2dc6`)でコードが該当項目を error→warn に降格済みで、本表がそれに追随していなかった（契約ドリフト）。
**機械可読 SoT**: 強度の正本は `src/lib/marker-contract.ts`（`MARKER_CONTRACT`）／`stem-contract.schema.json`。making 側 stem-audit はこれを読む。本表はその人間向け早見表。

| 区分 | 判定（NG=効いていない） |
|---|---|
| **error→突き返す** | TOP が無い / `<head>` が無い |
| **error→突き返す** | `data-stem-reviews` があるのに `<template data-stem-review>` か `[data-stem-review-list]` が無い |
| **error→突き返す** | `data-stem-instagram` があるのに `<template data-stem-ig>` か `[data-stem-ig-list]` が無い |
| **error→突き返す** | `data-stem-form` があるのに入力欄 `name="name|email|message"` が欠落（送信が空になる） |
| **error→突き返す** | `data-stem-variants` があるのに `data-stem-variant` の子が 2 個未満（切替が効かない） |
| **warning→通すが記録** | **TOP に JSON-LD(application/ld+json) が無い**（AIO品質） |
| **warning→通すが記録** | **`[data-speakable]` を speakable で参照しているのに可視要素に `data-speakable` が無い**（AIO品質） |
| **warning→通すが記録** | **FAQPage JSON-LD があるのに、その質問文が可視本文に出ていない（両層・死蔵の恐れ）** |
| **warning→通すが記録** | 非TOPページに JSON-LD が無い / TOP に meta description が無い |

※ **columns の器(`data-stem-columns`)欠落**は、初回取込/初回公開（`enforceContentSurface`）時のみ error 昇格、通常は warning（`enforceUpgradable`。プロダクト中核＝コラムの着地点のため初回だけ厳格）。

### FAQ の扱い（2026-07-22 確定）
- **`data-stem-faq` マーカーはランタイム未供給**（`site-import.ts` `injectStemRuntimes` に FAQ 差し込みが無い）。置いても Stem からは何も注入されない。
- **当面: 可視 FAQ は making 側で静的に焼く**（`site_settings.faq` は FAQPage JSON-LD 用のみ・可視への注入はしない）。§7 の warning「FAQPage の質問が可視本文に無い」は、この可視 FAQ が静的に在ることを促す。
- **恒久: FAQ は CMS 汎用コンテンツモデル（B プラン）に吸収**する（FAQ=コンテンツの一種として、任意 collection と同じ供給パイプラインに載せる）。専用ランタイムは作らない（1本化方針）。
- → 現時点で `data-stem-faq` を新規に使わない（運用差し込みを期待しない）。

レスポンス: 成功時 `hookWarnings: string[]` を返す。NG 時は `error` に全失敗項目を列挙して 422。

### 取込ZIPは Release に「アセット」として必要（自動添付がルール）
取込ルートは **Release に添付された `.zip` アセット**を読む（`pickZipAsset`）。**GitHub 自動生成のソース tarball/zipball は使わない**（あれは `assets[]` に入らない）。
→ **取込用 ZIP を Release に必ず添付する。手動は事故るので scaffold の GitHub Action で自動添付を標準とする。**

- **ZIP の中身＝`site/` の中身を ZIP 直下に**（`index.html`, `contact.html`, `en/index.html`…）。`site/` フォルダごと包むと `site/index`→slug `site` になり **TOP 判定が壊れる**。
- **scaffold 標準 Action**（各サイト repo の `.github/workflows/package-zip.yml`）: Release publish 時に `site/` を `site.zip` 化して同 Release にアセット添付。
  ```yaml
  name: Package take-in ZIP
  on: { release: { types: [published] } }
  jobs:
    zip:
      runs-on: ubuntu-latest
      permissions: { contents: write }
      steps:
        - uses: actions/checkout@v4
        - run: cd site && zip -r ../site.zip . -x '*.DS_Store'
        - env: { GH_TOKEN: "${{ github.token }}" }
          run: gh release upload "${{ github.event.release.tag_name }}" site.zip --clobber
  ```
- 手動添付する場合: `cd site && zip -r ../site.zip . && gh release upload <tag> ../site.zip --clobber`

### 公開・結び直しフロー（清書完了 → GitHub → Stem 再リンク）
「何を直すべきか」は推測でなく**取込 dry-run に判定させる**のが正。

```
1. 清書側: §3 を満たす（特に Tailwind safelist ビルド・フック残存）
2. GitHub へ Release 作成 → Action が site.zip を自動添付（手動なら上記コマンド）
3. Stem: 取込 dry-run  POST /api/admin/projects/{siteId}/import-from-release  body { "dryRun": true }
     → 422 の error 項目 = 必須で直す  /  warning = 任意
4. error を清書側で潰す → 2〜3 を繰り返す
5. クリア(200)で 本取込（dryRun なし）= Stem に結び直し完了
```
- 取込前提: 当該サイトの `site_settings.source_repo` に repo を登録（or 取込時に repo 明示）。
- **PV URL / 本番 URL は GitHub バージョンを上げても変わらない**（取込はプレビュー/編集層の更新）。
- 子サイトは親 repo で ignore（ZIP/Release 運用）＝設計どおり。版が**どこか（Release か子 repo）に残る**ことだけ担保する。
- **i18n（解消済み）**: `deriveSlug` が locale を保持し、 ja=`/{slug}`(ルート)・en=`/en/{slug}` の別ページで取り込む（`en/index`=EN TOP）。 site_pages に locale を持つ。 取込=正本で、 取込に無い既存ページは削除して完全一致させる。
- **アセットパス（i18n の必須事項）**: `en/` 配下のページは `../assets/tw.css`・`../images/...` と**相対上り(`../`)で参照**する（静的サイトとして正当）。 取込はアセットを Supabase Storage へ移設し、 **`./` `../` `../../` および先頭 `/` の相対参照すべてを公開URLへ書き換える**（ja のルート参照 `assets/...` と en の `../assets/...` を同一に解決）。 これを怠ると **EN だけ CSS/画像が出ない**（過去事故）。
- **書き出し不備の早期発見ループ（ルール）**: 取込時、 書き換え後も**ローカル相対のまま残ったアセット参照**を検知し `hookWarnings` に出す（ZIPに該当ファイルが無い／参照形式が想定外、等の**書き出し側の不備**を取込段階で炙る）。 警告が出たら清書側（ZIP/repo）を直してから再取込する。

### 書き出し＝必ず ZIP も一緒に出して再取込する（鉄則・反映の唯一経路）
**making 側でサイトを作る/直すたびに、その変更を ZIP に書き出して Release に添付し、Stem で再取込するまで Stem 側には一切反映されない。** コードを直しただけ・push しただけ・プレビューで見ただけでは反映ゼロ。
- **全ページ・全アセットを毎回まるごと ZIP 化**（差分 ZIP 禁止）。ja/en 両方、画像/CSS/JS を漏れなく `site/` 直下に同梱。取込は ZIP を**正本**として既存ページを上書き＋取込に無いページを削除するので、一部だけの ZIP は欠落ページを消す。
- **書き出しと ZIP 添付は 1 セット**：scaffold 標準 Action（`package-zip.yml`）で Release publish 時に `site.zip` を自動添付。手動添付は事故るので Action 必須。
- **反映の手順は必ず §7「公開・結び直しフロー」**：Release → dry-run(422 を潰す) → 本取込。これを踏んで初めて /share・サイト確認・公開で新しい状態が見える。

### Release 公開＝自動反映（webhook。making がバージョンを切るだけで /share・/site が更新される）
**実装済み**: `src/app/api/webhook/github-release/route.ts`。making 側で **GitHub Release を publish するだけ**で、手動の dry-run/本取込なしに Stem へ自動取込される。
```
making: gh release create vX.Y（package-zip.yml が site.zip を自動添付）
  → release.published webhook（HMAC-SHA256 署名検証）
  → source_repo 一致のプロジェクトを特定 → importSiteFromZip 自動実行（§7 フック検証ゲート込み）
  → Stem の編集/プレビュー層に反映 = /share・/site の中身が自動更新
```
- **成立条件（making repo 側に必要）**:
  1. GitHub repo に webhook 設定（Payload=`https://stem.lillyholdings.co.jp/api/webhook/github-release`、Secret=`GITHUB_WEBHOOK_SECRET`、event=Releases）
  2. `package-zip.yml`（scaffold 標準 Action）で Release に `site.zip` を自動添付
  3. Stem 側プロジェクトに `site_settings.source_repo` を登録（1プロジェクト↔1リポ）
  4. owner allowlist に含まれること
- **バージョンを切る = making 側の操作**（`gh release create vX.Y` か Action）。ZIP 添付は自動だが、**タグ作成は人/Action**。完全自動化したいなら making 側に「push で自動 Release」Action を足す。
- **対象は Stem ホストの /share・/site のみ**。顧客の独自ドメイン（本番）公開は webhook 対象外＝DNS 後の「公開設定」で別途。
- **コラム記事は公開/DNS/再取込で削除されない**（columns は取込の整合対象外。一括削除処理は存在せず、不要なデモ記事は CMS から手動削除する）。

### Stem 本体コード変更 ≠ making サイト変更（反映方法を取り違えない）
- **Stem 本体のコード変更**（CMS / 配信ルート / 記事生成ロジック等 = stem-cms `src/`）→ **main にマージ → Vercel が本番デプロイで完了。Release/タグ/ZIP は不要**。
- **making 製サイトの中身変更**（静的 HTML / デザイン）→ 上記の **Release → webhook 自動取込**（または手動 dry-run→本取込）。

## 7.5 配信モデル（Stem 自身が取込サイトを全ページ配信する）
取込サイトは**専用 Vercel にデプロイしない**。Stem 内のページ毎モック（`design_discussions` + `site_pages`）を **Stem 自身が配信**する。これが「本番と同じ挙動」を成立させる層。

- **配信エンドポイント**: `GET /api/{siteId}/serve/{...path}` … siteId + path から該当ページのモック HTML を解決し、**内部リンク（`<a>`/`<area>` の `href`）をこのエンドポイント上のクリーンパスへ書き換えて** `text/html` で返す。→ `news.html`→`/api/{siteId}/serve/news`、`column.html?slug=x`→`?slug=x` 保持、`en/faq.html`→`/api/{siteId}/serve/en/faq`、`#anchor` 保持。アセットは取込時に絶対URL化済み。**全ページ・内部ナビが本番同等に動く**。
  - **リンク書換は `<script>`/`<style>` の中身を対象外にする**（JS 文字列内の `<a href="?slug=">` 等を壊さない）。ランタイムが動的に作る相対リンク（`?slug=`）は配信先のクリーンURLに相対解決され、`/api/serve`・`/site` のどちらでも正しく動く。
- **恒久・公開URL**: `GET /site/{siteId}/{...path}` … **トークン不要・認証不要の永続URL**（`/share?token=` は期限付き=一時的なのに対し、こちらは恒久）。同じ site-serve ロジックで全ページ配信し、内部リンクは `/site/{siteId}/{path}` に書き換える。middleware が `/site/` を未認証許可＋relaxCdn（cdnjs/GSAP・supabase CSS 許可）にし、`X-Robots-Tag: noindex` で顧客本番ドメインと検索競合させない。
- **path 規約**（site_pages と一致）: **ルートロケール**の TOP=`""`(page_id=null) / ルートロケールの下層=`/{slug}` / 非ルートロケールの下層=`/{locale}/{slug}` / 非ルートロケールの TOP=`/{locale}/index`。
  - **ルートロケールは ja とは限らない。** 取込時に「ルート直下 index.html の `<html lang>`」から決まり、`site_pages.locale` に保存される。
    実例: kamura はルート=ja・`/en/` が en。**ninja-kabukitokyo.com はルート=en・`/ja/` が ja**（逆構成）。
  - **ja を決め打ちしてはいけない。** 2026-08-13 の監査で、sitemap/llms.txt の生成が `locale==="ja"` をルート扱いしていたため、
    ninja の EN記事18本が存在しない `/en/column?slug=` として出力されて**全部404**になり、実在する JA記事18本は**1本も載っていなかった**
    （GSC のインデックス通知の主因）。判定は必ず `site_pages` の**実在行**から引くこと（`src/lib/hosted-seo-files.ts` の `resolveColumnListPath`）。
  - **一覧ページが実在しない locale の記事URLは出さない。** 配信は path 完全一致で解決するので、推測でURLを組むと sitemap に404が載る。
- **認可 2 系統**: ①**共有リンク** `/share/{siteId}?token=` … token を serve が検証し **cookie 化** → 以降のクリーンURL遷移を認可（リンクから token を外すので runtime 生成の `?slug=` 相対リンクも壊れない）。②**ログイン顧客/LH**（`/portal` サイト確認）… `requireSiteAccess` の session 認可。
- **CSP**: `/api/**` は middleware 対象外なので serve が `SERVE_CSP` を response header で付与（supabase アセット/フォント・Google Maps 等を許可、`frame-ancestors 'self'` で same-origin iframe 限定）。
- **再帰描画バグの恒久対策**: 旧実装は alias/preview_url を iframe していたが、未デプロイ時 alias が Stem アプリ（ポータル）に解決し「サイト確認の中にサイト確認」が再帰した。**モックがあれば serve を使う**ことで解消（alias/preview は「モックが無く外部デプロイ済み」の時のみ）。

## 7.6 取込/配信の堅牢化原則（再発防止 = 「点で直さない」）
取込/配信のバグは「特定の形式・特定の値」を前提に点で直すと、別の形式で再発する。以下を原則とする。

1. **書換は形式・文脈に依存させない（列挙しない）**
   - 例: アセットパス書換は区切り文字（`" ' | , ;` 等）を列挙せず「**パス文字でない境界**」で判定し、`data-imgs="a|b|c"` / `srcset` / JS配列 等あらゆる文脈の相対パスを書き換える（`rewriteAssetPaths`）。境界に `/ :` を含めない → 挿入済み公開URLや長いパスの一部に誤マッチしない。
2. **取込時に機械検知（視覚バグになる前に気づく）**
   - 書換後HTMLに残る**ローカルアセット参照を文脈非依存で全部検出** → `hookWarnings`（dry-run/取込で表面化）。`validateSiteHooks` の §7 フック検証ゲートと合わせ、「箱だけ/参照漏れ」を取込段階で止める。
3. **HTML書換は非HTML領域（`<script>`/`<style>`）を壊さない**
   - リンク書換等は script/style をマスクしてから処理（JS文字列内の `<a href="?slug=">` 等を破壊しない）。
4. **配信は常に Stem 正本（`storagePath`）。外部 alias/デプロイに依存しない**
   - alias が Stem アプリに解決して再帰する/死URLを埋め込む事故を避ける。モックがあれば serve（`/api/serve`・`/site`）で配信。
5. **配信ドキュメントの CSP は顧客HTML向けに「寛容」（origin を列挙しない）**
   - `/api/serve`・`/site/` は顧客サイト本文をそのまま出す公開ドキュメント。許可 origin を列挙すると新CDN（jsdelivr等）で再発するため、`default-src *`系の寛容CSP＋`frame-ancestors 'self'` に統一（外部framingのみ禁止）。admin/portal 等アプリ面の厳格CSPとは分離。
6. **重い処理は非同期・並列（同期/逐次で timeout させない）**
   - 取込のアセットアップロードは並列チャンク。webhook は即 `202` を返し実取込は `after()` で継続（`maxDuration=300`）。GitHub の応答枠(~10s)・関数 timeout を超えない。

## 8. 付録: data-stem-* マーカー早見表 ＋ 最小雛形（build/清書が読む正本）

運用が差し込む「箱」。**マーカーを置くなら、下表の必須入れ子も必ず置く**（無いと取込で突き返される）。
箱の中には**静的フォールバック**を残してよい（API 0 件時はそれが見える）。差込内容・通知・記事生成は全て Stem 側。

| マーカー | 必須入れ子 | 運用が流すもの |
|---|---|---|
| `data-stem-form`（form属性） | 入力 `name="name"` `name="email"` `name="message"` | フォーム送信→Stem(DB保存+通知)。任意 `[data-stem-form-success]`/`[data-stem-form-error]` |
| `data-stem-columns` | （箱のみ可）。 **デザインは任意で内包**: `<template data-stem-column>`(一覧カード) / `<template data-stem-column-detail>`(詳細)。**making 構造** `[data-stem-column-list]` / `[data-stem-column-detail-mount]` を内包する場合は SSRスキップ→クライアント描画（下記「コラム描画」参照） | SEOコラム 一覧/詳細(?slug)。**テンプレがあれば“場所のデザイン”＝メイキング側、中身だけStemが流し込む**（口コミ/IGと同思想）。無ければ汎用prose にフォールバック。一覧 `{{title}}{{description}}{{slug}}{{date}}` / 詳細 `{{title}}{{description}}{{date}}{{body}}`（**body はHTMLなので非エスケープ**）。0件は静的を残す |
| `data-stem-column-related`（任意・詳細内） | （箱のみ可）。任意で `<template data-stem-related-item>`（`{{title}}{{description}}{{slug}}{{date}}`） | **関連記事（内部リンク=SEO/AIO）**。詳細(?slug)表示時に **同category優先＋keyword重複** で最大3件を算出して差し込む。`data-stem-column-detail` の中に置く。**置かなくても**詳細末尾に既定の関連記事 aside が自動付与される（＝既存サイトは再取込/再Releaseするだけで有効）。リンク先は `?slug=` |
| `data-stem-events` | （箱のみ） | イベント一覧 |
| `data-stem-topics` | （箱のみ） | お知らせ一覧 |
| `data-stem-reviews` | `<template data-stem-review>` ＋ `[data-stem-review-list]` | Google クチコミ**本文**。`{{author}}{{rating}}{{stars}}{{text}}{{relativeTime}}`。**SSRランタイム搭載サイトのみ反映（版ゲート）**＝新規は雛形標準装備、既存は再取込で有効化 |
| `data-stem-rating`（リーフ要素） | （入れ子不要・数字だけ内包） | Google **平均評価**。中身を実値(例`4.8`)へ差替。**全ページ・serve時注入（版ゲート無し）**。GBP接続かつ **rating≥4 & count>0** のときのみ。未接続/4未満は making 既定値を維持 |
| `data-stem-review-count`（リーフ要素） | （入れ子不要・数字だけ内包） | Google **口コミ件数**。中身を実値(例`4,230`)へ差替。反映範囲・条件は `data-stem-rating` と同一 |
| `data-stem-instagram` | `<template data-stem-ig>` ＋ `[data-stem-ig-list]` | IG 投稿。`{{image}}{{permalink}}{{caption}}` |
| `data-stem-variants="名"` | `data-stem-variant="A"` の子 ≥2 | A/B・時間帯・URL param・KW で**セクション丸ごと**表示切替（A/B両面をHTMLに焼く） |
| `data-stem-ab-group="名"` | 中に `data-stem-ab="名.キー"` を1つ以上 | **FV/CTA 部品レベル A/B**。A面=HTMLベタ打ち、B面=**管理画面で入れた部品値**(画像/見出し/CTA文言)を Stem が差し替え＝デザインは崩れない。`data-stem-ab-type="text\|image\|bg"`（既定: IMGはimage, 他はtext）。CTAに `data-stem-cv="hero-cta"` を付けると CV を variant 別に計測。露出/CVは `/track` 流用、勝敗は admin で集計 |
| `data-stem-kw` | （要素のみ） | `?kw=`/`?utm_term=` を textContent に差込（広告LP） |

### コラム描画（making構造は SSRスキップ→クライアント描画）＋ articleBody（2026-07-22 確定）

`data-stem-columns` 箱の描画は**箱の構造で二分**される。

- **making 構造（`[data-stem-column-list]` / `[data-stem-column-detail-mount]` を内包する箱）**: 配信 SSR（`src/lib/stem-ssr-inject.ts`）は**箱を焼かずスキップ**し、凍結ランタイム（`src/lib/stem-site-runtime.ts` / `src/lib/site-import.ts` が注入）が `[data-stem-column-list]` にカード一覧を、`[data-stem-column-detail-mount]` に記事詳細本文を**クライアント描画**する。理由: making が作り込んだ一覧/詳細レイアウトを SSR の文字列編集で上書きすると白画面・箱消失を起こすリスクが高いため、その高リスクを回避する。
- **非making 構造（`-list`/`-detail-mount` を持たない箱）**: 従来どおり **SSR で焼く**（`template[data-stem-column]` / `template[data-stem-column-detail]` を差し込み、無ければ汎用 prose にフォールバック）。
- **完全 SSR 対応**（making 構造も含めてサーバ描画し、JS 非依存で本文まで初期 HTML に載せる）は **follow-up**。現時点では下記 `articleBody` で AI クローラへの本文到達を担保する。

**Article JSON-LD に `articleBody`（本文プレーンテキスト）を追加**（`buildArticleJsonLd`、`src/lib/stem-ssr-inject.ts`）。making 構造ではコラム詳細本文がクライアント描画のため、**JS を実行しない AI クローラ（GPTBot / ClaudeBot 等）が可視本文を読めない**。これを補い、構造化データ経由で本文全文を届ける。可視本文はクライアント描画で必ず存在する（＝両層原則を維持・クローキングでない・死蔵でない）。

- **生成規約**: コラム本文 HTML から **①タグを除去** → **②HTML 実体参照を復元**（`&amp;`→`&` 等）→ 連続空白を整理 → **③20000 字を上限に切り詰め**、を経たプレーンテキストを `articleBody` に入れる（生 HTML は載せない）。
- **body が空なら `articleBody` を入れない**（フィールドごと出さない）。可視本文の無い記事に本文構造化データだけを付ける死蔵を防ぐ（`headline`（title）が空なら Article 自体を注入しない §1 と同思想）。

### 口コミ（Googleレビュー）反映の3パターン（必須・「どのパターンでも確実に反映」の保証ルール）

making が口コミをどの形（本文／件数／平均評価）で見せても Stem が実データを反映できるよう、下記マーカーを**該当する全ての可視箇所に必ず付ける**。**数字をハードコードで残さない**（残すとその箇所だけ古い値が出続ける＝2026-07 の ninja 事例：3,996 が残ったのはマーカー未装着が原因）。

| 見せ方 | マーカー | 反映範囲 | 前提 |
|---|---|---|---|
| ① 平均評価 | `data-stem-rating` | **全サイト**（serve時注入・版ゲート無し） | GBP接続 かつ rating≥4 & count>0 |
| ② 件数 | `data-stem-review-count` | **全サイト**（同上） | 同上 |
| ③ 口コミ本文 | `data-stem-reviews` + `<template data-stem-review>` + `[data-stem-review-list]` | **SSRランタイム搭載サイトのみ**（版ゲート）。新規は雛形標準装備で反映、既存は**再取込で有効化** | GBP接続 |

**運用側の接続（これが無いと実値が入らずフォールバックのまま）:**
- **GBP接続**: `/{siteId}/reviews` で **Place ID を入れるだけ**（OAuth不要）→ 日次cron（JST 06:00）が `google_rating`/`google_review_count`（＋Places口コミ）を供給。フル管理（返信・全件）は `/{siteId}/gbp` のOAuth。
- **③本文は SSRガードランタイム必須**: 新規サイトは雛形に標準装備。既存サイトは**再取込**で有効化。
- **rating≥4 ガード（意図的）**: 平均が4未満の店は評価・件数を反映しない（低評価を出さない運用方針）。

**making 側の必須ルール**: サイトで見せる**全パターンにマーカーを付け、数字はハードコードで残さない**。雛形（`STEM_READY_SITE_SPEC`）に ①②③ を標準装備すること。**同一の数字を複数箇所に出すなら全てにマーカーを付ける**（1箇所でも欠けるとそこだけ古い値になる）。

### AIO 必須（手作り清書サイトは HTML に焼く）
- **JSON-LD（TOP必須）**: `<script type="application/ld+json">` で Organization/業種 LocalBusiness 系・WebSite。`knowsAbout`/`areaServed`/`speakable` を入れる。
- **speakable**: 可視 h1・リード文に `data-speakable` を付ける（JSON-LD の speakable cssSelector と対応）。
- **FAQ（両層）**: 下記の通り**可視 FAQ ＋ FAQPage JSON-LD を必ずセット**で焼く（片方だけは死蔵→突き返し）。

```html
<!-- 可視 FAQ -->
<section>
  <h2 data-speakable>よくある質問</h2>
  <dl>
    <dt>営業時間は？</dt><dd>平日10:00〜19:00です。</dd>
  </dl>
</section>
<!-- 対応する FAQPage（質問文は可視 dt と一致させる） -->
<script type="application/ld+json">
{"@context":"https://schema.org","@type":"FAQPage","mainEntity":[
 {"@type":"Question","name":"営業時間は？","acceptedAnswer":{"@type":"Answer","text":"平日10:00〜19:00です。"}}
]}
</script>
```

> ※生成サイト(stem-base)の JSON-LD（Organization/Article 等）は運用が自動注入する。手作り清書は自分で焼く。

## 変更履歴
- 2026-06-28: 初版。pipeline 契約・両層原則・フック定義・チェックリスト・同期ルール・取込時検証ゲート(§7)・マーカー早見表(§8)を制定。dry-run/FAQPage両層チェックを追加。
- 2026-07-22: making 構造コラム（`[data-stem-column-list]`/`[data-stem-column-detail-mount]`）の**配信 SSRスキップ→クライアント描画**（非making はSSR継続・完全SSRは follow-up）と、Article JSON-LD の **`articleBody`**（本文プレーンテキスト＝JS非実行 AI クローラ向け／タグ除去・実体復元・20000字上限・body空なら非出力）を §1 両層原則・§8「コラム描画」に反映（P2-C 実装との整合）。
- 2026-07-20: 口コミ反映の3パターン契約を明記（§8）。`data-stem-rating`/`data-stem-review-count`（平均評価・件数＝全サイトserve時注入）を早見表に追加。①②③のマーカー完全装着・ハードコード数字禁止・GBP接続(Place ID/OAuth)・③本文のSSRランタイム要件・rating≥4ガードを保証ルールとして制定（ninja 3,996 残存事例の再発防止）。
