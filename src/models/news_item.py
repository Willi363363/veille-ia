from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime
from typing import Any


@dataclass(slots=True)
class NewsItem:
    title: str
    summary: str
    link: str
    source: str
    published_at: datetime | None
    tags: list[str]

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)
        payload["published_at"] = (
            self.published_at.isoformat() if self.published_at else None
        )
        return payload
