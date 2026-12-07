"""Small, typed-enough REST client for the reminder example."""
from __future__ import annotations

import os
import time
from typing import Any

import requests


class InfraiError(RuntimeError):
    def __init__(self, code: str, detail: dict[str, Any], status: int):
        super().__init__(f"{code}: {detail}")
        self.code = code
        self.status = status
        self.detail = detail


class Infrai:
    def __init__(self, key: str | None = None, base_url: str = "https://api.infrai.cc"):
        self.key = key or os.environ["INFRAI_API_KEY"]
        self.base_url = base_url.rstrip("/")

    def request(self, method: str, path: str, body: dict[str, Any] | None = None) -> dict[str, Any]:
        headers = {"Authorization": f"Bearer {self.key}", "Content-Type": "application/json"}
        for attempt in range(4):
            response = requests.request(method=method, url=f"{self.base_url}{path}", json=body, headers=headers, timeout=30)
            envelope = response.json()
            if not envelope.get("ok"):
                error = envelope.get("error") or {}
                if response.status_code == 429 and attempt < 3:
                    retry_after = float(response.headers.get("Retry-After", 2**attempt))
                    time.sleep(retry_after)
                    continue
                raise InfraiError(str(error.get("code") or "request rejected"), error, response.status_code)
            if response.status_code >= 500 and attempt < 3:
                time.sleep(2**attempt)
                continue
            return envelope.get("data") or {}
        raise RuntimeError("request attempts exhausted")

    def create_queue(self, name: str, dead_letter_queue: str | None = None, max_retries: int | None = None) -> dict[str, Any]:
        body: dict[str, Any] = {"name": name}
        if dead_letter_queue is not None:
            body["dead_letter_queue"] = dead_letter_queue
        if max_retries is not None:
            body["max_retries"] = max_retries
        return self.request("POST", "/v1/queue/create", body)

    def publish(self, queue: str, payload: dict[str, Any]) -> dict[str, Any]:
        return self.request("POST", "/v1/queue/publish", {"queue": queue, "payload": payload})

    def create_cron(self, cron_expr: str, task: str) -> dict[str, Any]:
        return self.request("POST", "/v1/cron/create", {"cron_expr": cron_expr, "task": task})
