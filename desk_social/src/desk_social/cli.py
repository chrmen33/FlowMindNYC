"""Thin CLI entrypoint for the desk social pipeline."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from desk_social import __version__
from desk_social.adapters import list_adapters
from desk_social.config import AppConfig
from desk_social.pipeline import SocialPipeline
from desk_social.queue.worker import QueueWorker


def _print_json(data: object) -> None:
    print(json.dumps(data, indent=2, default=str))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="desk-social",
        description="AI desk tech social posting pipeline",
    )
    parser.add_argument("--version", action="version", version=__version__)
    parser.add_argument(
        "--data-dir",
        type=Path,
        default=None,
        help="Override data directory (ideas + queue JSON)",
    )

    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("platforms", help="List registered platform adapters")
    sub.add_parser("config", help="Show effective configuration")

    p_add = sub.add_parser("add-idea", help="Add a manual content idea")
    p_add.add_argument("--title", required=True)
    p_add.add_argument("--body", required=True)
    p_add.add_argument("--tag", action="append", default=[])

    sub.add_parser("ingest", help="Collect ideas from notes/ sources")
    sub.add_parser(
        "prepare",
        help="Strategize + build drafts + enqueue for next slot",
    )
    sub.add_parser("queue", help="Show queued / stored drafts")

    p_tick = sub.add_parser("tick", help="Publish due queue items once")
    p_tick.add_argument(
        "--dry-run",
        action="store_true",
        help="Show what would post without calling adapters",
    )
    p_tick.add_argument(
        "--auto-post",
        action="store_true",
        help="Allow non-console adapters to publish",
    )

    p_serve = sub.add_parser("serve", help="Run the thin HTTP API")
    p_serve.add_argument("--host", default="127.0.0.1")
    p_serve.add_argument("--port", type=int, default=8787)

    return parser


def _config_from_args(args: argparse.Namespace) -> AppConfig:
    cfg = AppConfig.load()
    if args.data_dir:
        cfg.data_dir = args.data_dir
        cfg.ensure_dirs()
    if getattr(args, "auto_post", False):
        cfg.auto_post = True
    return cfg


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    config = _config_from_args(args)
    pipeline = SocialPipeline(config)

    if args.command == "platforms":
        # Import side-effect registers console adapter.
        _print_json({"platforms": list_adapters()})
        return 0

    if args.command == "config":
        _print_json(config.to_dict())
        return 0

    if args.command == "add-idea":
        idea = pipeline.ingestion.add_manual(
            title=args.title,
            body=args.body,
            tags=args.tag,
        )
        _print_json(idea.to_dict())
        return 0

    if args.command == "ingest":
        ideas = pipeline.ingest()
        _print_json({"ingested": len(ideas), "ideas": [i.to_dict() for i in ideas]})
        return 0

    if args.command == "prepare":
        drafts = pipeline.prepare_and_enqueue()
        _print_json(
            {
                "enqueued": len(drafts),
                "drafts": [d.to_dict() for d in drafts],
            }
        )
        return 0

    if args.command == "queue":
        drafts = pipeline.queue.load()
        _print_json({"count": len(drafts), "drafts": [d.to_dict() for d in drafts]})
        return 0

    if args.command == "tick":
        worker = QueueWorker(config, store=pipeline.queue)
        result = worker.tick(dry_run=args.dry_run)
        _print_json(result)
        return 0

    if args.command == "serve":
        from desk_social.api import serve

        serve(host=args.host, port=args.port, config=config)
        return 0

    parser.error(f"unknown command: {args.command}")
    return 2


if __name__ == "__main__":
    sys.exit(main())
