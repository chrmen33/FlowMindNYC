"""Idea sources that feed the strategist / content builder."""

from __future__ import annotations

from abc import ABC, abstractmethod
from pathlib import Path

from desk_social.models import ContentIdea, IdeaSource


class IdeaSourceAdapter(ABC):
    """Pluggable source of raw content ideas."""

    name: str = "base"

    @abstractmethod
    def collect(self) -> list[ContentIdea]:
        raise NotImplementedError


class ManualSource(IdeaSourceAdapter):
    """In-memory / CLI-supplied ideas."""

    name = "manual"

    def __init__(self, ideas: list[ContentIdea] | None = None) -> None:
        self._ideas = list(ideas or [])

    def add(self, title: str, body: str, tags: list[str] | None = None) -> ContentIdea:
        idea = ContentIdea(
            title=title,
            body=body,
            source=IdeaSource.MANUAL,
            tags=list(tags or []),
        )
        self._ideas.append(idea)
        return idea

    def collect(self) -> list[ContentIdea]:
        return list(self._ideas)


class FileNoteSource(IdeaSourceAdapter):
    """
    Read markdown / text notes from a directory.

    Each file becomes one idea: first line = title, rest = body.
    Filenames containing 'build' are tagged as build logs.
    """

    name = "file_notes"

    def __init__(self, root: Path) -> None:
        self.root = Path(root)

    def collect(self) -> list[ContentIdea]:
        if not self.root.exists():
            return []
        ideas: list[ContentIdea] = []
        for path in sorted(self.root.rglob("*")):
            if not path.is_file() or path.suffix.lower() not in {
                ".md",
                ".txt",
                ".markdown",
            }:
                continue
            text = path.read_text(encoding="utf-8").strip()
            if not text:
                continue
            lines = text.splitlines()
            title = lines[0].lstrip("# ").strip() or path.stem
            body = "\n".join(lines[1:]).strip() or text
            is_build = "build" in path.stem.lower()
            ideas.append(
                ContentIdea(
                    title=title,
                    body=body,
                    source=IdeaSource.BUILD_LOG if is_build else IdeaSource.NOTE,
                    tags=["build"] if is_build else ["note"],
                    metadata={"path": str(path)},
                )
            )
        return ideas
