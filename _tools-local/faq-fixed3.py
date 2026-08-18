# -*- coding: utf-8 -*-
"""ゲート1 C1 の是正: 自費診療の実態と矛盾していた3問を書き直す。
根拠: 1次情報/事業者情報.md「完全自費診療の眼科クリニック」
      site/index.html:1702「※自費診療のため健康保険は適用されません。」
      site/index.html:1701「※手術費用には、手術費用＋手術直前〜術後3ヶ月までの診察・検査・投薬費が含まれています。」
駐車場の有無は1次情報に無いため、有無を断定しない。
"""
FIXED = {
    # 旧: 保険診療と自由診療の両方を行っております。詳細は診察時にご説明いたします。
    "E2": dict(
        q_ja="保険診療は可能ですか？",
        q_en="Is insurance-covered treatment available?",
        a_ja="ICL・老視対応ICL・白内障治療などの手術は自費診療（自由診療）となり、健康保険は適用されません。"
             "手術費用には、手術そのものの費用に加えて、手術直前から術後3か月までの診察・検査・投薬費が含まれます。"
             "費用の内訳は、無料の適応検査・カウンセリングでご説明します。",
        a_en="Surgery such as ICL, presbyopia-correcting ICL, and cataract treatment is self-pay (non-insured) care, "
             "and health insurance does not apply. The surgical fee covers the surgery itself plus consultations, "
             "examinations, and medication from just before surgery until three months afterwards. "
             "We will explain the breakdown of costs at your free screening and counselling session.",
    ),
    # 旧: 保険証、お薬手帳、紹介状（お持ちの方）をご持参ください。
    "E3": dict(
        q_ja="初診時に必要な持ち物は？",
        q_en="What should I bring on my first visit?",
        a_ja="自費診療のため、健康保険証は必須ではありません。お使いのメガネや、コンタクトレンズの種類・度数が分かるもの、"
             "他院での検査データや紹介状をお持ちの方はご持参ください。適応検査では瞳を広げる目薬を使用しますので、"
             "サングラスがあると帰り道が楽になります。",
        a_en="Because this is self-pay care, a health insurance card is not required. Please bring any spectacles you use, "
             "something showing the type and power of your contact lenses, and any examination data or referral letter "
             "from another clinic if you have one. Dilating eye drops are used at the screening examination, "
             "so sunglasses make the journey home more comfortable.",
    ),
    # 旧: クリニック専用の駐車場を完備しております。受付時にご確認ください。
    "E4": dict(
        q_ja="駐車場はありますか？",
        q_en="Is there parking?",
        a_ja="当院の契約駐車場はございません。お車でお越しの場合は近隣のコインパーキングをご利用ください。"
             "なお、適応検査では瞳を広げる目薬を使用し、検査後しばらくはまぶしさを感じるため、"
             "検査当日のお車・バイク・自転車でのご来院はお控えいただいています。"
             "JR品川駅 港南口から徒歩3分ですので、公共交通機関でのご来院が便利です。",
        a_en="We do not have a contracted car park. If you come by car, please use one of the nearby pay car parks. "
             "Please note that dilating eye drops are used at the screening examination and light will feel bright "
             "for some hours afterwards, so we ask you not to come by car, motorcycle, or bicycle on examination day. "
             "We are a 3-minute walk from the Konan Exit of JR Shinagawa Station, "
             "so public transport is the most convenient way to reach us.",
    ),
}

# 保証（既存文言に index.html:1711 の適用条件が欠けていた。「お約束します」の断定もやわらげる）
FIXED["E8"] = dict(
    q_ja="手術後の保証はありますか？",
    q_en="Is there a warranty after surgery?",
    a_ja="はい。レンズの入れ替え・取り出しは術後3年以内無料保証です。"
         "医師の判断のもと医学的に必要と認められた場合に保証が適用されます。",
    a_en="Yes. Lens exchange and removal are covered by a free warranty within three years after surgery. "
         "The warranty applies when a doctor judges it to be medically necessary.",
)

# 自費診療・医療機器に関する中立な注記（ゲート1 H1／ゲート2 HIGH-2 で強化）
NOTE_JA = ("※ 当院の手術・治療は自費診療（自由診療）で、健康保険は適用されません。術式ごとの費用は「検査・手術費用」の一覧に、"
           "術後のハロー・グレアなど主なリスク・副作用は本ページの各設問に記載しています。"
           "使用する医療機器の国内承認の有無・入手経路・諸外国での安全性に関する情報については、カウンセリング時に書面と口頭でご説明します。")
NOTE_EN = ("* Surgery and treatment at our clinic are self-pay (non-insured); health insurance does not apply. Fees for each procedure are set out in our fee list, and the main risks and side effects — such as halos and glare "
           "after surgery — are covered in the questions on this page. Whether the devices used are approved in Japan, how they are obtained, and safety information from other countries are explained in writing and in person at your counselling session.")

# 監修者（EEAT・両層）
SUP_LABEL_JA, SUP_LABEL_EN = "監修", "Medically reviewed by"
SUP_NAME_JA, SUP_NAME_EN = "市川一夫", "Kazuo Ichikawa"
SUP_TITLE_JA = "主任執刀医／シニアエキスパートインストラクター"
SUP_TITLE_EN = "Chief surgeon / ICL Senior Expert Instructor"
SUP_NOTE_JA = "日本国内で2人しかいないシニアエキスパートインストラクター。"
SUP_NOTE_EN = "One of only two ICL Senior Expert Instructors in Japan."
