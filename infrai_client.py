import os
import time
from typing import Any

import requests


class InfraiError(RuntimeError):
    def __init__(self, code: str, detail: Any, status: int):
        super().__init__(f"{code}: {detail}")
        self.code = code
        self.status = status


class InfraiClient:
    def __init__(self, base_url: str = "https://api.infrai.cc", queue: str | None = None):
        self.base_url = base_url.rstrip("/")
        self.queue = queue

    def _queue_name(self) -> str:
        queue = self.queue or os.environ.get("INFRAI_QUEUE")
        if not queue:
            raise ValueError("Set INFRAI_QUEUE or supply a queue name to InfraiClient")
        return queue

    def _request(self, path: str, payload: dict, method: str = "POST", idem: str | None = None) -> dict:
        headers = {"Authorization": f"Bearer {os.environ['INFRAI_API_KEY']}"}
        if idem:
            headers["Idempotency-Key"] = idem
        for attempt in range(4):
            response = requests.request(method, f"{self.base_url}{path}", json=payload,
                                        headers=headers, timeout=30)
            envelope = response.json()
            if not envelope.get("ok"):
                error = envelope.get("error") or {}
                if response.status_code == 429 and attempt < 3:
                    retry_after = response.headers.get("Retry-After")
                    delay = float(retry_after) if retry_after else 2 ** attempt
                    time.sleep(delay)
                    continue
                raise InfraiError(str(error.get("code", "REQUEST_REJECTED")), error, response.status_code)
            if response.status_code >= 500 and attempt < 3:
                time.sleep(2 ** attempt)
                continue
            return envelope.get("data") or {}
        raise RuntimeError("request retries exhausted")

    def publish(self, payload: dict, message_key: str) -> dict:
        return self._request("/v1/queue/publish", {"queue": self._queue_name(), "payload": payload}, idem=message_key)

    def consume(self, max_messages: int, visibility_timeout: int) -> dict:
        return self._request("/v1/queue/consume", {
            "queue": self._queue_name(),
            "max_messages": max_messages,
            "visibility_timeout": visibility_timeout,
        })

    def ack(self, message_id: str) -> dict:
        return self._request("/v1/queue/ack", {"queue": self._queue_name(), "message_id": message_id})


class _QueueNamespace:
    def __init__(self, client: InfraiClient):
        self._client = client

    def publish(self, payload: dict, message_key: str) -> dict:
        return self._client.publish(payload, message_key)

    def consume(self, max_messages: int, visibility_timeout: int) -> dict:
        return self._client.consume(max_messages, visibility_timeout)

    def ack(self, message_id: str) -> dict:
        return self._client.ack(message_id)


queue_api = _QueueNamespace(InfraiClient())
