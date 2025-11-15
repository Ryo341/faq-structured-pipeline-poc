from dataclasses import dataclass, field
from typing import List, Optional, Literal
from datetime import datetime

SourceType = Literal["faq", "ticket", "manual"]
StatusType = Literal["active", "draft", "deprecated"]


@dataclass
class FAQRecord:
    # --- コアQ&A ---
    id: str
    question: str
    answer: str
    category: str
    sub_category: Optional[str] = None
    tags: List[str] = field(default_factory=list)

    # --- 出どころ ---
    source_type: SourceType = "faq"
    source_doc_id: Optional[str] = None
    source_item_id: Optional[str] = None
    source_url: Optional[str] = None

    # --- ライフサイクル ---
    lang: str = "ja"
    status: StatusType = "active"
    version: str = "1.0"
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)

    # --- 類似統合・品質 ---
    cluster_id: Optional[str] = None
    confidence: Optional[float] = None

    # --- ベクトルDB連携 ---
    embedding_key: Optional[str] = None

    def to_dict(self) -> dict:
        """JSONに書き出す用の dict に変換"""
        return {
            "id": self.id,
            "question": self.question,
            "answer": self.answer,
            "category": self.category,
            "sub_category": self.sub_category,
            "tags": self.tags,
            "source_type": self.source_type,
            "source_doc_id": self.source_doc_id,
            "source_item_id": self.source_item_id,
            "source_url": self.source_url,
            "lang": self.lang,
            "status": self.status,
            "version": self.version,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
            "cluster_id": self.cluster_id,
            "confidence": self.confidence,
            "embedding_key": self.embedding_key,
        }
