import os
import subprocess
import shutil

BASE_DIR = "/Users/tanabata/.gemini/antigravity/scratch/wakonyosai"
TARGET_DIR = "/Users/tanabata/Desktop/03_和魂洋才（Wakonyosai）/02_Instagram投稿用画像"
CHROME_PATH = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

os.makedirs(TARGET_DIR, exist_ok=True)

p = {
    "num": "12",
    "name": "12_post_osechi_allergy",
    "vol": "Special Tips",
    "sub": "安心なおもてなし ｜ お重を開ける前のアレルギー確認",
    "title": "「お重を開ける前のひと言」で<br><span>外国人客の不安を感動に変える</span>",
    "label": "📌 お重を開ける前の5秒確認カンペ",
    "en": "&quot;Before we open the jubako box, do you have any food allergies, especially to eggs, shrimp, or nuts?&quot;",
    "ja": "（お重を開ける前に、卵・海老・ナッツ類などのアレルギーはございませんか？）",
    "bg": os.path.join(BASE_DIR, "food_osechi_jubako.jpg"),
    "tag_color": "#dc2626",
    "tag_text": "安心・安全の接客英語 Special Tips"
}

def render_post_html(p):
    return f"""<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="UTF-8">
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    width: 1080px;
    height: 1080px;
    font-family: "Hiragino Kaku Gothic ProN", "Noto Sans JP", sans-serif;
    position: relative;
    overflow: hidden;
    background-color: #0c1017;
  }}
  .bg-image {{
    position: absolute;
    top: 0;
    left: 0;
    width: 1080px;
    height: 1080px;
    background-image: url('file://{p["bg"]}');
    background-size: cover;
    background-position: center center;
  }}
  .gradient-overlay {{
    position: absolute;
    bottom: 0;
    left: 0;
    width: 100%;
    height: 70%;
    background: linear-gradient(to top, rgba(10, 14, 23, 0.98) 0%, rgba(10, 14, 23, 0.92) 55%, rgba(10, 14, 23, 0.4) 85%, transparent 100%);
  }}
  .top-banner {{
    position: absolute;
    top: 40px;
    left: 50px;
    right: 50px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    z-index: 10;
  }}
  .brand {{
    background: rgba(10, 14, 23, 0.85);
    backdrop-filter: blur(8px);
    border: 1px solid rgba(212, 175, 55, 0.5);
    padding: 8px 22px;
    border-radius: 30px;
    font-family: "Hiragino Mincho ProN", serif;
    font-size: 20px;
    font-weight: 700;
    color: #d4af37;
    letter-spacing: 0.1em;
  }}
  .series-tag {{
    background: {p["tag_color"]};
    color: #ffffff;
    padding: 8px 20px;
    border-radius: 30px;
    font-size: 19px;
    font-weight: 700;
    box-shadow: 0 4px 15px rgba(0,0,0,0.5);
  }}
  .content-wrap {{
    position: absolute;
    bottom: 45px;
    left: 50px;
    right: 50px;
    z-index: 10;
    color: #ffffff;
  }}
  .catch-sub {{
    font-size: 24px;
    color: #f59e0b;
    font-weight: 700;
    letter-spacing: 0.08em;
    margin-bottom: 8px;
  }}
  .catch-title {{
    font-family: "Hiragino Mincho ProN", serif;
    font-size: 46px;
    font-weight: 700;
    line-height: 1.3;
    margin-bottom: 22px;
    color: #ffffff;
    text-shadow: 0 2px 10px rgba(0,0,0,0.7);
  }}
  .catch-title span {{
    color: #fde047;
  }}
  .card {{
    background: rgba(26, 35, 51, 0.88);
    backdrop-filter: blur(12px);
    border: 1px solid rgba(212, 175, 55, 0.45);
    border-radius: 14px;
    padding: 24px 28px;
    box-shadow: 0 15px 35px rgba(0, 0, 0, 0.5);
    margin-bottom: 18px;
  }}
  .card-label {{
    font-size: 19px;
    color: #d4af37;
    font-weight: 700;
    margin-bottom: 10px;
  }}
  .phrase-en {{
    font-size: 25px;
    font-weight: 700;
    line-height: 1.4;
    color: #38bdf8;
    margin-bottom: 10px;
  }}
  .phrase-ja {{
    font-size: 19px;
    color: #cbd5e1;
    line-height: 1.45;
  }}
  .footer-row {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: 18px;
    color: #94a3b8;
    padding-top: 10px;
    border-top: 1px solid rgba(255, 255, 255, 0.15);
  }}
  .footer-highlight {{
    color: #d4af37;
    font-weight: 700;
  }}
</style>
</head>
<body>
  <div class="bg-image"></div>
  <div class="gradient-overlay"></div>

  <div class="top-banner">
    <div class="brand">和魂洋才 ─ WAKONYOSAI ─</div>
    <div class="series-tag">{p["tag_text"]}</div>
  </div>

  <div class="content-wrap">
    <div class="catch-sub">{p["sub"]}</div>
    <h1 class="catch-title">{p["title"]}</h1>

    <div class="card">
      <div class="card-label">{p["label"]}</div>
      <div class="phrase-en">{p["en"]}</div>
      <div class="phrase-ja">{p["ja"]}</div>
    </div>

    <div class="footer-row">
      <div>日本料理・高級旅館専門の接客英語支援</div>
      <div class="footer-highlight">保存して現場でお使いください 🔖</div>
    </div>
  </div>
</body>
</html>
"""

html_name = f"post_{p['name']}.html"
png_name = f"{p['name']}.png"
html_path = os.path.join(BASE_DIR, html_name)
png_path = os.path.join(BASE_DIR, png_name)
target_png_path = os.path.join(TARGET_DIR, png_name)

with open(html_path, "w", encoding="utf-8") as f:
    f.write(render_post_html(p))

cmd = [
    CHROME_PATH,
    "--headless",
    "--disable-gpu",
    "--window-size=1080,1080",
    f"--screenshot={png_path}",
    html_path
]
subprocess.run(cmd, check=True)
shutil.copy2(png_path, target_png_path)
print(f"Generated: {png_name}")
