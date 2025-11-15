import os
import json

# プロジェクトルート
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(CURRENT_DIR)

INPUT_PATH = os.path.join(PROJECT_ROOT, "data", "output", "faq_records_clean.jsonl")
OUTPUT_PATH = os.path.join(PROJECT_ROOT, "data", "output", "faq_records_enriched.jsonl")


def normalize_category(cat: str) -> str:
    """category の表記ゆれをざっくり揃える"""
    if not cat:
        return "未分類"

    cat = str(cat)

    if "アカウント" in cat:
        return "アカウント"
    if "請求" in cat or "支払い" in cat:
        return "請求"
    if "トラブル" in cat or "エラー" in cat or "技術" in cat:
        return "トラブルシューティング"
    if "機能説明" in cat or "機能" in cat:
        return "機能"
    if "セキュリティ" in cat:
        return "セキュリティ"
    if "権限" in cat or "ユーザー" in cat:
        return "権限・ユーザー管理"
    if "契約" in cat or "プラン" in cat:
        return "契約・プラン"
    if "マニュアル" in cat:
        return "マニュアル"

    return cat or "未分類"


KEYWORD_TAGS = [
    ("ログイン", "ログイン"),
    ("パスワード", "パスワード"),
    ("二段階", "二段階認証"),
    ("認証", "認証"),
    ("メールアドレス", "メールアドレス"),
    ("請求書", "請求書"),
    ("支払い", "支払い"),
    ("クレジット", "クレジットカード"),
    ("領収書", "領収書"),
    ("プラン", "プラン"),
    ("自動更新", "自動更新"),
    ("通知", "通知"),
    ("メンバー", "メンバー管理"),
    ("チーム", "チーム管理"),
    ("権限", "権限"),
    ("アップロード", "ファイルアップロード"),
    ("ファイル", "ファイル"),
    ("エラー", "エラー"),
    ("E10", "エラーコード"),
    ("E102", "エラーコード"),
    ("E103", "エラーコード"),
    ("二段階認証", "二段階認証"),
    ("ダウンロード", "ダウンロード"),
    ("アーカイブ", "アーカイブ"),
    ("CSV", "CSVエクスポート"),
]


def build_tags(text: str, normalized_category: str) -> list:
    """question+answer からタグを作る（キーワードマッチ）"""
    tags = set()

    if normalized_category:
        tags.add(normalized_category)

    if not text:
        return list(tags)

    for kw, tag in KEYWORD_TAGS:
        if kw in text:
            tags.add(tag)

    return sorted(tags)


def main():
    if not os.path.exists(INPUT_PATH):
        print(f"入力ファイルが見つかりません: {INPUT_PATH}")
        return

    records = []
    with open(INPUT_PATH, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            rec = json.loads(line)

            # カテゴリを正規化
            raw_cat = rec.get("category", "")
            normalized_cat = normalize_category(raw_cat)
            rec["category"] = normalized_cat

            # タグを生成（question + answer ベース）
            q = rec.get("question", "") or ""
            a = rec.get("answer", "") or ""
            text = q + " " + a

            auto_tags = build_tags(text, normalized_cat)

            # 既存tagsがあればマージ
            existing = rec.get("tags") or []
            merged = set(existing) | set(auto_tags)
            rec["tags"] = sorted(merged)

            records.append(rec)

    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        for rec in records:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")

    print("✅ カテゴリ正規化＋タグ付け完了！")
    print(f"  入力: {INPUT_PATH}")
    print(f"  出力: {OUTPUT_PATH}")
    print(f"  レコード数: {len(records)}")


if __name__ == "__main__":
    main()