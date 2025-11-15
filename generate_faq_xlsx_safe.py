import pandas as pd
import openpyxl
from openpyxl.styles import Font
import os

# 出力パス
base_path = os.path.dirname(os.path.abspath(__file__))
xlsx_path = os.path.join(base_path, "sample_faq.xlsx")

# ---------------------------------------------------------
# 1. FAQ データ（40件）
# ---------------------------------------------------------
faq_data = [
    ["パスワードを忘れた場合、どうすれば再設定できますか？",
     "ログイン画面の「パスワードを忘れた方」から再設定リンクを取得できます。",
     "アカウント"],
    ["メールアドレスを変更したいです。どうすればいいですか？",
     "設定 > アカウント情報 から変更できます。",
     "アカウント"],
    # …（ここに40件入れる）…
]

# テスト用に少なくしてもOK
df = pd.DataFrame(faq_data, columns=["question", "answer", "category"])

# pandas でまず xlsx を生成
df.to_excel(xlsx_path, index=False)

# ---------------------------------------------------------
# 2. openpyxl で “フォント指定” を上書き
# ---------------------------------------------------------
wb = openpyxl.load_workbook(xlsx_path)
ws = wb.active

# 日本語フォント（WindowsでもMacでも安全）
jp_font = Font(name="MS Gothic")  # または "Yu Gothic"

for row in ws.iter_rows():
    for cell in row:
        cell.font = jp_font

wb.save(xlsx_path)

print("日本語フォント埋め込み済み sample_faq.xlsx を生成しました！")
