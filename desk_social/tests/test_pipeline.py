from pathlib import Path

from desk_social.config import AppConfig
from desk_social.pipeline import SocialPipeline


def test_prepare_from_manual_idea(tmp_path: Path) -> None:
    cfg = AppConfig(data_dir=tmp_path, enabled_platforms=["console"])
    pipe = SocialPipeline(cfg)
    pipe.ingestion.add_manual(
        title="Desk experiment",
        body="Shipped a broken cron, then fixed the lockfile.",
        tags=["build", "fix"],
    )
    drafts = pipe.prepare_and_enqueue()
    assert len(drafts) == 1
    assert drafts[0].platform == "console"
    assert drafts[0].scheduled_for is not None
    assert "Desk experiment" in drafts[0].text
