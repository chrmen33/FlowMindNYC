"""Compute next morning/evening posting slots."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, time, timedelta
from zoneinfo import ZoneInfo

from desk_social.config import AppConfig, ScheduleConfig
from desk_social.models import PostDraft, PostStatus


def _parse_hhmm(value: str) -> time:
    hour, minute = value.split(":")
    return time(hour=int(hour), minute=int(minute))


def next_slot(
    schedule: ScheduleConfig,
    *,
    after: datetime | None = None,
) -> datetime:
    """Return the next morning or evening slot after `after` (default: now)."""
    tz = ZoneInfo(schedule.timezone)
    now = after.astimezone(tz) if after else datetime.now(tz)
    slots = sorted(
        (_parse_hhmm(schedule.morning), _parse_hhmm(schedule.evening)),
        key=lambda t: (t.hour, t.minute),
    )
    for slot_t in slots:
        candidate = datetime.combine(now.date(), slot_t, tzinfo=tz)
        if candidate > now:
            return candidate
    # Both slots passed today → tomorrow morning
    tomorrow: date = now.date() + timedelta(days=1)
    return datetime.combine(tomorrow, slots[0], tzinfo=tz)


@dataclass(slots=True)
class ScheduleManager:
    """Attach schedule times to drafts and list due items."""

    config: AppConfig

    def assign_next_slot(self, draft: PostDraft) -> PostDraft:
        draft.scheduled_for = next_slot(self.config.schedule)
        if draft.status == PostStatus.DRAFT:
            draft.status = PostStatus.QUEUED
        return draft

    def assign_slots(self, drafts: list[PostDraft]) -> list[PostDraft]:
        return [self.assign_next_slot(d) for d in drafts]

    def due_drafts(
        self,
        drafts: list[PostDraft],
        *,
        now: datetime | None = None,
    ) -> list[PostDraft]:
        tz = ZoneInfo(self.config.schedule.timezone)
        current = now.astimezone(tz) if now else datetime.now(tz)
        due: list[PostDraft] = []
        for draft in drafts:
            if draft.status != PostStatus.QUEUED:
                continue
            if draft.scheduled_for is None:
                continue
            when = draft.scheduled_for
            if when.tzinfo is None:
                when = when.replace(tzinfo=tz)
            if when <= current:
                due.append(draft)
        return due
