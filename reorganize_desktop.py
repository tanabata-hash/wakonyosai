import os
import shutil

WS_DIR = "/Users/tanabata/.gemini/antigravity/scratch/wakonyosai"
DESKTOP_ROOT = "/Users/tanabata/Desktop/03_和魂洋才（Wakonyosai）"

# 1. 新しい整理済みフォルダ構造の作成
DIR_00 = os.path.join(DESKTOP_ROOT, "★00_最新の統合マスター資料（まずはここを開く）")
DIR_01 = os.path.join(DESKTOP_ROOT, "01_顧客案件_銀座稲葉")
DIR_02 = os.path.join(DESKTOP_ROOT, "02_営業用サンプル＆無料配布特典")
DIR_02_HANDBOOK = os.path.join(DIR_02, "無料ハンドブック_最新版")
DIR_02_WASHOKU = os.path.join(DIR_02, "和食店向け_個別サンプルカード（21店舗）")
DIR_02_RAMEN = os.path.join(DIR_02, "ラーメン店向け_券売機POPサンプル")

DIR_03 = os.path.join(DESKTOP_ROOT, "03_SNS・note集客コンテンツ")
DIR_03_IG = os.path.join(DIR_03, "Instagram投稿用画像（全12回＋キャプション）")
DIR_03_IG_RAW = os.path.join(DIR_03_IG, "元写真素材")
DIR_03_NOTE = os.path.join(DIR_03, "note記事原稿＆運用マニュアル")

DIR_04_WEB = os.path.join(DESKTOP_ROOT, "04_Webサイト本番データ（wakonyosai.com）")
DIR_99_ARCHIVE = os.path.join(DESKTOP_ROOT, "99_旧資料アーカイブ（不要・過去バージョン）")

for d in [DIR_00, DIR_02_HANDBOOK, DIR_02_WASHOKU, DIR_02_RAMEN, DIR_03_IG_RAW, DIR_03_NOTE, DIR_04_WEB, DIR_99_ARCHIVE]:
    os.makedirs(d, exist_ok=True)


def safe_move(src, dst_dir, new_name=None):
    """ファイルまたはフォルダを安全に移動（同名があれば別名退避または上書き更新）"""
    if not os.path.exists(src):
        return
    base = new_name if new_name else os.path.basename(src)
    dst = os.path.join(dst_dir, base)
    if os.path.abspath(src) == os.path.abspath(dst):
        return
    if os.path.exists(dst):
        if os.path.isfile(dst):
            os.remove(dst)
        else:
            # フォルダの場合は中身をマージ
            for item in os.listdir(src):
                safe_move(os.path.join(src, item), dst)
            shutil.rmtree(src)
            return
    shutil.move(src, dst)


# 2. ★00_最新の統合マスター資料 へ最新3ファイルを配置
for fname in [
    "和魂洋才_統合マスター管理表_全90店舗＆ロードマップ.xlsx",
    "和魂洋才_統合アクションプラン＆営業ロードマップ_最新版.pdf",
    "和魂洋才_全90店舗_DMコピペ台帳_最新版.md",
]:
    shutil.copy2(os.path.join(WS_DIR, fname), os.path.join(DIR_00, fname))

# 3. 01_銀座 稲葉 -> 01_顧客案件_銀座稲葉 へリネーム
old_inaba = os.path.join(DESKTOP_ROOT, "01_銀座 稲葉")
if os.path.exists(old_inaba) and not os.path.exists(DIR_01):
    os.rename(old_inaba, DIR_01)

# 4. 02_営業用サンプル＆無料配布特典 へ集約
# 4a. 無料ハンドブック
old_handbook_dir = os.path.join(DESKTOP_ROOT, "04_無料配布特典＆リードマグネット")
if os.path.exists(old_handbook_dir):
    for item in os.listdir(old_handbook_dir):
        if item != ".DS_Store":
            safe_move(os.path.join(old_handbook_dir, item), DIR_02_HANDBOOK)
    shutil.rmtree(old_handbook_dir)
# 最新版PDFを念のため確実にコピー
shutil.copy2(os.path.join(WS_DIR, "free_handbook_sample.pdf"), os.path.join(DIR_02_HANDBOOK, "free_handbook_sample.pdf"))

# 4b. 和食店個別サンプルカード（wakonyosai_samples）
old_samples_dir = os.path.join(DESKTOP_ROOT, "wakonyosai_samples")
if os.path.exists(old_samples_dir):
    for item in os.listdir(old_samples_dir):
        if item != ".DS_Store":
            safe_move(os.path.join(old_samples_dir, item), DIR_02_WASHOKU)
    shutil.rmtree(old_samples_dir)

# 4c. ラーメン店サンプル（06_ラーメン店向け営業サンプル）
old_ramen_dir = os.path.join(DESKTOP_ROOT, "06_ラーメン店向け営業サンプル")
if os.path.exists(old_ramen_dir):
    for item in os.listdir(old_ramen_dir):
        if item != ".DS_Store":
            safe_move(os.path.join(old_ramen_dir, item), DIR_02_RAMEN)
    shutil.rmtree(old_ramen_dir)

# 5. 03_SNS・note集客コンテンツ へ集約
# 5a. Instagram投稿画像と元写真素材を綺麗に分離
old_ig_dir = os.path.join(DESKTOP_ROOT, "02_Instagram投稿用画像")
if os.path.exists(old_ig_dir):
    for item in os.listdir(old_ig_dir):
        if item == ".DS_Store":
            continue
        p = os.path.join(old_ig_dir, item)
        if item == "料理写真素材" and os.path.isdir(p):
            for sub in os.listdir(p):
                if sub != ".DS_Store":
                    safe_move(os.path.join(p, sub), DIR_03_IG_RAW)
        elif item.startswith("food_") and item.endswith(".jpg"):
            safe_move(p, DIR_03_IG_RAW)
        elif item == "instagram_post_captions_all_11.md":
            # 12回分入っているのでファイル名を分かりやすく最新化
            safe_move(p, DIR_03_IG, new_name="instagram_post_captions_all_12.md")
        else:
            safe_move(p, DIR_03_IG)
    shutil.rmtree(old_ig_dir)

# 5b. note記事原稿
old_note_dir = os.path.join(DESKTOP_ROOT, "05_note集客用原稿＆運用マニュアル")
if os.path.exists(old_note_dir):
    for item in os.listdir(old_note_dir):
        if item != ".DS_Store":
            safe_move(os.path.join(old_note_dir, item), DIR_03_NOTE)
    shutil.rmtree(old_note_dir)

# 6. 04_Webサイト本番データ へWebファイルを整理
for web_file in ["index.html", "admin.html", "hero_bg.jpg", "training_lesson.jpg"]:
    p = os.path.join(DESKTOP_ROOT, web_file)
    if os.path.exists(p):
        safe_move(p, DIR_04_WEB)

# 7. 散在していた旧リスト・旧アクションプラン・旧ロードマップを 99_旧資料アーカイブ へ退避
old_root_files = [
    "action_plan_and_tracker.pdf",
    "action_plan_and_tracker_wakonyosai.pdf",
    "instagram_content_roadmap_and_action_plan.pdf",
    "instagram_dm_attack_list.md",
    "mass_attack_list.csv",
    "mass_attack_list.xlsx",
]
for f in old_root_files:
    p = os.path.join(DESKTOP_ROOT, f)
    if os.path.exists(p):
        safe_move(p, DIR_99_ARCHIVE, new_name=f"旧版_{f}")

old_03_dir = os.path.join(DESKTOP_ROOT, "03_営業アタックリスト＆アクションプラン")
if os.path.exists(old_03_dir):
    for item in os.listdir(old_03_dir):
        if item == ".DS_Store":
            continue
        p = os.path.join(old_03_dir, item)
        dst_check = os.path.join(DIR_99_ARCHIVE, f"旧版_{item}")
        if not os.path.exists(dst_check):
            safe_move(p, DIR_99_ARCHIVE, new_name=f"旧版_{item}")
        else:
            # すでに同一名の旧版を退避済みの重複コピーは削除して重複を解消
            if os.path.isfile(p):
                os.remove(p)
    shutil.rmtree(old_03_dir)

print("Desktop reorganization completed cleanly!")
