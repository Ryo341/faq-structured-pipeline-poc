# scripts/run_pipeline_basic.py

import os
import sys

# ★ここで project_root を sys.path に追加する
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(CURRENT_DIR)
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from pipeline.basic_loader import (
    load_faq_from_csv,
    load_tickets_from_csv,
    load_manual_from_txt,
    export_records_to_jsonl,
)


def main():
    project_root = PROJECT_ROOT

    faq_path = os.path.join(project_root, "data", "raw", "faq", "sample_faq.csv")
    tickets_path = os.path.join(project_root, "data", "raw", "tickets", "sample_tickets.csv")
    manual_path = os.path.join(project_root, "data", "raw", "manuals", "sample_manual.txt")

    output_path = os.path.join(project_root, "data", "output", "faq_records.jsonl")

    idx = 1

    faq_records = load_faq_from_csv(faq_path, start_index=idx)
    idx += len(faq_records)

    ticket_records = load_tickets_from_csv(tickets_path, start_index=idx)
    idx += len(ticket_records)

    manual_records = load_manual_from_txt(manual_path, start_index=idx)

    all_records = faq_records + ticket_records + manual_records

    export_records_to_jsonl(all_records, output_path)

    print("✅ 基本パイプライン完了！")
    print(f"  レコード数: {len(all_records)}")
    print(f"  出力: {output_path}")


if __name__ == "__main__":
    main()
