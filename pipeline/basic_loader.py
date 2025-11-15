import os
import json
from typing import List
from datetime import datetime

import pandas as pd

from pipeline.models.faq_record import FAQRecord


def make_faq_id(idx: int) -> str:
    """faq_000001 みたいなIDを作る"""
    return f"faq_{idx:06d}"


# 1) 既存FAQ（sample_faq.csv）
def load_faq_from_csv(path: str, start_index: int = 1) -> List[FAQRecord]:
    df = pd.read_csv(path)
    records: List[FAQRecord] = []

    idx = start_index
    for _, row in df.iterrows():
        rec = FAQRecord(
            id=make_faq_id(idx),
            question=str(row["question"]),
            answer=str(row["answer"]),
            category=str(row.get("category", "未分類")),
            sub_category=None,
            tags=[],
            source_type="faq",
            source_doc_id=os.path.basename(path),
            source_item_id=f"row_{idx}",
            source_url=None,
            lang="ja",
            status="active",
            version="1.0",
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
            cluster_id=None,
            confidence=None,
            embedding_key=make_faq_id(idx),
        )
        records.append(rec)
        idx += 1

    return records


# 2) チケット（sample_tickets.csv）
def load_tickets_from_csv(path: str, start_index: int) -> List[FAQRecord]:
    df = pd.read_csv(path)
    records: List[FAQRecord] = []

    idx = start_index
    for _, row in df.iterrows():
        rec = FAQRecord(
            id=make_faq_id(idx),
            question=str(row["user_question"]),
            answer=str(row["support_reply"]),
            category=str(row.get("category", "未分類")),
            sub_category=None,
            tags=[],
            source_type="ticket",
            source_doc_id=os.path.basename(path),
            source_item_id=str(row.get("ticket_id", f"row_{idx}")),
            source_url=None,
            lang="ja",
            status="active",
            version="1.0",
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
            cluster_id=None,
            confidence=None,
            embedding_key=make_faq_id(idx),
        )
        records.append(rec)
        idx += 1

    return records


# 3) マニュアル（sample_manual.txt）
def load_manual_from_txt(path: str, start_index: int) -> List[FAQRecord]:
    records: List[FAQRecord] = []

    with open(path, "r", encoding="utf-8") as f:
        content = f.read()

    raw_sections = [s.strip() for s in content.split("\n\n") if s.strip()]

    idx = start_index
    section_num = 1

    for sec in raw_sections:
        lines = [l for l in sec.splitlines() if l.strip()]
        if not lines:
            continue

        title = lines[0].strip()
        body = "\n".join(lines[1:]).strip() if len(lines) > 1 else ""

        rec = FAQRecord(
            id=make_faq_id(idx),
            question=title,
            answer=body if body else title,
            category="マニュアル",
            sub_category=None,
            tags=[],
            source_type="manual",
            source_doc_id=os.path.basename(path),
            source_item_id=f"section_{section_num:02d}",
            source_url=None,
            lang="ja",
            status="active",
            version="1.0",
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
            cluster_id=None,
            confidence=None,
            embedding_key=make_faq_id(idx),
        )
        records.append(rec)
        idx += 1
        section_num += 1

    return records


# 4) JSONLとして書き出す
def export_records_to_jsonl(records: List[FAQRecord], output_path: str) -> None:
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        for rec in records:
            json_line = json.dumps(rec.to_dict(), ensure_ascii=False)
            f.write(json_line + "\n")
