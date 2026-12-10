from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from desk_social.config import AppConfig, ScheduleConfig
from desk_social.models import PostDraft, PostStatus
from desk_social.queue.store import QueueStore
from desk_social.queue.worker import QueueWorker
from desk_social.scheduling.slots import next_slot


def test_next_slot_morning_and_evening() -> None:
    schedule = ScheduleConfig(morning="09:00", evening="17:00", timezone="UTC")
    before_morning = datetime(2026, 3, 10, 8, 0, tzinfo=ZoneInfo("UTC"))
    assert next_slot(schedule, after=before_morning).hour == 9
    after_morning = datetime(2026, 3, 10, 10, 0, tzinfo=ZoneInfo("UTC"))
    assert next_slot(schedule, after=after_morning).hour == 17
    after_evening = datetime(2026, 3, 10, 18, 0, tzinfo=ZoneInfo("UTC"))
    nxt = next_slot(schedule, after=after_evening)
    assert nxt.day == 11
    assert nxt.hour == 9


def test_queue_roundtrip(tmp_path: Path) -> None:
    cfg = AppConfig(data_dir=tmp_path)
    store = QueueStore(cfg)
    draft = PostDraft(
        idea_id="idea_1",
        platform="console",
        text="hello desk",
        status=PostStatus.QUEUED,
        scheduled_for=datetime(2020, 1, 1, tzinfo=ZoneInfo("UTC")),
    )
    store.enqueue([draft])
    loaded = store.load()
    assert len(loaded) == 1
    assert loaded[0].text == "hello desk"


def test_worker_posts_due_console(tmp_path: Path) -> None:
    cfg = AppConfig(data_dir=tmp_path, auto_post=False)
    store = QueueStore(cfg)
    draft = PostDraft(
        idea_id="idea_1",
        platform="console",
        text="tick me",
        status=PostStatus.QUEUED,
        scheduled_for=datetime(2020, 1, 1, tzinfo=ZoneInfo("UTC")),
    )
    store.enqueue([draft])
    result = QueueWorker(cfg, store=store).tick()
    assert result["due"] == 1
    assert result["results"][0]["ok"] is True
    assert store.load()[0].status == PostStatus.POSTED
