import os
import sys
import json
from typing import List

import numpy as np
from openai import OpenAI

# project_root をパスに追加
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(CURRENT_DIR)
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

INPUT_PATH = os.path.join(PROJECT_ROOT, "data", "output", "faq_records_enriched.jsonl")
EMBEDDINGS_PATH = os.path.join(PROJECT_ROOT, "data", "output", "faq_embeddings.npy")
METADATA_PATH = os.path.join(PROJECT_ROOT, "data", "output", "faq_metadata.jsonl")

MODEL_NAME = "text-embedding-3-small"  # コスパ良いやつ


def load_records(path: str) -> List[dict]:
    records = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            records.append(json.loads(line))
    return records


def main():
    if not os.path.exists(INPUT_PATH):
        print(f"入力ファイルが見つかりません: {INPUT_PATH}")
        return

    client = OpenAI()

    records = load_records(INPUT_PATH)
    print(f"📄 レコード読み込み完了: {len(records)}件")

    texts: List[str] = []
    metas: List[dict] = []

    for rec in records:
        q = rec.get("question", "")
        a = rec.get("answer", "")
        text = f"Q: {q}\nA: {a}"
        texts.append(text)

        metas.append(
            {
                "id": rec.get("id"),
                "question": q,
                "answer": a,
                "category": rec.get("category"),
                "tags": rec.get("tags", []),
                "source_type": rec.get("source_type"),
            }
        )

    embeddings: List[List[float]] = []

    batch_size = 64
    for i in range(0, len(texts), batch_size):
        batch = texts[i : i + batch_size]
        print(f"🧠 Embedding {i}〜{i+len(batch)-1} / {len(texts)}")

        resp = client.embeddings.create(
            model=MODEL_NAME,
            input=batch,
        )
        for item in resp.data:
            embeddings.append(item.embedding)

    embeddings_array = np.array(embeddings, dtype="float32")

    os.makedirs(os.path.dirname(EMBEDDINGS_PATH), exist_ok=True)
    np.save(EMBEDDINGS_PATH, embeddings_array)

    with open(METADATA_PATH, "w", encoding="utf-8") as f:
        for meta in metas:
            f.write(json.dumps(meta, ensure_ascii=False) + "\n")

    print("✅ 埋め込み生成完了！")
    print(f"  ベクトル: {EMBEDDINGS_PATH} (shape={embeddings_array.shape})")
    print(f"  メタ情報: {METADATA_PATH}")


if __name__ == "__main__":
    main()