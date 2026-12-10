"""Generic platform adapter interface."""

from __future__ import annotations

from abc import ABC, abstractmethod

from desk_social.models import PostDraft, PublishResult


class PlatformAdapter(ABC):
    """
    Contract every social platform must implement.

    Extend this class, implement `publish` / `format_text`, then call
    `register_adapter` (usually at module import time).
    """

    name: str = "base"
    max_chars: int = 280

    def format_text(self, text: str) -> str:
        """Clamp / reshape copy for this platform's limits."""
        cleaned = text.strip()
        if len(cleaned) <= self.max_chars:
            return cleaned
        cut = max(0, self.max_chars - 1)
        return cleaned[:cut].rstrip() + "…"

    def validate(self, draft: PostDraft) -> str | None:
        """Return an error string if the draft cannot be posted."""
        if draft.platform != self.name:
            return f"draft platform {draft.platform!r} != adapter {self.name!r}"
        if not draft.text.strip():
            return "draft text is empty"
        if len(draft.text) > self.max_chars:
            return f"text exceeds {self.max_chars} characters"
        return None

    @abstractmethod
    def publish(self, draft: PostDraft) -> PublishResult:
        """Send the draft to the remote platform (or a dry-run sink)."""
        raise NotImplementedError
