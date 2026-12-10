"""
Optional example stub for a second platform.

This module is NOT auto-registered. Copy the pattern, fill in API calls,
then import it from adapters/__init__.py and add "bluesky" to enabled_platforms.
"""

from __future__ import annotations

import os

from desk_social.adapters.base import PlatformAdapter
from desk_social.models import PostDraft, PublishResult


class BlueskyAdapter(PlatformAdapter):
    """Skeleton Bluesky adapter — wire credentials before enabling."""

    name = "bluesky"
    max_chars = 300

    def publish(self, draft: PostDraft) -> PublishResult:
        err = self.validate(draft)
        if err:
            return PublishResult(ok=False, platform=self.name, error=err)

        handle = os.environ.get("BLUESKY_HANDLE")
        password = os.environ.get("BLUESKY_APP_PASSWORD")
        if not handle or not password:
            return PublishResult(
                ok=False,
                platform=self.name,
                error="Set BLUESKY_HANDLE and BLUESKY_APP_PASSWORD",
            )

        # Placeholder: integrate atproto client here.
        return PublishResult(
            ok=False,
            platform=self.name,
            error="Bluesky publish not implemented — replace this stub",
            raw={"handle": handle, "draft_id": draft.id},
        )


# Intentionally not registered:
# from desk_social.adapters.registry import register_adapter
# register_adapter(BlueskyAdapter())
