"""End-to-end orchestrator: ingest → strategize → build → schedule → queue."""

from __future__ import annotations

from desk_social.config import AppConfig
from desk_social.content.builder import ContentBuilder
from desk_social.ingestion.pipeline import IngestionPipeline, default_notes_dir
from desk_social.ingestion.sources import FileNoteSource
from desk_social.models import PostDraft
from desk_social.queue.store import QueueStore
from desk_social.scheduling.slots import ScheduleManager
from desk_social.strategy.planner import StrategyBrief, StrategyPlanner


class SocialPipeline:
    """Thin façade wiring the modules into one posting run."""

    def __init__(self, config: AppConfig | None = None) -> None:
        self.config = config or AppConfig.load()
        self.config.ensure_dirs()
        notes = default_notes_dir(self.config)
        notes.mkdir(parents=True, exist_ok=True)
        self.ingestion = IngestionPipeline(
            self.config,
            sources=[FileNoteSource(notes)],
        )
        self.planner = StrategyPlanner(self.config)
        self.builder = ContentBuilder(self.config)
        self.schedule = ScheduleManager(self.config)
        self.queue = QueueStore(self.config)

    def ingest(self) -> list:
        return self.ingestion.collect_and_store()

    def plan(self) -> StrategyBrief | None:
        ideas = self.ingestion.load_ideas()
        if not ideas:
            self.ingest()
            ideas = self.ingestion.load_ideas()
        return self.planner.plan_next(ideas)

    def prepare_and_enqueue(self) -> list[PostDraft]:
        brief = self.plan()
        if brief is None:
            return []
        drafts = self.builder.build(brief)
        drafts = self.schedule.assign_slots(drafts)
        self.queue.enqueue(drafts)
        return drafts
