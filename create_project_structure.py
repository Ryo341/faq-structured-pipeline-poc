import os

project_root = os.path.dirname(os.path.abspath(__file__))

folders = [
    "data/raw/faq",
    "data/raw/tickets",
    "data/raw/manuals",
    "data/processed/chunks",
    "data/processed/qna",
    "data/processed/metadata",
    "data/output",
    "pipeline",
    "ui/components",
    "notebooks",
    "config/prompts",
    "scripts"
]

for folder in folders:
    os.makedirs(os.path.join(project_root, folder), exist_ok=True)

print("📁 プロジェクトフォルダ構成を作成しました！")
