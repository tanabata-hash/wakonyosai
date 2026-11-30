import os
import subprocess
import shutil

BASE_DIR = "/Users/tanabata/.gemini/antigravity/scratch/wakonyosai"
TARGET_DIR = "/Users/tanabata/Desktop/03_和魂洋才（Wakonyosai）/04_無料配布特典＆リードマグネット"
CHROME_PATH = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

os.makedirs(TARGET_DIR, exist_ok=True)

HTML_CONTENT = """<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="UTF-8">
<title>高級日本料理店・旅館のためのインバウンドおもてなし英語ハンドブック</title>
<style>
  @page {
    size: A4 portrait;
    margin: 10mm 14mm 10mm 14mm;
  }
  * { box-sizing: border-box; }
  body {
    font-family: "Hiragino Kaku Gothic ProN", "Noto Sans JP", sans-serif;
    color: #1e293b;
    line-height: 1.45;
    font-size: 8.5pt;
    margin: 0;
    padding: 0;
  }
  .header {
    border-bottom: 2px solid #0f172a;
    padding-bottom: 5px;
    margin-bottom: 10px;
    display: flex;
    justify-content: space-between;
    align-items: flex-end;
  }
  .brand { font-size: 13.5pt; font-weight: 700; color: #0f172a; font-family: "Hiragino Mincho ProN", serif; }
  .meta { font-size: 8pt; color: #64748b; }
  h1 { font-size: 13pt; margin: 0 0 4px 0; color: #0f172a; }
  h2 { font-size: 10pt; margin: 10px 0 5px 0; color: #0f172a; border-left: 4px solid #b45309; padding-left: 8px; }
  table { width: 100%; border-collapse: collapse; margin-bottom: 8px; font-size: 8pt; table-layout: fixed; }
  th { background-color: #f1f5f9; border: 1px solid #cbd5e1; padding: 4px 7px; text-align: left; font-weight: 700; }
  td { border: 1px solid #cbd5e1; padding: 4px 7px; vertical-align: top; }
  .badge { display: inline-block; padding: 2px 6px; border-radius: 4px; font-size: 7.2pt; font-weight: 700; }
  .badge-gold { background-color: #fef3c7; color: #92400e; }
  .badge-red { background-color: #fee2e2; color: #991b1b; }
  .badge-blue { background-color: #dbeafe; color: #1e40af; }
  .phrase-box { background-color: #f8fafc; border-left: 3px solid #0284c7; padding: 5px 8px; margin: 5px 0; border-radius: 0 4px 4px 0; }
  .phrase-en { font-weight: 700; color: #0369a1; font-size: 8.8pt; }
  .phrase-kana { font-size: 7pt; color: #64748b; margin-top: 1px; }
  .phrase-ja { font-size: 7.8pt; color: #334155; margin-top: 1px; }
  .page-break { page-break-after: always; }
  .footer { margin-top: 12px; border-top: 1px solid #e2e8f0; padding-top: 4px; font-size: 7.5pt; color: #94a3b8; display: flex; justify-content: space-between; }
  .lead-box { background: #fdfaf6; border-left: 3px solid #b45309; padding: 7px 11px; margin-bottom: 10px; font-size: 8pt; line-height: 1.4; }
  .alert-box { background: #fef2f2; border: 1px solid #f87171; border-radius: 6px; padding: 7px 11px; margin-bottom: 10px; font-size: 8pt; color: #991b1b; }
</style>
</head>
<body>

<!-- PAGE 1 -->
<div class="header">
  <div>
    <span class="brand">和魂洋才 ─ WAKONYOSAI ─</span>
    <span style="font-size: 10pt; font-weight: 700; margin-left: 10px;">特別無料進呈版</span>
  </div>
  <div class="meta">高級日本料理店・旅館専門 インバウンド接客英語ハンドブック</div>
</div>

<h1>今夜から現場で使える！外国人客の心を掴む「5秒接客カンペ」早見表</h1>

<div class="lead-box">
  外国人観光客に「ただ料理名を伝える」だけでは、追加注文や真の満足感（感動）は生まれません。<br>
  大切なのは、<strong>【料理名 ＋ こだわり・背景 ＋ 食べ方の一言】</strong> をセットで伝えること。<br>
  本シートは、銀座の高級店でも実際に導入されている「現場スタッフが5秒で言える基本フレーズ」を厳選した特別抜粋版です。
</div>

<h2>1. お出迎え・最初の一言（安心感と期待を高める）</h2>
<table>
  <tr>
    <th style="width: 28%;">シチュエーション</th>
    <th style="width: 72%;">英語フレーズ ＆ カナ・和訳</th>
  </tr>
  <tr>
    <td><strong>お出迎え・ご来店感謝</strong></td>
    <td>
      <strong>"Good evening! Welcome to [店名]. Thank you so much for joining us tonight."</strong><br>
      <span style="font-size: 7pt; color: #64748b;">グッド イブニング！ウェルカム トゥ 〇〇。サンキュー ソー マッチ フォー ジョイニング アス トゥナイト。</span><br>
      <span style="font-size: 7.8pt; color: #334155;">（いらっしゃいませ！今夜は当店にお越しいただき誠にありがとうございます。）</span>
    </td>
  </tr>
  <tr>
    <td><strong>苦手食材・アレルギー確認</strong><br><span class="badge badge-gold">※最重要トラブル防止</span></td>
    <td>
      <strong>"Before we begin, do you have any allergies or dietary restrictions?"</strong><br>
      <span style="font-size: 7pt; color: #64748b;">ビフォー ウィー ビギン、ドゥー ユー ハヴ エニー アラジーズ オア ダイエタリー リストリクションズ？</span><br>
      <span style="font-size: 7.8pt; color: #334155;">（お食事を始める前に、アレルギーや召し上がれない食材はございますか？）</span>
    </td>
  </tr>
  <tr>
    <td><strong>おすすめのお酒を聞かれた時</strong></td>
    <td>
      <strong>"May I recommend our seasonal Junmai Daiginjo sake? It pairs beautifully with tonight's dishes."</strong><br>
      <span style="font-size: 7pt; color: #64748b;">メイ アイ レコメンド アワ シーズナル ジュンマイダイギンジョウ サケ？イット ペアーズ ビューティフリー...</span><br>
      <span style="font-size: 7.8pt; color: #334155;">（季節の純米大吟醸はいかがでしょうか？今夜のお料理と素晴らしい相性です。）</span>
    </td>
  </tr>
</table>

<h2>2. 料理提供時の「5秒接客カンペ」（主要定番料理）</h2>
<table>
  <tr>
    <th style="width: 24%;">お料理名</th>
    <th style="width: 48%;">英語表現（5秒説明）</th>
    <th style="width: 28%;">食べ方の添え言葉</th>
  </tr>
  <tr>
    <td><strong>お造り（刺身）<br>Sashimi</strong></td>
    <td>
      <strong>"Today's fresh catch from Toyosu. Enjoy with a touch of wasabi and soy sauce."</strong><br>
      <span style="font-size: 7pt; color: #64748b;">（今朝豊洲から届いた旬の鮮魚です。山葵とお醤油を少しつけてどうぞ。）</span>
    </td>
    <td>"Please enjoy with wasabi directly on the fish."</td>
  </tr>
  <tr>
    <td><strong>出汁・お椀<br>Dashi Broth Soup</strong></td>
    <td>
      <strong>"This clear soup is made from pristine Rishiri kelp and freshly shaved bonito flakes."</strong><br>
      <span style="font-size: 7pt; color: #64748b;">（今朝引いた利尻昆布と削りたて鰹節の極上一番出汁です。香りをお楽しみください。）</span>
    </td>
    <td>"Please enjoy the delicate aroma first."</td>
  </tr>
  <tr>
    <td><strong>焼き物（炭火焼）<br>Charcoal Grill</strong></td>
    <td>
      <strong>"Charcoal-grilled over Bincho coals. The outside is crisp, and the inside stays succulent."</strong><br>
      <span style="font-size: 7pt; color: #64748b;">（最高級備長炭で焼き上げました。外は香ばしく、中は驚くほどジューシーです。）</span>
    </td>
    <td>"Please be careful, the plate is hot."</td>
  </tr>
  <tr>
    <td><strong>和牛（すき焼き等）<br>Wagyu Beef</strong></td>
    <td>
      <strong>"A5-grade premium Wagyu beef. It dissolves in melt-in-your-mouth tenderness."</strong><br>
      <span style="font-size: 7pt; color: #64748b;">（A5ランクの最高級和牛です。舌の上でとろけるような柔らかさをお楽しみください。）</span>
    </td>
    <td>"Dip in fresh whisked egg if you like."</td>
  </tr>
</table>

<div class="footer">
  <span>和魂洋才（WAKONYOSAI）— https://wakonyosai.com</span>
  <span>Page 1 / 3</span>
</div>

<div class="page-break"></div>

<!-- PAGE 2 -->
<div class="header">
  <div>
    <span class="brand">和魂洋才 ─ WAKONYOSAI ─</span>
    <span style="font-size: 10pt; font-weight: 700; margin-left: 10px;">実務特別シート</span>
  </div>
  <div class="meta">高級日本料理店・旅館専門 インバウンド接客英語ハンドブック</div>
</div>

<h1>【重要】お重・八寸・盛り合わせを開ける前の「アレルギー・安心確認」シート</h1>

<div class="alert-box">
  <strong>⚠️ 外国人ゲストが最も不安を感じる瞬間：</strong><br>
  おせち重箱、八寸、前菜盛り合わせなど「多品目が美しく詰められた料理」は、海外ゲストにとって最高の文化体験である一方、<strong>「何が入っているか分からずアレルギーが怖い」</strong>と感じる瞬間でもあります。蓋を開けるワクワク感の直前に一言添えるだけで、ゲストは深く安心し、店への絶対的な信頼を寄せます。
</div>

<h2>1. お重・盛り合わせの蓋を開ける前の「5秒確認カンペ」</h2>
<table>
  <tr>
    <th style="width: 32%;">シチュエーション</th>
    <th style="width: 68%;">英語フレーズ ＆ カナ・和訳</th>
  </tr>
  <tr>
    <td><strong>お重を開ける直前の一言</strong><br><span class="badge badge-red">※最重要確認</span></td>
    <td>
      <strong>"Before we open the jubako box, do you have any food allergies, especially to eggs, shrimp, sesame, or nuts?"</strong><br>
      <span style="font-size: 7pt; color: #64748b;">ビフォー ウィー オープン ザ ジュウバコ ボックス、ドゥー ユー ハヴ エニィ フード アラジーズ、エスペシャリィ トゥ エッグス、シュリンプ、セサミ、オア ナッツ？</span><br>
      <span style="font-size: 7.8pt; color: #334155;">（お重をお開けする前に、卵、海老、ごま、ナッツ類などのアレルギーはございませんか？）</span>
    </td>
  </tr>
  <tr>
    <td><strong>前菜・八寸をお出しする時</strong></td>
    <td>
      <strong>"Here is our seasonal appetizer platter. Please let us know if there are any ingredients you cannot eat."</strong><br>
      <span style="font-size: 7pt; color: #64748b;">ヒア イズ アワ シーズナル アペタイザー プラッター。プリーズ レット アス ノウ イフ ゼア アー エニィ イングリーディエンツ...</span><br>
      <span style="font-size: 7.8pt; color: #334155;">（季節の前菜盛り合わせでございます。召し上がれない食材がございましたらお知らせください。）</span>
    </td>
  </tr>
  <tr>
    <td><strong>代替品のご提案</strong></td>
    <td>
      <strong>"We can gladly prepare an alternative dish without [食材名] for you."</strong><br>
      <span style="font-size: 7pt; color: #64748b;">ウィー キャン グラッドリー プリペア アン オルタナティブ ディッシュ ウィズアウト 〇〇 フォー ユー。</span><br>
      <span style="font-size: 7.8pt; color: #334155;">（〇〇を使用しない安全な別のお料理を喜んでご用意いたします。）</span>
    </td>
  </tr>
</table>

<h2>2. 現場で指差し確認できる！主要アレルゲン・食事制限 日英対照表</h2>
<table>
  <tr>
    <th style="width: 25%;">日本語（食材）</th>
    <th style="width: 35%;">英語表記（English）</th>
    <th style="width: 40%;">注意すべき主な和食メニュー</th>
  </tr>
  <tr>
    <td><strong>卵（たまご）</strong></td>
    <td><strong>Eggs</strong></td>
    <td>伊達巻、茶碗蒸し、すき焼きの生卵、玉子焼き、衣</td>
  </tr>
  <tr>
    <td><strong>海老・蟹・甲殻類</strong></td>
    <td><strong>Shrimp / Crab / Shellfish</strong></td>
    <td>祝海老、天ぷら、蟹真丈、出汁（甲殻類系）</td>
  </tr>
  <tr>
    <td><strong>胡麻（ごま）</strong></td>
    <td><strong>Sesame / Sesame seeds</strong></td>
    <td>胡麻豆腐、叩き牛蒡、胡麻和え、薬味、胡麻油</td>
  </tr>
  <tr>
    <td><strong>くるみ・ナッツ類</strong></td>
    <td><strong>Walnuts / Peanuts / Tree Nuts</strong></td>
    <td>田作り（くるみ和え）、甘露煮、お菓子、薬味</td>
  </tr>
  <tr>
    <td><strong>小麦・グルテン</strong></td>
    <td><strong>Wheat / Gluten</strong></td>
    <td>醤油（濃口・薄口）、天ぷらの衣、生麩、うどん</td>
  </tr>
  <tr>
    <td><strong>豚肉・アルコール</strong></td>
    <td><strong>Pork / Alcohol (Mirin/Sake)</strong></td>
    <td>※ムスリム（ハラール）配慮：煮汁の味醂・料理酒</td>
  </tr>
  <tr>
    <td><strong>魚介類・魚出汁</strong></td>
    <td><strong>Fish / Fish Broth (Bonito Dashi)</strong></td>
    <td>※ベジタリアン/ヴィーガン配慮：鰹節・煮干しの一番出汁</td>
  </tr>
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
    <span style="font-size: 10pt; font-weight: 700; margin-left: 10px;">特別無料進呈版</span>
  </div>
  <div class="meta">高級日本料理店・旅館専門 インバウンド接客英語ハンドブック</div>
</div>

<h2>3. お会計・お見送り（リピートと口コミを生む結びの言葉）</h2>
<table>
  <tr>
    <th style="width: 28%;">シチュエーション</th>
    <th style="width: 72%;">英語フレーズ ＆ カナ・和訳</th>
  </tr>
  <tr>
    <td><strong>お会計のお渡し</strong></td>
    <td>
      <strong>"Here is your bill. We accept all major credit cards."</strong><br>
      <span style="font-size: 7pt; color: #64748b;">ヒア イズ ユア ビル。ウィー アクセプト オール メジャー クレジット カーズ。</span><br>
      <span style="font-size: 7.8pt; color: #334155;">（こちらがお会計でございます。各種クレジットカードをご利用いただけます。）</span>
    </td>
  </tr>
  <tr>
    <td><strong>お見送り（感動の余韻）</strong></td>
    <td>
      <strong>"Thank you so much for visiting us. Have a wonderful rest of your stay in Japan!"</strong><br>
      <span style="font-size: 7pt; color: #64748b;">サンキュー ソー マッチ フォー ヴィジティング アス。ハヴ ア ワンダフル レスト オブ ユア ステイ イン ジャパン！</span><br>
      <span style="font-size: 7.8pt; color: #334155;">（ご来店誠にありがとうございました。引き続き日本での素晴らしいご滞在をお楽しみください！）</span>
    </td>
  </tr>
</table>

<h2>4. なぜ「和魂洋才」の英語サポートが選ばれるのか？</h2>
<div class="lead-box" style="background: #f1f5f9; border-left-color: #0f172a;">
  <strong>■ 一般の翻訳会社や自動翻訳との決定的な違い：</strong><br>
  単語の直訳ではなく、料理人の想い、器の歴史、伝統の火入れなど、<strong>「文化の背景」を海外ゲストが最も感動するストーリーに昇華</strong>させます。
  さらに、ホールスタッフ様が現場でそのまま話せる「5秒接客カンペ（カタカナ・英語併記）」や「指差しシート」を作成し、最短2週間で店舗に定着させます。
</div>

<table>
  <tr>
    <th style="width: 32%;">ご提供サービス</th>
    <th style="width: 48%;">内容</th>
    <th style="width: 20%;">目安費用</th>
  </tr>
  <tr>
    <td><strong>① 季節のお品書き 英語ストーリー化</strong></td>
    <td>コース全品（先付〜甘味）の英語解説、文化ストーリー、アレルゲン表の制作</td>
    <td>25,000円〜</td>
  </tr>
  <tr>
    <td><strong>② 現場スタッフ用『指差し接客早見表』</strong></td>
    <td>ホール・板前スタッフがポケットに入れて即座に話せる防水パウチ用カンペ制作</td>
    <td>50,000円〜</td>
  </tr>
  <tr>
    <td><strong>③ 店舗専属 インバウンド接客研修</strong></td>
    <td>月2回の対面/オンラインレッスン（銀座稲葉様等での実績多数）、ロールプレイ指導</td>
    <td>月額100,000円〜</td>
  </tr>
</table>

<div style="font-size: 7.4pt; color: #166534; background: #f0fdf4; border: 1px solid #86efac; border-radius: 4px; padding: 4px 8px; margin-top: 6px; margin-bottom: 6px;">
  <strong>💡 補助金活用のご案内：</strong> 国の「小規模事業者持続化補助金（最大2/3補助）」や各自治体のインバウンド多言語化補助金の対象経費（販路開拓費）としてご申請いただけます。実質負担を大幅に抑えた導入のご相談も承っております。
</div>

<div style="background: #fafaf9; border: 1px solid #d4af37; border-radius: 6px; padding: 10px 14px; margin-top: 10px; text-align: center;">
  <div style="font-size: 9.8pt; font-weight: 700; color: #78350f; margin-bottom: 3px;">
    【貴店のお品書き（1〜2品）の無料英語ストーリー化を承り中】
  </div>
  <div style="font-size: 7.8pt; color: #334155; line-height: 1.45;">
    現在、貴店の看板料理のお品書き写真をメールまたはフォームからお送りいただくだけで、<br>
    <strong>「貴店専用の5秒英語カンペ＆ストーリー解説シート（PDF）」を完全無料でお作りいたします。</strong><br>
    公式サイト（wakonyosai.com）の「無料相談・試作フォーム」よりお気軽にお申し込みください。
  </div>
</div>

<div class="footer">
  <span>和魂洋才（WAKONYOSAI）— お問い合わせ: tanabata119@mac.com / 080-6523-8120</span>
  <span>Page 3 / 3</span>
</div>

</body>
</html>
"""

html_path = os.path.join(BASE_DIR, "free_handbook_sample.html")
pdf_path = os.path.join(BASE_DIR, "free_handbook_sample.pdf")
target_pdf_path = os.path.join(TARGET_DIR, "free_handbook_sample.pdf")

with open(html_path, "w", encoding="utf-8") as f:
    f.write(HTML_CONTENT)

cmd = [
    CHROME_PATH,
    "--headless",
    "--disable-gpu",
    f"--print-to-pdf={pdf_path}",
    html_path
]
subprocess.run(cmd, check=True)
shutil.copy2(pdf_path, target_pdf_path)
print(f"Generated 3-page PDF: {pdf_path} and copied to {target_pdf_path}")
