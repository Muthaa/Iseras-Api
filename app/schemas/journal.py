from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime

# normalize helper
def normalize_keywords(words: Optional[List[str]]) -> Optional[str]:
    if words is None:
        return None
    cleaned = sorted({w.strip().lower() for w in words if w and w.strip()})
    return ",".join(cleaned) if cleaned else None

def normalize_tags(tags: Optional[List[str]]) -> Optional[str]:
    if tags is None:
        return None
    # dedupe, trim, lower
    cleaned = sorted({t.strip().lower() for t in tags if t and t.strip()})
    return ",".join(cleaned) if cleaned else None

def split_tags(tags_str: Optional[str]) -> List[str]:
    if not tags_str:
        return []
    return [t for t in tags_str.split(",") if t]

class JournalCreate(BaseModel):
    title: str
    content: str
    tags: Optional[List[str]] = None
    keywords: Optional[List[str]] = None  # NEW

class JournalUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None
    tags: Optional[List[str]] = None
    keywords: Optional[List[str]] = None  # NEW

# adapt from_orm_with_tags to include keywords
def split_words(s: Optional[str]): return [w for w in (s or "").split(",") if w]

class JournalOut(BaseModel):
    id: str
    user_id: str
    title: str
    content: str
    tags: List[str]
    keywords: List[str]  # NEW
    created_at: datetime
    updated_at: datetime

    @classmethod
    def from_orm_with_tags(cls, obj):
        return cls(
            id=obj.id,
            user_id=obj.user_id,
            title=obj.title,
            content=obj.content,
            tags=split_tags(obj.tags),
            keywords=split_words(getattr(obj, "keywords", None)),
            created_at=obj.created_at,
            updated_at=obj.updated_at,
        )

    class Config:
        from_attributes = True

