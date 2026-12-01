import os
import csv
import subprocess
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

BASE_DIR = "/Users/tanabata/.gemini/antigravity/scratch/wakonyosai"
CHROME_PATH = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

OUT_XLSX = os.path.join(BASE_DIR, "和魂洋才_統合マスター管理表_最新版.xlsx")
OUT_MD = os.path.join(BASE_DIR, "和魂洋才_DMコピペ台帳_最新版.md")
OUT_HTML = os.path.join(BASE_DIR, "unified_master_roadmap.html")
OUT_PDF = os.path.join(BASE_DIR, "和魂洋才_統合アクションプラン＆営業ロードマップ_最新版.pdf")


def classify_tier(price_str):
    """客単価から Tier S / Tier A に分類する"""
    if any(k in price_str for k in ["2万円〜", "2.5万円", "3万円", "3.5万円", "4万円", "20,000", "25,000", "30,000", "35,000", "40,000"]):
        return "Tier S：高級料亭・名店（2万円〜）"
    return "Tier A：ミドルアッパー専門店（8千円〜2万円）"


def get_sample_attachment(no_int, tier):
    """添付すべきサンプルファイル名を返す"""
    if "Tier R" in tier:
        return "sample_ramen_pop.png（02_営業用サンプル内）"
    if no_int <= 21:
        return f"wakonyosai_sample_{no_int}_*.png（個別作成済）"
    return "返信後に個別作成／無料ハンドブック案内"


def get_recommended_offer(tier):
    """ティア別の主力オファー商材を返す"""
    if tier.startswith("Tier S"):
        return "導入スプリント18万円 / 季節お品書き英訳2.5万円〜（補助金2/3対応）"
    elif tier.startswith("Tier A"):
        return "看板料理3品4,980円〜 / 導入スプリント18万円（補助金2/3対応）"
    elif "中央線" in tier:
        return "【最優先】券売機＆こだわりPOP制作パック（買い切り39,800円・対面可）"
    else:
        return "券売機＆こだわりストーリーPOP制作パック（買い切り39,800円税込）"


def make_ramen_subject(genre):
    """Webフォーム・メール送信時の件名を生成する"""
    if "油そば" in genre:
        return "【外国人客の油そば食べ方ガイド】店頭用英語POPサンプルのご案内（和魂洋才）"
    return "【外国人客の券売機・注文対策】店頭用英語POPサンプルのご案内（和魂洋才）"


def make_ramen_dm(shop_name, specialty, pain_phrase=None, is_chuo=False, is_web_only=False):
    """有名ラーメン店向けの自然で丁寧なDM／フォーム本文を生成する"""
    area_intro = (
        "中央線沿線（荻窪〜立川）を中心に、人気飲食店様の外国人客対応をサポートしております、和魂洋才（Wakonyosai）の七夕と申します。"
        if is_chuo else
        "現在、都内の人気飲食店様向けに、外国人ゲストの注文スムーズ化と満足度を高める「インバウンド対応シート」の制作支援を行っております、和魂洋才（Wakonyosai）の七夕と申します。"
    )
    if pain_phrase:
        pain_text = (
            f"特に貴店のように「{pain_phrase}」という魅力や独自スタイルがある名店では、"
            "海外のお客様が券売機や注文方法・食べ方で迷ってしまい、現場スタッフ様の手が止まってしまうケースが増えています。"
        )
    else:
        pain_text = (
            "海外のお客様にとって、日本の券売機は「買い方が分からず迷ってしまう」最大の難所であり、"
            "現場スタッフ様の負担や回転率低下の原因になりがちです。"
        )

    attach_line = (
        "を1枚にまとめた「店頭・卓上用 英語POPサンプル」を作成しております。"
        if is_web_only else
        "を1枚にまとめた「店頭・卓上用 英語POPサンプル（添付画像）」を作成いたしました。"
    )
    closing_line = (
        "まずは見本のサンプル画像をメールでお送りすることも可能ですので（完全無料）、もしご興味がございましたらお気軽にご返信いただけますと幸いです！"
        if is_web_only else
        "まずは添付のサンプル画像を、現場の外国人接客のアイデアとしてご自由にお役立ていただけますと幸いです！"
    )

    return (
        f"{shop_name}様\n"
        "突然のご連絡にて大変失礼いたします。\n"
        "いつも素晴らしいラーメンのご提供・ご発信を拝見しております！\n\n"
        f"{area_intro}\n\n"
        f"{pain_text}\n\n"
        f"そこで、貴店の名物【{specialty}】のこだわりを海外のお客様にも瞬時に伝え、券売機前の渋滞を防ぐための\n"
        "【券売機の買い方 4ステップ ＋ スープ・麺のこだわり英語ストーリー ＋ 替え玉・お好み指差しシート】\n"
        f"{attach_line}\n\n"
        "もし「外国人のお客さんが券売機や食べ方で迷うのを防ぎたい」「自家製麺やスープのこだわりを英語で伝えたい」というお悩みがございましたら、貴店専用の写真とお品書きで最短3日（買い切り 39,800円税込）にてお作りしております。\n"
        + ("同じ中央線沿線ですので、お近くへ伺ってのお打ち合わせや実物サンプルのお渡しも大歓迎です。\n\n" if is_chuo else "\n")
        + f"{closing_line}\n\n"
        "▼ 私たちの制作実績・詳細\n"
        "https://wakonyosai.com"
    )


# =====================================================================
# 1. 既存74店舗（和食・高級店・ミドルアッパー専門店）の読み込み
# =====================================================================
existing_shops = []
with open(os.path.join(BASE_DIR, "mass_attack_list.csv"), "r", encoding="utf-8-sig") as f:
    reader = csv.DictReader(f)
    for row in reader:
        no_int = int(row["No"])
        tier = classify_tier(row["客単価"])
        existing_shops.append({
            "no": no_int,
            "tier": tier,
            "name": row["店舗名"].strip(),
            "area": row["エリア"].strip(),
            "genre": row["業態"].strip(),
            "price": row["客単価"].strip(),
            "status": row["ステータス"].strip() or "未送信（優先アタック）",
            "route": row["推奨ルート"].strip(),
            "offer": get_recommended_offer(tier),
            "attachment": get_sample_attachment(no_int, tier),
            "ig": row["Instagramアカウント"].strip(),
            "url": row["Webサイト_問い合わせURL"].strip(),
            "phone": row["電話番号"].strip(),
            "specialty": row["看板料理_差し込み用"].strip(),
            "subject": row["【コピペ用】送信件名（フォーム・メール時）"].strip(),
            "message": row["【コピペ用】送信メッセージ本文（完成版）"].strip(),
            "memo": ""
        })

existing_shops.sort(key=lambda x: x["no"])

# =====================================================================
# 2. 【最優先】中央線沿線 ラーメン名店 18店舗（No. 75〜92）
#    ※RAMEN CiQUE・麺処一笑・中華そばみたかの3店舗は除外済み
#    ※春木屋・ふっく・麺尊RAGE・えん寺・洞くつ家・ホープ軒本舗・さくら井・すず喜・珍々亭は12/01送信済反映
# =====================================================================
chuo_ramen_raw = [
    # (店舗名, エリア, 業態, 客単価, ステータス, IG/SNS, URL, TEL, 看板料理, 推奨ルート, 本文用ペイン表現, Web専用か, 社内攻略メモ)
    ("荻窪中華そば 春木屋 荻窪本店", "荻窪", "東京醤油中華そば", "1,000円〜1,500円", "送信済（2026/12/01 Webフォーム）", "@harukiya_ogikubo", "https://www.haruki-ya.co.jp/", "03-3391-4868", "昭和創業・極上ラード蓋と自家製ちぢれ麺の伝統中華そば", "Webフォーム / Instagram DM", "昭和創業の伝統と歴史ある味わい", True, "12/01 Webフォーム送信完了"),
    ("味噌っ子 ふっく", "荻窪", "濃厚味噌ラーメン", "1,000円〜1,400円", "送信済（2026/12/01 IG-DM）", "@hook_misokko_ogikubo", "https://www.instagram.com/hook_misokko_ogikubo/", "-", "炒めもやしと濃厚豚骨味噌スープ・極太麺（百名店）", "Instagram DM（POP画像添付）", "もやし大盛無料や濃厚味噌のこだわり", False, "12/01 IG-DM送信完了（@hook_misokko_ogikubo判明）"),
    ("麺尊 RAGE（めんそん れいじ）", "西荻窪", "軍鶏そば・まぜそば", "1,100円〜1,600円", "送信済（2026/12/01 IG-DM）", "@menson.rage", "https://www.instagram.com/menson.rage/", "03-6913-5845", "ミシュランビブグルマン・軍鶏そば＆特製まぜそば", "Instagram DM（POP画像添付）", "ミシュラン掲載の軍鶏そばやまぜそばの食べ方", False, "12/01 IG-DM送信完了（@menson.rage確定）"),
    ("つけ麺 えん寺 吉祥寺総本店", "吉祥寺", "濃厚ベジポタつけ麺", "1,000円〜1,500円", "送信済（2026/12/01 DM/問合せ）", "-", "https://tabelog.com/tokyo/A1320/A132001/13103468/", "-", "元祖ベジポタ濃厚スープ＆選べる3種の極太麺（胚芽麺等）", "DM / 店頭来店（南口1分）", "3種類から選ぶ極太麺とスープ割りの楽しみ方", True, "12/01 連絡完了"),
    ("洞くつ家（どうくつや）", "吉祥寺", "家系ラーメン", "950円〜1,400円", "送信済（2026/12/01 IG-DM）", "@dokutsuya_2003", "https://www.instagram.com/dokutsuya_2003/", "0422-46-9121", "吉祥寺随一の行列家系・濃厚豚骨醤油ラーメン", "Instagram DM（POP画像添付）", "麺の硬さ・味の濃さ・脂の量のお好み選択", False, "12/01 IG-DM送信完了（@dokutsuya_2003判明）"),
    ("ホープ軒本舗 吉祥寺店", "吉祥寺", "東京豚骨背脂醤油", "900円〜1,300円", "送信済（2026/12/01 IG-DM）", "@hopekenhonpo", "https://www.hopeken-honpo.jp/", "0422-20-0530", "昭和13年ルーツ・東京背脂豚骨醤油＆特製スパイス唐華", "Instagram DM（POP画像添付）", "創業90年の歴史と特製スパイス唐華の味変", False, "12/01 IG-DM＋POP画像送信完了（@hopekenhonpo判明）"),
    ("麺屋 さくら井", "三鷹", "淡麗醤油・煮干そば", "1,100円〜1,800円", "送信済（2026/12/01 IG-DM）", "@menya_sakurai", "https://www.instagram.com/menya_sakurai/", "-", "三鷹屈指の大行列・大山鶏と魚介の特製醤油らぁ麺（百名店）", "Instagram DM（POP画像添付）", "厳選素材で引く淡麗スープと自家製麺のこだわり", False, "12/01 IG-DM送信完了"),
    ("鶏こく中華 すず喜（夜：すず鬼）", "三鷹", "鶏こく中華 / スタミナ系", "1,000円〜1,400円", "送信済（2026/12/01 IG-DM）", "@suzukisutaman", "https://www.instagram.com/suzukisutaman/", "-", "昼は極上「鶏こく中華」、夜は行列「スタミナ満点すず鬼」", "Instagram DM（POP画像添付）", "昼夜二毛作のシステムや無料トッピングのコール方法", False, "12/01 IG-DM＋POP画像送信完了（@suzukisutaman判明）"),
    ("珍々亭（ちんちんてい）", "武蔵境", "元祖油そば（発祥店）", "850円〜1,200円", "送信済（2026/12/01 Webフォーム）", "X公式中心", "https://chinchintei.thebase.in/", "0422-51-2041", "1954年創業「油そば発祥の超老舗」・お酢とラー油で混ぜる逸品", "Webフォーム / 店頭来店", "油そば発祥の老舗ならではの混ぜ方・味変の楽しみ方", True, "12/01 BASEフォーム送信完了"),
    # --- ここから未送信の中央線ラーメン残り9店舗 ---
    ("東京味噌らーめん 鶉（うずら）", "武蔵境", "無化調味噌ラーメン", "1,000円〜1,500円", "未送信（★中央線最優先）", "X:@tatsu2502", "https://x.com/tatsu2502", "-", "数種のブレンド味噌無化調スープ＆自家製手揉み平打ち麺（百名店）", "X DM / 店頭来店（北口4分）", "無化調ブレンド味噌と手揉み自家製麺のこだわり", False, "ワンオペで忙しいため『貼るだけで接客自動化』が強く刺さる"),
    ("くじら食堂 nonowa東小金井店", "東小金井", "手揉み自家製麺・油そば", "1,000円〜1,500円", "未送信（★中央線最優先）", "X:@ks0154154", "https://x.com/ks0154154", "042-383-5322", "注文後手揉み自家製麺の極上醤油＆油そば（百名店）", "X DM / 店頭来店（駅直結）", "注文ごとに手揉みする自家製麺と油そばの食べ方", False, "駅高架下直結でアクセス抜群。ランチ手渡しも最適"),
    ("一平ソバ（いっぺいそば）", "武蔵小金井", "武蔵野油そば", "850円〜1,200円", "未送信（★中央線最優先）", "@ippeisoba", "https://www.instagram.com/ippeisoba/", "042-384-6217", "武蔵野ご当地名物「油そば」と秘伝タレ・お酢＆ラー油の味変", "Instagram DM（POP画像添付）", "武蔵野名物・油そばのお酢とラー油を使った美味しい混ぜ方", False, "IGアカウントあり！sample_ramen_pop.png添付送信推奨"),
    ("中華そば ムタヒロ 1号店", "国分寺", "煮干そば・鶏そば", "950円〜1,400円", "未送信（★中央線最優先）", "@mutahiro_group", "https://www.instagram.com/mutahiro_group/", "042-328-4339", "背脂煮干の「ワハハ煮干そば」と名物親父・活気ある名店", "Instagram DM（POP画像添付）", "背脂煮干スープやグループ各店の個性豊かなメニュー", False, "国分寺南口1分。グループ採用で複数店舗横展開のビッグチャンス！"),
    ("つけ麺 紅葉（もみじ）", "国分寺", "6種麺の濃厚つけ麺", "1,000円〜1,500円", "未送信（★中央線最優先）", "X公式中心", "https://tabelog.com/tokyo/A1325/A132502/13092184/", "042-326-3201", "6種類の自家製麺（太麺・平打・変り麺等）から選ぶ濃厚つけ麺（百名店）", "店頭来店・POP手渡し（南口5分）", "6種類の自家製麺から好みを選ぶ独自の注文スタイル", True, "6種類の麺選びは外国人が100%迷う！A4印刷POP手渡しが最強"),
    ("中華そば 初代 修（のぶ）", "国立", "魚介豚骨Wスープ", "950円〜1,400円", "未送信（★中央線最優先）", "X:@shodainobu", "https://x.com/shodainobu", "042-571-7888", "青葉系譜の動物系×魚介系Wスープ中華そば・つけ麺", "X DM / 店頭来店（富士見通り）", "動物系と魚介系のWスープやつけ麺のこだわり", False, "国立・一橋大留学生や海外訪問者多し"),
    ("らーめん愉悦処 鏡花（きょうか）立川本店", "立川", "和モダン極上醤油・塩", "1,300円〜2,000円", "未送信（★中央線最優先）", "X公式中心", "https://tabelog.com/tokyo/A1329/A132901/13005988/", "042-525-3371", "立川を代表する和モダン空間・極醤油＆極塩らーめん（百名店常連）", "店頭来店・POP手渡し（南口6分）", "和の美意識が宿る空間と極上の出汁スープ", True, "和魂洋才のブランド世界観と相性100点！立川No.1名店"),
    ("麺処 井の庄 立川店（たま館）", "立川", "濃厚魚介豚骨・辛辛魚", "1,050円〜1,500円", "未送信（★中央線最優先）", "@inosho_tachikawa", "https://www.instagram.com/inosho_tachikawa/", "042-527-6266", "激辛＆濃厚魚介豚骨「辛辛魚」らーめん・つけ麺", "Instagram DM（POP画像添付）", "名物「辛辛魚」の辛さレベル選択やつけ麺の楽しみ方", False, "IGアカウントあり！辛さレベル英語表の需要特大"),
    ("楽観（らっかん）立川店", "立川", "オリーブオイル淡麗系", "1,000円〜1,500円", "未送信（★中央線最優先）", "@rakkanjpn", "https://www.instagram.com/rakkanjpn/", "042-521-5366", "100%ピュアオリーブオイル香る「琥珀（醤油）」「パール（塩）」", "Instagram DM（POP画像添付）", "オリーブオイル香る淡麗スープの洗練された味わい", False, "昭和記念公園側の北口徒歩4分！IGアカウントあり"),
]

chuo_ramen_shops = []
for idx, (name, area, genre, price, status, ig, url, phone, specialty, route, pain_phrase, is_web, memo) in enumerate(chuo_ramen_raw, start=75):
    tier = "★Tier R-優先：中央線沿線ラーメン（対面・DM即動）"
    chuo_ramen_shops.append({
        "no": idx,
        "tier": tier,
        "name": name,
        "area": area,
        "genre": genre,
        "price": price,
        "status": status,
        "route": route,
        "offer": get_recommended_offer(tier),
        "attachment": get_sample_attachment(idx, tier),
        "ig": ig,
        "url": url,
        "phone": phone,
        "specialty": specialty,
        "subject": make_ramen_subject(genre),
        "message": make_ramen_dm(name, specialty, pain_phrase=pain_phrase, is_chuo=True, is_web_only=is_web),
        "memo": memo
    })

# =====================================================================
# 3. 都心有名ラーメン店 16店舗（No. 93〜108）
# =====================================================================
central_ramen_raw = [
    ("銀座 八五（はちごう）", "銀座", "清湯中華そば", "1,200円〜2,000円", "@ginza_hachigou", "https://katsumoto-japan.com/ginza_hachigou.html", "-", "タレを使わない黄金のコンソメ風中華そば（ミシュラン掲載）", "Instagram DM（POP画像添付）", False),
    ("銀座 むぎとオリーブ 銀座本店", "銀座", "蛤・鶏SOBA", "1,200円〜1,800円", "@mugiolive", "https://www.instagram.com/mugiolive/", "-", "三重県桑名産ハマグリと大山鶏のトリプルSOBA", "Instagram DM（POP画像添付）", False),
    ("銀座 篝（かがり）本店", "銀座", "鶏白湯SOBA", "1,300円〜2,000円", "-", "https://kagari.thebase.in/", "-", "濃厚クリーミーな極上鶏白湯SOBAと季節野菜", "Webフォーム / 店頭案内", True),
    ("つじ田 銀座店", "銀座", "濃厚つけ麺", "1,100円〜1,600円", "@tsujita_japan", "https://tsukemen-tsujita.com/", "-", "濃厚豚骨魚介つけ麺（すだち・黒七味の3段階味変）", "Instagram DM（POP画像添付）", False),
    ("麺 みつヰ（田原町・浅草）", "浅草", "手もみ中華そば", "1,100円〜1,600円", "@men.mitsuwi", "https://www.instagram.com/men.mitsuwi/", "-", "自家製手もみ多加水麺と芳醇な醤油スープ", "Instagram DM（POP画像添付）", False),
    ("浅草 よろゐ屋", "浅草", "和風醤油ラーメン", "1,000円〜1,500円", "-", "https://www.yoroiya.jp/", "03-3845-4618", "柚子香る和風出汁の老舗醤油ラーメンと双子味玉", "Webフォーム / 公式サイト", True),
    ("らーめん 鴨to葱 上野御徒町本店", "上野", "鴨だしラーメン", "1,100円〜1,700円", "@ramen_kamo_to_negi", "https://www.instagram.com/ramen_kamo_to_negi/", "-", "鴨と葱と水のみで炊き上げた極上鴨コンフィ麺", "Instagram DM（POP画像添付）", False),
    ("麺屋 海神（かいじん）新宿本店", "新宿", "あら炊き塩ラーメン", "1,000円〜1,500円", "-", "https://menya-kaijin.tokyo/", "03-3356-5658", "日替わり鮮魚のあら炊き透き通る極上塩スープ", "Webフォーム / 公式サイト", True),
    ("らぁ麺 はやし田 新宿本店", "新宿", "鴨・地鶏醤油ラーメン", "1,000円〜1,500円", "-", "https://www.ramenings.com/", "03-6380-0047", "鴨と大山鶏の丸鶏スープ・全粒粉ストレート麺", "Webフォーム / 運営会社窓口", True),
    ("風雲児（ふううんじ）新宿本店", "新宿", "濃厚鶏白湯つけ麺", "1,100円〜1,500円", "-", "https://www.fu-unji.com/", "03-6413-8480", "国産鶏白湯と瀬戸内海産魚介の濃厚Wスープつけ麺", "Webフォーム / 公式サイト", True),
    ("ラーメン凪 新宿ゴールデン街店本館", "新宿", "煮干ラーメン", "1,200円〜1,800円", "-", "https://nagispirits.com/", "03-3205-1925", "20種以上の煮干をブレンドした超濃厚すごい煮干スープ", "Webフォーム / 運営会社窓口", True),
    ("Jikasei MENSHO 渋谷パルコ店", "渋谷", "自家製麺・和牛・ヴィーガン", "1,300円〜2,200円", "@jikaseimensho", "https://www.instagram.com/jikaseimensho/", "-", "挽きたて自家製麺の和牛醤油・ヴィーガン担々麺", "Instagram DM（POP画像添付）", False),
    ("ハラル和牛ラーメン 牛門 渋谷店", "渋谷", "ハラル和牛ラーメン", "1,800円〜3,000円", "-", "https://gyumon-group.com/", "-", "訪日ムスリム客に大人気のハラル認証A5和牛ラーメン", "Webフォーム / 公式SNS", True),
    ("入鹿TOKYO（イルカトウキョウ）六本木", "六本木", "ポルチーニ醤油ラーメン", "1,400円〜2,200円", "-", "https://ameblo.jp/irukatokyo/", "-", "名古屋コーチン・黒豚・伊勢海老・ムール貝のカルテットスープ", "公式SNS / ブログ窓口", True),
    ("麺創房 無敵家（むてきや）池袋", "池袋", "濃厚豚骨ラーメン", "1,100円〜1,800円", "@mutekiya", "https://www.mutekiya.com/", "03-3982-7656", "16時間炊き上げたコク旨濃厚豚骨・分厚い角煮チャーシュー", "Instagram DM（POP画像添付）", False),
    ("麺処 ほん田 秋葉原本店", "秋葉原", "自家製麺・醤油・塩", "1,300円〜2,000円", "-", "https://noodleshonda.co.jp/", "-", "数種のブランド鶏と魚介の清湯スープ＆自家製熟成麺", "Webフォーム / 公式サイト", True),
]

central_ramen_shops = []
start_central = 75 + len(chuo_ramen_shops)
for idx, (name, area, genre, price, ig, url, phone, specialty, route, is_web) in enumerate(central_ramen_raw, start=start_central):
    tier = "Tier R-都心：都心有名ラーメン店（一部対応済確認）"
    central_ramen_shops.append({
        "no": idx,
        "tier": tier,
        "name": name,
        "area": area,
        "genre": genre,
        "price": price,
        "status": "未送信（都心ラーメン枠）",
        "route": route,
        "offer": get_recommended_offer(tier),
        "attachment": get_sample_attachment(idx, tier),
        "ig": ig,
        "url": url,
        "phone": phone,
        "specialty": specialty,
        "subject": make_ramen_subject(genre),
        "message": make_ramen_dm(name, specialty, is_chuo=False, is_web_only=is_web),
        "memo": "既対応の場合はこだわりストーリー刷新を提案"
    })

all_shops = existing_shops + chuo_ramen_shops + central_ramen_shops
print(f"Total unified shops: {len(all_shops)}")


# =====================================================================
# 4. 統合マスターExcelブック生成（4シート構成）
# =====================================================================
wb = openpyxl.Workbook()

FONT_FAMILY = "Hiragino Kaku Gothic ProN"
thin_border = Border(
    left=Side(style="thin", color="CBD5E1"),
    right=Side(style="thin", color="CBD5E1"),
    top=Side(style="thin", color="CBD5E1"),
    bottom=Side(style="thin", color="CBD5E1")
)
header_fill = PatternFill(start_color="0F172A", end_color="0F172A", fill_type="solid")
header_font = Font(name=FONT_FAMILY, size=10, bold=True, color="FFFFFF")
sub_font = Font(name=FONT_FAMILY, size=10, bold=True, color="B45309")
regular_font = Font(name=FONT_FAMILY, size=9.5, color="1E293B")
bold_font = Font(name=FONT_FAMILY, size=9.5, bold=True, color="0F172A")
link_font = Font(name=FONT_FAMILY, size=9.5, color="0284C7", underline="single")

fill_tier_s = PatternFill(start_color="FEF3C7", end_color="FEF3C7", fill_type="solid")
fill_tier_a = PatternFill(start_color="DBEAFE", end_color="DBEAFE", fill_type="solid")
fill_tier_r_chuo = PatternFill(start_color="FFEDD5", end_color="FFEDD5", fill_type="solid")
fill_tier_r_city = PatternFill(start_color="FEE2E2", end_color="FEE2E2", fill_type="solid")
fill_done = PatternFill(start_color="DCFCE7", end_color="DCFCE7", fill_type="solid")
fill_todo = PatternFill(start_color="FFFBEB", end_color="FFFBEB", fill_type="solid")

# ---------------------------------------------------------------------
# SHEET 1: ① KPI＆進捗ダッシュボード
# ---------------------------------------------------------------------
ws1 = wb.active
ws1.title = "① KPI＆進捗ダッシュボード"
ws1.views.sheetView[0].showGridLines = True

ws1["B2"] = f"和魂洋才（WAKONYOSAI）統合営業マスター管理表【全{len(all_shops)}店舗・最新版】"
ws1["B2"].font = Font(name=FONT_FAMILY, size=16, bold=True, color="0F172A")
ws1["B3"] = "最終更新：2026年12月01日 16:10 ｜ 中央線ラーメン9店舗送信済反映・3店舗除外済・全本文クリーニング完了"
ws1["B3"].font = Font(name=FONT_FAMILY, size=10, color="64748B")

ws1["B5"] = "■ 1. アタックリスト全体進捗（シート②のステータス変更で自動集計されます）"
ws1["B5"].font = sub_font

kpi_headers = ["指標・カテゴリ", "件数（自動集計）", "構成比 / 達成率", "主力オファー・単価目安"]
for idx, h in enumerate(kpi_headers, start=2):
    cell = ws1.cell(row=6, column=idx, value=h)
    cell.fill = header_fill
    cell.font = header_font
    cell.alignment = Alignment(horizontal="center", vertical="center")
    cell.border = thin_border

sheet2_ref = "'② 全店舗アタックリスト'"
kpi_rows = [
    ("全ターゲット店舗数（合計）", f"=COUNTA({sheet2_ref}!C2:C250)", "100.0%", "全業態カバー（中央線沿線・都心・京都・大阪）"),
    ("　├ ★Tier R-優先：中央線沿線ラーメン（荻窪〜立川）", f"=COUNTIF({sheet2_ref}!B2:B250,\"★Tier R-優先*\")", "=C8/$C$7", "【最優先】9店送信済・残り9店！（券売機POP 39,800円）"),
    ("　├ Tier A：ミドルアッパー専門店（8千円〜2万円）", f"=COUNTIF({sheet2_ref}!B2:B250,\"Tier A*\")", "=C9/$C$7", "看板料理3品4,980円〜 / 導入スプリント18万円（補助金2/3対応）"),
    ("　├ Tier S：高級料亭・名店（2万円〜）", f"=COUNTIF({sheet2_ref}!B2:B250,\"Tier S*\")", "=C10/$C$7", "導入スプリント18万円 / お品書き2.5万円〜（補助金2/3対応）"),
    ("　└ Tier R-都心：都心有名ラーメン店（銀座・新宿等）", f"=COUNTIF({sheet2_ref}!B2:B250,\"Tier R-都心*\")", "=C11/$C$7", "券売機＆こだわりストーリーPOP（買い切り39,800円税込）"),
    ("送信完了（アプローチ済）", f"=COUNTIF({sheet2_ref}!G2:G250,\"*送信済*\")", "=C12/$C$7", "和食26店 ＋ 中央線ラーメン9店 ＝ 計35店送信完了！"),
    ("未送信（これからアプローチ対象）", f"=C7-C12", "=C13/$C$7", "まずは中央線ラーメン残り9店舗（No.84〜92）を完了！"),
    ("商談中・サンプル返信あり", f"=COUNTIF({sheet2_ref}!G2:G250,\"*商談*\")+COUNTIF({sheet2_ref}!G2:G250,\"*返信*\")", "=C14/$C$7", "Zoom無料相談・店頭訪問・試作シート納品へ誘導"),
    ("成約・受注完了", f"=COUNTIF({sheet2_ref}!G2:G250,\"*成約*\")", "=C15/$C$7", "着手金回収＆即時制作スタート"),
]

for r_offset, (label, formula_cnt, formula_pct, note) in enumerate(kpi_rows, start=7):
    ws1.cell(row=r_offset, column=2, value=label).font = bold_font if r_offset in (7, 8, 12, 15) else regular_font
    c_cnt = ws1.cell(row=r_offset, column=3, value=formula_cnt)
    c_cnt.font = bold_font
    c_cnt.alignment = Alignment(horizontal="right", vertical="center")
    c_cnt.number_format = "#,##0\" 件\""

    c_pct = ws1.cell(row=r_offset, column=4, value=formula_pct)
    c_pct.font = regular_font
    c_pct.alignment = Alignment(horizontal="right", vertical="center")
    if isinstance(formula_pct, str) and formula_pct.startswith("="):
        c_pct.number_format = "0.0%"

    ws1.cell(row=r_offset, column=5, value=note).font = regular_font

    for col in range(2, 6):
        cell = ws1.cell(row=r_offset, column=col)
        cell.border = thin_border
        if r_offset == 8:
            cell.fill = fill_tier_r_chuo
        elif r_offset == 9:
            cell.fill = fill_tier_a
        elif r_offset == 10:
            cell.fill = fill_tier_s
        elif r_offset == 11:
            cell.fill = fill_tier_r_city
        elif r_offset in (12, 15):
            cell.fill = fill_done

# 目標収益モデル表
ws1["B18"] = "■ 2. 2026年12月 収益目標シミュレーション（目標月商：70万円）"
ws1["B18"].font = sub_font

rev_headers = ["収益柱（商品・プラン）", "対象ティア", "単価（税込/目安）", "目標件数", "想定売上（自動計算）"]
for idx, h in enumerate(rev_headers, start=2):
    cell = ws1.cell(row=19, column=idx, value=h)
    cell.fill = header_fill
    cell.font = header_font
    cell.alignment = Alignment(horizontal="center", vertical="center")
    cell.border = thin_border

rev_rows = [
    ("① 中央線ラーメン店 券売機＆こだわりPOPパック（最速回収柱）", "★Tier R-優先（中央線）", 39800, 5, "=D20*E20"),
    ("② おもてなし英語 導入スプリント（全部入り）", "Tier S / Tier A", 180000, 2, "=D21*E21"),
    ("③ 既存・月額顧問レッスン（銀座稲葉様 ほか）", "Tier S（継続）", 100000, 1, "=D22*E22"),
    ("④ 季節のお品書き英訳 / 指差しガイド制作", "Tier S / Tier A", 50000, 2, "=D23*E23"),
    ("⑤ 看板料理3品お試しパック（フロント入口）", "Tier A", 4980, 4, "=D24*E24"),
]

for idx, (prod, tgt, unit_p, qty, form_sum) in enumerate(rev_rows, start=20):
    ws1.cell(row=idx, column=2, value=prod).font = bold_font
    ws1.cell(row=idx, column=3, value=tgt).font = regular_font
    c_u = ws1.cell(row=idx, column=4, value=unit_p)
    c_u.number_format = "¥#,##0"
    c_u.font = regular_font
    c_q = ws1.cell(row=idx, column=5, value=qty)
    c_q.number_format = "0\" 件\""
    c_q.alignment = Alignment(horizontal="center")
    c_q.font = regular_font
    c_s = ws1.cell(row=idx, column=6, value=form_sum)
    c_s.number_format = "¥#,##0"
    c_s.font = bold_font
    for col in range(2, 7):
        ws1.cell(row=idx, column=col).border = thin_border

ws1.cell(row=25, column=2, value="【合計】月商シミュレーション").font = Font(name=FONT_FAMILY, size=10.5, bold=True, color="0F172A")
ws1.cell(row=25, column=5, value="=SUM(E20:E24)").number_format = "0\" 件\""
ws1.cell(row=25, column=5).font = bold_font
ws1.cell(row=25, column=5).alignment = Alignment(horizontal="center")
ws1.cell(row=25, column=6, value="=SUM(F20:F24)").number_format = "¥#,##0"
ws1.cell(row=25, column=6).font = Font(name=FONT_FAMILY, size=11, bold=True, color="15803D")
for col in range(2, 7):
    ws1.cell(row=25, column=col).border = thin_border
    ws1.cell(row=25, column=col).fill = fill_done

ws1.column_dimensions["A"].width = 3
ws1.column_dimensions["B"].width = 48
ws1.column_dimensions["C"].width = 24
ws1.column_dimensions["D"].width = 18
ws1.column_dimensions["E"].width = 52
ws1.column_dimensions["F"].width = 20

# ---------------------------------------------------------------------
# SHEET 2: ② 全店舗アタックリスト
# ---------------------------------------------------------------------
ws2 = wb.create_sheet(title="② 全店舗アタックリスト")
ws2.freeze_panes = "D2"

s2_headers = [
    "No", "ティア分類", "店舗名", "エリア", "業態", "客単価",
    "進捗ステータス", "推奨ルート", "推奨オファー商材", "添付サンプル",
    "Instagram / Xアカウント", "公式Web / 食べログURL", "電話番号",
    "看板料理・こだわり", "【コピペ用】フォーム件名", "【コピペ用】送信メッセージ本文（完成版）", "インバウンド攻略メモ・送信日"
]

for col_idx, h in enumerate(s2_headers, start=1):
    cell = ws2.cell(row=1, column=col_idx, value=h)
    cell.fill = header_fill
    cell.font = header_font
    cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    cell.border = thin_border
ws2.row_dimensions[1].height = 28

for row_idx, s in enumerate(all_shops, start=2):
    vals = [
        s["no"], s["tier"], s["name"], s["area"], s["genre"], s["price"],
        s["status"], s["route"], s["offer"], s["attachment"],
        s["ig"], s["url"], s["phone"], s["specialty"], s["subject"], s["message"], s["memo"]
    ]
    for col_idx, val in enumerate(vals, start=1):
        cell = ws2.cell(row=row_idx, column=col_idx, value=val)
        cell.border = thin_border
        cell.font = regular_font
        cell.alignment = Alignment(vertical="top", wrap_text=(col_idx in (2, 8, 9, 10, 14, 15, 16, 17)))

        if col_idx == 2:
            cell.font = bold_font
            if s["tier"].startswith("Tier S"):
                cell.fill = fill_tier_s
            elif s["tier"].startswith("Tier A"):
                cell.fill = fill_tier_a
            elif "中央線" in s["tier"]:
                cell.fill = fill_tier_r_chuo
            else:
                cell.fill = fill_tier_r_city

        if col_idx == 3:
            cell.font = bold_font

        if col_idx == 7:
            cell.font = bold_font
            if "送信済" in s["status"] or "成約" in s["status"]:
                cell.fill = fill_done
            elif "中央線" in s["status"]:
                cell.fill = fill_tier_r_chuo
            else:
                cell.fill = fill_todo

        if col_idx == 11 and val:
            if val.startswith("@"):
                cell.hyperlink = f"https://www.instagram.com/{val.lstrip('@')}/"
                cell.font = link_font
            elif val.startswith("X:@"):
                cell.hyperlink = f"https://x.com/{val.replace('X:@', '')}"
                cell.font = link_font

        if col_idx == 12 and val and val.startswith("http"):
            cell.hyperlink = val
            cell.font = link_font

    ws2.row_dimensions[row_idx].height = 44

ws2.auto_filter.ref = f"A1:Q{len(all_shops) + 1}"

col_widths_s2 = [6, 32, 28, 12, 18, 16, 26, 26, 36, 26, 24, 34, 15, 34, 38, 55, 36]
for idx, w in enumerate(col_widths_s2, start=1):
    ws2.column_dimensions[get_column_letter(idx)].width = w

# ---------------------------------------------------------------------
# SHEET 3: ③ SNS・note発信ロードマップ
# ---------------------------------------------------------------------
ws3 = wb.create_sheet(title="③ SNS・note発信ロードマップ")
ws3.freeze_panes = "A2"

s3_headers = ["回", "投稿予定日", "曜日・時間", "媒体", "テーマ・タイトル", "使用画像 / 原稿ファイル", "進捗ステータス", "導線・目的"]
for col_idx, h in enumerate(s3_headers, start=1):
    cell = ws3.cell(row=1, column=col_idx, value=h)
    cell.fill = header_fill
    cell.font = header_font
    cell.alignment = Alignment(horizontal="center", vertical="center")
    cell.border = thin_border
ws3.row_dimensions[1].height = 26

sns_roadmap = [
    ("Vol.1", "2026/11/26", "木 10:00", "Instagram / note", "定番料理の伝え方 ｜ お造り・刺身編", "01_post_sashimi.png / note_article_01", "投稿済", "プロフリンクから無料ハンドブックDLへ誘導"),
    ("Vol.2", "2026/12/01", "火 15:00", "Instagram / note", "年末年始の日本文化 ｜ おせち重箱編（追記反映済）", "02_post_osechi_culture.png / note_article_02", "投稿済（note追記済）", "Kaede様コメント反映済・無料ハンドブック誘導"),
    ("Vol.3", "2026/12/03", "木 15:00", "Instagram", "おせち料理の由来 ｜ 黒豆編", "03_post_kuromame.png", "予定", "保存率アップ・日本文化ストーリー訴求"),
    ("Special", "2026/12/05", "土 or 随時", "Instagram", "【特別Tips】お重を開ける前のアレルギー確認英語", "12_post_osechi_allergy.png", "予定（制作済）", "現場の安全配慮＋全3PハンドブックDL促進"),
    ("Vol.4", "2026/12/08", "火 15:00", "Instagram / note", "冬の極上魚 ｜ 寒鰤（かんぶり）出世魚編", "04_post_kanburi.png", "予定", "冬の旬メニュー英語化の需要喚起"),
    ("Vol.5", "2026/12/10", "木 15:00", "Instagram", "冬の高級珍味 ｜ 白子ポン酢編", "05_post_shirako.png", "予定", "外国人客の「What is this?」対策で保存狙い"),
    ("Vol.6", "2026/12/15", "火 15:00", "Instagram / note", "冬の最高峰 ｜ とらふぐ・てっさ安全説明編", "06_post_fugu.png", "予定", "高級和食・割烹店主の権威性アプローチ"),
    ("Vol.7", "2026/12/17", "木 15:00", "Instagram", "冬の日本酒 ｜ 熱燗の温度表現とペアリング編", "07_post_atsukan.png", "予定", "ドリンク単価アップに直結する接客英語"),
    ("Vol.8", "2026/12/22", "火 15:00", "Instagram", "冬至の文化 ｜ 柚子（ゆず）の香りと冬至編", "08_post_yuzu.png", "予定", "季節感・おもてなしの心を発信"),
    ("Vol.9", "2026/12/24", "木 15:00", "Instagram", "日本独自の文化 ｜ 日本のクリスマスと和食編", "09_post_christmas.png", "予定", "欧米豪の年末訪日客への会話ネタ提供"),
    ("Vol.10", "2026/12/29", "火 15:00", "Instagram", "大晦日の縁起物 ｜ 年越し蕎麦編", "10_post_toshikoshi_soba.png", "予定", "年末年始営業店舗の現場即戦力カンペ"),
    ("Vol.11", "2027/01/05", "火 15:00", "Instagram", "新年祝膳・仕事始め ｜ 東西お雑煮の違い編", "11_post_ozoni.png", "予定", "新年の挨拶＆1月度スプリント枠募集"),
]

for r_idx, row_vals in enumerate(sns_roadmap, start=2):
    for c_idx, val in enumerate(row_vals, start=1):
        cell = ws3.cell(row=r_idx, column=c_idx, value=val)
        cell.border = thin_border
        cell.font = bold_font if c_idx in (1, 5) else regular_font
        cell.alignment = Alignment(vertical="center", wrap_text=True)
        if c_idx == 7:
            cell.fill = fill_done if "投稿済" in val else fill_todo
    ws3.row_dimensions[r_idx].height = 26

for idx, w in enumerate([10, 14, 14, 18, 42, 36, 18, 38], start=1):
    ws3.column_dimensions[get_column_letter(idx)].width = w

# ---------------------------------------------------------------------
# SHEET 4: ④ 30日間アクションプラン（週次タスク）
# ---------------------------------------------------------------------
ws4 = wb.create_sheet(title="④ 30日間アクションプラン")
ws4.freeze_panes = "A2"

s4_headers = ["フェーズ", "期間", "アクション項目", "対象・使用ツール", "目標数値 / 完了基準", "進捗"]
for col_idx, h in enumerate(s4_headers, start=1):
    cell = ws4.cell(row=1, column=col_idx, value=h)
    cell.fill = header_fill
    cell.font = header_font
    cell.alignment = Alignment(horizontal="center", vertical="center")
    cell.border = thin_border
ws4.row_dimensions[1].height = 26

action_tasks = [
    ("基盤整備（完了）", "11月下旬〜12/01", "公式サイト・管理画面・Macカレンダー連携・3Pハンドブック・ラーメンPOPサンプル・統合マスター整備", "00_★最新の統合マスター資料", "すべて稼働・整備済", "完了"),
    ("Week 1：★中央線ラーメン 前半9店舗送信（完了）", "12/01", "春木屋・ふっく・麺尊RAGE・えん寺・洞くつ家・ホープ軒本舗・さくら井・すず喜・珍々亭へDM/フォーム連絡完了", "シート② No.75〜83", "9店舗送信完了（計35店済）", "完了"),
    ("Week 1：★中央線ラーメン 残り9店舗アタック", "12/01〜12/06", "【最優先】武蔵境（鶉）〜東小金井・武蔵小金井・国分寺・国立・立川（No.84〜92）へDM送信＆ランチ訪問手渡し", "シート② No.84〜92 + sample_ramen_pop.png", "残り9店舗全件接触・即決2件", "進行中"),
    ("Week 1：浅草・上野専門店DM＆SNS発信", "12/01〜12/06", "【Tier A】浅草・上野・麻布の未送信店舗（No.22〜41）へDM送信 ＋ Instagram Vol.3/Special投稿", "シート② No.22〜41 / 03_SNSコンテンツ", "14店舗送信・SNS投稿", "進行中"),
    ("Week 2：銀座・神楽坂＆商談ラッシュ", "12/07〜12/13", "【Tier S/A】銀座・日本橋・神楽坂・目黒の未送信名店（No.42〜57）へDM＆フォーム送信", "シート② No.42〜57", "16店舗全件アプローチ完了", "未着手"),
    ("Week 2：商談・POP高速制作納品", "12/07〜12/13", "中央線ラーメン店受注分（39,800円）の高速制作・納品 ＋ 和食店Zoom相談（補助金2/3提案）", "Macカレンダー予約連携 / 納品PDF", "ラーメンPOP 2〜3件納品・スプリント1件内定", "未着手"),
    ("Week 3：都心ラーメン＆京都・大阪展開", "12/14〜12/20", "【Tier S/A】京都・大阪（No.58〜74）＋【Tier R-都心】都心ラーメン（No.93〜108）へアプローチ", "シート② No.58〜74, 93〜108", "計33店舗アプローチ完了", "未着手"),
    ("Week 3：制作納品＆銀座稲葉おせち準備", "12/14〜12/20", "受注案件（スプリント18万／お品書き／ラーメンPOP）の制作・請求＋銀座稲葉12月レッスン", "01_顧客案件_銀座稲葉", "累計受注50万円突破", "未着手"),
    ("Week 4：掘り起こしフォロー＆70万円着金達成", "12/21〜12/31", "未返信の有望店舗へ「無料ハンドブック3P版」年末お礼フォロー＋全案件検収・着金回収", "シート② 全108店舗 / Looker Studio", "月商70万円達成・1月枠確保", "未着手"),
]

for r_idx, row_vals in enumerate(action_tasks, start=2):
    for c_idx, val in enumerate(row_vals, start=1):
        cell = ws4.cell(row=r_idx, column=c_idx, value=val)
        cell.border = thin_border
        cell.font = bold_font if c_idx in (1, 3) else regular_font
        cell.alignment = Alignment(vertical="center", wrap_text=True)
        if c_idx == 6:
            cell.alignment = Alignment(horizontal="center", vertical="center")
            if val == "完了":
                cell.fill = fill_done
            elif val == "進行中":
                cell.fill = fill_tier_r_chuo
            else:
                cell.fill = fill_todo
    ws4.row_dimensions[r_idx].height = 32

for idx, w in enumerate([30, 14, 48, 34, 28, 12], start=1):
    ws4.column_dimensions[get_column_letter(idx)].width = w

wb.save(OUT_XLSX)
print(f"Saved Unified Master Excel: {OUT_XLSX}")


# =====================================================================
# 5. 統合DMコピペ台帳 Markdown（全108店舗）生成
# =====================================================================
sent_cnt = sum(1 for s in all_shops if "送信済" in s["status"])
tier_s_cnt = sum(1 for s in all_shops if s["tier"].startswith("Tier S"))
tier_a_cnt = sum(1 for s in all_shops if s["tier"].startswith("Tier A"))
tier_r_chuo_cnt = sum(1 for s in all_shops if "中央線" in s["tier"])
tier_r_chuo_sent = sum(1 for s in chuo_ramen_shops if "送信済" in s["status"])
tier_r_city_cnt = sum(1 for s in all_shops if "都心" in s["tier"])

md_lines = [
    f"# 📘 和魂洋才（WAKONYOSAI）全{len(all_shops)}店舗 統合DM・営業コピペ台帳【最新版】",
    "",
    "**最終更新**: 2026年12月01日 16:10  ",
    "**進捗**: 累計 **35店舗送信完了**（和食26店舗 ＋ 中央線ラーメン9店舗）｜ RAMEN CiQUE・麺処一笑・中華そばみたかの3店舗を除外済",
    "",
    "---",
    "",
    "## 📊 全体サマリー（2026/12/01 16:10 時点）",
    f"- **総ターゲット店舗数**: **{len(all_shops)} 店舗**",
    f"  - 🍜 **★Tier R-優先（中央線沿線ラーメン：荻窪〜立川）**: **{tier_r_chuo_cnt} 店舗**（**{tier_r_chuo_sent}店舗送信済** ／ 残り **{tier_r_chuo_cnt - tier_r_chuo_sent}店舗**）",
    f"  - 🥈 **Tier A（ミドルアッパー専門店：8,000円〜2万円）**: **{tier_a_cnt} 店舗**",
    f"  - 🥇 **Tier S（高級料亭・名店：客単価2万円〜）**: **{tier_s_cnt} 店舗**",
    f"  - 🏙️ **Tier R-都心（都心有名ラーメン店：銀座・新宿・渋谷等）**: **{tier_r_city_cnt} 店舗**",
    f"- **累計送信完了**: **{sent_cnt} 店舗**",
    f"- **未送信（残りアプローチ対象）**: **{len(all_shops) - sent_cnt} 店舗**",
    "",
    "---",
    "",
    "## 🚶‍♂️ 中央線沿線ラーメン店へ「ランチ訪問＋手渡し」する時の30秒トークスクリプト",
    "```text",
    "ごちそうさまでした！めちゃくちゃ美味しかったです！",
    "私、この中央線沿線で飲食店さんのインバウンド英語メニューや券売機ガイドを作っている和魂洋才の七夕と申します。",
    "最近このあたりも海外のお客さんがすごく増えていますよね。",
    "券売機の前で外国の方が迷うのを防ぐ『買い方＆こだわり英語POP』のサンプルを作ったので、もしよろしければ後ほど眺めてみてください！（※A4サンプルを手渡し）",
    "うちは買い切り39,800円で、お店のラーメン写真とこだわりを入れて最短3日で作っているので、もし必要そうでしたらインスタかサイトからいつでもご連絡ください！ありがとうございました！",
    "```",
    "",
    "---",
    "",
    "## 🚀 返信が来た時の共通フォロー返信テンプレート",
    "",
    "### ① 和食店・専門店（Tier S / Tier A）から返信が来た時（補助金フック入り）",
    "```text",
    "ご返信いただき誠にありがとうございます！",
    "貴店の看板料理【〇〇】の職人技やこだわりを外国人客に5秒で伝える「英語ストーリー解説カード」をお送りいたします（※添付画像をご確認ください）。",
    "",
    "カウンター越しのお客様との会話や、現場スタッフ様の英語接客にぜひそのままご活用ください！",
    "",
    "また、現場で今夜から使える「インバウンド接客英語早見表（全3ページPDF・アレルギー確認シート付）」も公式サイトにて無料配布しております。",
    "👉 https://wakonyosai.com",
    "",
    "※なお、全メニューの英語化やスタッフ研修は、国の「小規模事業者持続化補助金（最大2/3補助）」や自治体のインバウンド支援金を活用して、実質負担を大幅に抑えて導入いただくことも可能です。申請サポートも含め、もし何かお力になれることがございましたらお気軽にお声がけください！",
    "```",
    "",
    "### ② ラーメン店（Tier R）から返信が来た時（買い切り39,800円プラン）",
    "```text",
    "ご返信いただき誠にありがとうございます！和魂洋才の七夕でございます。",
    "外国人のお客様が増えると嬉しい反面、券売機の前で立ち止まってしまったり、忙しい営業中に英語で聞かれて手が止まってしまうのが一番大変ですよね。",
    "",
    "本パッケージは、貴店のラーメン写真とお品書きを送っていただくだけで、以下のデータをすべてセットでお作りいたします。",
    "■ パッケージ内容（買い切り 39,800円 税込 / 納期3〜5日 / 納品後払い）",
    "① 券売機横・並び列用「英語の買い方＆メニュー解説POP（A4/A3対応高解像度PDF）」",
    "② カウンター卓上用「麺の硬さ・替え玉・油そば食べ方・お好み 指差しシート（PDF）」",
    "③ 店内掲示用「スープ・自家製麺・チャーシューのこだわり英語ストーリー（PDF）」",
    "",
    "同じ中央線沿線ですので、直接お店に伺って券売機を拝見しながらお打ち合わせすることも可能です。まずは看板ラーメンのお写真やお品書きをお送りいただければ、すぐに専用レイアウト案を作成いたします！",
    "```",
    "",
    "---",
    "",
    "## 🔥 【最優先】中央線沿線 ラーメン名店（No. 75〜92：残り9店舗を優先アタック！）",
    ""
]

def append_shop_md(lines, s):
    icon = "✅" if "送信済" in s["status"] else ("🔥" if "中央線" in s["tier"] else ("🍜" if "Tier R" in s["tier"] else "👉"))
    if s["ig"].startswith("@"):
        ig_link = f"[{s['ig']}](https://www.instagram.com/{s['ig'].lstrip('@')}/)"
    elif s["ig"].startswith("X:@"):
        ig_link = f"[{s['ig']}](https://x.com/{s['ig'].replace('X:@', '')})"
    else:
        ig_link = s["ig"]
    url_link = f"[{s['url']}]({s['url']})" if s["url"].startswith("http") else s["url"]
    lines.extend([
        f"### {icon} [{s['no']}] {s['name']} （{s['area']} / {s['genre']}）",
        f"- **ティア**: `{s['tier']}` ｜ **客単価**: {s['price']} ｜ **ステータス**: `{s['status']}`",
        f"- **推奨ルート**: **{s['route']}** ｜ **添付**: `{s['attachment']}`",
        f"- **SNS**: {ig_link} ｜ **Web**: {url_link} ｜ **TEL**: `{s['phone']}`",
        f"- **看板料理**: {s['specialty']}",
    ])
    if s["subject"] and s["subject"] != "-":
        lines.append(f"- **【Webフォーム件名】**: `{s['subject']}`")
    if s["memo"]:
        lines.append(f"- **💡 メモ**: {s['memo']}")
    lines.extend([
        "- **【コピペ用メッセージ本文】**:",
        "```text",
        s["message"],
        "```",
        ""
    ])

# 未送信の中央線ラーメン9店舗を最上部に表示し、その下に送信済9店舗を並べる！
for s in [x for x in chuo_ramen_shops if "送信済" not in x["status"]]:
    append_shop_md(md_lines, s)

md_lines.extend([
    "---",
    "",
    "## ✅ 送信完了済み：中央線沿線 ラーメン名店 9店舗（2026/12/01 完了）",
    ""
])
for s in [x for x in chuo_ramen_shops if "送信済" in x["status"]]:
    append_shop_md(md_lines, s)

md_lines.extend([
    "---",
    "",
    "## 📋 和食・専門店・高級料亭 74店舗（No. 1〜74）",
    ""
])
for s in existing_shops:
    append_shop_md(md_lines, s)

md_lines.extend([
    "---",
    "",
    "## 🏙️ 都心有名ラーメン店 16店舗（No. 93〜108）",
    ""
])
for s in central_ramen_shops:
    append_shop_md(md_lines, s)

with open(OUT_MD, "w", encoding="utf-8") as f:
    f.write("\n".join(md_lines))
print(f"Saved Unified Master Markdown: {OUT_MD}")


# =====================================================================
# 6. 統合アクションプラン＆営業ロードマップ PDF（全3ページ）生成
# =====================================================================
PDF_HTML = f"""<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="UTF-8">
<title>和魂洋才 統合アクションプラン＆営業ロードマップ【最新版】</title>
<style>
  @page {{
    size: A4 portrait;
    margin: 9.5mm 12.5mm 9.5mm 12.5mm;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    font-family: "Hiragino Kaku Gothic ProN", "Noto Sans JP", sans-serif;
    color: #1e293b;
    line-height: 1.42;
    font-size: 8.1pt;
    margin: 0;
    padding: 0;
  }}
  .header {{
    border-bottom: 2px solid #0f172a;
    padding-bottom: 4px;
    margin-bottom: 8px;
    display: flex;
    justify-content: space-between;
    align-items: flex-end;
  }}
  .brand {{ font-size: 12.8pt; font-weight: 700; color: #0f172a; font-family: "Hiragino Mincho ProN", serif; }}
  .meta {{ font-size: 7.2pt; color: #64748b; }}
  h2 {{ font-size: 9.6pt; margin: 9px 0 4px 0; color: #0f172a; border-left: 4px solid #b45309; padding-left: 7px; }}
  table {{
    width: 100%;
    table-layout: fixed;
    border-collapse: collapse;
    margin-bottom: 7px;
    font-size: 7.4pt;
    word-break: break-word;
  }}
  th {{ background-color: #0f172a; color: #ffffff; border: 1px solid #cbd5e1; padding: 3.5px 5.5px; text-align: left; font-weight: 700; }}
  td {{ border: 1px solid #cbd5e1; padding: 3.5px 5.5px; vertical-align: top; }}
  .orange-box {{ background: #fff7ed; border: 1px solid #fb923c; border-radius: 5px; padding: 6px 9px; margin-bottom: 8px; font-size: 7.6pt; color: #9a3412; }}
  .green-box {{ background: #f0fdf4; border: 1px solid #86efac; border-radius: 5px; padding: 6px 9px; margin-bottom: 8px; font-size: 7.6pt; color: #166534; }}
  .tier-grid {{ display: grid; grid-template-columns: repeat(2, 1fr); gap: 7px; margin-bottom: 8px; }}
  .tier-card {{ border: 1px solid #cbd5e1; border-radius: 5px; padding: 6px 8px; background: #ffffff; }}
  .tier-title {{ font-weight: 700; font-size: 8.3pt; margin-bottom: 3px; }}
  .badge {{ display: inline-block; padding: 1px 5px; border-radius: 3px; font-size: 6.7pt; font-weight: 700; }}
  .b-orange {{ background: #ffedd5; color: #c2410c; }}
  .b-gold {{ background: #fef3c7; color: #92400e; }}
  .b-blue {{ background: #dbeafe; color: #1e40af; }}
  .b-red {{ background: #fee2e2; color: #991b1b; }}
  .b-green {{ background: #dcfce7; color: #166534; }}
  .page-break {{ page-break-after: always; }}
  .footer {{ margin-top: 6px; border-top: 1px solid #e2e8f0; padding-top: 3px; font-size: 6.9pt; color: #94a3b8; display: flex; justify-content: space-between; }}
</style>
</head>
<body>

<!-- PAGE 1 -->
<div class="header">
  <div>
    <span class="brand">和魂洋才 ─ WAKONYOSAI ─</span>
    <span style="font-size: 10pt; font-weight: 700; margin-left: 8px;">統合アクションプラン＆営業ロードマップ【全{len(all_shops)}店舗 最新版】</span>
  </div>
  <div class="meta">2026年12月01日更新｜累計35店舗送信完了（中央線ラーメン9店達成）</div>
</div>

<div class="orange-box">
  <strong>🔥 【最重要ブルーオーシャン】中央線沿線（荻窪〜立川）ラーメン名店への集中アプローチ</strong><br>
  12/01時点で前半9店舗（春木屋・ふっく・麺尊RAGE・えん寺・洞くつ家・ホープ軒本舗・さくら井・すず鬼・珍々亭）への送信が完了！引き続き<strong>残り9店舗（武蔵境鶉〜立川鏡花・井の庄・楽観）</strong>へのDM送信および<strong>ランチ訪問＋A4サンプルPOP手渡し</strong>で最速成約を狙います。
</div>

<h2>1. 全{len(all_shops)}店舗「4ティア攻略ポートフォリオ」</h2>
<div class="tier-grid">
  <div class="tier-card" style="border-top: 3px solid #ea580c; background: #fffbf7;">
    <div class="tier-title"><span class="badge b-orange">★最優先 Tier R-中央線</span> 沿線ラーメン名店（{tier_r_chuo_cnt}店舗）</div>
    <div style="font-size: 7.2pt; color: #475569;"><strong>9店舗送信済</strong> ／ 残り9店舗（武蔵境・小金井・国分寺・国立・立川）</div>
    <div style="font-size: 7.2pt; margin-top: 3px;"><strong>商材：</strong>券売機＆こだわりPOP（買い切り39,800円）<br><strong>強み：</strong>油そば食べ方・6種麺選び・辛さ指定の悩みを即解決＋対面可</div>
  </div>
  <div class="tier-card" style="border-top: 3px solid #0284c7;">
    <div class="tier-title"><span class="badge b-blue">Tier A</span> ミドルアッパー専門店（{tier_a_cnt}店舗）</div>
    <div style="font-size: 7.2pt; color: #475569;">客単価 8,000円〜2万円（カウンター鮨・天ぷら・焼鳥・割烹）</div>
    <div style="font-size: 7.2pt; margin-top: 3px;"><strong>商材：</strong>看板料理3品4,980円〜 / 導入スプリント18万円<br><strong>強み：</strong>補助金（最大2/3補助）＋個別サンプル画像＋無料3Pハンドブック</div>
  </div>
  <div class="tier-card" style="border-top: 3px solid #d97706;">
    <div class="tier-title"><span class="badge b-gold">Tier S</span> 高級料亭・名店（{tier_s_cnt}店舗）</div>
    <div style="font-size: 7.2pt; color: #475569;">客単価 2万円〜6万円（銀座・麻布・赤坂・京都・北新地）</div>
    <div style="font-size: 7.2pt; margin-top: 3px;"><strong>商材：</strong>導入スプリント18万円 / 月額研修10万円<br><strong>強み：</strong>銀座稲葉様のリアル指導実績＋補助金2/3活用提案</div>
  </div>
  <div class="tier-card" style="border-top: 3px solid #dc2626;">
    <div class="tier-title"><span class="badge b-red">Tier R-都心</span> 都心有名ラーメン店（{tier_r_city_cnt}店舗）</div>
    <div style="font-size: 7.2pt; color: #475569;">銀座・浅草・上野・新宿・渋谷・六本木・池袋・秋葉原</div>
    <div style="font-size: 7.2pt; margin-top: 3px;"><strong>商材：</strong>券売機＆こだわりストーリーPOP（39,800円）<br><strong>強み：</strong>既存の機械翻訳POPから「職人の魂が伝わる英語」への刷新提案</div>
  </div>
</div>

<h2>2. 2026年12月 月商70万円 達成シミュレーション</h2>
<table>
  <thead>
    <tr>
      <th style="width: 40%;">商品・サービス柱</th>
      <th style="width: 22%;">対象ティア</th>
      <th style="width: 14%;">単価目安</th>
      <th style="width: 9%;">目標</th>
      <th style="width: 15%;">想定売上</th>
    </tr>
  </thead>
  <tbody>
    <tr style="background: #fff7ed;">
      <td><strong>① 中央線ラーメン 券売機＆こだわりPOPパック（最速回収柱）</strong></td>
      <td>★Tier R-優先（中央線）</td>
      <td>39,800円</td>
      <td>5件</td>
      <td><strong>199,000円</strong></td>
    </tr>
    <tr>
      <td><strong>② おもてなし英語 導入スプリント（全部入り・補助金2/3対象）</strong></td>
      <td>Tier S / Tier A</td>
      <td>180,000円</td>
      <td>2件</td>
      <td><strong>360,000円</strong></td>
    </tr>
    <tr>
      <td><strong>③ 既存・月額顧問レッスン（銀座稲葉様 ほか）</strong></td>
      <td>Tier S（継続）</td>
      <td>100,000円</td>
      <td>1件</td>
      <td><strong>100,000円</strong></td>
    </tr>
    <tr>
      <td><strong>④ 季節のお品書き英訳 / 指差しガイド制作</strong></td>
      <td>Tier S / Tier A</td>
      <td>50,000円</td>
      <td>2件</td>
      <td><strong>100,000円</strong></td>
    </tr>
    <tr>
      <td><strong>⑤ 看板料理3品お試しパック（フロント入口）</strong></td>
      <td>Tier A</td>
      <td>4,980円</td>
      <td>4件</td>
      <td><strong>19,920円</strong></td>
    </tr>
    <tr style="background: #dcfce7;">
      <td colspan="3"><strong>【合計】2026年12月 目標売上シミュレーション</strong></td>
      <td><strong>14件</strong></td>
      <td><strong>778,920円</strong></td>
    </tr>
  </tbody>
</table>

<div class="green-box">
  <strong>💰 補助金フック（国の小規模事業者持続化補助金）：</strong> Tier S・Tier A の導入スプリント（18万円）や英語HP制作は、最大2/3補助の対象経費として案内可能。実質自己負担6万円〜で導入できる訴求をWeb・ハンドブック・DMすべてに実装済です。
</div>

<div class="footer">
  <span>和魂洋才（WAKONYOSAI）— https://wakonyosai.com</span>
  <span>Page 1 / 3</span>
</div>
<div class="page-break"></div>

<!-- PAGE 2 -->
<div class="header">
  <div>
    <span class="brand">和魂洋才 ─ WAKONYOSAI ─</span>
    <span style="font-size: 10pt; font-weight: 700; margin-left: 8px;">12月週次アクションプラン ＆ SNS発信ロードマップ</span>
  </div>
  <div class="meta">中央線沿線即動（対面・DM）✕ ノンボイス営業 ✕ SNS全12回連動</div>
</div>

<h2>3. 12月 週次実行スケジュール</h2>
<table>
  <thead>
    <tr>
      <th style="width: 13%;">期間</th>
      <th style="width: 24%;">重点テーマ</th>
      <th style="width: 45%;">具体的な実行アクション</th>
      <th style="width: 18%;">目標KPI</th>
    </tr>
  </thead>
  <tbody>
    <tr style="background: #fff7ed;">
      <td><strong>Week 1</strong><br>12/01〜12/06</td>
      <td><span class="badge b-orange">★進行中</span> 中央線ラーメン残り9店＆浅草・上野集中</td>
      <td>① <span class="badge b-green">完了</span> 中央線前半9店舗送信済（計35店済）<br>② 中央線残り9店（鶉・くじら食堂・一平ソバ・ムタヒロ・紅葉・修・鏡花・井の庄・楽観）へDM/訪問手渡し<br>③ 浅草・上野専門店（No.22〜41）へDM送信 ＋ IG特別Tips投稿</td>
      <td>中央線18店完了<br>浅草・上野14店送信<br>ラーメンPOP 2件成約</td>
    </tr>
    <tr>
      <td><strong>Week 2</strong><br>12/07〜12/13</td>
      <td><span class="badge b-blue">本命</span> 銀座・神楽坂アタック＆商談ラッシュ</td>
      <td>① 銀座・日本橋・神楽坂・目黒の未送信名店（No.42〜57）へ送信<br>② 受注した中央線ラーメンPOP（39,800円）を最短3日で高速制作・納品<br>③ 和食店Zoom相談（補助金2/3活用＋全3Pハンドブック提示）</td>
      <td>送信 16件<br>POP 2〜3件納品<br>スプリント1件内定</td>
    </tr>
    <tr>
      <td><strong>Week 3</strong><br>12/14〜12/20</td>
      <td><span class="badge b-gold">拡大</span> 京都・大阪＆都心ラーメン展開</td>
      <td>① 京都祇園・大阪北新地（No.58〜74）＋都心ラーメン（No.93〜108）へ送信<br>② 受注案件（導入スプリント・お品書き・POP）の制作納品＆請求<br>③ 銀座稲葉様 12月おせちレッスンの最終準備・実施</td>
      <td>計33店舗アプローチ<br>累計受注 50万円〜</td>
    </tr>
    <tr>
      <td><strong>Week 4</strong><br>12/21〜12/31</td>
      <td><span class="badge b-green">回収</span> 掘り起こしフォロー＆70万円着金達成</td>
      <td>① 過去送信済・未返信の有望店舗へ「無料3Pハンドブック」年末フォロー<br>② 全納品案件の検収・残額回収および1月分予約枠の確保<br>③ Looker Studio / GA4で12月の流入元・CVRを振り返り</td>
      <td>月商 70万円達成<br>全108店舗一巡完了</td>
    </tr>
  </tbody>
</table>

<h2>4. Instagram（全12回）＆ note 発信カレンダー（毎週火・木 15:00固定）</h2>
<table>
  <thead>
    <tr>
      <th style="width: 9%;">回</th>
      <th style="width: 15%;">予定日時</th>
      <th style="width: 35%;">テーマ・企画タイトル</th>
      <th style="width: 27%;">使用画像ファイル</th>
      <th style="width: 14%;">ステータス</th>
    </tr>
  </thead>
  <tbody>
    <tr><td>Vol.1</td><td>11/26(木) 10:00</td><td>定番料理の伝え方｜お造り・刺身編（note連動）</td><td><code>01_post_sashimi.png</code></td><td><span class="badge b-green">投稿済</span></td></tr>
    <tr><td>Vol.2</td><td>12/01(火) 15:00</td><td>年末年始の文化｜おせち重箱編（note追記反映済）</td><td><code>02_post_osechi_culture.png</code></td><td><span class="badge b-green">投稿済</span></td></tr>
    <tr><td>Vol.3</td><td>12/03(木) 15:00</td><td>おせちの由来｜黒豆「まめに働く」ストーリー編</td><td><code>03_post_kuromame.png</code></td><td>予定</td></tr>
    <tr style="background: #fef2f2;"><td><strong>Special</strong></td><td><strong>12/05(土) 随時</strong></td><td><strong>【読者反響企画】お重を開ける前のアレルギー確認英語</strong></td><td><code>12_post_osechi_allergy.png</code></td><td><strong>制作済・推奨</strong></td></tr>
    <tr><td>Vol.4</td><td>12/08(火) 15:00</td><td>冬の極上魚｜寒鰤（かんぶり）出世魚編</td><td><code>04_post_kanburi.png</code></td><td>予定</td></tr>
    <tr><td>Vol.5</td><td>12/10(木) 15:00</td><td>冬の高級珍味｜白子ポン酢「What is this?」対策</td><td><code>05_post_shirako.png</code></td><td>予定</td></tr>
    <tr><td>Vol.6</td><td>12/15(火) 15:00</td><td>冬の最高峰｜とらふぐ・てっさ国家免許の安心英語</td><td><code>06_post_fugu.png</code></td><td>予定</td></tr>
    <tr><td>Vol.7</td><td>12/17(木) 15:00</td><td>冬の日本酒｜熱燗の温度帯表現＆ペアリング</td><td><code>07_post_atsukan.png</code></td><td>予定</td></tr>
    <tr><td>Vol.8</td><td>12/22(火) 15:00</td><td>冬至の文化｜柚子（ゆず）の香りと無病息災</td><td><code>08_post_yuzu.png</code></td><td>予定</td></tr>
    <tr><td>Vol.9</td><td>12/24(木) 15:00</td><td>日本独自の文化｜日本のクリスマスと和食の楽しみ方</td><td><code>09_post_christmas.png</code></td><td>予定</td></tr>
    <tr><td>Vol.10</td><td>12/29(火) 15:00</td><td>大晦日の縁起物｜年越し蕎麦の2つの由来</td><td><code>10_post_toshikoshi_soba.png</code></td><td>予定</td></tr>
    <tr><td>Vol.11</td><td>01/05(火) 15:00</td><td>新年祝膳｜東京（角餅）と京都（丸餅）のお雑煮</td><td><code>11_post_ozoni.png</code></td><td>予定</td></tr>
  </tbody>
</table>

<div class="footer">
  <span>和魂洋才（WAKONYOSAI）— https://wakonyosai.com</span>
  <span>Page 2 / 3</span>
</div>
<div class="page-break"></div>

<!-- PAGE 3 -->
<div class="header">
  <div>
    <span class="brand">和魂洋才 ─ WAKONYOSAI ─</span>
    <span style="font-size: 10pt; font-weight: 700; margin-left: 8px;">毎日の黄金ルーティン ＆ 整理済みフォルダ構成マップ</span>
  </div>
  <div class="meta">迷わず動ける日次ガイド＆デスクトップ管理ルール</div>
</div>

<h2>5. 毎日60分で完結する「黄金の営業ルーティン」</h2>
<table>
  <thead>
    <tr>
      <th style="width: 18%;">時間帯</th>
      <th style="width: 24%;">作業内容</th>
      <th style="width: 58%;">具体的な手順（これだけやればOK）</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><strong>午前（10:00〜11:00）</strong><br>30分</td>
      <td>新規DM・フォーム送信<br>（1日 5〜8店舗）</td>
      <td>① 統合Excelの「② 全店舗アタックリスト」を開き、未送信店舗を5〜8件選ぶ<br>② 相手の最新投稿に「いいね」を押してからコピペ本文（ラーメン店は <code>sample_ramen_pop.png</code> 添付）を送信<br>③ 送信後、Excelの「進捗ステータス」を <code>送信済（12/XX IG-DM）</code> に更新</td>
    </tr>
    <tr style="background: #fff7ed;">
      <td><strong>昼下がり（13:30〜15:00）</strong><br>週2〜3日</td>
      <td>中央線ラーメン店<br>ランチ訪問＆POP手渡し</td>
      <td>① <code>sample_ramen_pop.png</code> をA4カラー印刷してクリアファイルに入れて持参<br>② ピークを外した14時頃に食事を楽しみ、会計時に「英語POPのサンプルです！」と30秒で直接手渡し（圧倒的高確率！）</td>
    </tr>
    <tr>
      <td><strong>午後（15:00〜17:15）</strong><br>15〜30分</td>
      <td>SNS投稿＆返信・KPI確認</td>
      <td>① 火・木15:00にInstagram投稿／DM・noteコメント・メール返信対応<br>② 予約通知メールの「📅 Macカレンダーに追加」リンクを1クリック<br>③ 管理画面（<code>wakonyosai.com/admin</code>）と統合Excel①のKPI進捗を確認</td>
    </tr>
  </tbody>
</table>

<h2>6. デスクトップフォルダ構成マップ（全6フォルダ・迷わない設計）</h2>
<table>
  <thead>
    <tr>
      <th style="width: 38%;">フォルダ名</th>
      <th style="width: 62%;">中に入っているファイルと用途</th>
    </tr>
  </thead>
  <tbody>
    <tr style="background: #fef3c7;">
      <td><strong>00_★最新の統合マスター資料（まずはここを開く）</strong></td>
      <td>
        ・<code>和魂洋才_統合マスター管理表_最新版.xlsx</code>（<strong>★最重要・日々更新用</strong>）<br>
        ・<code>和魂洋才_統合アクションプラン＆営業ロードマップ_最新版.pdf</code>（本PDF）<br>
        ・<code>和魂洋才_DMコピペ台帳_最新版.md</code>（テキスト閲覧・コピペ用）
      </td>
    </tr>
    <tr>
      <td><strong>01_顧客案件_銀座稲葉</strong></td>
      <td>銀座稲葉様の月別レッスン教材・献立・おせち資料一式（20261007 / 20261109 / 202612）</td>
    </tr>
    <tr>
      <td><strong>02_営業用サンプル＆無料配布特典</strong></td>
      <td>
        ・<code>無料ハンドブック_最新版/free_handbook_sample.pdf</code>（全3P・アレルギー確認＆補助金入）<br>
        ・<code>和食店向け_個別サンプルカード（21店舗）/</code>（No.1〜21の店舗別画像）<br>
        ・<code>ラーメン店向け_券売機POPサンプル/sample_ramen_pop.png</code>（★A4印刷・DM添付用）
      </td>
    </tr>
    <tr>
      <td><strong>03_SNS・note集客コンテンツ</strong></td>
      <td>
        ・<code>Instagram投稿用画像（全12回＋キャプション）/</code>（01〜12完成画像＋キャプション集＋元写真素材）<br>
        ・<code>note記事原稿＆運用マニュアル/</code>（第1回刺身編・第2回おせち編追記済・チェックリスト）
      </td>
    </tr>
    <tr>
      <td><strong>04_Webサイト本番データ（wakonyosai.com）</strong></td>
      <td>本番サイト稼働ファイル（<code>index.html</code>, <code>admin.html</code>, 背景画像類）</td>
    </tr>
    <tr style="background: #f1f5f9;">
      <td><strong>99_旧資料アーカイブ（不要・過去バージョン）</strong></td>
      <td>過去の旧版ファイルを安全に退避。通常業務では開く必要なし。</td>
    </tr>
  </tbody>
</table>

<div class="footer">
  <span>和魂洋才（WAKONYOSAI）— 管理画面: https://wakonyosai.com/admin (PIN: 1320)</span>
  <span>Page 3 / 3</span>
</div>

</body>
</html>
"""

with open(OUT_HTML, "w", encoding="utf-8") as f:
    f.write(PDF_HTML)

subprocess.run([
    CHROME_PATH,
    "--headless",
    "--disable-gpu",
    f"--print-to-pdf={OUT_PDF}",
    OUT_HTML
], check=True)

print(f"Saved Unified Master PDF: {OUT_PDF}")
