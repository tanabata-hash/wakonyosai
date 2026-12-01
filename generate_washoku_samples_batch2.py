import os
import re
import subprocess
import concurrent.futures

BASE_DIR = "/Users/tanabata/.gemini/antigravity/scratch/wakonyosai"
CHROME_PATH = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

LOCAL_OUT_DIR = os.path.join(BASE_DIR, "samples_washoku_all")
DESKTOP_WASHOKU_DIR = "/Users/tanabata/Desktop/03_和魂洋才（Wakonyosai）/02_営業用サンプル＆無料配布特典/和食店向け_個別サンプルカード（21店舗）"
DESKTOP_UNIVERSAL_DIR = "/Users/tanabata/Desktop/03_和魂洋才（Wakonyosai）/02_営業用サンプル＆無料配布特典/和食店向け_汎用サンプル（高級店・専門店用）"

os.makedirs(LOCAL_OUT_DIR, exist_ok=True)

# =====================================================================
# 未送信の和食・高級料亭・専門店 全47店舗（No.22〜74）の個別ストーリーデータ
# =====================================================================
SHOPS_BATCH2 = [
    {
        "no": 22, "name": "浅草 駒形 どぜう 本店", "area": "浅草", "genre": "江戸料理・どじょう",
        "dish": "創業220年を超える江戸の伝統「どぜう鍋」",
        "story_en": "Edo Heritage Dozeu Nabe (Since 1801): Freshwater loach gently simmered in sake until bone-soft, then stewed in a shallow iron pot over charcoal with sweet Edo miso and rich bonito-soy broth. Top generously with fresh Kyoto-style green scallions and a dash of aromatic sansho pepper.",
        "story_ja": "享和元年（1801年）創業の江戸の味。酒でふっくらと煮込んだ丸どじょうを、炭火の浅鍋で甘味噌と秘伝の割り下で仕立てます。刻みねぎを山盛り乗せ、香り高い山椒や七味を振りかけて味わう粋な逸品です。",
        "phrase_en": "\"This is our 220-year-old Edo classic, Dozeu Nabe. Pile fresh scallions on top and add a pinch of sansho pepper for an unforgettable aroma.\"",
        "phrase_kana": "ジス イズ アワ トゥーハンドレッド トゥエンティ イヤー オールド エド クラシック、ドジョウナベ。パイル フレッシュ スキャリオンズ オン トップ アンド アド ア ピンチ オブ サンショウ ペッパー。",
        "phrase_ja": "「創業220年を超える江戸伝統のどぜう鍋です。ねぎをたっぷり乗せ、山椒を少し振ってお召し上がりください。」",
        "pairing": "Dry Honjozo Sake served warm (Atsukan) ／ 辛口本醸造の熱燗・江戸の地酒"
    },
    {
        "no": 24, "name": "浅草 てんぷら大黒家 本店", "area": "浅草", "genre": "天ぷら",
        "dish": "胡麻油香る特製天丼・車海老天ぷら",
        "story_en": "Asakusa-Style Sesame Oil Tendon (Since 1887): Plump tiger prawns fried exclusively in 100% pure roasted sesame oil for a deeply nutty aroma, then dipped in our century-old dark sweet-savory tare glaze so every grain of rice absorbs Edo umami.",
        "story_ja": "明治20年創業。胡麻油100%で香ばしく揚げた大ぶりの車海老を、創業以来継ぎ足す秘伝の濃い甘辛ダレにたっぷりとくぐらせた浅草名物の天丼です。キツネ色の衣と芳醇な胡麻の香りが食欲をそそります。",
        "phrase_en": "\"We fry our prawns in 100% pure sesame oil and dip them in our 130-year-old sweet soy glaze for a rich, classic Asakusa flavor.\"",
        "phrase_kana": "ウィー フライ アワ プローンズ イン ワンハンドレッド パーセント ピュア セサミ オイル アンド ディップ ゼム イン アワ スウィート ソイ グレイズ。",
        "phrase_ja": "「純胡麻油100%で香ばしく揚げ、創業130余年の秘伝ダレにくぐらせた浅草伝統の味わいです。」",
        "pairing": "Crisp Japanese Draft Beer or Dry Junmai Sake ／ キレのある生ビール・辛口純米酒"
    },
    {
        "no": 25, "name": "浅草 紀文寿司", "area": "浅草", "genre": "江戸前鮨",
        "dish": "創業明治の江戸前握り・小鰭と穴子",
        "story_en": "Meiji-Era Edomae Craftsmanship: True Edo-style sushi honors the art of 'shigoto'—curing silver-skinned Kohada (gizzard shad) in salt and vinegar for vibrant balance, and simmering sea eel (Anago) until it melts effortlessly with our dark aged tsume glaze.",
        "story_ja": "明治創業の伝統を受け継ぐ本格江戸前鮨。塩と酢で絶妙に締めた光り物の華「小鰭（こはだ）」と、秘伝のツメでふっくらと煮上げた「穴子」に、下町職人の揺るぎない技が息づいています。",
        "phrase_en": "\"This is traditional Edomae sushi—lightly cured Kohada and melt-in-your-mouth simmered sea eel glazed with our house-aged sweet sauce.\"",
        "phrase_kana": "ジス イズ トラディショナル エドマエ スシ、ライトリー キュアード コハダ アンド メルト イン ユア マウス アナゴ。",
        "phrase_ja": "「伝統の江戸前仕事で締めた小鰭と、秘伝のツメで口の中でとろける煮穴子でございます。」",
        "pairing": "Clean Junmai Ginjo Sake or Green Tea (Agari) ／ 端麗辛口の純米吟醸・極上煎茶"
    },
    {
        "no": 27, "name": "上野 伊豆栄 本店", "area": "上野", "genre": "鰻・割烹",
        "dish": "三河一色産鰻の蒲焼・重箱仕立て",
        "story_en": "300 Years of Edo Unagi Heritage: Premium Mikawa-Isshiki eel is delicately steamed to render excess fat, then charcoal-grilled while brushed repeatedly with our centuries-old soy-and-mirin tare. Served in a traditional lacquered jubako box.",
        "story_ja": "創業300年の歴史を誇る上野の名門。三河一色産の極上鰻を江戸前流にふっくらと蒸し上げ、醤油と味醂のみで代々受け継ぐ秘伝のタレを纏わせ備長炭で焼き上げた至高の鰻重です。",
        "phrase_en": "\"Our eel is steamed in the Tokyo style for airy tenderness, then charcoal-grilled with our 300-year-old secret glaze. Enjoy with a touch of sansho.\"",
        "phrase_kana": "アワ イール イズ スチームド イン ザ トウキョウ スタイル フォー エアリー テンダネス、ゼン チャコール グリルド。",
        "phrase_ja": "「江戸前流にふっくら蒸し上げ、300年受け継ぐ秘伝のタレで炭火焼きした鰻重です。山椒を添えてどうぞ。」",
        "pairing": "Aged Junmai Sake or Light Pinot Noir ／ 旨口純米酒・軽やかなピノノワール"
    },
    {
        "no": 28, "name": "上野 韻松亭", "area": "上野", "genre": "豆富・会席",
        "dish": "上野公園の杜で味わう豆菜料理・湯葉",
        "story_en": "Forest Pavilion Tofu Kaiseki (Since 1875): Nestled among the ancient trees of Ueno Park, we craft handmade silky tofu and freshly lifted yuba (soy milk skin) each morning, celebrating gentle plant-based Japanese elegance in seasonal wooden tiers.",
        "story_ja": "明治8年創業、上野の杜に佇む歴史的木造建築。毎朝仕込む自家製寄せ豆富や引き上げ湯葉を中心に、四季の豆菜料理を優美な器に盛り込んだ、心ほどける伝統会席です。",
        "phrase_en": "\"This is freshly made artisanal tofu and delicate yuba soy skin, prepared every morning here in Ueno Park. Enjoy the subtle natural sweetness first.\"",
        "phrase_kana": "ジス イズ フレッシュリー メイド アルチザナル トウフ アンド デリケート ユバ。エンジョイ ザ ナチュラル スウィートネス ファースト。",
        "phrase_ja": "「上野の杜で毎朝手作りする自家製豆富と繊細な湯葉です。まずはそのまま大豆本来の甘みをお楽しみください。」",
        "pairing": "Elegant Junmai Daiginjo or Roasted Hojicha ／ 華やかな純米大吟醸・香り高い焙じ茶"
    },
    {
        "no": 30, "name": "西麻布 鮨 真", "area": "西麻布", "genre": "江戸前鮨",
        "dish": "赤酢のシャリと豊洲極上白身の熟成握り",
        "story_en": "Aged White Fish & Red Vinegar Shari: Wild seasonal white fish selected each dawn at Toyosu is rested patiently to unlock peak amino umami, then paired with warm red-vinegar seasoned rice (Akazu) that elevates every delicate note.",
        "story_ja": "豊洲市場で目利きした極上の天然白身魚を、それぞれの魚質に合わせて絶妙に熟成。コクとキレのある赤酢シャリの人肌の温度と相まって、舌の上で一体となる至高の江戸前握りです。",
        "phrase_en": "\"We aged this wild white fish to deepen its natural umami and paired it with warm red-vinegar shari. It is already seasoned, so please enjoy as is.\"",
        "phrase_kana": "ウィー エイジド ジス ワイルド ホワイト フィッシュ アンド ペアード イット ウィズ ウォーム レッド ビネガー シャリ。",
        "phrase_ja": "「旨味を引き出すため熟成させた天然白身に、赤酢のシャリを合わせました。煮切りを塗っておりますのでそのままどうぞ。」",
        "pairing": "Mineral Chablis or Junmai Daiginjo ／ ミネラル感豊かなシャブリ・純米大吟醸"
    },
    {
        "no": 31, "name": "西麻布 き久ち", "area": "西麻布", "genre": "日本料理・割烹",
        "dish": "厳選された旬の鮮魚と繊細な出汁の椀物",
        "story_en": "The Soul of Ichiban Dashi: Our signature clear soup is drawn fresh moments before serving using aged Rishiri kelp and freshly shaved bonito flakes—creating an ethereal, golden broth that frames the pinnacle of seasonal seafood.",
        "story_ja": "日本料理の真髄である一番出汁。熟成利尻昆布と削りたての本枯節から引く透き通った黄金の出汁が、旬の鮮魚の繊細な甘みを優しく包み込む、心奪われるお椀です。",
        "phrase_en": "\"Please lift the lid and savor the delicate aroma of our freshly brewed kelp-and-bonito dashi first—it is the very heart of Japanese cuisine.\"",
        "phrase_kana": "プリーズ リフト ザ リッド アンド セイヴァー ザ デリケート アロマ オブ アワ フレッシュリー ブリュード ダシ ファースト。",
        "phrase_ja": "「まず蓋を開けて、引き立ての一番出汁の繊細な香りをお楽しみください。日本料理の真髄でございます。」",
        "pairing": "Delicate Junmai Ginjo served chilled ／ 繊細な香りの純米吟醸（冷酒）"
    },
    {
        "no": 33, "name": "麻布十番 酉囃子（とりばやし）", "area": "麻布十番", "genre": "焼鳥割烹",
        "dish": "紀州備長炭で焼き上げる希少部位のコース",
        "story_en": "Rare Heritage Cuts over Kishu Binchotan: Using ultra-high-heat Kishu white oak charcoal, our master skewers rare artisan cuts—such as tender chochin and juicy harami—sealing smoky crispness outside while preserving succulent juices inside.",
        "story_ja": "最高級の紀州備長炭が放つ強烈な遠赤外線で、希少部位を一串ごとに火入れの秒単位まで見極めて焼き上げる焼鳥割烹。パリッと香ばしい皮目と溢れ出す極上の肉汁をご堪能ください。",
        "phrase_en": "\"This rare heritage cut is seared over Kishu white charcoal—crispy on the outside and remarkably juicy inside. Enjoy while piping hot.\"",
        "phrase_kana": "ジス レア ヘリテージ カット イズ シアード オーヴァー キシュウ ホワイト チャコール。エンジョイ ワイル パイピング ホット。",
        "phrase_ja": "「紀州備長炭で焼き上げた希少部位です。外は香ばしく中は驚くほどジューシーですので、熱々のうちにどうぞ。」",
        "pairing": "Burgundy Pinot Noir or Dry Champagne ／ ブルゴーニュ産ピノノワール・辛口シャンパーニュ"
    },
    {
        "no": 34, "name": "六本木 鮨 さいとう", "area": "六本木", "genre": "江戸前鮨",
        "dish": "究極の温度管理シャリと極上本鮪握り",
        "story_en": "The Pinnacle of Temperature & Harmony: Every grain of our red-vinegar shari is calibrated to exact body temperature so that when paired with prime wild Pacific bluefin tuna (Hon-Maguro), rice and fish dissolve simultaneously on the tongue.",
        "story_ja": "究極の江戸前鮨の真髄は「温度」と「ほどけ方」。ネタの脂の融点に合わせて緻密に調整した赤酢シャリと、極上の天然本鮪が口中で一瞬にして一体となる奇跡の一貫です。",
        "phrase_en": "\"This prime wild bluefin tuna is served over body-temperature shari so the fish and rice melt together in perfect harmony.\"",
        "phrase_kana": "ジス プライム ワイルド ブルーフィン ツナ イズ サーヴド オーヴァー ボディ テンパラチャー シャリ。",
        "phrase_ja": "「極上の天然本鮪に、人肌のシャリを合わせました。口の中で鮪の脂とシャリが同時にほどける一体感をお楽しみください。」",
        "pairing": "Refined Junmai Daiginjo or Blanc de Blancs ／ 洗練された純米大吟醸・ブラン・ド・ブラン"
    },
    {
        "no": 35, "name": "南麻布 やきとり嶋家", "area": "六本木", "genre": "焼鳥",
        "dish": "比内地鶏抱き身・厳選日本酒ペアリング",
        "story_en": "Hinai-Jidori Dakimi: Akita's prized free-range Hinai-Jidori breast is carefully wrapped in its own crisp golden skin and grilled over white charcoal—combining lean elegance with rich, crackling skin.",
        "story_ja": "日本三大地鶏・秋田産比内地鶏のふっくらとした胸肉を、旨味溢れる自身の皮で包み込んで焼き上げる名物「抱き身」。厳選された季節の日本酒とのペアリングで至福の余韻が広がります。",
        "phrase_en": "\"This is our signature Dakimi—Akita Hinai-Jidori breast wrapped in its own crispy skin. It pairs wonderfully with our seasonal sake.\"",
        "phrase_kana": "ジス イズ アワ シグネチャー ダキミ、アキタ ヒナイジドリ ブレスト ラップト イン クリスピー スキン。",
        "phrase_ja": "「名物の比内地鶏『抱き身』です。パリッと香ばしい皮で包んだジューシーな胸肉を、ぜひ厳選日本酒とご一緒にどうぞ。」",
        "pairing": "Seasonal Junmai Ginjo Sake Flight ／ 季節の厳選純米吟醸ペアリング"
    },
    {
        "no": 38, "name": "赤坂 すき焼き 吉法師", "area": "赤坂", "genre": "すき焼き",
        "dish": "厳選A5黒毛和牛サーロインすき焼き",
        "story_en": "A5 Kuroge Wagyu Sirloin Sukiyaki: Finely marbled A5 Japanese Black Wagyu sirloin is gently seared in our house-blended sweet soy warishita, then dipped in fresh, rich pasture-raised raw egg for an impossibly velvety finish.",
        "story_ja": "繊細な霜降りが美しい厳選A5ランク黒毛和牛のサーロインを、秘伝の割り下でさっと焼き上げる極上すき焼き。新鮮なこだわり卵にくぐらせることで、舌の上でとろける甘みが広がります。",
        "phrase_en": "\"This is A5-grade Kuroge Wagyu sirloin simmered in our signature sweet soy broth. Dip it in the whisked fresh egg for a silky, melt-in-your-mouth finish.\"",
        "phrase_kana": "ジス イズ エーファイブ グレード クロゲ ワギュウ サーロイン。ディップ イット イン ザ ウィスクト フレッシュ エッグ。",
        "phrase_ja": "「A5ランク黒毛和牛サーロインのすき焼きです。溶いた新鮮な卵にくぐらせて、とろける口当たりをお楽しみください。」",
        "pairing": "Full-Bodied Bordeaux Red or Aged Junmai ／ フルボディの赤ワイン・熟成純米酒"
    },
    {
        "no": 39, "name": "西麻布 拓", "area": "西麻布", "genre": "江戸前鮨・ワイン",
        "dish": "ソムリエ常駐の握りとブルゴーニュペアリング",
        "story_en": "Edomae Sushi Meets Fine Burgundy: Authentic Toyosu-sourced Edomae sushi—crafted with both red and white vinegar shari tailored to each fish—curated alongside rare Burgundy and Champagne vintages selected by our resident sommelier.",
        "story_ja": "ネタに合わせて赤酢と白酢の2種のシャリを使い分ける繊細な江戸前握りと、常駐ソムリエが選ぶ極上ブルゴーニュワイン＆シャンパーニュの奇跡のマリアージュを愉しむ大人の鮨処です。",
        "phrase_en": "\"Our sommelier paired this Burgundy vintage specifically to match the delicate acidity of our shari and the richness of today's fish.\"",
        "phrase_kana": "アワ ソムリエ ペアード ジス ブルゴーニュ ヴィンテージ トゥ マッチ ザ デリケート アシディティ オブ アワ シャリ。",
        "phrase_ja": "「シャリの繊細な酸味と本日の鮮魚の旨味に合わせて、ソムリエが厳選したブルゴーニュワインとのマリアージュをどうぞ。」",
        "pairing": "Curated Burgundy White / Vintage Champagne ／ ソムリエ厳選ブルゴーニュ白・ヴィンテージシャンパン"
    },
    {
        "no": 40, "name": "麻布十番 割烹 喜作", "area": "麻布十番", "genre": "季節割烹",
        "dish": "旬の走りを楽しむお椀・炭火焼き鮮魚",
        "story_en": "Celebrating 'Hashiri' (The First Taste of the Season): In Japanese gastronomy, savoring the season's very first harvest brings vitality. Enjoy our luminous dashi soup and charcoal-seared seasonal fish cooked to crisp perfection over binchotan.",
        "story_ja": "日本の食文化で最も尊ばれる「旬の走り」を味わう季節割烹。香り高い一番出汁のお椀と、備長炭で皮目をパリッと焼き上げた旬魚の炭火焼きで、日本の四季の移ろいを五感で届けます。",
        "phrase_en": "\"In Japan, we treasure 'Hashiri'—the very first taste of a new season. Enjoy the crisp skin and juicy flesh of tonight's charcoal-grilled fish.\"",
        "phrase_kana": "イン ジャパン、ウィー トレジャー ハシリ、ザ ファースト テイスト オブ ア ニュー シーズン。",
        "phrase_ja": "「日本では季節の始まり『旬の走り』を尊びます。今夜の炭火焼き鮮魚の香ばしい皮目と旨味をお楽しみください。」",
        "pairing": "Seasonal Hiyaoroshi or Dry Junmai ／ 季節限定のひやおろし・辛口純米酒"
    },
    {
        "no": 41, "name": "六本木 天ぷら 味覚", "area": "六本木", "genre": "天ぷら",
        "dish": "車海老頭揚げ・活穴子の揚げたて天ぷら",
        "story_en": "Counter-Side Live Tempura Artistry: Live tiger prawn heads fried to feather-light crispness like oceanic crackers, followed by fresh whole sea eel split open just before frying—so steam gently cooks the fish inside its whisper-thin golden veil.",
        "story_ja": "目の前で揚がる極上の江戸前天ぷら。サクサクと香ばしい活車海老の頭から始まり、捌きたての活穴子を薄衣で一気に蒸し揚げる職人技。塩と天つゆの両方で軽やかな食感をご堪能ください。",
        "phrase_en": "\"Tempura is actually a steaming technique inside a crisp veil. Please enjoy this freshly fried prawn head with a pinch of sea salt while it's crisp.\"",
        "phrase_kana": "テンプラ イズ アクチュアリー ア スチーミング テクニック。プリーズ エンジョイ ウィズ ア ピンチ オブ シーソルト。",
        "phrase_ja": "「天ぷらは薄い衣の中で素材の旨味を蒸し上げる料理です。揚げたての活車海老を、まずは天然塩でお召し上がりください。」",
        "pairing": "Brut Champagne or Crisp Dry Sake ／ 辛口シャンパーニュ・端麗辛口冷酒"
    },
    {
        "no": 42, "name": "銀座 小十", "area": "銀座", "genre": "日本料理",
        "dish": "ミシュラン星獲得の名店・極上一番出汁と炭火焼",
        "story_en": "Ginza's Acclaimed Kaiseki Artistry: Rooted in the finest waters, wild mountain-and-sea ingredients, and masterfully shaved bonito dashi. Every dish—from our radiant clear soup to binchotan charcoal-seared seasonal fish—embodies pure Japanese harmony.",
        "story_ja": "銀座を代表する日本料理の名店。最高級の昆布と削りたての本枯節から引く極上一番出汁と、選び抜かれた旬の食材を備長炭で昇華させる炭火焼が、世界に誇る日本の美意識を体現します。",
        "phrase_en": "\"This course celebrates the pure harmony of Japan's mountains and seas—starting with the delicate aroma of our freshly drawn Ichiban Dashi.\"",
        "phrase_kana": "ジス コース セレブレイツ ザ ピュア ハーモニー オブ ジャパンズ マウンテンズ アンド シーズ。",
        "phrase_ja": "「日本の山海の恵みを調和させた献立でございます。まずは引き立ての極上一番出汁の香りからお楽しみください。」",
        "pairing": "Grand Cru White Burgundy or Rare Daiginjo ／ グランクリュ白ワイン・希少大吟醸"
    },
    {
        "no": 43, "name": "銀座 鮨 よしたけ", "area": "銀座", "genre": "江戸前鮨",
        "dish": "赤酢シャリと鮑の肝ソース和え",
        "story_en": "Steamed Abalone with Velvet Liver Sauce: Wild Ezo abalone slow-steamed for hours in sake until tender like butter, served with an intoxicating, silky sauce crafted from its own rich liver. Afterward, we add warm red-vinegar shari to savor every last drop.",
        "story_ja": "世界を魅了する銀座の名店が誇る名物「蒸し鮑の肝ソース」。数時間じっくり蒸し上げた極上鮑に濃厚な肝ソースを絡め、最後に赤酢のシャリを投入してリゾットのように余韻まで堪能する珠玉の逸品です。",
        "phrase_en": "\"This is slow-steamed abalone with our signature rich liver sauce. Please save the remaining sauce—we will add warm shari to enjoy every drop!\"",
        "phrase_kana": "ジス イズ スロー スチームド アバロン ウィズ アワ リッチ リバー ソース。プリーズ セイヴ ザ リメイニング ソース。",
        "phrase_ja": "「名物の蒸し鮑・濃厚肝ソース添えです。ソースを残していただければ、後ほど赤酢シャリを入れてお楽しみいただけます。」",
        "pairing": "Prestige Champagne or Junmai Daiginjo ／ プレステージシャンパン・極上純米大吟醸"
    },
    {
        "no": 44, "name": "銀座 天ぷら 近藤", "area": "銀座", "genre": "天ぷら",
        "dish": "人参の千切り天ぷら・旬野菜と江戸前魚介",
        "story_en": "Pioneering Vegetable Tempura Mastery: Celebrated worldwide for elevating humble vegetables into haute cuisine—from airy, lace-like julienned carrots bursting with sweetness to crisp seasonal roots and pristine Edo-bay seafood, fried in light, fragrant oil.",
        "story_ja": "「野菜天ぷら」という新境地を切り拓いた伝説的名店。驚くほど軽やかで甘みが凝縮した名物・人参の千切り天ぷらや旬の京野菜、江戸前魚介を、極薄衣で油を感じさせず揚げ上げます。",
        "phrase_en": "\"We elevate seasonal vegetables into fine tempura—this julienned carrot is fried light as lace to concentrate its natural sweetness.\"",
        "phrase_kana": "ウィー エレヴェイト シーズナル ヴェジタブルズ イントゥ ファイン テンプラ。ジス キャロット イズ フライド ライト アズ レース。",
        "phrase_ja": "「野菜の甘みを極限まで引き出す名物・人参の天ぷらです。驚くほど軽やかな衣と自然な甘みをお楽しみください。」",
        "pairing": "Crisp Champagne or Chilled Dry Ginjo ／ キレのあるシャンパーニュ・冷酒吟醸"
    },
    {
        "no": 45, "name": "銀座 うち山", "area": "銀座", "genre": "懐石・日本料理",
        "dish": "名物焼き胡麻豆腐・極上の鯛茶漬け",
        "story_en": "Seared Sesame Tofu & Signature Tai Chazuke: Our iconic sesame tofu is seared until crisp outside while molten and nutty within. To conclude, wild sea bream coated in roasted sesame paste is enjoyed first over steamed rice, then steeped in aromatic green tea.",
        "story_ja": "銀座の粋を象徴する二大名物。外は香ばしく中はとろりとクリーミーな「焼き胡麻豆腐」と、秘伝の胡麻ダレを纏った天然真鯛をまずは刺身ご飯で、二杯目は熱い煎茶を注いで味わう「鯛茶漬け」です。",
        "phrase_en": "\"Enjoy our seared sesame tofu while the center is molten. For Tai Chazuke, taste the sesame-glazed sea bream over rice first, then pour hot green tea!\"",
        "phrase_kana": "エンジョイ アワ シアード セサミ トウフ。フォー タイチャヅケ、テイスト オーヴァー ライス ファースト、ゼン ポア ホット グリーン ティー。",
        "phrase_ja": "「中がとろりと熱い名物・焼き胡麻豆腐と、一杯目はそのまま、二杯目は煎茶を注いで味わう極上鯛茶漬けでございます。」",
        "pairing": "Fragrant Sencha Tea or Elegant Junmai ／ 香り高い極上煎茶・上品な純米酒"
    },
    {
        "no": 46, "name": "銀座 鮨 あらい", "area": "銀座", "genre": "江戸前鮨",
        "dish": "選び抜かれた本鮪の握りと丁寧な仕込み",
        "story_en": "Devotion to Hon-Maguro (Bluefin Tuna): Hand-selected from Tokyo's premier tuna wholesalers, our wild bluefin cuts—Akami, Chutoro, and Otoro—are paired with deeply seasoned red-vinegar shari to showcase the unmistakable majesty of tuna.",
        "story_ja": "日本最高峰の鮪仲卸から仕入れる極上天然本鮪への飽くなき情熱。赤身・中トロ・大トロそれぞれの脂と酸味に合わせて丁寧に仕事し、力強い赤酢シャリで握り上げる至高の鮪コースです。",
        "phrase_en": "\"Hon-Maguro is our passion. Notice how the bold acidity of our red-vinegar shari balances the rich, sweet marbling of today's wild bluefin tuna.\"",
        "phrase_kana": "ホンマグロ イズ アワ パッション。ノーティス ハウ ザ レッド ビネガー シャリ バランシズ ザ リッチ マーブリング。",
        "phrase_ja": "「私たちが最も情熱を注ぐ天然本鮪の握りです。赤酢シャリのキレと鮪の豊かな甘みの調和をご堪能ください。」",
        "pairing": "Structured Junmai Sake or Champagne ／ 骨格のある純米酒・シャンパーニュ"
    },
    {
        "no": 47, "name": "銀座 ざくろ 銀座店", "area": "銀座", "genre": "すき焼き・しゃぶしゃぶ",
        "dish": "厳選黒毛和牛しゃぶしゃぶ・秘伝胡麻ダレ",
        "story_en": "Pioneers of Tokyo Shabu-Shabu (Since 1955): Paper-thin slices of select Kuroge Wagyu are gently swished ('shabu-shabu') in simmering kelp broth for just seconds, then dipped in our iconic rich roasted sesame sauce layered with garlic and chili oil.",
        "story_ja": "東京にしゃぶしゃぶ文化を広めた銀座の老舗名店。厳選黒毛和牛を昆布出汁にさっとくぐらせ、数種の香辛料とすり胡麻を合わせた秘伝の胡麻ダレで味わう、世代を超えて愛される逸品です。",
        "phrase_en": "\"Swish the Wagyu slice gently in the kelp broth for just 3 seconds until rosy pink, then dip into our famous house-crafted sesame sauce.\"",
        "phrase_kana": "スウィッシュ ザ ワギュウ スライス ジェントリー イン ザ ケルプ ブロス フォー スリー セカンズ、ゼン ディップ イン セサミ ソース。",
        "phrase_ja": "「和牛を昆布出汁に3秒ほどくぐらせ、ほんのり桜色になりましたら名物の秘伝胡麻ダレでお召し上がりください。」",
        "pairing": "Medium-Bodied Red Wine or Dry Beer ／ ミディアムボディ赤ワイン・プレミアムビール"
    },
    {
        "no": 48, "name": "日本橋 蛇の市本店", "area": "日本橋", "genre": "江戸前鮨",
        "dish": "志賀直哉命名の伝統赤酢握り・穴子",
        "story_en": "Literary Edo Heritage (Since 1889): Named by famed Japanese novelist Naoya Shiga, our Nihonbashi counter preserves Meiji-era Edomae craft—featuring classic red-vinegar shari and sumptuously tender simmered sea eel.",
        "story_ja": "明治22年創業、文豪・志賀直哉が名付け親となった日本橋の歴史ある江戸前鮨。古き良き東京の粋を宿す赤酢シャリと、口の中でふわりと解ける伝統の煮穴子が多くの食通を魅了し続けています。",
        "phrase_en": "\"Founded in 1889 and named by renowned author Naoya Shiga, we preserve classic Nihonbashi Edomae sushi—please enjoy our signature simmered eel.\"",
        "phrase_kana": "ファウンデッド イン エイティーン エイティナイン、ウィー プリザーヴ クラシック ニホンバシ エドマエ スシ。",
        "phrase_ja": "「明治22年創業、文豪・志賀直哉ゆかりの伝統江戸前鮨です。日本橋に息づく赤酢握りと名物の煮穴子をどうぞ。」",
        "pairing": "Traditional Tokyo Sake or Junmai ／ 江戸ゆかりの純米酒・辛口冷酒"
    },
    {
        "no": 49, "name": "元赤坂 懐石 辻留", "area": "日本橋", "genre": "茶懐石",
        "dish": "裏千家茶道御用達・季節の茶懐石コース",
        "story_en": "The Essence of Cha-Kaiseki (Urasenke Tea Tradition): Rooted in Kyoto's tea ceremony hospitality ('Ichigo Ichie'—one lifetime, one encounter), every vessel, broth, and seasonal delicacy is presented with quiet reverence and timeless beauty.",
        "story_ja": "裏千家茶道御用達として百年以上受け継がれる茶懐石の最高峰。「一期一会」の心と、名工の器に映える繊細な季節の滋味、研ぎ澄まされた出汁の美学が心静かな感動をもたらします。",
        "phrase_en": "\"Cha-Kaiseki embodies 'Ichigo Ichie'—treasuring this once-in-a-lifetime gathering through seasonal flavors, artisan vessels, and tranquil hospitality.\"",
        "phrase_kana": "チャカイセキ エンボディーズ イチゴイチエ、トレジャリング ジス ワンス イン ア ライフタイム ギャザリング。",
        "phrase_ja": "「茶懐石は『一期一会』の心を体現するおもてなし料理です。名工の器と四季の移ろいを心ゆくまでご堪能ください。」",
        "pairing": "Kyoto Fushimi Daiginjo & Ceremonial Matcha ／ 京都伏見の大吟醸・お薄（抹茶）"
    },
    {
        "no": 50, "name": "銀座 くらはし（新橋）", "area": "新橋", "genre": "割烹料理",
        "dish": "旬の鮮魚お造り・丹波黒豆と季節椀",
        "story_en": "Heartfelt Seasonal Kappo: Fresh wild sashimi carved to highlight peak seasonal texture, complemented by plump glossy Tamba black soybeans and an aromatic clear seasonal bowl crafted with quiet precision.",
        "story_ja": "目利きが選んだ旬の天然鮮魚のお造りと、ふっくら艶やかに炊き上げた丹波黒豆、そして季節の香りを閉じ込めた一番出汁のお椀。職人の温かな手仕事が光る隠れ家割烹です。",
        "phrase_en": "\"Tonight's sashimi highlights Japan's peak seasonal catch, followed by tender Tamba black soybeans and our freshly brewed seasonal dashi bowl.\"",
        "phrase_kana": "トゥナイツ サシミ ハイライツ ジャパンズ ピーク シーズナル キャッチ、フォロウド バイ タンバ ブラック ソイビーンズ。",
        "phrase_ja": "「今夜の旬魚のお造りと、ふっくら炊き上げた丹波黒豆、季節のお椀でございます。旬の香りをお楽しみください。」",
        "pairing": "Smooth Junmai Ginjo Sake ／ 柔らかな口当たりの純米吟醸"
    },
    {
        "no": 51, "name": "銀座 炭火焼鳥 かしわ", "area": "銀座", "genre": "焼鳥",
        "dish": "比内地鶏の極上つくね・紀州備長炭焼",
        "story_en": "Artisanal Hinai-Jidori Tsukune: Coarsely hand-minced Akita Hinai-Jidori chicken blended with delicate cartilage for subtle crunch, grilled over glowing Kishu binchotan charcoal and brushed with our richly reduced tare glaze.",
        "story_ja": "秋田産比内地鶏の旨味を凝縮し、軟骨の軽快な食感をアクセントに加えた極上つくね。紀州備長炭の香り高い煙を纏わせ、秘伝のタレで艶やかに焼き上げた銀座の逸品です。",
        "phrase_en": "\"This is our hand-minced Hinai-Jidori tsukune, charcoal-grilled over Kishu binchotan with rich sweet-soy glaze. Enjoy the juicy crunch!\"",
        "phrase_kana": "ジス イズ アワ ハンド ミンスト ヒナイジドリ ツクネ、チャコール グリルド オーヴァー キシュウ ビンチョウタン。",
        "phrase_ja": "「紀州備長炭で焼き上げた比内地鶏の極上つくねです。香ばしい炭の香りとジューシーな食感をお楽しみください。」",
        "pairing": "Dry Japanese Highball or Red Wine ／ キレのあるジャパニーズハイボール・赤ワイン"
    },
    {
        "no": 52, "name": "神楽坂 虎白", "area": "神楽坂", "genre": "日本料理",
        "dish": "ミシュラン三つ星・トリュフやキャビア香る和食",
        "story_en": "Three-Michelin-Star Innovative Kaiseki: Honoring the sacred foundation of Japanese dashi while boldly weaving world delicacies—such as black truffle and caviar—into poetic, one-of-a-kind dishes you can experience nowhere else on earth.",
        "story_ja": "ミシュラン三つ星に輝く神楽坂の革新日本料理。揺るぎない和の出汁を軸に、トリュフやキャビアといった世界の美食食材を繊細な和の感性で融合させた、唯一無二の独創懐石です。",
        "phrase_en": "\"We honor traditional Japanese dashi while pairing it with aromatic truffle and caviar to create a completely new harmony of flavors.\"",
        "phrase_kana": "ウィー オナー トラディショナル ジャパニーズ ダシ ワイル ペアリング イット ウィズ トリュフ アンド キャビア。",
        "phrase_ja": "「伝統の和出汁を軸に、芳醇なトリュフやキャビアを調和させた当店ならではの新しい日本料理の調べをお楽しみください。」",
        "pairing": "Vintage Champagne or Grand Cru Burgundy ／ ヴィンテージシャンパン・特級ブルゴーニュ"
    },
    {
        "no": 53, "name": "神楽坂 鮨 心（こころ）", "area": "神楽坂", "genre": "江戸前鮨",
        "dish": "丁寧な江戸前仕事のコハダ・煮蛤・雲丹",
        "story_en": "Heartfelt Edomae Classics in Kagurazaka: Precision-cured Kohada, sweet simmered Hamaguri clam glazed with rich clam reduction, and creamy Hokkaido sea urchin—each piece crafted with quiet devotion at our intimate counter.",
        "story_ja": "神楽坂の粋な路地に佇む本格江戸前鮨。丁寧な酢締めの小鰭、濃厚なツメを纏うふっくら煮蛤、口どけ滑らかな極上雲丹まで、一貫ごとに職人の真心が宿る正統派の味わいです。",
        "phrase_en": "\"Here are three classics of Edomae craft—cured Kohada, sweet simmered clam, and creamy Hokkaido sea urchin. Each is already brushed with seasoning.\"",
        "phrase_kana": "ヒア アー スリー クラシックス オブ エドマエ クラフト、キュアード コハダ、シマード クラム、アンド ホッカイドウ シーアーチン。",
        "phrase_ja": "「丁寧な江戸前仕事で仕上げた小鰭・煮蛤・北海道産雲丹でございます。そのまま一貫ずつお召し上がりください。」",
        "pairing": "Crisp Junmai Ginjo Sake ／ すっきりとした純米吟醸"
    },
    {
        "no": 54, "name": "銀座 蓮 三四七（旧 神楽坂 蓮）", "area": "銀座", "genre": "日本料理・割烹",
        "dish": "旬の厳選素材を活かしたミシュラン星付き懐石",
        "story_en": "Pure Expression of Japan's Micro-Seasons: Guided by serene restraint and refined dashi technique, every plate highlights peak seasonal fish and heirloom vegetables with crystalline clarity and heartfelt hospitality.",
        "story_ja": "厳選された旬の天然魚と伝統野菜の持ち味を、研ぎ澄まされた出汁と引き算の美学で引き出す星付き懐石。銀座の静謐な空間で、日本の四季の奥深さを堪能していただけます。",
        "phrase_en": "\"Our cuisine follows Japan's philosophy of 'subtraction'—removing all excess so the pure taste of each seasonal ingredient shines through.\"",
        "phrase_kana": "アワ キュイジーヌ フォローズ ジャパンズ フィロソフィー オブ サブトラクション、ソー ザ ピュア テイスト シャインズ。",
        "phrase_ja": "「余計なものを削ぎ落とし、旬の素材本来の旨味を最大限に輝かせる『引き算の日本料理』をお楽しみください。」",
        "pairing": "Elegant Junmai Daiginjo or White Wine ／ 繊細な純米大吟醸・エレガントな白ワイン"
    },
    {
        "no": 55, "name": "目黒 鳥しき", "area": "目黒", "genre": "焼鳥",
        "dish": "日本最高峰の近火の強火・伊達鶏の炭火串",
        "story_en": "The Pinnacle of Yakitori ('Chikabi-no-Tsuyobi'): Master-grilled just millimeters above intense Kishu binchotan embers—our signature close-fire technique locks explosive juiciness inside Fukushima Date-dori chicken while perfuming the skin with smoky crispness.",
        "story_ja": "日本最高峰の焼鳥と称される「近火の強火」。紀州備長炭の極限の火力で福島産伊達鶏を一気呵成に焼き上げ、肉汁を完璧に閉じ込める神業の火入れが世界中の美食家を唸らせます。",
        "phrase_en": "\"We grill Fukushima Date-dori millimeters above blazing white charcoal—our 'close-fire' method seals in extraordinary juiciness and smoky aroma.\"",
        "phrase_kana": "ウィー グリル ダテドリ ミリメーターズ アバヴ ブレイジング ホワイト チャコール、アワ クロース ファイア メソッド。",
        "phrase_ja": "「紀州備長炭の『近火の強火』で肉汁を完璧に閉じ込めた伊達鶏の串です。焼き立ての極上の香ばしさをどうぞ。」",
        "pairing": "Dry Sake or Fine Burgundy Red ／ 辛口純米酒・ブルゴーニュ赤ワイン"
    },
    {
        "no": 56, "name": "中目黒 料理屋かめ田（旧 いふう）", "area": "中目黒", "genre": "日本料理・和ビストロ",
        "dish": "名物 炭火焼きと季節の土鍋ご飯コース",
        "story_en": "Charcoal Craft & Clay-Pot Donabe Rice: Seasonal ingredients seared over fragrant charcoal, culminating in our signature earthenware donabe rice cooked fresh to order—where glistening grains absorb seasonal umami and crispy golden rice crust (okoge).",
        "story_ja": "中目黒で愛される洗練の日本料理。香ばしい炭火焼き料理の数々と、コースの締めくくりに土鍋でふっくら炊き上げる季節の炊き込みご飯は、香ばしいおこげまで感動を呼ぶ名物です。",
        "phrase_en": "\"Our seasonal rice is freshly steamed in this traditional clay donabe pot. Don't miss the crispy, caramelized 'okoge' rice at the bottom!\"",
        "phrase_kana": "アワ シーズナル ライス イズ フレッシュリー スチームド イン ジス ドナベ ポット。ドント ミス ザ クリスピー オコゲ。",
        "phrase_ja": "「ご注文ごとに土鍋でふっくら炊き上げた季節の土鍋ご飯です。底にできる香ばしい『おこげ』もぜひお楽しみください。」",
        "pairing": "Natural Wine or Artisanal Junmai Sake ／ ナチュラルワイン・こだわり純米酒"
    },
    {
        "no": 57, "name": "神楽坂 石かわ", "area": "神楽坂", "genre": "日本料理・懐石",
        "dish": "日本の四季を五感で味わう至高の懐石コース",
        "story_en": "Three-Michelin-Star Serenity in Kagurazaka: Rooted in quiet reverence for nature's bounty, every course—from pristine dashi to charcoal-kissed seasonal seafood—awakens all five senses in a timeless celebration of Japanese warmth and precision.",
        "story_ja": "神楽坂の石畳の先に佇むミシュラン三つ星の名店。自然の恵みへの深い敬意と、五感すべてに響く優美な出汁と炭火の仕事が、言葉を超えた日本のおもてなしの極致を届けます。",
        "phrase_en": "\"Every dish tonight is crafted to honor Japan's fleeting season with quiet warmth—please enjoy the aroma, warmth, and delicate balance.\"",
        "phrase_kana": "エヴリ ディッシュ トゥナイト イズ クラフテッド トゥ オナー ジャパンズ フリーティング シーズン。",
        "phrase_ja": "「移ろいゆく日本の四季への敬意を込めた今夜の懐石でございます。香り・温度・繊細な余韻を五感でお楽しみください。」",
        "pairing": "Rare Artisanal Daiginjo Sake ／ 蔵元厳選の希少大吟醸"
    },
    {
        "no": 58, "name": "京都 祇園 さゝ木", "area": "京都・祇園", "genre": "割烹・日本料理",
        "dish": "ミシュラン三つ星・劇場型カウンター懐石",
        "story_en": "Kyoto's Three-Star Culinary Theater: Around our sweeping stage-like wooden counter, live charcoal roasting, bread-oven aromas, and rhythmic culinary artistry transform traditional Kyoto kaiseki into an exhilarating, unforgettable live performance.",
        "story_ja": "京都祇園が世界に誇る「さゝ木劇場」。舞台のような大カウンターの目の前で繰り広げられる炭火や窯焼きのライブ感と、圧倒的な技・遊び心が織りなすミシュラン三つ星の感動体験です。",
        "phrase_en": "\"Welcome to our culinary theater! Watch our chefs roast tonight's seasonal delicacies live right before your eyes for maximum aroma and excitement.\"",
        "phrase_kana": "ウェルカム トゥ アワ カリナリー シアター！ウォッチ アワ シェフズ ロースト トゥナイツ デリカシーズ ライブ。",
        "phrase_ja": "「ようこそ『さゝ木劇場』へ！目の前で繰り広げられる炭火のライブ感と、出来立ての香り・臨場感をお楽しみください。」",
        "pairing": "Prestige Champagne & Kyoto Sake Pairing ／ プレステージシャンパン＆京都地酒ペアリング"
    },
    {
        "no": 59, "name": "京都 菊乃井 本店", "area": "京都・東山", "genre": "京懐石",
        "dish": "ミシュラン三つ星・伝統の美を極めた京懐石",
        "story_en": "Kyoto Kaiseki Perfection in Higashiyama (Since 1912): Drawn from our sacred subterranean well water, our luminous dashi and poetic Hassun platters showcase Kyoto's seasonal festivals, heirloom vegetables, and centuries of imperial aesthetic harmony.",
        "story_ja": "東山の静寂に抱かれる京都料亭の最高峰。敷地内の名水で引く繊細な京出汁と、古都の歳時記を美しく映し出す季節の八寸が、世界に誇る京懐石の伝統美を伝えます。",
        "phrase_en": "\"Our dashi is brewed with pure spring water from Higashiyama, and this seasonal Hassun platter reflects Kyoto's poetic festivals and nature.\"",
        "phrase_kana": "アワ ダシ イズ ブリュード ウィズ ピュア スプリング ウォーター フロム ヒガシヤマ。ジス ハッスン リフレクツ キョウトズ ネイチャー。",
        "phrase_ja": "「東山の名水で引いた京出汁と、古都・京都の歳時記と自然の美しさを映し出した季節の八寸でございます。」",
        "pairing": "Kyoto Fushimi Junmai Daiginjo ／ 京都伏見の極上純米大吟醸"
    },
    {
        "no": 60, "name": "京都 南禅寺 瓢亭", "area": "京都・左京区", "genre": "懐石・朝がゆ",
        "dish": "創業400年の名物瓢亭玉子・極上朝がゆ",
        "story_en": "400 Years of Kyoto Tea-House Heritage: Beginning as a resting teahouse for Nanzen-ji pilgrims four centuries ago, we serve our legendary soft-yolk 'Hyotei Tamago' egg and serene morning rice porridge drizzled with velvety dashi-kuzu glaze.",
        "story_ja": "南禅寺の参拝客の茶店として創業400年余の歴史を刻む伝説的名料亭。半熟の黄身が宝石のように輝く名物「瓢亭玉子」と、特製あんをかけて味わう清らかな「朝がゆ」は京都文化の象徴です。",
        "phrase_en": "\"This is our 400-year-old signature, Hyotei Tamago—perfectly soft-boiled with a jewel-like yolk. Enjoy our morning porridge with warm dashi glaze.\"",
        "phrase_kana": "ジス イズ アワ フォーハンドレッド イヤー オールド シグネチャー、ヒョウテイ タマゴ。エンジョイ ウィズ ウォーム ダシ グレイズ。",
        "phrase_ja": "「創業400年の伝統を受け継ぐ名物『瓢亭玉子』と、香り高い特製あんを添えて味わう極上の朝がゆでございます。」",
        "pairing": "Uji Gyokuro Tea or Crisp Kyoto Sake ／ 宇治の極上玉露・京都の淡麗吟醸酒"
    },
    {
        "no": 61, "name": "京都 祇園 末友", "area": "京都・祇園", "genre": "京懐石",
        "dish": "八坂神社の水で引く一番出汁・季節の八寸",
        "story_en": "Sacred Yasaka Shrine Water & Kyoto Craft: Our delicate Ichiban Dashi is drawn using pure underground water shared with historic Yasaka Shrine—yielding an extraordinary soft sweetness that elevates every seasonal Kyoto delicacy.",
        "story_ja": "祇園・八坂神社と同じ清らかな地下水（名水）を用いて引く、驚くほどまろやかな一番出汁。茶懐石の精神を宿す端正な八寸とともに、京都の土地の恵みをそのまま味わえる名割烹です。",
        "phrase_en": "\"We brew this clear dashi using the same pure underground water as historic Yasaka Shrine—notice its remarkably soft, lingering sweetness.\"",
        "phrase_kana": "ウィー ブリュー ジス クリア ダシ ユージング ザ ピュア アンダーグラウンド ウォーター オブ ヤサカ シュライン。",
        "phrase_ja": "「八坂神社と同じ清らかな地下水で引いた一番出汁です。京都の名水ならではの柔らかな甘みと余韻をご堪能ください。」",
        "pairing": "Delicate Kyoto Junmai Daiginjo ／ 柔らかな伏見の純米大吟醸"
    },
    {
        "no": 62, "name": "京都 侘家古暦堂 祇園本店", "area": "京都・祇園", "genre": "焼鳥・鶏懐石",
        "dish": "丹波黒鶏の炭火串・名物石焼親子丼",
        "story_en": "Gion Charcoal Chicken & Sizzling Stone-Pot Oyakodon: Flavorful Kyoto Tamba Kurodori chicken grilled over charcoal, paired with our theatrical sizzling stone-pot Oyakodon—where rich red-yolk eggs are folded tableside into bubbling dashi rice.",
        "story_ja": "花見小路の風情ある町家で味わう鶏料理の名店。旨味豊かな丹波黒鶏の炭火焼鳥と、熱々の石鍋にこだわりの赤卵を目の前で絡めて仕上げる名物「石焼親子丼」が海外客にも大人気です。",
        "phrase_en": "\"Watch as we fold fresh rich egg into our sizzling stone-pot Oyakodon tableside—mix gently and enjoy the savory crispy rice crust!\"",
        "phrase_kana": "ウォッチ アズ ウィー フォールド フレッシュ エッグ イントゥ アワ シズリング ストーンポット オヤコドン。",
        "phrase_ja": "「熱々の石鍋にこだわり卵を目の前で絡めて仕上げる名物『石焼親子丼』です。香ばしいおこげとご一緒にどうぞ！」",
        "pairing": "Kyoto Craft Beer or Chilled Junmai ／ 京都クラフトビール・冷酒純米"
    },
    {
        "no": 63, "name": "京都 祇園 天ぷら 八坂圓堂", "area": "京都・祇園", "genre": "天ぷら会席",
        "dish": "名物トウモロコシ天ぷら・京野菜と瀬戸内魚介",
        "story_en": "Kyoto-Style Light Tempura (Since 1885): Unlike heavy Tokyo sesame-oil frying, our Kyoto tempura uses pure cottonseed oil for an ethereal, zero-grease crunch—showcasing our beloved sweet corn tempura, heirloom Kyo-yasai vegetables, and Seto Inland seafood.",
        "story_ja": "明治18年創業、祇園の風情溢れる京天ぷらの名門。軽やかな最高級綿実油で揚げる名物「トウモロコシの天ぷら」や瑞々しい京野菜、瀬戸内の鮮魚を、宇治抹茶塩と天つゆで上品に味わいます。",
        "phrase_en": "\"Kyoto tempura is fried in pure cottonseed oil for a remarkably light crunch. Try our signature sweet corn tempura with a pinch of Uji matcha salt!\"",
        "phrase_kana": "キョウト テンプラ イズ フライド イン ピュア コットンシード オイル。トライ アワ スウィート コーン ウィズ マッチャ ソルト。",
        "phrase_ja": "「軽やかな綿実油で揚げた京天ぷらです。名物の甘いトウモロコシの天ぷらを、ぜひ宇治抹茶塩でお召し上がりください。」",
        "pairing": "Champagne or Kyoto Dry Junmai ／ シャンパーニュ・京都の辛口純米酒"
    },
    {
        "no": 64, "name": "京都 嵐山 吉兆", "area": "京都・嵐山", "genre": "日本料理",
        "dish": "世界に誇る嵐山の最高峰日本料理・器と旬",
        "story_en": "The Zenith of Japanese Hospitality in Arashiyama: Overlooking the emerald Katsura River and Arashiyama mountains, every course unites museum-worthy antique vessels, transcendent seasonal dashi, and the timeless grace of Japan's grandest ryotei.",
        "story_ja": "嵐山・大堰川の絶景を望み、世界各国の要人をも魅了してきた日本料理の最高峰。国宝級の名器と四季折々の極上食材、そして一期一会の設えが織りなす生涯忘れ得ぬ感動の舞台です。",
        "phrase_en": "\"Each antique vessel and seasonal delicacy is chosen to mirror today's Arashiyama scenery—we wish you an unforgettable moment of Japanese beauty.\"",
        "phrase_kana": "イーチ アンティーク ヴェッセル アンド シーズナル デリカシー イズ チョーズン トゥ ミラー アラシヤマ シーナリー。",
        "phrase_ja": "「今日の嵐山の景色と響き合う名器と旬の滋味をご用意いたしました。日本の美の極致を心ゆくまでご堪能ください。」",
        "pairing": "Prestige Vintage Champagne & Rare Sake ／ 最高峰シャンパーニュ・秘蔵大吟醸"
    },
    {
        "no": 65, "name": "京都 緒方", "area": "京都・下京区", "genre": "日本料理",
        "dish": "間人蟹・旬の素材の力を極限まで引き出す割烹",
        "story_en": "Elemental Purity of Peak Ingredients: Celebrated for legendary winter Taiza snow crab and wild seasonal treasures, Chef Ogata strips away ornamentation—using only fire, water, and salt to unleash the breathtaking life force of each ingredient.",
        "story_ja": "幻の間人（たいざ）蟹をはじめ、日本各地の極上食材の生命力を極限まで引き出す京都随一の名割烹。装飾を排し、炭火・塩・水のみで素材の真髄をストレートに届ける潔い美学が胸を打ちます。",
        "phrase_en": "\"Tonight we feature prized Taiza snow crab prepared with minimal seasoning—allowing the pure, extraordinary sweetness of the sea to speak for itself.\"",
        "phrase_kana": "トゥナイト ウィー フィーチャー プライズド タイザ スノークラブ プリペアド ウィズ ミニマル シーズニング。",
        "phrase_ja": "「今夜は幻の間人蟹を最小限の調味で仕立てました。極上素材が持つ圧倒的な甘みと生命力をそのままお味わいください。」",
        "pairing": "Refined Junmai Daiginjo or White Burgundy ／ 研ぎ澄まされた大吟醸・白ブルゴーニュ"
    },
    {
        "no": 66, "name": "京都 祇園 にしかわ", "area": "京都・祇園", "genre": "会席料理",
        "dish": "坪庭を望む数寄屋造り・鯖寿司と季節椀",
        "story_en": "Sukiya-Style Elegance & Signature Saba Sushi: Set beside a tranquil moss courtyard in Gion, our refined kaiseki shines with luminous seasonal dashi and thick, glistening cured mackerel sushi (Saba-zushi) wrapped in delicate white kelp.",
        "story_ja": "祇園の美しい坪庭を望む数寄屋造りの名店。繊細な京出汁のお椀と、脂の乗った肉厚の鯖を白板昆布で美しく包んだ名物「鯖寿司」が、古都の雅な余韻を心に残します。",
        "phrase_en": "\"Please enjoy our signature Kyoto Saba-zushi—plump cured mackerel draped in translucent white kelp—while taking in our tranquil courtyard garden.\"",
        "phrase_kana": "プリーズ エンジョイ アワ シグネチャー キョウト サバズシ、プランプ キュアード マッケレル ドレイプト イン ホワイト ケルプ。",
        "phrase_ja": "「坪庭の風情とともに、白板昆布を纏わせた京都名物の肉厚『鯖寿司』と季節のお椀をお楽しみください。」",
        "pairing": "Kyoto Dry Junmai Ginjo ／ 京都の端麗純米吟醸"
    },
    {
        "no": 67, "name": "京都 鮨 まつもと", "area": "京都・祇園", "genre": "江戸前鮨",
        "dish": "新橋しみづ直伝の赤酢握り・明石の天然白身",
        "story_en": "Edomae Mastery Meets Akashi Sea Treasures: Trained at Tokyo's legendary Shinbashi Shimizu, our counter unites crisp, assertive red-vinegar shari with the finest wild white fish from Akashi Strait—a rare marriage of Tokyo technique and Kansai seafood.",
        "story_ja": "東京・新橋しみづ直伝のキレのある赤酢シャリと、潮流豊かな明石海峡で獲れる極上の天然白身魚が出会う祇園の名鮨店。江戸前の粋と関西の海の幸が織りなす唯一無二の握りです。",
        "phrase_en": "\"We unite classic Tokyo red-vinegar shari with wild white fish caught in the swift tides of Akashi Strait—celebrating the best of both East and West.\"",
        "phrase_kana": "ウィー ユナイト クラシック トウキョウ レッド ビネガー シャリ ウィズ ワイルド ホワイト フィッシュ フロム アカシ。",
        "phrase_ja": "「江戸前直伝の赤酢シャリと、明石海峡の極上天然白身が出会う一貫です。東西の美食の融合をお楽しみください。」",
        "pairing": "Dry Junmai Sake or Blanc de Blancs ／ キレのある純米酒・ブラン・ド・ブラン"
    },
    {
        "no": 68, "name": "北新地 弧柳", "area": "大阪・北新地", "genre": "日本料理",
        "dish": "浪速割烹の精神を受け継ぐ魚・野菜の共演",
        "story_en": "Modern Naniwa Kappo Mastery: Rooted in Osaka's proud merchant-city food culture ('Kuidaore'), we celebrate vibrant local fish and heirloom Naniwa vegetables with bold, crystalline dashi and warm counter hospitality.",
        "story_ja": "大阪・浪速割烹の伝統精神を現代に昇華する北新地の名店。瀬戸内・近海の極上鮮魚と個性豊かななにわ伝統野菜を、キレのある出汁と温かなカウンターのもてなしで表現します。",
        "phrase_en": "\"Welcome to Naniwa Kappo—Osaka's vibrant culinary tradition celebrating pristine coastal fish, heirloom local vegetables, and rich savory dashi.\"",
        "phrase_kana": "ウェルカム トゥ ナニワ カッポウ、オオサカズ ヴァイブラント カリナリー トラディション。",
        "phrase_ja": "「大阪の粋『浪速割烹』へようこそ。近海の極上鮮魚となにわ伝統野菜の力強い共演をどうぞお楽しみください。」",
        "pairing": "Kansai Artisanal Junmai Ginjo ／ 関西蔵元のこだわり純米吟醸"
    },
    {
        "no": 69, "name": "北新地 寿し処 黒杉", "area": "大阪・北新地", "genre": "江戸前鮨",
        "dish": "ミシュラン星獲得・丁寧な仕込みの江戸前握り",
        "story_en": "Michelin-Starred Counter Craft in Kitashinchi: Blending refined Edomae curing and aging techniques with Kansai's abundant seasonal seafood, our intimate counter serves jewel-like nigiri calibrated to perfection.",
        "story_ja": "大阪・北新地を代表するミシュラン星付きの江戸前鮨。繊細な熟成や締めといった正統派の江戸前仕事に、関西ならではの極上ネタと温かなおもてなしが調和する至福のカウンターです。",
        "phrase_en": "\"Each piece combines traditional Edomae aging techniques with the freshest seasonal catch from Western Japan. Please enjoy it directly by hand or chopsticks.\"",
        "phrase_kana": "イーチ ピース コンバインズ トラディショナル エドマエ エイジング テクニークス ウィズ ザ フレッシェスト キャッチ。",
        "phrase_ja": "「丁寧な江戸前の熟成仕事と西日本の極上鮮魚を合わせた一貫です。お箸でも手でもお好きなようにお召し上がりください。」",
        "pairing": "Crisp Champagne or Chilled Daiginjo ／ シャンパーニュ・冷酒大吟醸"
    },
    {
        "no": 70, "name": "大阪 本湖月", "area": "大阪・中央区", "genre": "日本料理",
        "dish": "日本屈指の伝統美・器と旬が織りなす極上会席",
        "story_en": "Osaka's Crown Jewel of Traditional Kaiseki: Revered across Japan for museum-grade antique pottery and deeply soulful seasonal cooking, every plate tells a quiet story of artisanal beauty, warmth, and timeless culinary devotion.",
        "story_ja": "日本全国から美食家が巡礼する大阪・法善寺横丁の名門。名工による骨董の器に映える凛とした旬の料理と、静かで温かなもてなしが、日本料理の真髄を深く心に刻みます。",
        "phrase_en": "\"We serve tonight's seasonal delicacies on cherished antique vessels—please savor both the delicate flavors and the centuries of artistry in your hands.\"",
        "phrase_kana": "ウィー サーヴ トゥナイツ シーズナル デリカシーズ オン チェリッシュド アンティーク ヴェッセルズ。",
        "phrase_ja": "「大切に受け継いできた骨董の器に、今夜の旬の滋味を盛り付けました。器の手触りと料理の調和をどうぞご堪能ください。」",
        "pairing": "Classic Aged Junmai Sake ／ 風格ある熟成純米酒"
    },
    {
        "no": 71, "name": "北新地 野口太郎", "area": "北新地", "genre": "割烹・日本料理",
        "dish": "独創的な発想で織りなす極上割烹コース",
        "story_en": "Playful, Creative Kitashinchi Kappo: Anchored in authentic Japanese broth and seasonal seafood yet sparked with joyful creativity—including our unforgettable truffle-scented delicacies and soulful late-night ramen finale.",
        "story_ja": "確かな和食の技に遊び心と独創性を吹き込む、北新地きっての予約困難割烹。驚きと笑顔が生まれる革新的な一皿の数々で、記憶に残る大阪の夜を演出します。",
        "phrase_en": "\"Our kappo blends traditional Japanese craft with playful modern surprises—we hope every single course brings a smile to your table!\"",
        "phrase_kana": "アワ カッポウ ブレンズ トラディショナル ジャパニーズ クラフト ウィズ プレイフル モダン サプライズ。",
        "phrase_ja": "「伝統の和食の技に、心躍る遊び心を添えた独創割烹です。一皿ごとの驚きと笑顔をお楽しみください！」",
        "pairing": "Champagne & Creative Wine Pairing ／ シャンパーニュ・独創ワインペアリング"
    },
    {
        "no": 72, "name": "心斎橋 桝田", "area": "大阪・心斎橋", "genre": "会席料理",
        "dish": "四季折々の浪速割烹・遊び心溢れる八寸",
        "story_en": "Seasonal Naniwa Elegance in Shinsaibashi: Our colorful Hassun appetizer platter captures Osaka's festive seasons in miniature—each jewel-like bite crafted from peak local seafood and vegetables with playful artistry.",
        "story_ja": "心斎橋で愛されるミシュラン星付きの浪速割烹。季節の風物詩を色鮮やかに表現した遊び心溢れる「八寸」は、蓋を開けた瞬間に歓声が上がる美しさと繊細な味わいを誇ります。",
        "phrase_en": "\"This seasonal Hassun platter is a miniature portrait of Japan's current season—please enjoy each bite like discovering tiny culinary treasures.\"",
        "phrase_kana": "ジス シーズナル ハッスン プラッター イズ ア ミニチュア ポートレイト オブ ジャパンズ カレント シーズン。",
        "phrase_ja": "「日本の四季を小さな器に映した遊び心溢れる八寸でございます。宝箱を味わうように一品ずつお楽しみください。」",
        "pairing": "Aromatic Junmai Ginjo Sake ／ 香り華やかな純米吟醸"
    },
    {
        "no": 73, "name": "北新地 焼鳥 市松", "area": "大阪・北新地", "genre": "焼鳥",
        "dish": "比内地鶏をコースで堪能するミシュラン焼鳥",
        "story_en": "Michelin-Starred Hinai-Jidori Yakitori Kaiseki: Elevating yakitori into a full fine-dining course—each skewer of Akita Hinai-Jidori is charcoal-grilled to exact precision alongside creative seasonal small plates and fine wines.",
        "story_ja": "焼鳥を極上のガストロノミーへと昇華させた北新地のミシュラン星付き名店。秋田産比内地鶏の多彩な部位を繊細な火入れでコース仕立てにし、ワインや日本酒との極上の調和をお届けします。",
        "phrase_en": "\"We present Akita Hinai-Jidori as a full fine-dining course—each cut is grilled over white charcoal to highlight its unique texture and rich umami.\"",
        "phrase_kana": "ウィー プレゼンツ アキタ ヒナイジドリ アズ ア フル ファインダイニング コース。",
        "phrase_ja": "「秋田産比内地鶏の多彩な部位をコース仕立てでご堪能いただく焼鳥割烹です。部位ごとの食感と旨味の違いをお楽しみください。」",
        "pairing": "Burgundy Red & Artisanal Sake Pairing ／ ブルゴーニュ赤ワイン＆厳選日本酒"
    },
    {
        "no": 74, "name": "北新地 味神田川（神田川グループ）", "area": "大阪・北新地", "genre": "日本料理・割烹",
        "dish": "伝統の関西割烹・季節の鍋とお造り",
        "story_en": "Iconic Kansai Kappo Heritage: Continuing the celebrated spirit of Osaka's legendary culinary house, we present glistening wild sashimi and heartwarming seasonal hot-pot dishes steeped in deeply comforting kelp-and-bonito dashi.",
        "story_ja": "大阪・北新地で名を馳せる関西割烹の名門。目利きが誇る極上のお造りと、昆布と鰹の旨味が沁み渡る季節の鍋料理に、浪速ならではの温かな心意気と確かな技が息づきます。",
        "phrase_en": "\"This is classic Kansai Kappo—rich, comforting kelp dashi and pristine seasonal sashimi served with warm Osaka hospitality.\"",
        "phrase_kana": "ジス イズ クラシック カンサイ カッポウ、リッチ コンフォート ケルプ ダシ アンド プリスティン サシミ。",
        "phrase_ja": "「昆布出汁の深い旨味が生きる伝統の関西割烹です。旬のお造りと温かなお鍋を大阪のおもてなしとともにお楽しみください。」",
        "pairing": "Smooth Warmed Sake or Junmai Ginjo ／ まろやかな燗酒・純米吟醸"
    },
]

# =====================================================================
# 汎用サンプル 2種（新規開拓・どんな和食店にもすぐ添付できる万能カード）
# =====================================================================
UNIVERSAL_SAMPLES = [
    {
        "filename": "和魂洋才_汎用サンプル_高級料亭・懐石向け.png",
        "badge": "高級料亭・京懐石・旅館向け 見本サンプル",
        "title_sub": "LUXURY KAISEKI & RYOTEI SAMPLE",
        "name": "【見本】季節の懐石コース ＆ 一番出汁のお椀",
        "area": "銀座・京都・高級旅館 導入モデル",
        "genre": "日本料理・懐石・茶懐石",
        "dish": "利尻昆布と本枯節の一番出汁お椀 ／ 季節の八寸",
        "story_en": "Ichiban Dashi (The Soul of Kaiseki): Drawn moments before serving from two-year-aged Rishiri kelp and freshly shaved bonito flakes. Its crystalline aroma frames Japan's micro-seasons without masking nature's delicate gift.\nSeasonal Hassun: A poetic curation of mountain-and-sea delicacies honoring 'Ichigo Ichie' (treasuring a once-in-a-lifetime encounter).",
        "story_ja": "【極上一番出汁のお椀】熟成利尻昆布と削りたての本枯節から引く黄金の出汁が、四季の食材の繊細な甘みを引き立てます。\n【季節の八寸】日本の二十四節気と「一期一会」の心を優美な器に映し出した、日本の美意識の結晶です。",
        "phrase_en": "\"Before we open the lid, do you have any food allergies? Please savor the delicate aroma of our freshly brewed kelp-and-bonito dashi first—it is the heart of Japanese cuisine.\"",
        "phrase_kana": "ビフォー ウィー オープン ザ リッド、ドゥー ユー ハヴ エニィ フード アラジーズ？ プリーズ セイヴァー ザ デリケート アロマ オブ アワ ダシ ファースト。",
        "phrase_ja": "「蓋を開ける前にアレルギーはございませんか？まず引き立ての一番出汁の香りをお楽しみください。日本料理の真髄でございます。」",
        "pairing": "※お品書き英訳（25,000円〜）＋ホール用指差しガイド＋研修は国の補助金（最大2/3補助）対象です"
    },
    {
        "filename": "和魂洋才_汎用サンプル_ミドルアッパー専門店向け.png",
        "badge": "カウンター鮨・天ぷら・焼鳥・割烹向け 見本サンプル",
        "title_sub": "COUNTER SUSHI, TEMPURA & YAKITORI SAMPLE",
        "name": "【見本】職人技が5秒で伝わるカウンター接客カンペ",
        "area": "客単価8,000円〜2万円 実力派専門店モデル",
        "genre": "江戸前鮨・天ぷら・炭火焼鳥・割烹",
        "dish": "紀州備長炭の炭火焼 ／ 豊洲直送の熟成鮮魚・江戸前握り",
        "story_en": "Artisanal Counter Craft: Whether searing heritage poultry millimeters above white Kishu binchotan charcoal, frying seasonal seafood inside a whisper-thin tempura veil, or pairing aged wild fish with warm red-vinegar shari—translating the chef's quiet devotion turns a meal into a lifelong memory.",
        "story_ja": "【職人の手仕事を英語ストーリーに】紀州備長炭の火入れ、薄衣で蒸し揚げる天ぷら、熟成鮮魚と赤酢シャリの調和——ただ料理名を伝えるだけでなく「職人のこだわり」を5秒で添えるだけで、海外ゲストの感動と追加注文（日本酒・ペアリング）が劇的に変わります。",
        "phrase_en": "\"Seared over Kishu white charcoal—crispy outside and wonderfully juicy inside. Enjoy with a touch of freshly grated wasabi and our seasonal sake!\"",
        "phrase_kana": "シアード オーヴァー キシュウ ホワイト チャコール、クリスピー アウトサイド アンド ジューシー インサイド。エンジョイ ウィズ ア タッチ オブ ワサビ！",
        "phrase_ja": "「紀州備長炭で焼き上げました。外は香ばしく中はジューシーですので、おろしたての山葵と季節の日本酒でご一緒にどうぞ！」",
        "pairing": "※自店の看板料理3品お試しパック（4,980円税込）から、補助金2/3活用の全部入りスプリントまで対応"
    }
]


def render_html(item, is_universal=False):
    badge_text = item.get("badge") or f"貴店専用 英語ストーリー見本 ｜ {item['area']}・{item['genre']}"
    title_sub = item.get("title_sub") or f"BESPOKE OMOTE-NASHI ENGLISH CARD — NO.{item['no']}"
    story_en_html = item["story_en"].replace("\n", "<br>")
    story_ja_html = item["story_ja"].replace("\n", "<br>")
    return f"""<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="UTF-8">
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    width: 1080px;
    height: 1350px;
    font-family: "Hiragino Kaku Gothic ProN", "Noto Sans JP", sans-serif;
    background: radial-gradient(circle at top right, #1e293b 0%, #0b1120 55%, #060911 100%);
    color: #f8fafc;
    padding: 42px 48px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    position: relative;
    overflow: hidden;
  }}
  .gold-frame {{
    position: absolute;
    top: 18px; left: 18px; right: 18px; bottom: 18px;
    border: 1.5px solid rgba(212, 175, 55, 0.45);
    border-radius: 14px;
    pointer-events: none;
  }}
  .header {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    border-bottom: 1px solid rgba(212, 175, 55, 0.35);
    padding-bottom: 18px;
    z-index: 2;
  }}
  .brand {{
    font-family: "Hiragino Mincho ProN", serif;
    font-size: 24px;
    font-weight: 700;
    color: #d4af37;
    letter-spacing: 0.14em;
  }}
  .badge {{
    background: linear-gradient(135deg, rgba(212,175,55,0.22), rgba(180,83,9,0.25));
    border: 1px solid rgba(212, 175, 55, 0.65);
    color: #fde047;
    padding: 8px 18px;
    border-radius: 30px;
    font-size: 16px;
    font-weight: 700;
  }}
  .title-block {{
    margin-top: 18px;
    z-index: 2;
  }}
  .title-sub {{
    font-size: 15px;
    color: #94a3b8;
    letter-spacing: 0.15em;
    font-weight: 700;
    margin-bottom: 6px;
  }}
  .shop-name {{
    font-family: "Hiragino Mincho ProN", serif;
    font-size: 40px;
    font-weight: 700;
    color: #ffffff;
    line-height: 1.25;
    margin-bottom: 12px;
  }}
  .dish-pill {{
    display: inline-block;
    background: rgba(56, 189, 248, 0.12);
    border: 1px solid rgba(56, 189, 248, 0.45);
    color: #38bdf8;
    padding: 8px 18px;
    border-radius: 8px;
    font-size: 20px;
    font-weight: 700;
  }}
  .section-card {{
    background: rgba(15, 23, 42, 0.85);
    border: 1px solid rgba(212, 175, 55, 0.3);
    border-radius: 14px;
    padding: 24px 28px;
    margin-top: 18px;
    box-shadow: 0 12px 30px rgba(0, 0, 0, 0.45);
    z-index: 2;
  }}
  .sec-label {{
    font-size: 16px;
    font-weight: 800;
    color: #d4af37;
    letter-spacing: 0.08em;
    margin-bottom: 10px;
    display: flex;
    align-items: center;
    gap: 8px;
  }}
  .story-en {{
    font-family: Georgia, "Times New Roman", serif;
    font-size: 22px;
    line-height: 1.5;
    color: #f8fafc;
    margin-bottom: 14px;
  }}
  .story-ja {{
    font-size: 17px;
    line-height: 1.55;
    color: #cbd5e1;
    border-top: 1px dashed rgba(255, 255, 255, 0.15);
    padding-top: 12px;
  }}
  .phrase-card {{
    background: linear-gradient(135deg, rgba(12, 74, 110, 0.45) 0%, rgba(15, 23, 42, 0.92) 100%);
    border: 1.5px solid rgba(56, 189, 248, 0.55);
    border-radius: 14px;
    padding: 24px 28px;
    margin-top: 18px;
    z-index: 2;
  }}
  .phrase-en {{
    font-size: 24px;
    font-weight: 700;
    color: #7dd3fc;
    line-height: 1.42;
    margin-bottom: 10px;
  }}
  .phrase-kana {{
    font-size: 15px;
    color: #94a3b8;
    line-height: 1.45;
    margin-bottom: 10px;
  }}
  .phrase-ja {{
    font-size: 18px;
    color: #e2e8f0;
    font-weight: 600;
    line-height: 1.45;
  }}
  .pairing-box {{
    margin-top: 16px;
    background: rgba(212, 175, 55, 0.1);
    border-left: 4px solid #d4af37;
    border-radius: 0 8px 8px 0;
    padding: 14px 20px;
    font-size: 17px;
    color: #fde68a;
    font-weight: 600;
    z-index: 2;
  }}
  .footer {{
    margin-top: 18px;
    padding-top: 14px;
    border-top: 1px solid rgba(255, 255, 255, 0.15);
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: 15px;
    color: #94a3b8;
    z-index: 2;
  }}
  .footer-right {{
    color: #d4af37;
    font-weight: 700;
    text-align: right;
  }}
</style>
</head>
<body>
  <div class="gold-frame"></div>

  <div>
    <div class="header">
      <div class="brand">和魂洋才 ─ WAKONYOSAI ─</div>
      <div class="badge">{badge_text}</div>
    </div>

    <div class="title-block">
      <div class="title-sub">{title_sub}</div>
      <h1 class="shop-name">{item['name']}</h1>
      <div class="dish-pill">🍽 看板料理：{item['dish']}</div>
    </div>

    <div class="section-card">
      <div class="sec-label">✨ 外国人ゲストの心を掴む「英語ストーリー解説」（メニュー・Web・接客用）</div>
      <div class="story-en">{story_en_html}</div>
      <div class="story-ja">{story_ja_html}</div>
    </div>

    <div class="phrase-card">
      <div class="sec-label" style="color: #38bdf8;">🗣 そのまま言える！現場スタッフ用「5秒接客カンペ」</div>
      <div class="phrase-en">{item['phrase_en']}</div>
      <div class="phrase-kana">【カタカナ発音】{item['phrase_kana']}</div>
      <div class="phrase-ja">{item['phrase_ja']}</div>
    </div>

    <div class="pairing-box">
      🍶 おすすめペアリング ／ 導入メモ：{item['pairing']}
    </div>
  </div>

  <div class="footer">
    <div>日本料理店・高級旅館専門 インバウンドおもてなし英語支援<br>国の「小規模事業者持続化補助金（最大2/3補助）」活用相談可</div>
    <div class="footer-right">和魂洋才 公式サイト<br>https://wakonyosai.com</div>
  </div>
</body>
</html>
"""


def safe_filename(no_int, name):
    clean = re.sub(r'[\\/*?:"<>|（）()\s　]+', '_', name).strip('_')
    return f"wakonyosai_sample_{no_int}_{clean}.png"


def render_one(task):
    html_path, png_path, html_str = task
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(html_str)
    subprocess.run([
        CHROME_PATH,
        "--headless",
        "--disable-gpu",
        "--window-size=1080,1350",
        f"--screenshot={png_path}",
        html_path
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return os.path.basename(png_path)


if __name__ == "__main__":
    os.makedirs(DESKTOP_WASHOKU_DIR, exist_ok=True)
    os.makedirs(DESKTOP_UNIVERSAL_DIR, exist_ok=True)

    tasks = []
    # 1. 47店舗個別サンプル
    for s in SHOPS_BATCH2:
        fname = safe_filename(s["no"], s["name"])
        html_p = os.path.join(LOCAL_OUT_DIR, fname.replace(".png", ".html"))
        png_p = os.path.join(DESKTOP_WASHOKU_DIR, fname)
        tasks.append((html_p, png_p, render_html(s, is_universal=False)))

    # 2. 汎用サンプル 2種
    for idx, u in enumerate(UNIVERSAL_SAMPLES, start=1):
        html_p = os.path.join(LOCAL_OUT_DIR, f"universal_{idx}.html")
        png_p = os.path.join(DESKTOP_UNIVERSAL_DIR, u["filename"])
        tasks.append((html_p, png_p, render_html(u, is_universal=True)))

    print(f"Rendering {len(tasks)} high-resolution sample PNG cards (47 shops + 2 universal)...")
    done_cnt = 0
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
        for res in ex.map(render_one, tasks):
            done_cnt += 1
            if done_cnt % 10 == 0 or done_cnt == len(tasks):
                print(f"  Progress: {done_cnt}/{len(tasks)} ({res})")

    print("ALL 49 SAMPLE PNG CARDS GENERATED SUCCESSFULLY!")
