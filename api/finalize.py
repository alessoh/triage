"""POST /api/finalize — accept a transcript, produce a packet, store it."""
from __future__ import annotations

import json
import os
import sys
import traceback
from http.server import BaseHTTPRequestHandler

# Ensure the _lib package is importable when Vercel runs this file.
_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

from _lib.kv import KVStore
from _lib.orchestrator import produce_packet


def _send_json(handler: BaseHTTPRequestHandler, status: int, body: dict) -> None:
    payload = json.dumps(body).encode("utf-8")
    handler.send_response(status)
    handler.send_header("Content-Type", "application/json")
    handler.send_header("Access-Control-Allow-Origin", "*")
    handler.send_header("Access-Control-Allow-Methods", "POST, OPTIONS")
    handler.send_header("Access-Control-Allow-Headers", "Content-Type")
    handler.send_header("Content-Length", str(len(payload)))
    handler.end_headers()
    handler.wfile.write(payload)


class handler(BaseHTTPRequestHandler):  # noqa: N801 — Vercel requires this name
    def do_OPTIONS(self) -> None:  # noqa: N802
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_POST(self) -> None:  # noqa: N802
        try:
            length = int(self.headers.get("Content-Length", "0"))
            raw = self.rfile.read(length).decode("utf-8") if length else "{}"
            data = json.loads(raw)
        except Exception:
            _send_json(self, 400, {"error": "Invalid JSON body"})
            return

        transcript = (data or {}).get("transcript", "").strip()
        if not transcript:
            _send_json(self, 400, {"error": "Missing 'transcript' in request body"})
            return

        try:
            packet = produce_packet(transcript)
        except Exception as e:
            traceback.print_exc()
            _send_json(self, 500, {"error": f"Pipeline failure: {e}"})
            return

        try:
            KVStore().store_packet(packet["packet_id"], packet)
        except Exception as e:
            # Persistence failure should not block the demo response.
            packet["persistence_warning"] = f"KV store failed: {e}"

        _send_json(self, 200, packet)
