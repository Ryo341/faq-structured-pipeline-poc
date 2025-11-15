from pathlib import Path
import random
from datetime import datetime, timedelta

import pandas as pd


# -----------------------------
# 共通設定
# -----------------------------
BASE_DIR = Path(__file__).resolve().parent
RNG = random.Random(42)  # 再現性のため固定シード


def random_date(days_back: int = 60) -> str:
    """過去 days_back 日以内のランダムな日付を返す"""
    delta = RNG.randint(0, days_back)
    dt = datetime.now() - timedelta(days=delta)
    return dt.strftime("%Y-%m-%d %H:%M:%S")


# -----------------------------
# ① FAQサンプル生成（Excel）
# -----------------------------
def generate_faq_excel(path: Path, n: int = 15) -> None:
    categories = [
        "アカウント",
        "料金・請求",
        "機能・使い方",
        "セキュリティ",
        "外部サービス連携",
    ]

    qa_templates = [
        (
            "パスワードを忘れた場合の再設定方法を教えてください。",
            "ログイン画面の「パスワードをお忘れの方」をクリックし、登録メールアドレス宛に送信されるリンクから再設定してください。",
        ),
        (
            "無料トライアル期間はどのくらいですか？",
            "現在、14日間の無料トライアルをご提供しています。トライアル終了前に自動課金は行われません。",
        ),
        (
            "同時に何人まで利用できますか？",
            "スタンダードプランでは1テナントあたり50ユーザーまでご利用いただけます。追加が必要な場合は営業担当までご相談ください。",
        ),
        (
            "請求書の宛名を変更したいのですが。",
            "管理画面の「請求情報」から宛名・住所を編集のうえ、次回請求分から反映されます。過去分の修正が必要な場合はサポートまでお問い合わせください。",
        ),
        (
            "IP制限はかけられますか？",
            "エンタープライズプランでは、管理画面からアクセス可能なIPアドレスの制限が可能です。",
        ),
        (
            "Slack と連携して通知を受け取れますか？",
            "連携設定画面から Slack ワークスペースを接続すると、指定したチャンネルに通知を送信できます。",
        ),
        (
            "データのバックアップはどのように行われていますか？",
            "すべてのデータは日次バックアップを取得しており、最大30日分の復元が可能です。",
        ),
        (
            "退職したユーザーのアカウントはどうすればよいですか？",
            "管理画面から対象ユーザーを「無効化」することで、ログイン不可となりますが、作成したデータは残ります。",
        ),
    ]

    rows = []
    for i in range(1, n + 1):
        faq_id = f"FAQ-{i:03d}"
        category = RNG.choice(categories)
        question, answer = RNG.choice(qa_templates)
        updated_at = random_date(90)
        tags = []

        if "パスワード" in question:
            tags = ["ログイン", "認証"]
        elif "請求" in question or "料金" in question:
            tags = ["請求", "料金"]
        elif "Slack" in question:
            tags = ["連携", "Slack"]
        elif "IP" in question or "セキュリティ" in category:
            tags = ["セキュリティ"]

        rows.append(
            {
                "faq_id": faq_id,
                "category": category,
                "question": question,
                "answer": answer,
                "updated_at": updated_at,
                "tags": ", ".join(tags),
            }
        )

    df = pd.DataFrame(rows)
    df.to_excel(path, index=False)  # openpyxl が使われる
    print(f"[OK] FAQサンプルを作成しました: {path}")


# -----------------------------
# ② チケット履歴サンプル生成（CSV / UTF-8-SIG）
# -----------------------------
def generate_ticket_csv(path: Path, n: int = 20) -> None:
    categories = [
        "ログイン",
        "請求",
        "機能質問",
        "不具合報告",
        "連携設定",
    ]
    status_list = ["open", "pending", "resolved", "closed"]
    channels = ["メール", "チャット", "電話", "Webフォーム"]

    user_questions = [
        "ログインできなくなりました。エラーコード：E102 が表示されます。",
        "先月分の請求金額について確認したいです。",
        "タスクボードのビューを共有する方法はありますか？",
        "スマホアプリで通知が届かないのですが、原因はわかりますか？",
        "Slack 通知が二重に飛んでしまいます。",
        "管理者を追加する手順を教えてください。",
        "CSV エクスポート時に日本語が文字化けします。",
        "SAML 認証でログインできないユーザーがいます。",
        "API の利用上限はありますか？",
        "添付ファイルのアップロードに失敗します。",
    ]

    support_replies = [
        "ご不便をおかけして申し訳ございません。まずはブラウザのキャッシュクリアをお試しください。",
        "エラーコード E102 は一時的な接続エラーの可能性がございます。数分おいてから再度お試しください。",
        "請求明細は管理画面「請求情報」よりダウンロードいただけます。詳細は添付マニュアルをご参照ください。",
        "該当の現象は既知の不具合であり、現在修正対応中です。進捗があり次第ご連絡差し上げます。",
        "こちらで通知設定をリセットいたしました。お手数ですが、再度連携設定をお試しください。",
        "文字コードを UTF-8 で保存いただくことで改善する可能性がございます。",
        "管理者ロールの付与手順について、手順書のURLをお送りいたします。",
    ]

    rows = []
    for i in range(1, n + 1):
        ticket_id = f"TCK-{i:03d}"
        q = RNG.choice(user_questions)
        r = RNG.choice(support_replies)
        created_at = random_date(60)
        category = RNG.choice(categories)
        status = RNG.choice(status_list)
        channel = RNG.choice(channels)

        # FAQ への紐づけ（たまに空）
        if RNG.random() < 0.7:
            faq_id_link = f"FAQ-{RNG.randint(1, 15):03d}"
        else:
            faq_id_link = ""

        rows.append(
            {
                "ticket_id": ticket_id,
                "user_question": q,
                "support_reply": r,
                "created_at": created_at,
                "category": category,
                "status": status,
                "channel": channel,
                "faq_id_link": faq_id_link,
            }
        )

    df = pd.DataFrame(rows)

    # ★ ここが超重要：UTF-8-SIG で書き出すことで文字化けを防ぐ
    df.to_csv(path, index=False, encoding="utf-8-sig")
    print(f"[OK] チケット履歴サンプルを作成しました: {path}")


# -----------------------------
# ③ マニュアル／ヘルプページ サンプル（TXT）
# -----------------------------
def generate_manual_txt(path: Path) -> None:
    sections = [
        (
            "1. ログイン方法",
            """本システムのログインは、登録済みメールアドレスとパスワードを使用します。
1. ログインページにアクセスします。
2. メールアドレスとパスワードを入力します。
3. 「ログイン」ボタンをクリックします。
パスワードを忘れた場合は、「パスワードをお忘れの方」リンクから再設定してください。""",
        ),
        (
            "2. ユーザーの招待",
            """管理者権限を持つユーザーは、新しいユーザーを招待できます。
1. 画面右上のアイコンから「管理画面」を開きます。
2. 「ユーザー管理」メニューを選択します。
3. 「ユーザーを招待」ボタンをクリックし、メールアドレスを入力します。
招待メールの有効期限は24時間です。""",
        ),
        (
            "3. プロジェクトの作成",
            """プロジェクトはチームでのタスク管理の単位です。
1. サイドバーの「プロジェクト」から「新規作成」を選択します。
2. プロジェクト名と説明、担当者を設定します。
3. 必要に応じてテンプレートを選択し、「作成」をクリックします。""",
        ),
        (
            "4. 通知設定",
            """通知は、メール・アプリ内・Slack など複数のチャネルに送信できます。
各ユーザーは「プロフィール」画面から通知のオン／オフを個別に設定できます。
重要なお知らせは、すべてのチャネルに強制配信される場合があります。""",
        ),
        (
            "5. 権限ロールについて",
            """本システムには「管理者」「一般ユーザー」「閲覧のみ」の3種類のロールがあります。
・管理者：すべての設定とデータにアクセス可能
・一般ユーザー：自分が所属するプロジェクトのデータにアクセス可能
・閲覧のみ：編集権限を持たず、閲覧のみ可能""",
        ),
        (
            "6. 外部サービスとの連携",
            """本システムは Slack / Google Workspace / Microsoft 365 などと連携可能です。
「連携設定」画面から各サービスに対して認可を行うことで、通知やカレンダー連携が可能になります。""",
        ),
        (
            "7. データのエクスポート",
            """CSV 形式でタスクやプロジェクト情報をエクスポートできます。
1. 対象の一覧画面右上にある「エクスポート」ボタンをクリックします。
2. 期間やフィルタ条件を指定し、「ダウンロード」を選択します。""",
        ),
        (
            "8. セキュリティとバックアップ",
            """全通信は TLS により暗号化されています。
データは日次でバックアップを取得しており、最大30日分の復元が可能です。
詳細なセキュリティ仕様については、別途セキュリティホワイトペーパーをご参照ください。""",
        ),
        (
            "9. よくあるトラブルシューティング",
            """・ログインできない：
  → ブラウザのキャッシュクリア、別ブラウザでの再試行をお試しください。
・通知が届かない：
  → 通知設定と迷惑メールフォルダをご確認ください。""",
        ),
        (
            "10. サポートへのお問い合わせ方法",
            """画面右下の「サポート」ボタンからチャットでお問い合わせいただけます。
もしくは support@example.com までメールにてご連絡ください。
受付時間は平日10:00〜18:00（祝日を除く）です。""",
        ),
    ]

    lines = []
    for title, body in sections:
        lines.append(title)
        lines.append("-" * len(title))
        lines.append(body)
        lines.append("")  # 空行

    text = "\n".join(lines)

    with path.open("w", encoding="utf-8") as f:
        f.write(text)

    print(f"[OK] マニュアルサンプルを作成しました: {path}")


# -----------------------------
# メイン処理
# -----------------------------
def main():
    faq_path = BASE_DIR / "sample_faq.xlsx"
    tickets_path = BASE_DIR / "sample_tickets.csv"
    manual_path = BASE_DIR / "sample_manual.txt"

    generate_faq_excel(faq_path, n=15)
    generate_ticket_csv(tickets_path, n=20)
    generate_manual_txt(manual_path)

    print("\nすべてのサンプルデータ生成が完了しました。")


if __name__ == "__main__":
    main()
