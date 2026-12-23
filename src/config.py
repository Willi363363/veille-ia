from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class AppConfig:
    llm_base_url: str
    llm_api_key: str
    llm_model: str
    discord_webhook_url: str
    max_news_items: int
    request_timeout_seconds: int
    llm_timeout_seconds: int
    llm_max_tokens: int

    # Multiple runs a day: UTC schedule handled in GitHub Actions.
    cron_expression: str


DEFAULT_RSS_SOURCES: dict[str, str] = {
    "Google News Finance FR": "https://news.google.com/rss/search?q=finance+OR+macro+OR+inflation+OR+taux&hl=fr&gl=FR&ceid=FR:fr",
    "Google News Geopolitique FR": "https://news.google.com/rss/search?q=geopolitique+OR+guerre+OR+sanctions+OR+petrole&hl=fr&gl=FR&ceid=FR:fr",
    "Google News M&A EN": "https://news.google.com/rss/search?q=merger+OR+acquisition+markets&hl=en-US&gl=US&ceid=US:en",
    "Google News IA": "https://news.google.com/rss/search?q=intelligence+artificielle+entreprises&hl=fr&gl=FR&ceid=FR:fr",
    "Google News Energie": "https://news.google.com/rss/search?q=prix+energie+OR+petrole+OR+electricite&hl=fr&gl=FR&ceid=FR:fr",
    "CNBC Markets": "https://www.cnbc.com/id/100003114/device/rss/rss.html",
    "DJ Markets": "https://feeds.a.dj.com/rss/RSSMarketsMain.xml",
}

# Topics the digest follows closely: name -> keywords found in titles/summaries.
# Replace with your own watchlist (companies, sectors, competitors...).
WATCHLIST: dict[str, list[str]] = {
    "Intelligence artificielle": ["intelligence artificielle", " ia ", "openai", "anthropic", "llm"],
    "Semi-conducteurs": ["semi-conducteur", "semiconductor", "nvidia", "asml", "tsmc"],
    "Energie": ["energie", "energy", "petrole", "oil", "electricite"],
}

KEYWORD_TOPICS: list[str] = [
    "inflation",
    "interest rates",
    "taux",
    "fed",
    "ecb",
    "banque centrale",
    "geopolit",
    "war",
    "sanction",
    "m&a",
    "merger",
    "acquisition",
    "earnings",
    "results",
    "guidance",
    "tariff",
    "opec",
    "oil",
    "recession",
    "pmi",
    "gdp",
    "bce",
    "cession",
    "takeover",
]


def _env(*names: str, default: str = "") -> str:
    # GitHub Actions sets missing secrets to "", so empty values fall back too.
    for name in names:
        value = os.getenv(name, "").strip()
        if value:
            return value
    return default


def load_config() -> AppConfig:
    return AppConfig(
        llm_base_url=_env("LLM_BASE_URL", default="https://api.groq.com/openai/v1"),
        llm_api_key=_env("LLM_API_KEY"),
        llm_model=_env("LLM_MODEL", default="openai/gpt-oss-120b"),
        discord_webhook_url=os.getenv("DISCORD_WEBHOOK_URL", ""),
        max_news_items=int(_env("MAX_NEWS_ITEMS", default="20")),
        request_timeout_seconds=int(_env("REQUEST_TIMEOUT_SECONDS", default="20")),
        llm_timeout_seconds=int(_env("LLM_TIMEOUT_SECONDS", default="600")),
        llm_max_tokens=int(_env("LLM_MAX_TOKENS", default="4096")),
        cron_expression=_env("DIGEST_CRON", default="0 7,12,18 * * *"),
    )
