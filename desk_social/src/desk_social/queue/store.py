"""JSON-backed post queue (simple, durable enough for a desk pipeline)."""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

from desk_social.config import AppConfig
from desk_social.models import PostDraft, PostStatus


class QueueStore:
    """Load / save PostDraft items under config.queue_path."""

    def __init__(self, config: AppConfig) -> None:
        self.config = config

    @property
    def path(self) -> Path:
        return self.config.queue_path

    def load(self) -> list[PostDraft]:
        if not self.path.is_file():
            return []
        raw = json.loads(self.path.read_text(encoding="utf-8"))
        return [_draft_from_dict(item) for item in raw]

    def save(self, drafts: list[PostDraft]) -> None:
        self.config.ensure_dirs()
        self.path.write_text(
            json.dumps([d.to_dict() for d in drafts], indent=2),
            encoding="utf-8",
        )

    def enqueue(self, drafts: list[PostDraft]) -> list[PostDraft]:
        existing = self.load()
        by_id = {d.id: d for d in existing}
        for draft in drafts:
            if draft.status == PostStatus.DRAFT:
                draft.status = PostStatus.QUEUED
            by_id[draft.id] = draft
        merged = list(by_id.values())
        self.save(merged)
        return drafts

    def update(self, draft: PostDraft) -> None:
        drafts = self.load()
        by_id = {d.id: d for d in drafts}
        by_id[draft.id] = draft
        self.save(list(by_id.values()))

    def list_by_status(self, status: PostStatus) -> list[PostDraft]:
        return [d for d in self.load() if d.status == status]


def _draft_from_dict(data: dict) -> PostDraft:
    def _dt(value: str | None) -> datetime | None:
        return datetime.fromisoformat(value) if value else None

    return PostDraft(
        id=data["id"],
        idea_id=data["idea_id"],
        platform=data["platform"],
        text=data["text"],
        media_paths=list(data.get("media_paths", [])),
        status=PostStatus(data.get("status", "draft")),
        scheduled_for=_dt(data.get("scheduled_for")),
        created_at=datetime.fromisoformat(data["created_at"]),
        posted_at=_dt(data.get("posted_at")),
        external_id=data.get("external_id"),
        error=data.get("error"),
        metadata=dict(data.get("metadata", {})),
    )
