from desk_social.adapters.base import PlatformAdapter
from desk_social.adapters.console import ConsoleAdapter
from desk_social.adapters.registry import get_adapter, list_adapters
from desk_social.models import PostDraft


def test_console_registered() -> None:
    assert "console" in list_adapters()
    adapter = get_adapter("console")
    assert isinstance(adapter, PlatformAdapter)
    assert adapter.name == "console"


def test_console_publish(capsys) -> None:
    draft = PostDraft(
        idea_id="idea_1",
        platform="console",
        text="Built it. Broke it. Fixed it.",
    )
    result = ConsoleAdapter().publish(draft)
    assert result.ok
    assert result.external_id
    captured = capsys.readouterr()
    assert "Built it. Broke it. Fixed it." in captured.out


def test_format_text_truncates() -> None:
    adapter = ConsoleAdapter()
    adapter.max_chars = 20
    text = adapter.format_text("x" * 50)
    assert len(text) <= 20
    assert text.endswith("…")
