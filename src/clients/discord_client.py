from __future__ import annotations

import requests


class DiscordClient:
    def __init__(self, webhook_url: str, timeout_seconds: int = 20) -> None:
        self._webhook_url = webhook_url
        self._timeout_seconds = timeout_seconds

    def send_message(self, content: str) -> None:
        if not self._webhook_url:
            raise ValueError("DISCORD_WEBHOOK_URL is missing")

        chunks = self._chunk(content, max_size=1900)
        for chunk in chunks:
            response = requests.post(
                self._webhook_url,
                timeout=self._timeout_seconds,
                json={"content": chunk},
            )
            response.raise_for_status()

    @staticmethod
    def _chunk(content: str, max_size: int) -> list[str]:
        if len(content) <= max_size:
            return [content]

        chunks: list[str] = []
        start = 0
        while start < len(content):
            end = min(start + max_size, len(content))
            chunks.append(content[start:end])
            start = end
        return chunks
