# 非定形データの構造化およびFAQ検索システム PoC

## 概要

このプロジェクトは、小規模SaaS企業のサポートチームを想定した

- 既存FAQ
- チケット履歴
- マニュアル

といった**非構造化〜半構造化データを統合・構造化**し、  
LLMとベクトル検索を組み合わせて **社内FAQボットとして活用する PoC** です。

---

## 機能一覧

### 🔹 データ構造化パイプライン

`data/raw/` 以下の生データから、以下の流れで構造化します。

1. `sample_faq.csv` / `sample_tickets.csv` / `sample_manual.txt` を読み込み
2. dataclass `FAQRecord` 形式に正規化
3. JSONL 形式で `faq_records.jsonl` に出力
4. チケット由来の質問文を FAQ向けの表現に整形  
5. カテゴリの正規化 & キーワードベースのタグ付け  
6. 埋め込み生成（`text-embedding-3-small`）

主な成果物：

- `data/output/faq_records.jsonl`  
- `data/output/faq_records_clean.jsonl`  
- `data/output/faq_records_enriched.jsonl`  
- `data/output/faq_embeddings.npy`  
- `data/output/faq_metadata.jsonl`

---

### 🔹 FAQ検索 & LLM回答（RAG）

`streamlit` による Web UI から：

1. ユーザーの質問を入力
2. ベクトル検索で類似FAQを取得
3. 類似FAQをコンテキストとして LLM（`gpt-4.1-mini` 等）に渡す
4. FAQに基づいた自然な日本語の回答を生成

参考にしたFAQもあわせて表示することで、  
**「どのFAQを根拠に回答したか」** が確認できるようになっています。

---

### 🔹 管理画面（FAQ編集コンソール）

同じ Streamlit アプリ内の「🛠 管理」タブから：

- FAQの一覧表示
- カテゴリ＆キーワードで絞り込み
- 個別の質問・回答・カテゴリ・タグの編集
- 新規FAQの追加
- FAQの削除
- 変更内容を `faq_records_enriched.jsonl` に保存
- ボタン一つで **埋め込み再生成**（`scripts/generate_embeddings.py` 実行）

これにより、運用フェーズでの FAQメンテナンスも想定しています。

---

## ディレクトリ構成

```text
project_root/
├── data/
│   ├── raw/
│   │   ├── faq/
│   │   │   └── sample_faq.csv
│   │   ├── tickets/
│   │   │   └── sample_tickets.csv
│   │   └── manuals/
│   │       └── sample_manual.txt
│   └── output/
│       ├── faq_records.jsonl
│       ├── faq_records_clean.jsonl
│       ├── faq_records_enriched.jsonl
│       ├── faq_embeddings.npy
│       └── faq_metadata.jsonl
├── pipeline/
│   ├── __init__.py
│   ├── basic_loader.py
│   └── models/
│       ├── __init__.py
│       └── faq_record.py
├── scripts/
│   ├── run_pipeline_basic.py
│   ├── clean_ticket_questions.py
│   ├── add_categories_and_tags.py
│   └── generate_embeddings.py
├── ui/
│   └── app.py         # Streamlit アプリ（検索＋管理）
└── README.md




セットアップ手順
1. 仮想環境の用意（任意）
python -m venv .venv
.\.venv\Scripts\activate  # Windows

2. 必要ライブラリのインストール
pip install pandas numpy streamlit openai

3. OpenAI API キーの設定

PowerShell の例：

$env:OPENAI_API_KEY = "YOUR_API_KEY"

パイプライン実行手順
1. 生データ → 構造化FAQ (faq_records.jsonl)
python scripts/run_pipeline_basic.py

2. チケット質問のFAQ向け整形 → faq_records_clean.jsonl
python scripts/clean_ticket_questions.py

3. カテゴリ正規化 & タグ付け → faq_records_enriched.jsonl
python scripts/add_categories_and_tags.py

4. 埋め込み生成
python scripts/generate_embeddings.py


Web UI の起動
streamlit run ui/app.py


ブラウザで自動的に開かない場合は、コンソールに表示される URL を開きます：

http://localhost:8501

🔎 検索タブ

質問を入力すると

類似FAQ TopK件を取得

LLM が最終回答文を生成

参考にしたFAQも表示

🛠 管理タブ

カテゴリ／キーワードでFAQを絞り込み

選択したFAQの編集・削除

新規FAQの追加

「埋め込みを再生成する」ボタンで、検索に反映

使っている主な技術

言語モデル・埋め込み

OpenAI API

gpt-4.1-mini（チャット）

text-embedding-3-small（埋め込み）

アプリケーション

Python 3.x

Streamlit

データ処理

pandas

numpy

dataclasses（FAQRecord）

今後の拡張アイデア

回答の「信頼スコア」表示（類似度＋LLMの自信度）

ハルシネーション抑制の強化（スコア閾値で「分からない」回答に切り替え）

ユーザー権限（閲覧専用 / 管理者用）とログイン機能

Docker 化＆社内サーバーへのデプロイ

クリックログ（どのFAQが最終的に選ばれたか）の収集とランキング改善



## アーキテクチャ構成図

## アーキテクチャ構成図（全体）

```mermaid
flowchart TD

    subgraph RAW[Rawデータ層]
        FAQ[FAQ CSV\nsample_faq.csv]
        TICKETS[チケット履歴 CSV\nsample_tickets.csv]
        MANUALS[マニュアル TXT\nsample_manual.txt]
    end

    subgraph PIPE[構造化パイプライン層\n(pipeline/ & scripts/)]
        LOADER[run_pipeline_basic.py\n+ basic_loader.py\n→ FAQRecord(JSONL)]
        CLEAN[clean_ticket_questions.py\n→ 質問文整形]
        TAGGING[add_categories_and_tags.py\n→ カテゴリ正規化 & タグ付け]
    end

    subgraph DATA[構造化データ層\n(data/output/)]
        RAW_JSONL[faq_records.jsonl]
        CLEAN_JSONL[faq_records_clean.jsonl]
        ENRICHED_JSONL[faq_records_enriched.jsonl]
    end

    subgraph EMBED[Embedding層\n(scripts/generate_embeddings.py)]
        EMBEDDER[text-embedding-3-small]
        VECS[faq_embeddings.npy\n(ベクトル)]
        META[faq_metadata.jsonl\n(メタ情報)]
    end

    subgraph UI[UI層\n(ui/app.py)]
        SEARCH[🔎 検索タブ\nRAG回答生成]
        ADMIN[🛠 管理タブ\nFAQ編集・追加・削除\n埋め込み再生成]
    end

    FAQ --> LOADER
    TICKETS --> LOADER
    MANUALS --> LOADER

    LOADER --> RAW_JSONL
    RAW_JSONL --> CLEAN
    CLEAN --> CLEAN_JSONL
    CLEAN_JSONL --> TAGGING
    TAGGING --> ENRICHED_JSONL

    ENRICHED_JSONL --> EMBEDDER
    EMBEDDER --> VECS
    EMBEDDER --> META

    VECS --> SEARCH
    META --> SEARCH

    ENRICHED_JSONL --> ADMIN
    ADMIN --> ENRICHED_JSONL



---

## ② RAGフロー専用の図



```markdown
## RAG 検索 & 回答フロー

```mermaid
sequenceDiagram
    participant U as ユーザー
    participant UI as Streamlit UI\n(検索タブ)
    participant EMB as 埋め込みDB\n(faq_embeddings.npy)
    participant LLM as LLM\n(gpt-4.1-mini)

    U->>UI: 質問を入力
    UI->>LLM: 質問のEmbedding生成\n(text-embedding-3-small)
    UI->>EMB: 類似ベクトル検索\nTop K FAQ
    EMB-->>UI: 類似FAQのID & スコア
    UI->>UI: faq_metadata.jsonl から\n質問・回答・カテゴリ・タグ取得
    UI->>LLM: 質問 + 類似FAQ群をコンテキストとして送信
    LLM-->>UI: FAQに基づいた回答文を生成
    UI-->>U: 回答 + 参考FAQを表示



---

## ③ READMEに足すといい見出し例



```markdown
## アーキテクチャ概要

このシステムは、以下の3レイヤー構造になっています。

1. **データ整形・構造化レイヤー**  
   - `pipeline/`, `scripts/` 配下のスクリプト群で  
     FAQ / チケット / マニュアルを `FAQRecord` に正規化し、  
     JSONL形式に統合します。

2. **検索・Embeddingレイヤー**  
   - `faq_records_enriched.jsonl` を元に  
     `text-embedding-3-small` でベクトル化し、  
     `faq_embeddings.npy` + `faq_metadata.jsonl` として保存します。

3. **アプリケーションレイヤー（UI）**  
   - `ui/app.py` (Streamlit) による Web UI  
     - 🔎 検索タブ: 類似FAQ検索 + LLM回答(RAG)  
     - 🛠 管理タブ: FAQ編集・追加・削除・埋め込み再生成
