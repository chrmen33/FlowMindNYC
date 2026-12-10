# desk-social

Python pipeline for **AI Desk Tech** social posting: ingest build/break notes, strategize, draft per platform, queue for twice-daily slots, and publish through adapters.

Default stack is **stdlib-only** (Python 3.11+): JSON persistence, argparse CLI, and a thin `http.server` API. No cloud queue required for v1.

## Architecture

```
notes / manual ideas
        │
        ▼
   ingestion  ──►  strategy  ──►  content builder  ──►  schedule
                                                              │
                                                              ▼
                                                         queue store
                                                              │
                                                              ▼
                                                          worker
                                                              │
                                              ┌───────────────┼───────────────┐
                                              ▼               ▼               ▼
                                         console*          (x)            (linkedin)
                                    *shipped example
```

| Stage | Module | Role |
| --- | --- | --- |
| Ingest | `desk_social.ingestion` | Collect ideas from files or CLI |
| Strategize | `desk_social.strategy` | Pick an idea + angle + platforms |
| Build | `desk_social.content` | Format platform-shaped drafts |
| Schedule | `desk_social.scheduling` | Assign next morning/evening slot |
| Queue | `desk_social.queue` | Persist drafts; worker publishes due items |
| Adapters | `desk_social.adapters` | Platform publish interface + registry |
| Entry | `desk_social.cli` / `api` | Thin CLI and HTTP surface |

Orchestration lives in `desk_social.pipeline.SocialPipeline`.

## Quick start

```bash
cd desk_social
pip install -e ".[dev]"

# Add an idea
desk-social add-idea --title "Broke the uploader" --body "Fixed the CORS path. Shipping tonight." --tag break --tag fix

# Or drop markdown into ~/.desk_social/notes/
desk-social ingest

# Plan → draft → enqueue for the next 09:00 / 17:00 America/New_York slot
desk-social prepare

# Inspect queue
desk-social queue

# Publish due items (console adapter prints to stdout)
desk-social tick

# Optional HTTP API
desk-social serve --port 8787
```

Data defaults to `~/.desk_social/` (`ideas.json`, `queue.json`, `notes/`). Override with `--data-dir` or `DESK_SOCIAL_DATA_DIR`.

## Twice-daily schedule

Configured in `ScheduleConfig` / `config.json`:

- Morning: `09:00`
- Evening: `17:00`
- Timezone: `America/New_York` (`DESK_SOCIAL_TZ`)

`desk-social tick` (or `POST /tick`) should be run by cron / systemd / a host scheduler around those windows. The worker only publishes drafts whose `scheduled_for` is due and status is `queued`.

Safety default: `auto_post=False`. The shipped **console** adapter always may publish (dry-run sink). Real networks require `--auto-post` or `auto_post: true` in config.

## Extending with a new platform

1. **Subclass** `PlatformAdapter` in `src/desk_social/adapters/<platform>.py`.
2. Set `name` and `max_chars`.
3. Implement `publish(self, draft) -> PublishResult`.
4. Optionally override `format_text` / `validate`.
5. Call `register_adapter(YourAdapter())` at import time.
6. Import the module from `adapters/__init__.py` (side-effect registration).
7. Add the platform name to `enabled_platforms` in config.

Skeleton:

```python
from desk_social.adapters.base import PlatformAdapter
from desk_social.adapters.registry import register_adapter
from desk_social.models import PostDraft, PublishResult

class BlueskyAdapter(PlatformAdapter):
    name = "bluesky"
    max_chars = 300

    def publish(self, draft: PostDraft) -> PublishResult:
        # call API with env-based credentials; never hardcode secrets
        return PublishResult(ok=True, platform=self.name, external_id="...")

register_adapter(BlueskyAdapter())
```

Keep credentials in environment variables (for example `BLUESKY_HANDLE`, `BLUESKY_APP_PASSWORD`). Do not commit tokens.

## CLI reference

| Command | Meaning |
| --- | --- |
| `platforms` | List registered adapters |
| `config` | Show effective config |
| `add-idea` | Store a manual idea |
| `ingest` | Pull from `notes/` |
| `prepare` | Strategy + drafts + enqueue |
| `queue` | Dump queue JSON |
| `tick [--dry-run] [--auto-post]` | Process due items |
| `serve` | HTTP API on `:8787` |

## Brand voice

Default brand: **AI Desk Tech** — *Build things. Break them. Fix them.*  
Swap copy in `BrandConfig` or `~/.desk_social/config.json`.

## Tests

```bash
pip install -e ".[dev]"
pytest
```
