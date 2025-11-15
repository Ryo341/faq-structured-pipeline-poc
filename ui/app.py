# ui/app.py

import os
import sys
import json
from typing import List, Tuple

import numpy as np
import streamlit as st
from openai import OpenAI
import subprocess
from datetime import datetime

# ===== パス設定 =====
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(CURRENT_DIR)
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

EMBEDDINGS_PATH = os.path.join(PROJECT_ROOT, "data", "output", "faq_embeddings.npy")
METADATA_PATH = os.path.join(PROJECT_ROOT, "data", "output", "faq_metadata.jsonl")
ENRICHED_PATH = os.path.join(PROJECT_ROOT, "data", "output", "faq_records_enriched.jsonl")

EMBED_MODEL = "text-embedding-3-small"
CHAT_MODEL = "gpt-4.1-mini"

client = OpenAI()


# ===== ファイル読み書き =====

@st.cache_resource
def load_embeddings_and_metadata():
    """埋め込みとメタ情報を読み込む（キャッシュ付き）"""
    if not os.path.exists(EMBEDDINGS_PATH):
        raise FileNotFoundError(f"埋め込みが見つかりません: {EMBEDDINGS_PATH}")
    if not os.path.exists(METADATA_PATH):
        raise FileNotFoundError(f"メタ情報が見つかりません: {METADATA_PATH}")

    embeddings = np.load(EMBEDDINGS_PATH)

    metas = []
    with open(METADATA_PATH, "r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                metas.append(json.loads(line))

    return embeddings, metas


def load_enriched_records():
    """構造化済みFAQ（カテゴリ・タグ付き）を読み込む"""
    if not os.path.exists(ENRICHED_PATH):
        raise FileNotFoundError(f"enriched FAQ が見つかりません: {ENRICHED_PATH}")

    records = []
    with open(ENRICHED_PATH, "r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                records.append(json.loads(line))
    return records


def save_enriched_records(records):
    """構造化済みFAQを書き戻す"""
    with open(ENRICHED_PATH, "w", encoding="utf-8") as f:
        for rec in records:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")


def get_new_id(records):
    """faq_000001 形式で次のIDを採番する"""
    max_num = 0
    for rec in records:
        rid = str(rec.get("id", ""))
        if rid.startswith("faq_"):
            try:
                n = int(rid.split("_")[1])
                max_num = max(max_num, n)
            except ValueError:
                continue
    return f"faq_{max_num + 1:06d}"


def run_reembed():
    """scripts/generate_embeddings.py を叩いて埋め込みを再生成"""
    script_path = os.path.join(PROJECT_ROOT, "scripts", "generate_embeddings.py")
    result = subprocess.run(
        [sys.executable, script_path],
        capture_output=True,
        text=True,
    )
    # 再生成したのでキャッシュをクリア
    try:
        load_embeddings_and_metadata.clear()
    except Exception:
        pass
    return result


# ===== Embedding & 検索 =====

def embed_text(text: str) -> np.ndarray:
    resp = client.embeddings.create(
        model=EMBED_MODEL,
        input=[text],
    )
    vec = np.array(resp.data[0].embedding, dtype="float32")
    return vec


def cosine_sim_all(embeddings, query_vec):
    emb_norm = embeddings / np.linalg.norm(embeddings, axis=1, keepdims=True)
    q_norm = query_vec / np.linalg.norm(query_vec)
    return np.dot(emb_norm, q_norm)


def search_faq(query: str, top_k: int = 5) -> List[Tuple[float, dict]]:
    embeddings, metas = load_embeddings_and_metadata()
    q_vec = embed_text(query)
    sims = cosine_sim_all(embeddings, q_vec)
    idxs = np.argsort(-sims)[:top_k]

    results: List[Tuple[float, dict]] = []
    for i in idxs:
        score = float(sims[i])
        meta = metas[int(i)]
        results.append((score, meta))
    return results


def build_rag_answer(query: str, contexts: List[dict]) -> str:
    """FAQをコンテキストにして LLM で最終回答を生成"""

    context_blocks = []
    for i, c in enumerate(contexts, start=1):
        block = (
            f"[FAQ{i}] カテゴリ: {c.get('category')}\n"
            f"Q: {c.get('question')}\n"
            f"A: {c.get('answer')}"
        )
        context_blocks.append(block)

    system_prompt = (
        "あなたはSaaSプロダクトのサポート担当です。"
        "与えられたFAQのみを根拠に、正確かつ分かりやすく日本語で回答してください。"
        "FAQから判断できない内容は想像で補わず、"
        "「このFAQデータからは確実な回答ができません」と答えてください。"
    )

    user_prompt = (
        f"ユーザーの質問:\n{query}\n\n"
        f"参考となるFAQを以下に示します:\n\n" +
        "\n\n".join(context_blocks) +
        "\n\nこれらを踏まえて、ユーザーへの回答文を1つ作成してください。"
    )

    resp = client.chat.completions.create(
        model=CHAT_MODEL,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        temperature=0.2,
    )

    return resp.choices[0].message.content


# ===== 検索画面 =====

def search_view():
    st.header("🔍 FAQ検索（RAG）")

    query = st.text_input("質問を入力してください", placeholder="例）ログインできないときの対処方法を知りたい")

    col1, col2 = st.columns([1, 1])
    with col1:
        top_k = st.slider("検索件数", 3, 10, 5)
    with col2:
        show_context = st.checkbox("参考FAQも表示する", value=True)

    if st.button("検索する", type="primary") and query.strip():
        with st.spinner("FAQ検索中…"):
            results = search_faq(query, top_k=top_k)

        contexts = [meta for _, meta in results]

        with st.spinner("LLMで回答生成中…"):
            answer = build_rag_answer(query, contexts)

        st.subheader("🤖 回答")
        st.write(answer)

        if show_context:
            st.markdown("---")
            st.subheader("📚 参考にしたFAQ")
            for rank, (score, meta) in enumerate(results, start=1):
                st.markdown(f"**{rank}. {meta.get('question')} (score={score:.4f})**")
                st.write(meta.get("answer"))
                st.caption(
                    f"カテゴリ: {meta.get('category')} / "
                    f"タグ: {', '.join(meta.get('tags', []))} / "
                    f"source_type: {meta.get('source_type')}"
                )


# ===== 管理画面 =====

def admin_view():
    st.header("🛠 FAQ管理画面")

    # 全レコード読み込み
    try:
        records = load_enriched_records()
    except FileNotFoundError as e:
        st.error(str(e))
        return

    # --- 絞り込みUI ---
    categories = sorted({rec.get("category", "未分類") for rec in records})
    col_filter_1, col_filter_2 = st.columns(2)

    with col_filter_1:
        selected_cat = st.selectbox(
            "カテゴリで絞り込み",
            ["すべて"] + categories,
            index=0,
        )

    with col_filter_2:
        keyword = st.text_input("質問のキーワードで絞り込み", "")

    # 絞り込みロジック
    filtered = []
    for rec in records:
        if selected_cat != "すべて" and rec.get("category") != selected_cat:
            continue
        if keyword and keyword not in rec.get("question", ""):
            continue
        filtered.append(rec)

    if not filtered:
        st.info("絞り込み条件に一致するFAQがありません。")
        return

    # 表示用ラベル
    options = {
        rec["id"]: f"[{rec.get('category','')}] {rec.get('question','')[:40]}"
        for rec in filtered
    }

    selected_id = st.selectbox(
        "編集するFAQを選択",
        list(options.keys()),
        format_func=lambda x: options[x],
    )

    target = next(rec for rec in records if rec["id"] == selected_id)

    st.subheader("✏️ 編集フォーム")
    new_q = st.text_area("質問", target.get("question", ""), height=100)
    new_a = st.text_area("回答", target.get("answer", ""), height=180)
    new_cat = st.text_input("カテゴリ", target.get("category", "未分類"))
    new_tags_str = ", ".join(target.get("tags", []))
    new_tags_input = st.text_input("タグ（カンマ区切り）", new_tags_str)

    col_btn1, col_btn2 = st.columns(2)

    with col_btn1:
        if st.button("このFAQを保存する", type="primary"):
            target["question"] = new_q.strip()
            target["answer"] = new_a.strip()
            target["category"] = new_cat.strip() or "未分類"
            target["tags"] = [t.strip() for t in new_tags_input.split(",") if t.strip()]
            target["updated_at"] = datetime.utcnow().isoformat()

            save_enriched_records(records)
            st.success("保存しました！（検索結果に反映するには下の「埋め込み再生成」を実行してください）")

    with col_btn2:
        if st.button("このFAQを削除する", type="secondary"):
            new_records = [rec for rec in records if rec["id"] != selected_id]
            save_enriched_records(new_records)
            st.success("削除しました。ページを再読み込みすると一覧から消えます。")
            st.stop()

    st.markdown("---")

    # --- 新規FAQ追加 ---
    with st.expander("➕ 新規FAQを追加する"):
        new_q2 = st.text_area("新規FAQの質問", "", height=80)
        new_a2 = st.text_area("新規FAQの回答", "", height=150)
        new_cat2 = st.text_input("新規FAQのカテゴリ", "")
        new_tags2 = st.text_input("新規FAQのタグ（カンマ区切り）", "")

        if st.button("この内容でFAQを追加する"):
            if not new_q2.strip() or not new_a2.strip():
                st.warning("質問と回答は必須です。")
            else:
                new_id = get_new_id(records)
                now = datetime.utcnow().isoformat()
                rec = {
                    "id": new_id,
                    "question": new_q2.strip(),
                    "answer": new_a2.strip(),
                    "category": new_cat2.strip() or "未分類",
                    "sub_category": None,
                    "tags": [t.strip() for t in new_tags2.split(",") if t.strip()],
                    "source_type": "faq",
                    "source_doc_id": "manual_edit",
                    "source_item_id": new_id,
                    "source_url": None,
                    "lang": "ja",
                    "status": "active",
                    "version": "1.0",
                    "created_at": now,
                    "updated_at": now,
                    "cluster_id": None,
                    "confidence": None,
                    "embedding_key": new_id,
                }
                records.append(rec)
                save_enriched_records(records)
                st.success(f"FAQを追加しました！（ID: {new_id}）")

    st.markdown("---")

    # --- 埋め込み再生成 ---
    st.subheader("🧠 埋め込みの再生成")
    st.caption("FAQの追加・編集・削除後に、検索結果へ反映したいときに使います。")

    if st.button("埋め込みを再生成する"):
        with st.spinner("埋め込みを再生成中...（少し時間がかかることがあります）"):
            result = run_reembed()

        if result.returncode == 0:
            st.success("埋め込みの再生成が完了しました！ 検索タブを再読み込みして使ってください。")
        else:
            st.error("埋め込み再生成中にエラーが出ました。コンソールログを確認してください。")
            st.text(result.stdout)
            st.text(result.stderr)


# ===== メイン =====

def main():
    st.set_page_config(page_title="FAQシステム PoC", page_icon="💡")

    tabs = st.tabs(["🔎 検索", "🛠 管理"])

    with tabs[0]:
        search_view()

    with tabs[1]:
        admin_view()


if __name__ == "__main__":
    main()
