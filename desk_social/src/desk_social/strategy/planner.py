"""Lightweight strategist that picks ideas and shapes posting intent."""

from __future__ import annotations

from dataclasses import dataclass

from desk_social.config import AppConfig, BrandConfig
from desk_social.models import ContentIdea


@dataclass(slots=True)
class StrategyBrief:
    """What to draft for the next slot."""

    idea: ContentIdea
    platforms: list[str]
    angle: str
    hook: str
    cta: str


class StrategyPlanner:
    """
    Deterministic first-cut strategist for the build/break/fix brand.

    Replace or wrap this with an LLM later; keep the brief shape stable.
    """

    def __init__(self, config: AppConfig) -> None:
        self.config = config
        self.brand: BrandConfig = config.brand

    def plan_next(
        self,
        ideas: list[ContentIdea],
        platforms: list[str] | None = None,
    ) -> StrategyBrief | None:
        if not ideas:
            return None
        # Prefer freshest unused-looking idea (simple: last created).
        idea = sorted(ideas, key=lambda i: i.created_at, reverse=True)[0]
        targets = platforms or list(self.config.enabled_platforms)
        angle = self._angle_for(idea)
        hook = f"{self.brand.name}: {idea.title}"
        cta = "Follow the desk while it breaks in public."
        return StrategyBrief(
            idea=idea,
            platforms=targets,
            angle=angle,
            hook=hook,
            cta=cta,
        )

    def _angle_for(self, idea: ContentIdea) -> str:
        tags = {t.lower() for t in idea.tags}
        body_l = idea.body.lower()
        if "build" in tags or "build" in body_l:
            return "show the build in progress"
        if "break" in body_l or "broke" in body_l or "fail" in body_l:
            return "own the breakage honestly"
        if "fix" in body_l or "repair" in body_l:
            return "celebrate the fix with receipts"
        return "share a desk-side experiment"
