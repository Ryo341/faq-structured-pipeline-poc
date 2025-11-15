# scripts/clean_ticket_questions.py

import os
import json

# project_root を特定
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(CURRENT_DIR)

INPUT_PATH = os.path.join(PROJECT_ROOT, "data", "output", "faq_records.jsonl")
OUTPUT_PATH = os.path.join(PROJECT_ROOT, "data", "output", "faq_records_clean.jsonl")


def normalize_ticket_question(q: str) -> str:
    """チケット由来の質問文を FAQっぽい聞き方に整形する"""
    if not q:
        return q

    q = q.strip()

    # 末尾の「。」は一旦削る
    if q.endswith("。"):
        q = q[:-1]

    # すでに「？」で終わってたらそのまま
    if q.endswith("？"):
        return q

    # ざっくり「〜場合はどうすればよいですか？」を付ける
    return q + "場合はどうすればよいですか？"


def main():
    if not os.path.exists(INPUT_PATH):
        print(f"入力ファイルが見つかりません: {INPUT_PATH}")
        return

    records = []

    # 読み込み
    with open(INPUT_PATH, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            rec = json.loads(line)

            # source_type が ticket のときだけ質問を整形
            if rec.get("source_type") == "ticket":
                original_q = rec.get("question", "")
                rec["question"] = normalize_ticket_question(original_q)

            records.append(rec)

    # 書き出し
    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        for rec in records:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")

    print("✅ チケット質問の整形が完了しました！")
    print(f"  入力: {INPUT_PATH}")
    print(f"  出力: {OUTPUT_PATH}")
    print(f"  レコード数: {len(records)}")


if __name__ == "__main__":
    main()
