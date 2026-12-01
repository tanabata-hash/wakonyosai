import os
import csv
import re
import subprocess
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

BASE_DIR = "/Users/tanabata/.gemini/antigravity/scratch/wakonyosai"
CHROME_PATH = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

OUT_XLSX = os.path.join(BASE_DIR, "和魂洋才_統合マスター管理表_全90店舗＆ロードマップ.xlsx")
OUT_MD = os.path.join(BASE_DIR, "和魂洋才_全90店舗_DMコピペ台帳_最新版.md")
OUT_HTML = os.path.join(BASE_DIR, "unified_master_roadmap.html")
OUT_PDF = os.path.join(BASE_DIR, "和魂洋才_統合アクションプラン＆営業ロードマップ_最新版.pdf")


# =====================================================================
# 1. 既存74店舗の読み込みとティア分類
# =====================================================================
def classify_tier(price_str, genre_str):
    """客単価と業態から Tier S（高級料亭・名店）と Tier A（ミドルアッパー専門店）に分類する"""
    if "ラーメン" in genre_str or "つけ麺" in genre_str or "中華そば" in genre_str:
        return "Tier R：有名ラーメン店（POP特化）"
    # 2万円以上・2.5万円以上・3万円以上・4万円以上・20,000円以上を Tier S とする
    if any(k in price_str for k in ["2万円〜", "2.5万円", "3万円", "3.5万円", "4万円", "20,000", "25,000", "30,000", "35,000", "40,000"]):
        return "Tier S：高級料亭・名店（2万円〜）"
    return "Tier A：ミドルアッパー専門店（8千円〜2万円）"


def get_sample_attachment(no_int, shop_name, tier):
    """添付すべきサンプルファイル名を返す"""
    if tier.startswith("Tier R"):
        return "sample_ramen_pop.png（02_営業用サンプル内）"
    if no_int <= 21:
        return f"wakonyosai_sample_{no_int}_*.png（個別作成済）"
    return "返信後に個別作成／無料ハンドブック案内"


def get_recommended_offer(tier):
    """ティア別の主力オファー商材を返す"""
    if tier.startswith("Tier S"):
        return "導入スプリント18万円 / 季節お品書き英訳2.5万円〜（補助金2/3対応）"
    elif tier.startswith("Tier A"):
        return "看板料理3品英語化4,980円〜 / 導入スプリント18万円（補助金2/3対応）"
    else:
        return "券売機＆こだわりストーリーPOP制作パック（買い切り39,800円税込）"


def make_ramen_dm(shop_name, specialty):
    """有名ラーメン店向けの画像添付型DM本文を生成する"""
    return (
        f"{shop_name}様\n"
        "突然のメッセージにて大変失礼いたします。\n"
        "いつも素晴らしいラーメンのご発信を拝見しております！\n\n"
        "現在、都内の人気飲食店様向けに、外国人ゲストの注文スムーズ化と満足度を高める「インバウンド対応シート」の制作支援を行っております、和魂洋才（Wakonyosai）の七夕と申します。\n\n"
        "海外のお客様にとって、日本の券売機は「買い方が分からず迷ってしまう」最大の難所であり、現場スタッフ様の負担や回転率低下の原因になりがちです。\n\n"
        f"貴店の名物【{specialty}】のこだわりを海外のお客様にも瞬時に伝え、券売機前の渋滞を防ぐための\n"
        "【券売機の買い方 4ステップ ＋ スープ・麺のこだわり英語ストーリー ＋ 替え玉・お好み指差しシート】\n"
        "を1枚にまとめた「店頭・卓上用 英語POPサンプル（添付画像）」を作成いたしました。\n\n"
        "もし「外国人のお客さんが券売機で迷うのを防ぎたい」「スープや自家製麺のこだわりを英語で伝えたい」というお悩みがございましたら、貴店専用の写真とお品書きで最短3日（買い切り 39,800円税込）にてお作りしております。\n\n"
        "まずは添付のサンプル画像を、現場の外国人接客のアイデアとしてご自由にお役立ていただけますと幸いです！\n\n"
        "▼ 私たちの制作実績・詳細\n"
        "https://wakonyosai.com"
    )


# 既存74店舗を mass_attack_list.csv から読み込む
existing_shops = []
with open(os.path.join(BASE_DIR, "mass_attack_list.csv"), "r", encoding="utf-8-sig") as f:
    reader = csv.DictReader(f)
    for row in reader:
        no_int = int(row["No"])
        tier = classify_tier(row["客単価"], row["業態"])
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
            "attachment": get_sample_attachment(no_int, row["店舗名"], tier),
            "ig": row["Instagramアカウント"].strip(),
            "url": row["Webサイト_問い合わせURL"].strip(),
            "phone": row["電話番号"].strip(),
            "specialty": row["看板料理_差し込み用"].strip(),
            "message": row["【コピペ用】送信メッセージ本文（完成版）"].strip(),
            "memo": ""
        })

# No順に昇順ソート（No.20とNo.21のズレを綺麗に修正）
existing_shops.sort(key=lambda x: x["no"])

# =====================================================================
# 2. 新規追加：有名・行列ラーメン店 16店舗（No. 75〜90）
# =====================================================================
ramen_shops_raw = [
    (75, "銀座 八五（はちごう）", "銀座", "清湯中華そば", "1,200円〜2,000円", "@ginza_hachigou", "https://katsumoto-japan.com/ginza_hachigou.html", "-", "タレを使わない黄金のコンソメ風中華そば（ミシュラン掲載）", "Instagram DM（POP画像添付）"),
    (76, "銀座 むぎとオリーブ 銀座本店", "銀座", "蛤・鶏SOBA", "1,200円〜1,800円", "@mugiolive", "https://www.instagram.com/mugiolive/", "-", "三重県桑名産ハマグリと大山鶏のトリプルSOBA", "Instagram DM（POP画像添付）"),
    (77, "銀座 篝（かがり）本店", "銀座", "鶏白湯SOBA", "1,300円〜2,000円", "-", "https://kagari.thebase.in/", "-", "濃厚クリーミーな極上鶏白湯SOBAと季節野菜", "Webフォーム / 店頭案内"),
    (78, "つじ田 銀座店", "銀座", "濃厚つけ麺", "1,100円〜1,600円", "@tsujita_japan", "https://tsukemen-tsujita.com/", "-", "濃厚豚骨魚介つけ麺（すだち・黒七味の3段階味変）", "Instagram DM（POP画像添付）"),
    (79, "麺 みつヰ（田原町・浅草）", "浅草", "手もみ中華そば", "1,100円〜1,600円", "@men.mitsuwi", "https://www.instagram.com/men.mitsuwi/", "-", "自家製手もみ多加水麺と芳醇な醤油スープ", "Instagram DM（POP画像添付）"),
    (80, "浅草 よろゐ屋", "浅草", "和風醤油ラーメン", "1,000円〜1,500円", "-", "https://www.yoroiya.jp/", "03-3845-4618", "柚子香る和風出汁の老舗醤油ラーメンと双子味玉", "Webフォーム / 公式サイト"),
    (81, "らーめん 鴨to葱 上野御徒町本店", "上野", "鴨だしラーメン", "1,100円〜1,700円", "@ramen_kamo_to_negi", "https://www.instagram.com/ramen_kamo_to_negi/", "-", "鴨と葱と水のみで炊き上げた極上鴨コンフィ麺", "Instagram DM（POP画像添付）"),
    (82, "麺屋 海神（かいじん）新宿本店", "新宿", "あら炊き塩ラーメン", "1,000円〜1,500円", "-", "https://menya-kaijin.tokyo/", "03-3356-5658", "日替わり鮮魚のあら炊き透き通る極上塩スープ", "Webフォーム / 公式サイト"),
    (83, "らぁ麺 はやし田 新宿本店", "新宿", "鴨・地鶏醤油ラーメン", "1,000円〜1,500円", "-", "https://www.ramenings.com/", "03-6380-0047", "鴨と大山鶏の丸鶏スープ・全粒粉ストレート麺", "Webフォーム / 運営会社窓口"),
    (84, "風雲児（ふううんじ）新宿本店", "新宿", "濃厚鶏白湯つけ麺", "1,100円〜1,500円", "-", "https://www.fu-unji.com/", "03-6413-8480", "国産鶏白湯と瀬戸内海産魚介の濃厚Wスープつけ麺", "Webフォーム / 公式サイト"),
    (85, "ラーメン凪 新宿ゴールデン街店本館", "新宿", "煮干ラーメン", "1,200円〜1,800円", "-", "https://nagispirits.com/", "03-3205-1925", "20種以上の煮干をブレンドした超濃厚すごい煮干スープ", "Webフォーム / 運営会社窓口"),
    (86, "Jikasei MENSHO 渋谷パルコ店", "渋谷", "自家製麺・和牛・ヴィーガン", "1,300円〜2,200円", "@jikaseimensho", "https://www.instagram.com/jikaseimensho/", "-", "挽きたて自家製麺の和牛醤油・ヴィーガン担々麺", "Instagram DM（POP画像添付）"),
    (87, "ハラル和牛ラーメン 牛門 渋谷店", "渋谷", "ハラル和牛ラーメン", "1,800円〜3,000円", "-", "https://gyumon-group.com/", "-", "訪日ムスリム客に大人気のハラル認証A5和牛ラーメン", "Webフォーム / 公式SNS"),
    (88, "入鹿TOKYO（イルカトウキョウ）六本木", "六本木", "ポルチーニ醤油ラーメン", "1,400円〜2,200円", "-", "https://ameblo.jp/irukatokyo/", "-", "名古屋コーチン・黒豚・伊勢海老・ムール貝のカルテットスープ", "公式SNS / ブログ窓口"),
    (89, "麺創房 無敵家（むてきや）池袋", "池袋", "濃厚豚骨ラーメン", "1,100円〜1,800円", "@mutekiya", "https://www.mutekiya.com/", "03-3982-7656", "16時間炊き上げたコク旨濃厚豚骨・分厚い角煮チャーシュー", "Instagram DM（POP画像添付）"),
    (90, "麺処 ほん田 秋葉原本店", "秋葉原", "自家製麺・醤油・塩", "1,300円〜2,000円", "-", "https://noodleshonda.co.jp/", "-", "数種のブランド鶏と魚介の清湯スープ＆自家製熟成麺", "Webフォーム / 公式サイト"),
]

ramen_shops = []
for no_int, name, area, genre, price, ig, url, phone, specialty, route in ramen_shops_raw:
    tier = "Tier R：有名ラーメン店（POP特化）"
    ramen_shops.append({
        "no": no_int,
        "tier": tier,
        "name": name,
        "area": area,
        "genre": genre,
        "price": price,
        "status": "未送信（新規ラーメン枠）",
        "route": route,
        "offer": get_recommended_offer(tier),
        "attachment": get_sample_attachment(no_int, name, tier),
        "ig": ig,
        "url": url,
        "phone": phone,
        "specialty": specialty,
        "message": make_ramen_dm(name, specialty),
        "memo": "sample_ramen_pop.png を添付送信"
    })

all_shops = existing_shops + ramen_shops
print(f"Total unified shops: {len(all_shops)}")


# =====================================================================
# 3. 統合マスターExcelブック生成（4シート構成）
# =====================================================================
wb = openpyxl.Workbook()

# 共通スタイル定義
FONT_FAMILY = "Hiragino Kaku Gothic ProN"
thin_border = Border(
    left=Side(style="thin", color="CBD5E1"),
    right=Side(style="thin", color="CBD5E1"),
    top=Side(style="thin", color="CBD5E1"),
    bottom=Side(style="thin", color="CBD5E1")
)
header_fill = PatternFill(start_color="0F172A", end_color="0F172A", fill_type="solid")
header_font = Font(name=FONT_FAMILY, size=10, bold=True, color="FFFFFF")
title_font = Font(name=FONT_FAMILY, size=14, bold=True, color="0F172A")
sub_font = Font(name=FONT_FAMILY, size=10, bold=True, color="B45309")
regular_font = Font(name=FONT_FAMILY, size=9.5, color="1E293B")
bold_font = Font(name=FONT_FAMILY, size=9.5, bold=True, color="0F172A")
link_font = Font(name=FONT_FAMILY, size=9.5, color="0284C7", underline="single")

# 色分け塗りつぶし
fill_tier_s = PatternFill(start_color="FEF3C7", end_color="FEF3C7", fill_type="solid")   # ゴールド系
fill_tier_a = PatternFill(start_color="DBEAFE", end_color="DBEAFE", fill_type="solid")   # ブルー系
fill_tier_r = PatternFill(start_color="FEE2E2", end_color="FEE2E2", fill_type="solid")   # レッド系
fill_done = PatternFill(start_color="DCFCE7", end_color="DCFCE7", fill_type="solid")     # グリーン（送信済）
fill_todo = PatternFill(start_color="FFFBEB", end_color="FFFBEB", fill_type="solid")     # 薄い黄色（未送信）
fill_card = PatternFill(start_color="F8FAFC", end_color="F8FAFC", fill_type="solid")

# ---------------------------------------------------------------------
# SHEET 1: ① KPI＆進捗ダッシュボード
# ---------------------------------------------------------------------
ws1 = wb.active
ws1.title = "① KPI＆進捗ダッシュボード"
ws1.views.sheetView[0].showGridLines = True

ws1["B2"] = "和魂洋才（WAKONYOSAI）統合営業マスター管理表"
ws1["B2"].font = Font(name=FONT_FAMILY, size=16, bold=True, color="0F172A")
ws1["B3"] = "最終更新：2026年12月01日 ｜ 高級料亭・ミドルアッパー専門店・行列ラーメン店 全90店舗＆SNS・行動計画 一体型"
ws1["B3"].font = Font(name=FONT_FAMILY, size=10, color="64748B")

# KPIサマリー表（数式連動）
ws1["B5"] = "■ 1. アタックリスト全体進捗（シート②のステータス変更で自動集計されます）"
ws1["B5"].font = sub_font

kpi_headers = ["指標・カテゴリ", "件数（自動集計）", "構成比 / 達成率", "主力オファー・単価目安"]
for idx, h in enumerate(kpi_headers, start=2):
    cell = ws1.cell(row=6, column=idx, value=h)
    cell.fill = header_fill
    cell.font = header_font
    cell.alignment = Alignment(horizontal="center", vertical="center")
    cell.border = thin_border

sheet2_ref = "'② 全90店舗アタックリスト'"
kpi_rows = [
    ("全ターゲット店舗数（合計）", f"=COUNTA({sheet2_ref}!C2:C200)", "100.0%", "全業態カバー（東京・京都・大阪）"),
    ("　├ Tier S：高級料亭・名店（2万円〜）", f"=COUNTIF({sheet2_ref}!B2:B200,\"Tier S*\")", "=C8/$C$7", "導入スプリント18万円 / お品書き2.5万円〜（補助金対応）"),
    ("　├ Tier A：ミドルアッパー専門店（8千円〜2万円）", f"=COUNTIF({sheet2_ref}!B2:B200,\"Tier A*\")", "=C9/$C$7", "看板料理3品4,980円〜 / 導入スプリント18万円（補助金対応）"),
    ("　└ Tier R：有名ラーメン店（POP特化）", f"=COUNTIF({sheet2_ref}!B2:B200,\"Tier R*\")", "=C10/$C$7", "券売機＆こだわりストーリーPOP（買い切り39,800円税込）"),
    ("送信完了（アプローチ済）", f"=COUNTIF({sheet2_ref}!G2:G200,\"*送信済*\")", "=C11/$C$7", "返信待ち・フォローアップ対象"),
    ("未送信（これからアプローチ対象）", f"=C7-C11", "=C12/$C$7", "毎日5〜10件ずつDM／フォーム送信を実行"),
    ("商談中・サンプル返信あり", f"=COUNTIF({sheet2_ref}!G2:G200,\"*商談*\")+COUNTIF({sheet2_ref}!G2:G200,\"*返信*\")", "=C13/$C$7", "Zoom無料相談・試作シート納品へ誘導"),
    ("成約・受注完了", f"=COUNTIF({sheet2_ref}!G2:G200,\"*成約*\")", "=C14/$C$7", "着手金50%回収＆即時制作スタート"),
]

for r_offset, (label, formula_cnt, formula_pct, note) in enumerate(kpi_rows, start=7):
    ws1.cell(row=r_offset, column=2, value=label).font = bold_font if r_offset in (7, 11, 14) else regular_font
    c_cnt = ws1.cell(row=r_offset, column=3, value=formula_cnt)
    c_cnt.font = bold_font
    c_cnt.alignment = Alignment(horizontal="right", vertical="center")
    c_cnt.number_format = "#,##0\" 件\""

    c_pct = ws1.cell(row=r_offset, column=4, value=formula_pct)
    c_pct.font = regular_font
    c_pct.alignment = Alignment(horizontal="right", vertical="center")
    if isinstance(formula_pct, str) and formula_pct.startswith("="):
        c_pct.number_format = "0.0%"

    c_note = ws1.cell(row=r_offset, column=5, value=note)
    c_note.font = regular_font

    for col in range(2, 6):
        cell = ws1.cell(row=r_offset, column=col)
        cell.border = thin_border
        if r_offset == 8:
            cell.fill = fill_tier_s
        elif r_offset == 9:
            cell.fill = fill_tier_a
        elif r_offset == 10:
            cell.fill = fill_tier_r
        elif r_offset in (11, 14):
            cell.fill = fill_done

# 目標収益モデル表
ws1["B17"] = "■ 2. 2026年12月 収益目標シミュレーション（目標月商：70万円）"
ws1["B17"].font = sub_font

rev_headers = ["収益柱（商品・プラン）", "対象ティア", "単価（税込/目安）", "目標件数", "想定売上（自動計算）"]
for idx, h in enumerate(rev_headers, start=2):
    cell = ws1.cell(row=18, column=idx, value=h)
    cell.fill = header_fill
    cell.font = header_font
    cell.alignment = Alignment(horizontal="center", vertical="center")
    cell.border = thin_border

rev_rows = [
    ("① おもてなし英語 導入スプリント（全部入り）", "Tier S / Tier A", 180000, 2, "=D19*E19"),
    ("② 有名ラーメン店 券売機＆こだわりPOPパック", "Tier R（ラーメン）", 39800, 4, "=D20*E20"),
    ("③ 季節のお品書き英訳 / 指差しガイド制作", "Tier S / Tier A", 50000, 2, "=D21*E21"),
    ("④ 既存・月額顧問レッスン（銀座稲葉様 ほか）", "Tier S（継続）", 100000, 1, "=D22*E22"),
    ("⑤ 看板料理3品お試しパック（フロント商品）", "Tier A（入口）", 4980, 4, "=D23*E23"),
]

for idx, (prod, tgt, unit_p, qty, form_sum) in enumerate(rev_rows, start=19):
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

# 合計行
ws1.cell(row=24, column=2, value="【合計】月商シミュレーション").font = Font(name=FONT_FAMILY, size=10.5, bold=True, color="0F172A")
ws1.cell(row=24, column=5, value="=SUM(E19:E23)").number_format = "0\" 件\""
ws1.cell(row=24, column=5).font = bold_font
ws1.cell(row=24, column=5).alignment = Alignment(horizontal="center")
ws1.cell(row=24, column=6, value="=SUM(F19:F23)").number_format = "¥#,##0"
ws1.cell(row=24, column=6).font = Font(name=FONT_FAMILY, size=11, bold=True, color="15803D")
for col in range(2, 7):
    ws1.cell(row=24, column=col).border = thin_border
    ws1.cell(row=24, column=col).fill = fill_done

ws1["B26"] = "💡 補助金フックの活用：Tier S・Tier A の導入スプリント（18万円）や英語HP制作は、国の「小規模事業者持続化補助金（補助率2/3）」や自治体インバウンド補助金の対象経費として提案可能です。"
ws1["B26"].font = Font(name=FONT_FAMILY, size=9, bold=True, color="166534")

ws1.column_dimensions["A"].width = 3
ws1.column_dimensions["B"].width = 44
ws1.column_dimensions["C"].width = 22
ws1.column_dimensions["D"].width = 18
ws1.column_dimensions["E"].width = 46
ws1.column_dimensions["F"].width = 20

# ---------------------------------------------------------------------
# SHEET 2: ② 全90店舗アタックリスト
# ---------------------------------------------------------------------
ws2 = wb.create_sheet(title="② 全90店舗アタックリスト")
ws2.freeze_panes = "D2"

s2_headers = [
    "No", "ティア分類", "店舗名", "エリア", "業態", "客単価",
    "進捗ステータス", "推奨ルート", "推奨オファー商材", "添付サンプル",
    "Instagramアカウント", "公式Web / フォームURL", "電話番号",
    "看板料理・こだわり", "【コピペ用】送信メッセージ本文（完成版）", "送信日・メモ"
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
        s["ig"], s["url"], s["phone"], s["specialty"], s["message"], s["memo"]
    ]
    for col_idx, val in enumerate(vals, start=1):
        cell = ws2.cell(row=row_idx, column=col_idx, value=val)
        cell.border = thin_border
        cell.font = regular_font
        cell.alignment = Alignment(vertical="top", wrap_text=(col_idx in (2, 9, 10, 14, 15, 16)))

        # ティア色分け
        if col_idx == 2:
            cell.font = bold_font
            if s["tier"].startswith("Tier S"):
                cell.fill = fill_tier_s
            elif s["tier"].startswith("Tier A"):
                cell.fill = fill_tier_a
            else:
                cell.fill = fill_tier_r

        # 店舗名太字
        if col_idx == 3:
            cell.font = bold_font

        # ステータス色分け
        if col_idx == 7:
            cell.font = bold_font
            if "送信済" in s["status"] or "成約" in s["status"]:
                cell.fill = fill_done
            else:
                cell.fill = fill_todo

        # Instagramハイパーリンク
        if col_idx == 11 and val and val.startswith("@"):
            handle = val.lstrip("@")
            cell.hyperlink = f"https://www.instagram.com/{handle}/"
            cell.font = link_font

        # Web URLハイパーリンク
        if col_idx == 12 and val and val.startswith("http"):
            cell.hyperlink = val
            cell.font = link_font

    ws2.row_dimensions[row_idx].height = 42

ws2.auto_filter.ref = f"A1:P{len(all_shops) + 1}"

col_widths_s2 = [6, 28, 26, 13, 18, 16, 24, 22, 34, 26, 22, 32, 15, 32, 55, 22]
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
    ("基盤整備（完了）", "11月下旬", "公式サイト（wakonyosai.com）・管理画面・Macカレンダー連携・GA4/Looker Studio構築", "wakonyosai.com / admin", "本番稼働・テスト済", "完了"),
    ("基盤整備（完了）", "11/30〜12/01", "無料ハンドブック3P版（アレルギー確認＋補助金案内）＆ラーメン券売機POPサンプル完成", "free_handbook_sample.pdf / sample_ramen_pop.png", "全資材デスクトップ同期済", "完了"),
    ("Week 1：ラーメン店＆浅草・上野集中アタック", "12/01〜12/06", "【Tier R】有名ラーメン店16店舗へPOPサンプル画像添付でInstagram DM / フォーム送信", "シート② No.75〜90 + sample_ramen_pop.png", "16店舗全件送信・返信2〜3件獲得", "進行中"),
    ("Week 1：ラーメン店＆浅草・上野集中アタック", "12/01〜12/06", "【Tier A】浅草・上野・麻布の未送信専門店（No.22〜41）へInstagram DM送信", "シート② No.22〜41", "未送信14店舗へ送信完了", "進行中"),
    ("Week 1：SNS発信", "12/01〜12/06", "Instagram Vol.2（おせち）・Vol.3（黒豆）・特別Tips（アレルギー確認）を投稿", "03_SNS・note集客コンテンツ", "計3本投稿・note返信交流", "進行中"),
    ("Week 2：銀座・神楽坂＆商談ラッシュ", "12/07〜12/13", "【Tier S/A】銀座・日本橋・神楽坂・目黒の未送信名店（No.42〜57）へDM＆フォーム送信", "シート② No.42〜57", "16店舗全件アプローチ完了", "未着手"),
    ("Week 2：銀座・神楽坂＆商談ラッシュ", "12/07〜12/13", "返信があった店舗へ試作シート送付＆Zoom無料相談（補助金2/3活用提案）を実施", "予約フォーム / Macカレンダー自動登録", "商談3〜4件・ラーメンPOP 1〜2件受注", "未着手"),
    ("Week 2：SNS発信", "12/07〜12/13", "Instagram Vol.4（寒鰤）・Vol.5（白子）投稿＋note第3回公開", "03_SNS・note集客コンテンツ", "火木15:00厳守で投稿", "未着手"),
    ("Week 3：京都・大阪エリア展開＆制作納品", "12/14〜12/20", "【Tier S/A】京都祇園・大阪北新地の名店（No.58〜74）へ一斉アプローチ", "シート② No.58〜74", "関西17店舗全件アプローチ完了", "未着手"),
    ("Week 3：京都・大阪エリア展開＆制作納品", "12/14〜12/20", "受注したラーメンPOP（39,800円）および導入スプリント（18万円）の高速制作・納品", "PDF納品 / 着手金請求", "累計受注40〜50万円突破", "未着手"),
    ("Week 3：SNS発信", "12/14〜12/20", "Instagram Vol.6（とらふぐ）・Vol.7（熱燗）投稿", "03_SNS・note集客コンテンツ", "年末繁忙期の駆け込み需要獲得", "未着手"),
    ("Week 4：フォローアップ＆70万円着金達成", "12/21〜12/31", "11月・12月上旬送信済で未返信の有望店舗へ「無料ハンドブック3P版」の年末お礼フォロー", "シート② 送信済リスト（約50件）", "掘り起こし商談2〜3件獲得", "未着手"),
    ("Week 4：フォローアップ＆70万円着金達成", "12/21〜12/31", "銀座稲葉様 おせちレッスン実施＆新規受注案件の最終納品・残額回収", "01_顧客案件_銀座稲葉 / 請求書", "月商70万円達成・1月予約枠確保", "未着手"),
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
                cell.fill = fill_tier_a
            else:
                cell.fill = fill_todo
    ws4.row_dimensions[r_idx].height = 30

for idx, w in enumerate([26, 14, 48, 34, 28, 12], start=1):
    ws4.column_dimensions[get_column_letter(idx)].width = w

wb.save(OUT_XLSX)
print(f"Saved Unified Master Excel: {OUT_XLSX}")


# =====================================================================
# 4. 統合DMコピペ台帳 Markdown（全90店舗）生成
# =====================================================================
sent_cnt = sum(1 for s in all_shops if "送信済" in s["status"])
tier_s_cnt = sum(1 for s in all_shops if s["tier"].startswith("Tier S"))
tier_a_cnt = sum(1 for s in all_shops if s["tier"].startswith("Tier A"))
tier_r_cnt = sum(1 for s in all_shops if s["tier"].startswith("Tier R"))

md_lines = [
    "# 📘 和魂洋才（WAKONYOSAI）全90店舗 統合DM・営業コピペ台帳【最新版】",
    "",
    "**最終更新**: 2026年12月01日  ",
    "**対象**: 高級料亭・旅館（Tier S）〜 ミドルアッパー専門店（Tier A）〜 行列・有名ラーメン店（Tier R）まで全90店舗を一元化",
    "",
    "---",
    "",
    "## 📊 全体サマリー（2026/12/01 時点）",
    f"- **総ターゲット店舗数**: **{len(all_shops)} 店舗**",
    f"  - 🥇 **Tier S（高級料亭・名店：客単価2万円〜）**: **{tier_s_cnt} 店舗**",
    f"  - 🥈 **Tier A（ミドルアッパー専門店：8,000円〜2万円）**: **{tier_a_cnt} 店舗**",
    f"  - 🍜 **Tier R（有名・行列ラーメン店：券売機POP 39,800円）**: **{tier_r_cnt} 店舗**",
    f"- **送信済（アプローチ完了）**: **{sent_cnt} 店舗**",
    f"- **未送信（これからの注力対象）**: **{len(all_shops) - sent_cnt} 店舗**",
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
    "### ② 有名ラーメン店（Tier R）から返信が来た時（買い切り39,800円プラン）",
    "```text",
    "ご返信いただき誠にありがとうございます！和魂洋才の七夕でございます。",
    "外国人のお客様が増えると嬉しい反面、券売機の前で立ち止まってしまったり、忙しい営業中に英語で聞かれて手が止まってしまうのが一番大変ですよね。",
    "",
    "本パッケージは、貴店のラーメン写真とお品書きを送っていただくだけで、以下のデータをすべてセットでお作りいたします。",
    "■ パッケージ内容（買い切り 39,800円 税込 / 納期3〜5日 / 納品後払い）",
    "① 券売機横・並び列用「英語の買い方＆メニュー解説POP（A4/A3対応高解像度PDF）」",
    "② カウンター卓上用「麺の硬さ・替え玉・スープ割り 指差しシート（PDF）」",
    "③ 店内掲示用「スープ・自家製麺・チャーシューのこだわり英語ストーリー（PDF）」",
    "",
    "もしご興味がございましたら、貴店の一番の看板ラーメンのお写真やお品書きをこのDMでお送りいただければ、すぐに専用のレイアウト案を作成いたします！",
    "```",
    "",
    "---",
    "",
    "## 📋 全90店舗 リスト＆コピペ用メッセージ一覧",
    ""
]

for s in all_shops:
    icon = "✅" if "送信済" in s["status"] else ("🍜" if s["tier"].startswith("Tier R") else "👉")
    ig_link = f"[{s['ig']}](https://www.instagram.com/{s['ig'].lstrip('@')}/)" if s["ig"].startswith("@") else s["ig"]
    url_link = f"[{s['url']}]({s['url']})" if s["url"].startswith("http") else s["url"]
    md_lines.extend([
        f"### {icon} [{s['no']}] {s['name']} （{s['area']} / {s['genre']}）",
        f"- **ティア**: `{s['tier']}` ｜ **客単価**: {s['price']} ｜ **ステータス**: `{s['status']}`",
        f"- **推奨ルート**: **{s['route']}** ｜ **添付**: `{s['attachment']}`",
        f"- **Instagram**: {ig_link} ｜ **Web**: {url_link} ｜ **TEL**: `{s['phone']}`",
        f"- **看板料理**: {s['specialty']}",
        "- **【コピペ用メッセージ本文】**:",
        "```text",
        s["message"],
        "```",
        ""
    ])

with open(OUT_MD, "w", encoding="utf-8") as f:
    f.write("\n".join(md_lines))
print(f"Saved Unified Master Markdown: {OUT_MD}")


# =====================================================================
# 5. 統合アクションプラン＆営業ロードマップ PDF（全4ページ）生成
# =====================================================================
PDF_HTML = f"""<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="UTF-8">
<title>和魂洋才 統合アクションプラン＆営業ロードマップ【最新版】</title>
<style>
  @page {{
    size: A4 portrait;
    margin: 10mm 13mm 10mm 13mm;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    font-family: "Hiragino Kaku Gothic ProN", "Noto Sans JP", sans-serif;
    color: #1e293b;
    line-height: 1.45;
    font-size: 8.3pt;
    margin: 0;
    padding: 0;
  }}
  .header {{
    border-bottom: 2px solid #0f172a;
    padding-bottom: 5px;
    margin-bottom: 10px;
    display: flex;
    justify-content: space-between;
    align-items: flex-end;
  }}
  .brand {{ font-size: 13pt; font-weight: 700; color: #0f172a; font-family: "Hiragino Mincho ProN", serif; }}
  .meta {{ font-size: 7.4pt; color: #64748b; }}
  h1 {{ font-size: 13pt; margin: 0 0 6px 0; color: #0f172a; }}
  h2 {{ font-size: 10pt; margin: 10px 0 5px 0; color: #0f172a; border-left: 4px solid #b45309; padding-left: 7px; }}
  table {{
    width: 100%;
    table-layout: fixed;
    border-collapse: collapse;
    margin-bottom: 8px;
    font-size: 7.6pt;
    word-break: break-word;
  }}
  th {{ background-color: #0f172a; color: #ffffff; border: 1px solid #cbd5e1; padding: 4px 6px; text-align: left; font-weight: 700; }}
  td {{ border: 1px solid #cbd5e1; padding: 4px 6px; vertical-align: top; }}
  .lead-box {{ background: #fdfaf6; border-left: 3px solid #b45309; padding: 7px 10px; margin-bottom: 9px; font-size: 7.8pt; }}
  .green-box {{ background: #f0fdf4; border: 1px solid #86efac; border-radius: 5px; padding: 7px 10px; margin-bottom: 9px; font-size: 7.8pt; color: #166534; }}
  .tier-grid {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px; margin-bottom: 10px; }}
  .tier-card {{ border: 1px solid #cbd5e1; border-radius: 6px; padding: 8px 9px; background: #ffffff; }}
  .tier-title {{ font-weight: 700; font-size: 8.6pt; margin-bottom: 4px; }}
  .badge {{ display: inline-block; padding: 1px 5px; border-radius: 3px; font-size: 6.8pt; font-weight: 700; }}
  .b-gold {{ background: #fef3c7; color: #92400e; }}
  .b-blue {{ background: #dbeafe; color: #1e40af; }}
  .b-red {{ background: #fee2e2; color: #991b1b; }}
  .b-green {{ background: #dcfce7; color: #166534; }}
  .page-break {{ page-break-after: always; }}
  .footer {{ margin-top: 8px; border-top: 1px solid #e2e8f0; padding-top: 4px; font-size: 7pt; color: #94a3b8; display: flex; justify-content: space-between; }}
  .script-box {{ background: #f8fafc; border: 1px solid #cbd5e1; border-radius: 5px; padding: 7px 10px; font-size: 7.5pt; white-space: pre-wrap; margin-bottom: 8px; line-height: 1.45; }}
</style>
</head>
<body>

<!-- PAGE 1: 全体戦略・3ティア体制・月商70万円モデル -->
<div class="header">
  <div>
    <span class="brand">和魂洋才 ─ WAKONYOSAI ─</span>
    <span style="font-size: 10.5pt; font-weight: 700; margin-left: 10px;">統合アクションプラン＆営業ロードマップ【2026年12月 最新版】</span>
  </div>
  <div class="meta">全90店舗対応（高級店〜ラーメン店）｜完全一本化マスター</div>
</div>

<div class="lead-box">
  <strong>【本マスター資料の役割】</strong><br>
  これまで散在していた「アタックリスト」「30日間アクションプラン」「Instagramロードマップ」「ラーメン店営業マニュアル」を<strong>完全統合した唯一の最新マスター資料</strong>です。日々の進捗チェックと送信作業は、同フォルダ内のExcel（<code>和魂洋才_統合マスター管理表_全90店舗＆ロードマップ.xlsx</code>）と連動して進めます。
</div>

<h2>1. 全業態カバー「3ティア（Tier）攻略戦略」</h2>
<div class="tier-grid">
  <div class="tier-card" style="border-top: 3px solid #d97706;">
    <div class="tier-title"><span class="badge b-gold">Tier S</span> 高級料亭・名店（{tier_s_cnt}店舗）</div>
    <div style="font-size: 7.4pt; color: #475569; margin-bottom: 4px;">客単価 2万円〜6万円（銀座・麻布・赤坂・京都・北新地）</div>
    <ul style="margin: 0; padding-left: 14px; font-size: 7.4pt;">
      <li><strong>主力商材：</strong>導入スプリント（18万円）/ 月額研修（10万円）</li>
      <li><strong>フック：</strong>銀座稲葉様実績＋補助金（最大2/3補助）</li>
    </ul>
  </div>
  <div class="tier-card" style="border-top: 3px solid #0284c7;">
    <div class="tier-title"><span class="badge b-blue">Tier A</span> ミドルアッパー専門店（{tier_a_cnt}店舗）</div>
    <div style="font-size: 7.4pt; color: #475569; margin-bottom: 4px;">客単価 8,000円〜2万円（カウンター鮨・天ぷら・焼鳥・割烹）</div>
    <ul style="margin: 0; padding-left: 14px; font-size: 7.4pt;">
      <li><strong>主力商材：</strong>看板料理3品4,980円〜 / お品書き英訳2.5万円〜</li>
      <li><strong>フック：</strong>個別サンプル画像＋補助金活用＋無料3Pハンドブック</li>
    </ul>
  </div>
  <div class="tier-card" style="border-top: 3px solid #dc2626;">
    <div class="tier-title"><span class="badge b-red">Tier R</span> 有名・行列ラーメン店（{tier_r_cnt}店舗）</div>
    <div style="font-size: 7.4pt; color: #475569; margin-bottom: 4px;">客単価 1,000円〜2,000円（銀座・新宿・渋谷・浅草・池袋）</div>
    <ul style="margin: 0; padding-left: 14px; font-size: 7.4pt;">
      <li><strong>主力商材：</strong>券売機＆こだわりストーリーPOP（買い切り39,800円）</li>
      <li><strong>フック：</strong><code>sample_ramen_pop.png</code> 添付で一発理解・即決狙い</li>
    </ul>
  </div>
</div>

<div class="green-box">
  <strong>💰 補助金フック（Tier S・Tier A の成約率を劇的に引き上げる武器）：</strong><br>
  国の「小規模事業者持続化補助金（補助率2/3、上限50万〜200万円）」や東京都インバウンド対応力強化支援事業の対象経費（多言語メニュー・英語HP・販路開拓）として活用可能です。「実質3分の1の自己負担で導入できます」という案内をWebサイト・ハンドブック・DM返信すべてに標準搭載済みです。
</div>

<h2>2. 2026年12月 月商70万円 達成シミュレーション</h2>
<table>
  <thead>
    <tr>
      <th style="width: 38%;">商品・サービス柱</th>
      <th style="width: 18%;">対象ティア</th>
      <th style="width: 15%;">単価目安</th>
      <th style="width: 11%;">目標件数</th>
      <th style="width: 18%;">想定売上</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><strong>① おもてなし英語 導入スプリント（全部入り）</strong></td>
      <td>Tier S / Tier A</td>
      <td>180,000円</td>
      <td>2件</td>
      <td><strong>360,000円</strong></td>
    </tr>
    <tr>
      <td><strong>② ラーメン店 券売機＆こだわりPOPパック</strong></td>
      <td>Tier R（ラーメン）</td>
      <td>39,800円</td>
      <td>4件</td>
      <td><strong>159,200円</strong></td>
    </tr>
    <tr>
      <td><strong>③ 季節のお品書き英訳 / 指差しガイド制作</strong></td>
      <td>Tier S / Tier A</td>
      <td>50,000円</td>
      <td>2件</td>
      <td><strong>100,000円</strong></td>
    </tr>
    <tr>
      <td><strong>④ 既存・月額顧問レッスン（銀座稲葉様 等）</strong></td>
      <td>Tier S（継続）</td>
      <td>100,000円</td>
      <td>1件</td>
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
      <td><strong>13件</strong></td>
      <td><strong>739,120円</strong></td>
    </tr>
  </tbody>
</table>

<div class="footer">
  <span>和魂洋才（WAKONYOSAI）— https://wakonyosai.com</span>
  <span>Page 1 / 3</span>
</div>
<div class="page-break"></div>

<!-- PAGE 2: 12月週次アクションプラン ＆ SNS発信ロードマップ -->
<div class="header">
  <div>
    <span class="brand">和魂洋才 ─ WAKONYOSAI ─</span>
    <span style="font-size: 10.5pt; font-weight: 700; margin-left: 10px;">12月週次アクションプラン ＆ SNS発信ロードマップ</span>
  </div>
  <div class="meta">ノンボイス特化（Instagram DM・Webフォーム・note・無料DL連動）</div>
</div>

<h2>3. 12月 週次実行スケジュール（ノンボイス営業＋制作納品）</h2>
<table>
  <thead>
    <tr>
      <th style="width: 14%;">期間</th>
      <th style="width: 24%;">重点テーマ</th>
      <th style="width: 44%;">具体的な実行アクション</th>
      <th style="width: 18%;">目標KPI</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><strong>Week 1</strong><br>12/01〜12/06</td>
      <td><span class="badge b-red">最優先</span> ラーメン16店＆浅草・上野集中アタック</td>
      <td>① Tier R（No.75〜90）へ <code>sample_ramen_pop.png</code> 添付でDM/フォーム送信<br>② Tier A 浅草・上野・麻布の未送信（No.22〜41）へDM送信<br>③ noteおせち記事の読者コメント返信＆特別Tips画像投稿</td>
      <td>送信 30件<br>返信 4〜5件<br>ラーメンPOP 1件成約</td>
    </tr>
    <tr>
      <td><strong>Week 2</strong><br>12/07〜12/13</td>
      <td><span class="badge b-blue">本命</span> 銀座・神楽坂アタック＆商談ラッシュ</td>
      <td>① 銀座・日本橋・神楽坂・目黒の未送信名店（No.42〜57）へ送信<br>② 返信店舗へZoom無料相談（補助金2/3活用＋ハンドブック3P版提示）<br>③ 受注したラーメンPOPの制作＆納品（納期3〜5日）</td>
      <td>送信 16件<br>商談 3〜4件<br>スプリント1件内定</td>
    </tr>
    <tr>
      <td><strong>Week 3</strong><br>12/14〜12/20</td>
      <td><span class="badge b-gold">拡大</span> 京都・大阪展開＆高速納品フェーズ</td>
      <td>① 京都祇園・大阪北新地（No.58〜74）へ一斉アプローチ<br>② 受注案件（スプリント／お品書き／POP）の制作・納品＆請求<br>③ 銀座稲葉様 12月おせちレッスンの最終準備・実施</td>
      <td>送信 17件<br>累計受注 45万円〜</td>
    </tr>
    <tr>
      <td><strong>Week 4</strong><br>12/21〜12/31</td>
      <td><span class="badge b-green">回収</span> 掘り起こしフォロー＆70万円着金達成</td>
      <td>① 過去送信済・未返信の有望店舗へ「年末お礼＋無料3Pハンドブック」再送<br>② 全納品案件の検収・残額回収および1月分予約枠の確保<br>③ Looker Studio / GA4で12月の流入元・CVRを振り返り</td>
      <td>月商 70万円達成<br>全90店舗一巡完了</td>
    </tr>
  </tbody>
</table>

<h2>4. Instagram（全12回）＆ note 発信カレンダー（毎週火・木 15:00固定）</h2>
<table>
  <thead>
    <tr>
      <th style="width: 9%;">回</th>
      <th style="width: 15%;">予定日時</th>
      <th style="width: 34%;">テーマ・企画タイトル</th>
      <th style="width: 28%;">使用画像ファイル</th>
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

<!-- PAGE 3: 毎日の運用ルーティン ＆ フォルダマップ -->
<div class="header">
  <div>
    <span class="brand">和魂洋才 ─ WAKONYOSAI ─</span>
    <span style="font-size: 10.5pt; font-weight: 700; margin-left: 10px;">毎日の営業ルーティン ＆ フォルダ運用ガイド</span>
  </div>
  <div class="meta">迷わず動ける日次チェックリスト＆整理整頓マップ</div>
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
      <td>新規アタック送信<br>（1日 5〜8店舗）</td>
      <td>① 統合Excelの「② 全90店舗アタックリスト」を開き、未送信店舗を5〜8件選ぶ<br>② 相手のInstagram最新投稿に「いいね」を1回押し、コピペ本文（ラーメン店は <code>sample_ramen_pop.png</code> 添付）を送信<br>③ 送信完了後、Excelの「進捗ステータス」を <code>送信済（12/XX IG-DM）</code> に更新</td>
    </tr>
    <tr>
      <td><strong>午後（14:30〜15:00）</strong><br>15分</td>
      <td>SNS投稿＆返信確認<br>（火・木は必須）</td>
      <td>① 火・木は15:00に <code>03_SNS・note集客コンテンツ</code> から予定の画像を投稿<br>② Instagram DM・noteコメント・メール（<code>tanabata119@mac.com</code>）の返信を確認<br>③ 予約が入った場合は、通知メール内の「📅 Macカレンダーに追加」リンクを1クリック</td>
    </tr>
    <tr>
      <td><strong>夕方（17:00〜17:15）</strong><br>15分</td>
      <td>管理画面＆KPI確認</td>
      <td>① <code>https://wakonyosai.com/admin</code> と Looker Studio で当日のアクセス・DL数を確認<br>② 統合Excelの「① KPI＆進捗ダッシュボード」で進捗率を確認し、翌日の送信対象をマーク</td>
    </tr>
  </tbody>
</table>

<h2>6. 整理完了！デスクトップフォルダ構成マップ（迷わない設計）</h2>
<table>
  <thead>
    <tr>
      <th style="width: 36%;">フォルダ名</th>
      <th style="width: 64%;">中に入っているファイルと用途</th>
    </tr>
  </thead>
  <tbody>
    <tr style="background: #fef3c7;">
      <td><strong>★00_最新の統合マスター資料</strong><br>（まずはここを開く！）</td>
      <td>
        ・<code>和魂洋才_統合マスター管理表_全90店舗＆ロードマップ.xlsx</code>（<strong>★最重要・日々更新用</strong>）<br>
        ・<code>和魂洋才_統合アクションプラン＆営業ロードマップ_最新版.pdf</code>（本PDF）<br>
        ・<code>和魂洋才_全90店舗_DMコピペ台帳_最新版.md</code>（テキスト閲覧・コピペ用）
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
        ・<code>ラーメン店向け_券売機POPサンプル/sample_ramen_pop.png</code>（ラーメン店DM添付用）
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
      <td><strong>99_旧資料アーカイブ（不要・過去版）</strong></td>
      <td>重複していた旧PDF・旧74店舗リスト（CSV/Excel/MD）を安全に退避。通常業務では開く必要なし。</td>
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
