"""Vercel KV wrapper using the redis Python client.

Vercel KV exposes a Redis-compatible URL via the KV_URL environment
variable. Packets are stored as JSON strings under
``triage:packet:{id}`` with a 30-day TTL.
"""
from __future__ import annotations

import json
import os
from typing import Any, Dict, Optional

KEY_PREFIX = "triage:packet:"
TTL_SECONDS = 30 * 24 * 3600


class KVStore:
    def __init__(self, url: Optional[str] = None) -> None:
        self.url = url or os.environ.get("KV_URL")
        self._client = None

    def _get_client(self):
        if self._client is None:
            if not self.url:
                raise RuntimeError("KV_URL is not set; cannot connect to Vercel KV.")
            import redis
            self._client = redis.from_url(self.url, decode_responses=True)
        return self._client

    def store_packet(self, packet_id: str, packet: Dict[str, Any]) -> None:
        client = self._get_client()
        client.set(KEY_PREFIX + packet_id, json.dumps(packet), ex=TTL_SECONDS)

    def get_packet(self, packet_id: str) -> Optional[Dict[str, Any]]:
        client = self._get_client()
        raw = client.get(KEY_PREFIX + packet_id)
        if raw is None:
            return None
        return json.loads(raw)
