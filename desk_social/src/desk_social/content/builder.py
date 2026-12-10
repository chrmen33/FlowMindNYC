"""Draft generator that formats briefs per platform limits."""

from __future__ import annotations

from desk_social.adapters.base import PlatformAdapter
from desk_social.adapters.registry import get_adapter
from desk_social.config import AppConfig
from desk_social.models import PostDraft, PostStatus
from desk_social.strategy.planner import StrategyBrief


class ContentBuilder:
    """Build one PostDraft per target platform from a StrategyBrief."""

    def __init__(self, config: AppConfig) -> None:
        self.config = config

    def build(self, brief: StrategyBrief) -> list[PostDraft]:
        drafts: list[PostDraft] = []
        for platform in brief.platforms:
            adapter = get_adapter(platform)
            text = self._compose(brief, adapter)
            drafts.append(
                PostDraft(
                    idea_id=brief.idea.id,
                    platform=adapter.name,
                    text=text,
                    status=PostStatus.DRAFT,
                    metadata={
                        "angle": brief.angle,
                        "hook": brief.hook,
                        "cta": brief.cta,
                    },
                )
            )
        return drafts

    def _compose(self, brief: StrategyBrief, adapter: PlatformAdapter) -> str:
        brand = self.config.brand
        parts = [
            brief.hook,
            "",
            brief.idea.body.strip(),
            "",
            f"Angle: {brief.angle}",
            brand.tagline,
            brief.cta,
        ]
        text = "\n".join(parts).strip()
        return adapter.format_text(text)
