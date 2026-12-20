from __future__ import annotations

from src.clients.rss_client import RSSClient
from src.config import KEYWORD_TOPICS, WATCHLIST
from src.models.news_item import NewsItem


class NewsService:
    def __init__(self, rss_client: RSSClient) -> None:
        self._rss_client = rss_client

    def collect_relevant_news(
        self,
        rss_sources: dict[str, str],
        max_items: int,
    ) -> list[NewsItem]:
        all_items: list[NewsItem] = []
        for source_name, url in rss_sources.items():
            try:
                all_items.extend(self._rss_client.fetch(source_name, url))
            except Exception:
                # Ignore one-source failures so the pipeline still produces a digest.
                continue

        deduped: dict[str, NewsItem] = {}
        for item in all_items:
            key = item.link.strip().lower() or item.title.strip().lower()
            deduped[key] = item

        ranked_items = sorted(
            deduped.values(),
            key=lambda item: (self._relevance_score(item), item.published_at or 0),
            reverse=True,
        )

        relevant = [item for item in ranked_items if self._relevance_score(item) > 0]

        # Fallback: if filtering is too strict, complete with latest market news.
        min_items = min(max_items, 12)
        if len(relevant) < min_items:
            selected_links = {item.link for item in relevant}
            for item in ranked_items:
                if item.link in selected_links:
                    continue
                relevant.append(item)
                selected_links.add(item.link)
                if len(relevant) >= min_items:
                    break

        return relevant[:max_items]

    def _relevance_score(self, item: NewsItem) -> int:
        content = f"{item.title}\n{item.summary}".lower()
        tags = " ".join(item.tags).lower()

        score = 0

        for keyword in KEYWORD_TOPICS:
            if keyword in content or keyword in tags:
                score += 2

        for _, aliases in WATCHLIST.items():
            if any(alias in content for alias in aliases):
                score += 3

        if "market" in content or "bourse" in content:
            score += 1

        return score
