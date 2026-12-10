"""Shared domain types for the posting pipeline."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any
from uuid import uuid4


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def new_id(prefix: str = "item") -> str:
    return f"{prefix}_{uuid4().hex[:12]}"


class PostStatus(str, Enum):
    DRAFT = "draft"
    QUEUED = "queued"
    POSTING = "posting"
    POSTED = "posted"
    FAILED = "failed"
    CANCELLED = "cancelled"


class IdeaSource(str, Enum):
    NOTE = "note"
    BUILD_LOG = "build_log"
    MANUAL = "manual"
    COMMIT = "commit"


@dataclass(slots=True)
class ContentIdea:
    """Raw material ingested before strategy / drafting."""

    title: str
    body: str
    source: IdeaSource = IdeaSource.MANUAL
    tags: list[str] = field(default_factory=list)
    id: str = field(default_factory=lambda: new_id("idea"))
    created_at: datetime = field(default_factory=utc_now)
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        data["source"] = self.source.value
        data["created_at"] = self.created_at.isoformat()
        return data


@dataclass(slots=True)
class PostDraft:
    """Platform-shaped copy ready for the queue."""

    idea_id: str
    platform: str
    text: str
    media_paths: list[str] = field(default_factory=list)
    status: PostStatus = PostStatus.DRAFT
    scheduled_for: datetime | None = None
    id: str = field(default_factory=lambda: new_id("draft"))
    created_at: datetime = field(default_factory=utc_now)
    posted_at: datetime | None = None
    external_id: str | None = None
    error: str | None = None
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        data["status"] = self.status.value
        data["created_at"] = self.created_at.isoformat()
        data["scheduled_for"] = (
            self.scheduled_for.isoformat() if self.scheduled_for else None
        )
        data["posted_at"] = self.posted_at.isoformat() if self.posted_at else None
        return data


@dataclass(slots=True)
class PublishResult:
    """Outcome returned by a platform adapter."""

    ok: bool
    platform: str
    external_id: str | None = None
    url: str | None = None
    error: str | None = None
    raw: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
