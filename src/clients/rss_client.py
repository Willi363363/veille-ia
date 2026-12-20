from __future__ import annotations

from datetime import datetime
from time import struct_time

import feedparser

from src.models.news_item import NewsItem


class RSSClient:
    def __init__(self, timeout_seconds: int = 20) -> None:
        self._timeout_seconds = timeout_seconds

    def fetch(self, source_name: str, url: str) -> list[NewsItem]:
        parsed = feedparser.parse(url, request_headers={"User-Agent": "my-aladdin/1.0"})
        items: list[NewsItem] = []

        for entry in parsed.entries:
            published = self._parse_date(
                getattr(entry, "published_parsed", None)
                or getattr(entry, "updated_parsed", None)
            )

            title = getattr(entry, "title", "").strip()
            summary = getattr(entry, "summary", "").strip()
            link = getattr(entry, "link", "").strip()

            if not title or not link:
                continue

            tags = [tag.term for tag in getattr(entry, "tags", []) if getattr(tag, "term", None)]

            items.append(
                NewsItem(
                    title=title,
                    summary=summary,
                    link=link,
                    source=source_name,
                    published_at=published,
                    tags=tags,
                )
            )

        return items

    @staticmethod
    def _parse_date(raw_date: struct_time | None) -> datetime | None:
        if raw_date is None:
            return None
        return datetime(*raw_date[:6])
