"""Thin stdlib HTTP API for status and triggering pipeline steps."""

from __future__ import annotations

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any
from urllib.parse import urlparse

from desk_social import __version__
from desk_social.adapters import list_adapters
from desk_social.config import AppConfig
from desk_social.pipeline import SocialPipeline
from desk_social.queue.worker import QueueWorker


def _json_response(handler: BaseHTTPRequestHandler, status: int, payload: Any) -> None:
    body = json.dumps(payload, indent=2, default=str).encode("utf-8")
    handler.send_response(status)
    handler.send_header("Content-Type", "application/json; charset=utf-8")
    handler.send_header("Content-Length", str(len(body)))
    handler.end_headers()
    handler.wfile.write(body)


def make_handler(config: AppConfig) -> type[BaseHTTPRequestHandler]:
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, fmt: str, *args: object) -> None:
            # Quieter default logging for desk use.
            sys_stderr_write = __import__("sys").stderr.write
            sys_stderr_write("%s - %s\n" % (self.address_string(), fmt % args))

        def do_GET(self) -> None:  # noqa: N802
            path = urlparse(self.path).path
            pipeline = SocialPipeline(config)
            if path in {"/", "/health"}:
                _json_response(
                    self,
                    200,
                    {
                        "ok": True,
                        "service": "desk-social",
                        "version": __version__,
                        "platforms": list_adapters(),
                    },
                )
                return
            if path == "/config":
                _json_response(self, 200, config.to_dict())
                return
            if path == "/queue":
                drafts = pipeline.queue.load()
                _json_response(
                    self,
                    200,
                    {"count": len(drafts), "drafts": [d.to_dict() for d in drafts]},
                )
                return
            if path == "/ideas":
                ideas = pipeline.ingestion.load_ideas()
                _json_response(
                    self,
                    200,
                    {"count": len(ideas), "ideas": [i.to_dict() for i in ideas]},
                )
                return
            _json_response(self, 404, {"error": "not found", "path": path})

        def do_POST(self) -> None:  # noqa: N802
            path = urlparse(self.path).path
            pipeline = SocialPipeline(config)
            if path == "/ingest":
                ideas = pipeline.ingest()
                _json_response(
                    self,
                    200,
                    {
                        "ingested": len(ideas),
                        "ideas": [i.to_dict() for i in ideas],
                    },
                )
                return
            if path == "/prepare":
                drafts = pipeline.prepare_and_enqueue()
                _json_response(
                    self,
                    200,
                    {
                        "enqueued": len(drafts),
                        "drafts": [d.to_dict() for d in drafts],
                    },
                )
                return
            if path == "/tick":
                worker = QueueWorker(config, store=pipeline.queue)
                _json_response(self, 200, worker.tick())
                return
            _json_response(self, 404, {"error": "not found", "path": path})

    return Handler


def serve(
    host: str = "127.0.0.1",
    port: int = 8787,
    config: AppConfig | None = None,
) -> None:
    cfg = config or AppConfig.load()
    server = ThreadingHTTPServer((host, port), make_handler(cfg))
    print(f"desk-social API on http://{host}:{port}")
    print("GET /health /config /queue /ideas")
    print("POST /ingest /prepare /tick")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nshutting down")
        server.shutdown()
