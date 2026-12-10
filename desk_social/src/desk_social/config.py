"""Runtime configuration with sensible defaults for AI desk tech posting."""

from __future__ import annotations

import json
import os
from dataclasses import dataclass, field
from pathlib import Path


DEFAULT_DATA_DIR = Path(
    os.environ.get("DESK_SOCIAL_DATA_DIR", Path.home() / ".desk_social")
)


@dataclass(slots=True)
class ScheduleConfig:
    """Twice-daily posting windows (local wall-clock strings HH:MM)."""

    morning: str = "09:00"
    evening: str = "17:00"
    timezone: str = os.environ.get("DESK_SOCIAL_TZ", "America/New_York")


@dataclass(slots=True)
class BrandConfig:
    name: str = "AI Desk Tech"
    tagline: str = "Build things. Break them. Fix them."
    voice_notes: list[str] = field(
        default_factory=lambda: [
            "First-person builder voice",
            "Honest about breakage and repair",
            "Short, concrete, no corporate fluff",
        ]
    )


@dataclass(slots=True)
class AppConfig:
    data_dir: Path = field(default_factory=lambda: DEFAULT_DATA_DIR)
    brand: BrandConfig = field(default_factory=BrandConfig)
    schedule: ScheduleConfig = field(default_factory=ScheduleConfig)
    enabled_platforms: list[str] = field(default_factory=lambda: ["console"])
    auto_post: bool = False
    max_chars_default: int = 280

    @property
    def queue_path(self) -> Path:
        return self.data_dir / "queue.json"

    @property
    def ideas_path(self) -> Path:
        return self.data_dir / "ideas.json"

    def ensure_dirs(self) -> None:
        self.data_dir.mkdir(parents=True, exist_ok=True)

    def to_dict(self) -> dict:
        return {
            "data_dir": str(self.data_dir),
            "brand": {
                "name": self.brand.name,
                "tagline": self.brand.tagline,
                "voice_notes": list(self.brand.voice_notes),
            },
            "schedule": {
                "morning": self.schedule.morning,
                "evening": self.schedule.evening,
                "timezone": self.schedule.timezone,
            },
            "enabled_platforms": list(self.enabled_platforms),
            "auto_post": self.auto_post,
            "max_chars_default": self.max_chars_default,
        }

    @classmethod
    def load(cls, path: Path | None = None) -> "AppConfig":
        cfg = cls()
        config_path = path or Path(
            os.environ.get("DESK_SOCIAL_CONFIG", DEFAULT_DATA_DIR / "config.json")
        )
        if config_path.is_file():
            raw = json.loads(config_path.read_text(encoding="utf-8"))
            brand = raw.get("brand", {})
            schedule = raw.get("schedule", {})
            cfg = cls(
                data_dir=Path(raw.get("data_dir", DEFAULT_DATA_DIR)),
                brand=BrandConfig(
                    name=brand.get("name", cfg.brand.name),
                    tagline=brand.get("tagline", cfg.brand.tagline),
                    voice_notes=brand.get("voice_notes", cfg.brand.voice_notes),
                ),
                schedule=ScheduleConfig(
                    morning=schedule.get("morning", cfg.schedule.morning),
                    evening=schedule.get("evening", cfg.schedule.evening),
                    timezone=schedule.get("timezone", cfg.schedule.timezone),
                ),
                enabled_platforms=list(
                    raw.get("enabled_platforms", cfg.enabled_platforms)
                ),
                auto_post=bool(raw.get("auto_post", cfg.auto_post)),
                max_chars_default=int(
                    raw.get("max_chars_default", cfg.max_chars_default)
                ),
            )
        cfg.ensure_dirs()
        return cfg


def default_config() -> AppConfig:
    return AppConfig.load()
