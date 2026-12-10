"""Worker that publishes due queued drafts through platform adapters."""

from __future__ import annotations

from datetime import datetime

from desk_social.adapters.registry import get_adapter
from desk_social.config import AppConfig
from desk_social.models import PostStatus, utc_now
from desk_social.queue.store import QueueStore
from desk_social.scheduling.slots import ScheduleManager


class QueueWorker:
    """
    Process due items once (tick) or until idle.

    Side effects go through adapters; queue status is updated in the store.
    Dedupes by draft id — re-running a tick will not re-post `posted` items.
    """

    def __init__(self, config: AppConfig, store: QueueStore | None = None) -> None:
        self.config = config
        self.store = store or QueueStore(config)
        self.schedule = ScheduleManager(config)

    def tick(self, *, now: datetime | None = None, dry_run: bool = False) -> dict:
        drafts = self.store.load()
        due = self.schedule.due_drafts(drafts, now=now)
        results: list[dict] = []

        for draft in due:
            if dry_run or (not self.config.auto_post and draft.platform != "console"):
                # Safety: non-console platforms require auto_post=True.
                if draft.platform != "console" and not self.config.auto_post:
                    results.append(
                        {
                            "draft_id": draft.id,
                            "skipped": True,
                            "reason": "auto_post disabled; approve / enable to post",
                        }
                    )
                    continue
                if dry_run:
                    results.append(
                        {
                            "draft_id": draft.id,
                            "dry_run": True,
                            "platform": draft.platform,
                            "text": draft.text,
                        }
                    )
                    continue

            draft.status = PostStatus.POSTING
            self.store.update(draft)
            try:
                adapter = get_adapter(draft.platform)
                outcome = adapter.publish(draft)
            except Exception as exc:  # noqa: BLE001 — record and continue
                draft.status = PostStatus.FAILED
                draft.error = str(exc)
                self.store.update(draft)
                results.append(
                    {
                        "draft_id": draft.id,
                        "ok": False,
                        "error": str(exc),
                    }
                )
                continue

            if outcome.ok:
                draft.status = PostStatus.POSTED
                draft.posted_at = utc_now()
                draft.external_id = outcome.external_id
                draft.error = None
            else:
                draft.status = PostStatus.FAILED
                draft.error = outcome.error or "publish failed"
            self.store.update(draft)
            results.append({"draft_id": draft.id, **outcome.to_dict()})

        return {
            "due": len(due),
            "processed": len(results),
            "results": results,
        }
