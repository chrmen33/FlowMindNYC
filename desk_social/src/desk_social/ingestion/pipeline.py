"""Collect ideas from registered sources and persist them."""

from __future__ import annotations

import json
from pathlib import Path

from desk_social.config import AppConfig
from desk_social.ingestion.sources import IdeaSourceAdapter
from desk_social.models import ContentIdea, IdeaSource


class IngestionPipeline:
    """Fan-in collector for content ideas."""

    def __init__(
        self,
        config: AppConfig,
        sources: list[IdeaSourceAdapter] | None = None,
    ) -> None:
        self.config = config
        self.sources = list(sources or [])

    def add_source(self, source: IdeaSourceAdapter) -> None:
        self.sources.append(source)

    def collect(self) -> list[ContentIdea]:
        ideas: list[ContentIdea] = []
        for source in self.sources:
            ideas.extend(source.collect())
        return ideas

    def collect_and_store(self) -> list[ContentIdea]:
        ideas = self.collect()
        existing = self.load_ideas()
        by_id = {i.id: i for i in existing}
        for idea in ideas:
            by_id[idea.id] = idea
        merged = list(by_id.values())
        self.save_ideas(merged)
        return ideas

    def add_manual(
        self,
        title: str,
        body: str,
        tags: list[str] | None = None,
    ) -> ContentIdea:
        idea = ContentIdea(
            title=title,
            body=body,
            source=IdeaSource.MANUAL,
            tags=list(tags or []),
        )
        ideas = self.load_ideas()
        ideas.append(idea)
        self.save_ideas(ideas)
        return idea

    def load_ideas(self) -> list[ContentIdea]:
        path = self.config.ideas_path
        if not path.is_file():
            return []
        raw = json.loads(path.read_text(encoding="utf-8"))
        return [_idea_from_dict(item) for item in raw]

    def save_ideas(self, ideas: list[ContentIdea]) -> None:
        self.config.ensure_dirs()
        path = self.config.ideas_path
        path.write_text(
            json.dumps([i.to_dict() for i in ideas], indent=2),
            encoding="utf-8",
        )


def _idea_from_dict(data: dict) -> ContentIdea:
    from datetime import datetime

    return ContentIdea(
        id=data["id"],
        title=data["title"],
        body=data["body"],
        source=IdeaSource(data.get("source", "manual")),
        tags=list(data.get("tags", [])),
        created_at=datetime.fromisoformat(data["created_at"]),
        metadata=dict(data.get("metadata", {})),
    )


def default_notes_dir(config: AppConfig) -> Path:
    return config.data_dir / "notes"
