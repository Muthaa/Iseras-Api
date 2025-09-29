from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime

def normalize_tags(tags: Optional[List[str]]) -> Optional[str]:
    if tags is None:
        return None
    cleaned = sorted({t.strip().lower() for t in tags if t and t.strip()})
    return ",".join(cleaned) if cleaned else None

def split_tags(tags_str: Optional[str]) -> List[str]:
    if not tags_str:
        return []
    return [t for t in tags_str.split(",") if t]

class ContentCreate(BaseModel):
    title: str = Field(..., min_length=3, max_length=200)
    summary: Optional[str] = Field(None, max_length=400)
    body: str = Field(..., min_length=1)
    tags: Optional[List[str]] = None
    status: str = Field("draft", pattern="^(draft|published)$")
    audience: Optional[str] = Field(None, max_length=30)

class ContentUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=3, max_length=200)
    summary: Optional[str] = Field(None, max_length=400)
    body: Optional[str] = Field(None, min_length=1)
    tags: Optional[List[str]] = None
    status: Optional[str] = Field(None, pattern="^(draft|published)$")
    audience: Optional[str] = Field(None, max_length=30)

class ContentOut(BaseModel):
    id: str
    author_id: Optional[str]
    title: str
    summary: Optional[str]
    body: str
    tags: List[str]
    status: str
    audience: Optional[str]
    created_at: datetime
    updated_at: datetime

    @classmethod
    def from_orm_with_tags(cls, obj):
        return cls(
            id=obj.id,
            author_id=obj.author_id,
            title=obj.title,
            summary=obj.summary,
            body=obj.body,
            tags=split_tags(obj.tags),
            status=obj.status,
            audience=obj.audience,
            created_at=obj.created_at,
            updated_at=obj.updated_at,
        )

    class Config:
        from_attributes = True
