"""Concrete example adapter: prints posts to stdout (safe dry-run sink)."""

from __future__ import annotations

from desk_social.adapters.base import PlatformAdapter
from desk_social.adapters.registry import register_adapter
from desk_social.models import PostDraft, PublishResult, new_id


class ConsoleAdapter(PlatformAdapter):
    """
    Example platform adapter used until real X/LinkedIn/etc. keys exist.

    Publishing writes a clearly marked block to stdout and returns a fake
    external id so the queue/worker path can be exercised end-to-end.
    """

    name = "console"
    max_chars = 2000

    def publish(self, draft: PostDraft) -> PublishResult:
        err = self.validate(draft)
        if err:
            return PublishResult(ok=False, platform=self.name, error=err)

        external_id = new_id("console")
        print("─" * 48)
        print(f"[console] publish {draft.id} → {external_id}")
        print(draft.text)
        print("─" * 48)
        return PublishResult(
            ok=True,
            platform=self.name,
            external_id=external_id,
            url=f"console://{external_id}",
            raw={"draft_id": draft.id},
        )


register_adapter(ConsoleAdapter())
