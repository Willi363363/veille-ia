from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Any


@dataclass(slots=True)
class Digest:
    generated_at: datetime
    content_markdown: str
    source_count: int
    item_count: int

    def to_dict(self) -> dict[str, Any]:
        return {
            "generated_at": self.generated_at.isoformat(),
            "content_markdown": self.content_markdown,
            "source_count": self.source_count,
            "item_count": self.item_count,
        }
