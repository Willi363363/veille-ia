from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from src.models.digest import Digest
from src.models.news_item import NewsItem


class HistoryStore:
    def __init__(self, base_dir: Path) -> None:
        self._base_dir = base_dir
        self._base_dir.mkdir(parents=True, exist_ok=True)

    def save_digest(self, digest: Digest, items: list[NewsItem]) -> Path:
        ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        target_file = self._base_dir / f"digest_{ts}.json"

        payload: dict[str, Any] = {
            "digest": digest.to_dict(),
            "news_items": [item.to_dict() for item in items],
        }

        target_file.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        return target_file
