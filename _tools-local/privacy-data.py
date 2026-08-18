# -*- coding: utf-8 -*-
"""プライバシーポリシー本文（JA/EN 1データ源）。
根拠:
 - 事業者情報 … 1次情報/事業者情報.md, nap-sot.json（名称・住所・電話・診療時間）
 - 外部送信先 … site/*.html を機械棚卸しした結果のみ（fonts.googleapis.com / fonts.gstatic.com /
   www.youtube.com の iframe。wakumy.lyd.inc / line.me / maps.app.goo.gl は「クリックで遷移」のみ）
 - 構成 … 個人情報保護法32条1項の公表事項（名称・住所・代表者氏名・利用目的・開示等の手続・苦情申出先）
注意: 保存期間の年数は創作しない。
      法人の登記上の代表者氏名は 1次情報にも写経元サイトにも無いため書かない
      （写経元 tokyoeyeclinic.com の privacy-policy も代表者名を書いていない）。
      公開前にクリニックへ確認すべき事項は docs/plans/2026-08-18-privacy-page.md にまとめてある。
"""

LAST_UPDATED = "2026-08-18"          # 可視表記と JSON-LD の dateModified はここから導出する
LAST_UPDATED_JA = "2026年8月18日"
LAST_UPDATED_EN = "18 August 2026"

# 事業者名は写経元 tokyoeyeclinic.com と同じ「クリニック名」で名乗る。
# 「医療法人いさな会」は 1次情報 nap-sot.json でも conflict 扱いで未確定、
# 英語表記 "Isana-kai Medical Corporation" は根拠のない訳語だった（2026-08-18 ゲート2 H-3）。
# 公式サイトの英語表記は "Grand Central Tower Tokyo Eye Clinic"（fix-en.mjs:9-12 の規約）。
CLINIC_JA = "グランドセントラルタワー Tokyoアイクリニック"
CLINIC_EN = "Grand Central Tower Tokyo Eye Clinic"
ADDR_JA = "〒108-0075　東京都港区港南2-16-4　品川グランドセントラルタワー16階"
ADDR_EN = "16F Shinagawa Grand Central Tower, 2-16-4 Konan, Minato-ku, Tokyo 108-0075, Japan"
TEL = "0120-210-109"

LEAD_JA = ("グランドセントラルタワー Tokyoアイクリニック（以下「当院」）は、患者さまおよび当ウェブサイトを"
           "ご利用いただく皆さまの個人情報を、個人情報の保護に関する法律その他の関係法令、および"
           "「医療・介護関係事業者における個人情報の適切な取扱いのためのガイダンス」に従って取り扱います。")
LEAD_EN = ("Grand Central Tower Tokyo Eye Clinic (“the Clinic”) handles the personal information of patients "
           "and visitors to this website in accordance with Japan's Act on the Protection of Personal Information, "
           "related laws and regulations, and the national guidance on the appropriate handling of personal "
           "information by medical and long-term care providers.")

# ("p", ja, en) / ("ul", [(ja, en), ...]) / ("dl", [(term_ja, term_en, desc_ja, desc_en), ...])
SECTIONS = [
("basic", "1. 基本方針", "1. Our basic policy", [
 ("p", "当院は、診療および当ウェブサイトの運営にあたり取得する個人情報について、"
       "取得の目的を明らかにし、目的の範囲内で適正に利用します。"
       "個人情報の漏えい・滅失・毀損の防止その他の安全管理のために必要かつ適切な措置を講じ、"
       "取扱いに従事する職員に対して必要な監督を行います。",
       "The Clinic makes clear the purposes for which it obtains personal information in the course of medical care "
       "and the operation of this website, and uses that information appropriately within those purposes. "
       "We take necessary and appropriate measures to prevent leakage, loss or damage of personal information and to "
       "otherwise keep it secure, and we supervise the staff who handle it."),
]),

("operator", "2. 事業者の名称・住所・管理者", "2. Name, address and manager of the operator", [
 ("dl", [
   ("名称", "Name", CLINIC_JA, CLINIC_EN),
   ("住所", "Address", ADDR_JA, ADDR_EN),
   # 法人の登記上の代表者は 1次情報にも写経元サイトにも無いため書かない。
   # 代わりに、両サイトに実在する「院長」を個人情報保護管理者として置く。
   ("個人情報保護管理者", "Personal information protection manager",
    "院長　市川 翔", "Sho Ichikawa, Director"),
   ("連絡先", "Contact", f"電話 {TEL}（診療時間内）", f"Tel. {TEL} (during consultation hours)"),
 ]),
]),

("collect", "3. 取得する個人情報", "3. Personal information we obtain", [
 ("p", "当院は、次の方法により個人情報を取得します。",
       "The Clinic obtains personal information in the following ways."),
 ("ul", [
   ("**診療・検査を通じて**：お名前、生年月日、性別、住所、電話番号、メールアドレス、"
    "問診票の記載内容、検査結果、診療の経過や治療内容などの診療に関する情報。",
    "**Through medical care and examinations**: name, date of birth, gender, address, telephone number, "
    "e-mail address, the contents of your medical questionnaire, examination results, and information about "
    "the course of your care and treatment."),
   ("**お問い合わせ・ご予約を通じて**：お電話、ご予約システム、LINE などでご連絡いただいた際の、"
    "お名前、ご連絡先、ご希望の日時、お問い合わせの内容。",
    "**Through enquiries and bookings**: when you contact us by telephone, through the booking system, "
    "or via LINE — your name, contact details, preferred date and time, and the content of your enquiry."),
   ("**お問い合わせフォームを設置している場合**：お名前、メールアドレス、お問い合わせの区分、"
    "お問い合わせ内容。送信された内容は、当ウェブサイトの配信基盤（Stem）に保存され、当院へ通知されます。",
    "**Where an enquiry form is provided**: your name, e-mail address, enquiry category and the content of your "
    "enquiry. Submitted content is stored on the platform that delivers this website (Stem) and notified to the Clinic."),
   ("**ご本人以外から取得する場合**：他の医療機関からの紹介状や、他院でお受けになった検査データを"
    "お持ちいただいた場合に、そこに記載された情報を取得します。",
    "**Information obtained from sources other than yourself**: where you bring a referral letter from another "
    "medical institution, or examination data from another clinic, we obtain the information recorded in it."),
   ("**当ウェブサイトのご利用を通じて（自動的に取得されるもの）**：IPアドレス、ブラウザの種類、"
    "参照元ページ、閲覧日時などのアクセス情報。これらは通常、単独で特定の個人を識別するものではありません。",
    "**Through your use of this website (obtained automatically)**: access information such as your IP address, "
    "browser type, referring page and the date and time of access. This information does not normally identify "
    "a specific individual on its own."),
 ]),
]),

("purpose", "4. 利用目的", "4. Purposes of use", [
 ("p", "当院は、取得した個人情報を次の目的で利用します。これら以外の目的で利用する場合は、"
       "あらかじめご本人の同意をいただきます。",
       "The Clinic uses the personal information it obtains for the purposes below. "
       "If we need to use it for any other purpose, we will obtain your consent in advance."),
 ("ul", [
   ("診療、検査、手術および術後の経過観察など、患者さまへの医療の提供",
    "Providing medical care to patients, including consultations, examinations, surgery and post-operative follow-up"),
   ("ご予約の受付、変更・キャンセルのご連絡、検査や手術の日程のご案内",
    "Accepting bookings, contacting you about changes or cancellations, and advising you of examination and surgery dates"),
   ("お問い合わせ、ご相談、セカンドオピニオンへの回答",
    "Responding to enquiries, consultations and requests for a second opinion"),
   ("診療費の計算、請求および会計処理",
    "Calculating, invoicing and accounting for treatment fees"),
   ("他の医療機関、薬局、検査機関等との連携（あらかじめご本人の同意をいただいたうえで、必要な範囲に限り行います）",
    "Cooperation with other medical institutions, pharmacies and testing laboratories "
    "(carried out only with your prior consent and limited to what is necessary)"),
   ("医療事故等の報告、当院内における医療サービスの質の向上のための検討",
    "Reporting of medical incidents and internal review aimed at improving the quality of our medical services"),
   ("法令に基づく対応、および当院の管理運営業務",
    "Responding to obligations under laws and regulations, and the administration of the Clinic"),
   ("当ウェブサイトの運営、閲覧状況の把握および改善",
    "Operating this website and understanding and improving how it is used"),
 ]),
]),

("sensitive", "5. 要配慮個人情報の取扱い", "5. Handling of special care-required personal information", [
 ("p", "診療の経過、検査結果、既往症など、健康状態に関する情報は、個人情報の保護に関する法律上の"
       "「要配慮個人情報」にあたります。当院はこれらの情報を、法令に基づく場合を除き、"
       "あらかじめご本人の同意をいただいたうえで取得し、慎重に取り扱います。",
       "Information about your state of health — such as the course of your care, examination results and medical "
       "history — constitutes “special care-required personal information” under Japanese law. Except where "
       "laws and regulations provide otherwise, the Clinic obtains such information only with your prior consent "
       "and handles it with particular care."),
]),

("thirdparty", "6. 個人情報の第三者提供", "6. Provision to third parties", [
 ("p", "当院は、次のいずれかに該当する場合を除き、あらかじめご本人の同意をいただくことなく"
       "個人情報を第三者に提供することはありません。",
       "The Clinic does not provide personal information to third parties without your prior consent, "
       "except in any of the following cases."),
 ("ul", [
   ("法令に基づく場合", "Where required by laws or regulations"),
   ("人の生命、身体または財産の保護のために必要があり、ご本人の同意を得ることが困難である場合",
    "Where it is necessary to protect a person's life, body or property and it is difficult to obtain your consent"),
   ("公衆衛生の向上または児童の健全な育成の推進のために特に必要があり、ご本人の同意を得ることが困難である場合",
    "Where it is particularly necessary for improving public health or promoting the sound development of children "
    "and it is difficult to obtain your consent"),
   ("国の機関等の法令の定める事務に協力する必要があり、ご本人の同意を得ることで当該事務の遂行に支障を及ぼす"
    "おそれがある場合",
    "Where cooperation with a state organ carrying out duties prescribed by law is required and obtaining your "
    "consent would risk impeding those duties"),
 ]),
 ("p", "また、利用目的の達成に必要な範囲で業務を外部に委託する場合には、"
       "委託先に対して必要かつ適切な監督を行います。",
       "Where we outsource work to the extent necessary to achieve the purposes of use, we exercise necessary "
       "and appropriate supervision over the contractor."),
]),

("entrust", "7. 業務の委託", "7. Outsourcing", [
 ("p", "当院は、利用目的の達成に必要な範囲で、次のような業務を外部の事業者に委託することがあります。"
       "委託先との間では個人情報の取扱いについて必要な取り決めを行い、必要かつ適切な監督を行います。"
       "委託は第三者への提供にはあたりません。",
       "To the extent necessary to achieve the purposes of use, the Clinic may outsource the work described below. "
       "We put the necessary arrangements in place with contractors regarding the handling of personal information "
       "and exercise necessary and appropriate supervision over them. Outsourcing is not the same as providing "
       "information to a third party."),
 ("ul", [
   ("ご予約の受付（外部の予約システム事業者）",
    "Accepting bookings (an external booking system provider)"),
   ("当ウェブサイトの配信および管理（サイト配信基盤の提供事業者）",
    "Delivery and management of this website (the provider of the site delivery platform)"),
   ("お問い合わせフォームを設置している場合の、送信内容の保存および通知",
    "Where an enquiry form is provided, the storage of submitted content and notification of it to the Clinic"),
 ]),
]),

("external", "8. 外部サービスの利用", "8. Third-party services used on this website", [
 ("p", "当ウェブサイトでは、次の外部サービスを利用しています。これらのサービスの提供者は、"
       "それぞれの事業者のプライバシーポリシーに従って情報を取り扱います。",
       "This website uses the third-party services listed below. Each provider handles information in accordance "
       "with its own privacy policy."),
 ("ul", [
   ("**YouTube（Google LLC）**：トップページに動画を埋め込んでいます。動画の表示にあたり、"
    "IPアドレスなどの情報が Google に送信され、Cookie が設定される場合があります。",
    "**YouTube (Google LLC)**: a video is embedded on the top page. When the video is displayed, information such "
    "as your IP address may be sent to Google and cookies may be set."),
   ("**Google Fonts（Google LLC）**：ウェブフォントの配信のため、ページの表示時に"
    "IPアドレスなどの情報が Google に送信されます。",
    "**Google Fonts (Google LLC)**: web fonts are delivered from Google, so information such as your IP address "
    "is sent to Google when a page is displayed."),
   ("**ご予約システム（外部事業者）／LINE**：ご予約ボタンから外部のサービスへ移動します。"
    "移動先で入力された情報は、それぞれの事業者が取り扱います。",
    "**Booking system (external provider) / LINE**: the booking buttons take you to external services. "
    "Information you enter after leaving this site is handled by those providers."),
   ("**Google マップ**：アクセス案内のリンク先として利用しています。",
    "**Google Maps**: used as the link destination for directions to the Clinic."),
 ]),
]),

("cookie", "9. Cookie とアクセス解析", "9. Cookies and access analysis", [
 ("p", "当ウェブサイトでは、閲覧状況の把握とサービス向上のため、次の計測を行っています。"
       "いずれも氏名などを直接取得するものではありません。",
       "This website carries out the measurements below in order to understand how the site is used and to improve "
       "our service. None of them collect your name or similar details directly."),
 ("ul", [
   ("**ページの閲覧状況の計測**：当ウェブサイトの全ページで、閲覧されたページや閲覧日時などを記録しています。",
    "**Page view measurement**: on every page of this website, we record which pages are viewed and when."),
   ("**ボタンのクリック計測**：ご予約ボタンやお電話ボタンなどが押されたことを記録しています。"
    "押された内容の記録であり、通話やご予約の中身を取得するものではありません。",
    "**Button click measurement**: we record when buttons such as the booking and telephone buttons are pressed. "
    "This records the fact that a button was pressed; it does not capture the content of your call or booking."),
   ("**表示内容の出し分け**：ページの一部について複数の表示案を用意し、どちらを表示したかを"
    "お使いの端末側で保持する場合があります。",
    "**Display variations**: for parts of a page we may prepare more than one version, and which version was shown "
    "may be retained on your device."),
 ]),
 ("p", "これらの計測やお使いの端末での保持には、Cookie（クッキー）等の技術を用いる場合があります。"
       "Cookie はブラウザの設定によって無効にすることができます。"
       "無効にした場合、一部の機能が正しく動作しないことがあります。",
       "Cookies and similar technologies may be used for these measurements and for retaining information on your "
       "device. You can disable cookies in your browser settings; if you do, some features may not work correctly."),
]),

("overseas", "10. 外国における個人情報の取扱い", "10. Handling of personal information outside Japan", [
 ("p", "第8章に記載した外部サービスのうち、YouTube および Google Fonts は"
       "アメリカ合衆国に所在する事業者によって提供されています。"
       "これらのサービスをご利用の際は、IPアドレスなどの情報が同国において取り扱われることがあります。",
       "Of the third-party services described in Section 8, YouTube and Google Fonts are provided by a company "
       "located in the United States of America. When these services are used, information such as your IP address "
       "may be handled in that country."),
 ("p", "日本国外からご覧の場合、お客さまの居住国の法令が定める保護の水準と、"
       "日本の法令が定める水準は異なることがあります。",
       "If you are viewing this site from outside Japan, please note that the level of protection provided by the "
       "laws of your country of residence may differ from that provided by Japanese law."),
]),

("security", "11. 安全管理措置", "11. Security control measures", [
 ("p", "当院は、個人情報の漏えい、滅失または毀損の防止その他の安全管理のために、"
       "組織的・人的・物理的・技術的な安全管理措置を講じます。"
       "個人情報を取り扱う職員に対しては、必要な教育と監督を行います。",
       "The Clinic implements organisational, personnel, physical and technical security control measures to "
       "prevent the leakage, loss or damage of personal information and otherwise keep it secure. "
       "Staff who handle personal information receive the necessary training and supervision."),
 ("p", "講じている安全管理措置の詳細については、第13章に記載の窓口までお問い合わせください。",
       "For details of the security control measures we have implemented, please contact the desk given in Section 13."),
]),

("retention", "12. 個人情報の保存期間", "12. Retention periods", [
 ("p", "当院は、利用目的の達成に必要な期間、個人情報を保存します。"
       "診療録など、法令によって保存期間が定められているものについては、その期間保存します。"
       "保存期間の経過後は、適切な方法により廃棄または消去します。",
       "The Clinic retains personal information for as long as is necessary to achieve the purposes of use. "
       "Where laws and regulations prescribe a retention period — for example for medical records — we retain "
       "the information for that period. After the retention period has passed, we dispose of or erase the "
       "information by appropriate means."),
]),

("disclosure", "13. 開示・訂正・利用停止等のご請求", "13. Requests for disclosure, correction or suspension of use", [
 ("p", "ご本人またはその代理人の方から、保有個人データの利用目的の通知、開示、内容の訂正・追加・削除、"
       "利用の停止・消去、第三者への提供の停止のご請求があった場合、"
       "当院は法令に従って対応します。",
       "If you, or your representative, request notification of the purpose of use, disclosure, correction, "
       "addition or deletion of the contents, suspension of use or erasure, or suspension of provision to third "
       "parties, of retained personal data, the Clinic will respond in accordance with laws and regulations."),
 ("p", "ご請求は、下記の窓口までお申し出ください。"
       "ご本人であること（代理人の場合は代理権があること）を確認させていただいたうえで対応いたします。"
       "なお、法令により、ご請求にお応えできない場合があります。その場合は理由をご説明します。",
       "Please contact the desk below to make a request. We will respond after confirming your identity "
       "(or, for a representative, their authority to act). Please note that in some cases laws and regulations "
       "prevent us from meeting a request; where that happens we will explain the reason."),
 ("dl", [
   ("受付窓口", "Where to apply", "グランドセントラルタワー Tokyoアイクリニック 受付",
    "Reception, Grand Central Tower Tokyo Eye Clinic"),
   ("電話", "Telephone", f"{TEL}（診療時間内）", f"{TEL} (during consultation hours)"),
   ("診療時間", "Consultation hours", "水〜土 10:00〜18:00 ／ 日 10:00〜13:00（月・火は定休日）",
    "Wed–Sat 10:00–18:00 / Sun 10:00–13:00 (closed Mon and Tue)"),
   ("本人確認の方法", "How we verify identity",
    "ご本人であることを確認できる公的な書類をご提示ください。"
    "代理人の方は、あわせて代理権を確認できる書類と、代理人ご自身の確認書類をご提示ください。"
    "必要な書類は受付でご案内します。",
    "Please present official documentation confirming your identity. A representative should also present a "
    "document evidencing their authority to act, together with their own identification. "
    "Reception will tell you which documents are required."),
   ("手数料", "Fees",
    "利用目的の通知および開示のご請求については、実費相当額の手数料を申し受ける場合があります。"
    "金額は受付時にご案内します。訂正・利用停止等のご請求について手数料はいただきません。",
    "For requests for notification of the purpose of use and for disclosure, we may charge a fee equivalent to our "
    "actual costs; we will tell you the amount when you apply. No fee is charged for requests for correction or "
    "suspension of use."),
 ]),
]),

("complaints", "14. 苦情の申出先", "14. Where to raise a complaint", [
 ("p", "個人情報の取扱いに関するご意見・苦情は、上記の受付窓口までお申し出ください。"
       "当院において適切かつ迅速に対応いたします。",
       "Please raise any comments or complaints about our handling of personal information with the desk above. "
       "The Clinic will respond appropriately and promptly."),
 ("p", "なお、個人情報の取扱いに関するご相談は、個人情報保護委員会の相談窓口にお申し出いただくことも"
       "できます。",
       "You may also raise concerns about the handling of personal information with the consultation desk of "
       "Japan's Personal Information Protection Commission."),
]),

("minors", "15. 未成年者の個人情報", "15. Personal information of minors", [
 ("p", "未成年の方が診療をお受けになる場合やお問い合わせをいただく場合は、"
       "保護者の方の同意を得たうえでご利用ください。",
       "If you are a minor receiving treatment or making an enquiry, please do so with the consent of a parent "
       "or guardian."),
]),

("governing", "16. 準拠法および言語", "16. Governing law and language", [
 ("p", "本ポリシーは、日本法に基づいて解釈されます。"
       "本ポリシーは日本語版を正文とし、英語版は参考のための翻訳です。"
       "日本語版と英語版の間に相違がある場合は、日本語版が優先します。",
       "This policy is interpreted in accordance with the laws of Japan. The Japanese version is the authoritative "
       "text; the English version is a translation provided for reference only. In the event of any discrepancy "
       "between the two, the Japanese version prevails."),
]),

("revision", "17. 本ポリシーの改定", "17. Changes to this policy", [
 ("p", "当院は、法令の改正や運用の変更に応じて、本ポリシーの内容を見直し、改定することがあります。"
       "改定後の内容は、当ウェブサイトに掲載した時点から適用されます。",
       "The Clinic may review and revise this policy in response to changes in laws and regulations or in our "
       "practices. Any revised version applies from the time it is published on this website."),
 ("dl", [
   ("最終更新日", "Last updated", LAST_UPDATED_JA, LAST_UPDATED_EN),
 ]),
]),
]
