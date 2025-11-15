import os
import sys
import json
from typing import List, Tuple

import numpy as np
from openai import OpenAI

# project_root をパスに追加
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(CURRENT_DIR)
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

EMBEDDINGS_PATH = os.path.join(PROJECT_ROOT, "data", "output", "faq_embeddings.npy")
METADATA_PATH = os.path.join(PROJECT_ROOT, "data", "output", "faq_metadata.jsonl")

MODEL_NAME = "text-embedding-3-small"


def load_metadata(path: str) -> List[dict]:
    metas = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            metas.append(json.loads(line))
    return metas


def cosine_sim(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    a_norm = a / np.linalg.norm(a, axis=1, keepdims=True)
    b_norm = b / np.linalg.norm(b)
    return np.dot(a_norm, b_norm)


def search(query: str, top_k: int = 5) -> List[Tuple[float, dict]]:
    client = OpenAI()

    if not os.path.exists(EMBEDDINGS_PATH) or not os.path.exists(METADATA_PATH):
        raise FileNotFoundError("埋め込み or メタ情報ファイルが見つかりません。先に generate_embeddings.py を実行してください。")

    embeddings = np.load(EMBEDDINGS_PATH)
    metas = load_metadata(METADATA_PATH)

    resp = client.embeddings.create(
        model=MODEL_NAME,
        input=[query],
    )
    q_emb = np.array(resp.data[0].embedding, dtype="float32")

    sims = cosine_sim(embeddings, q_emb)
    idxs = np.argsort(-sims)[:top_k]

    results: List[Tuple[float, dict]] = []
    for i in idxs:
        score = float(sims[i])
        meta = metas[int(i)]
        results.append((score, meta))

    return results


def main():
    print("🔍 FAQ 検索モード（終了するには空エンター）")

    while True:
        q = input("\n質問を入力してください > ").strip()
        if not q:
            print("終了します。")
            break

        try:
            results = search(q, top_k=5)
        except Exception as e:
            print("エラーが発生しました:", e)
            break

        print("\n=== 検索結果 Top5 ===")
        for rank, (score, meta) in enumerate(results, start=1):
            print(f"\n[{rank}] スコア: {score:.4f}")
            print(f"  質問: {meta.get('question')}")
            print(f"  回答: {meta.get('answer')}")
            print(f"  カテゴリ: {meta.get('category')}")
            print(f"  タグ: {', '.join(meta.get('tags') or [])}")
            print(f"  source_type: {meta.get('source_type')}")


if __name__ == "__main__":
    main()