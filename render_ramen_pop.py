import os
import subprocess
import shutil

BASE_DIR = "/Users/tanabata/.gemini/antigravity/scratch/wakonyosai"
TARGET_DIR = "/Users/tanabata/Desktop/03_和魂洋才（Wakonyosai）/06_ラーメン店向け営業サンプル"
CHROME_PATH = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

os.makedirs(TARGET_DIR, exist_ok=True)

html_path = os.path.join(BASE_DIR, "sample_ramen_pop.html")
png_path = os.path.join(BASE_DIR, "sample_ramen_pop.png")
target_png_path = os.path.join(TARGET_DIR, "sample_ramen_pop.png")
target_html_path = os.path.join(TARGET_DIR, "sample_ramen_pop.html")

cmd = [
    CHROME_PATH,
    "--headless",
    "--disable-gpu",
    "--window-size=1080,1440",
    f"--screenshot={png_path}",
    html_path
]

print(f"Running Chrome to screenshot {html_path} -> {png_path}...")
subprocess.run(cmd, check=True)
shutil.copy2(png_path, target_png_path)
shutil.copy2(html_path, target_html_path)
print(f"Successfully generated: {png_path}")
print(f"Copied to Desktop: {target_png_path}")
