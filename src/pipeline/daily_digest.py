from __future__ import annotations

from pathlib import Path

from src.clients.discord_client import DiscordClient
from src.clients.llm_client import LLMClient
from src.clients.rss_client import RSSClient
from src.config import DEFAULT_RSS_SOURCES, load_config
from src.services.analyze import AnalyzerService
from src.services.fetch_news import NewsService
from src.services.notify import DiscordNotifier
from src.storage.history_store import HistoryStore


def run_daily_digest() -> None:
    config = load_config()

    news_service = NewsService(RSSClient(timeout_seconds=config.request_timeout_seconds))
    analyzer = AnalyzerService(
        LLMClient(
            base_url=config.llm_base_url,
            api_key=config.llm_api_key,
            timeout_seconds=config.llm_timeout_seconds,
            max_tokens=config.llm_max_tokens,
        ),
        model=config.llm_model,
    )
    notifier = DiscordNotifier(
        DiscordClient(
            webhook_url=config.discord_webhook_url,
            timeout_seconds=config.request_timeout_seconds,
        )
    )
    history_store = HistoryStore(base_dir=Path("data/history"))

    news_items = news_service.collect_relevant_news(
        rss_sources=DEFAULT_RSS_SOURCES,
        max_items=config.max_news_items,
    )

    digest = analyzer.build_digest(news_items)
    history_file = history_store.save_digest(digest, news_items)

    enriched_message = (
        f"{digest.content_markdown}\n\n"
        f"_Meta: {digest.item_count} news, {digest.source_count} sources, "
        f"historique: {history_file.name}_"
    )
    notifier.send(enriched_message)
