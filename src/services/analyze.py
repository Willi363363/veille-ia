from __future__ import annotations

import html
import json
import re
from datetime import datetime, timezone

from src.clients.llm_client import LLMClient
from src.config import WATCHLIST
from src.models.digest import Digest
from src.models.news_item import NewsItem


class AnalyzerService:
    def __init__(self, llm_client: LLMClient, model: str) -> None:
        self._llm_client = llm_client
        self._model = model

    def build_digest(self, items: list[NewsItem]) -> Digest:
        if not items:
            empty_msg = (
                "# Digest financier\n\n"
                "## Resume global\n"
                "- Les flux n'ont pas retourne d'actualites exploitables sur cette execution.\n"
                "- Aucun signal macro/sectoriel frais n'a pu etre consolide automatiquement.\n"
                "- Le risque principal est un angle mort informationnel temporaire.\n\n"
                "## Scenarios probables (24-72h)\n"
                "- Stabilite des hypotheses precedentes tant qu'aucun catalyseur nouveau n'est capte.\n"
                "- Reprise des mises a jour au prochain passage cron avec d'autres sources disponibles.\n\n"
                "## Suivi de la watchlist\n"
                + "".join(f"- {name}: pas de nouveau signal detecte sur cette execution.\n" for name in WATCHLIST)
                + "\n"
                "_Contenu informatif, non conseil financier personnalise._"
            )
            return Digest(
                generated_at=datetime.now(timezone.utc),
                content_markdown=empty_msg,
                source_count=0,
                item_count=0,
            )

        system_prompt = (
            "Tu es un analyste financier prudent. "
            "Tu fournis des scenarios et du contexte, jamais des ordres d'achat ou vente."
        )

        user_prompt = self._build_prompt(items)
        analysis = self._llm_client.chat_completion(
            model=self._model,
            system_prompt=system_prompt,
            user_prompt=user_prompt,
        )

        source_count = len({item.source for item in items})
        return Digest(
            generated_at=datetime.now(timezone.utc),
            content_markdown=analysis,
            source_count=source_count,
            item_count=len(items),
        )

    @staticmethod
    def _build_prompt(items: list[NewsItem]) -> str:
        # Keep the prompt small: local models run with a limited context window.
        serializable_items = [
            {
                "title": item.title,
                "summary": _clean_summary(item.summary),
                "source": item.source,
                "published_at": item.published_at.isoformat() if item.published_at else None,
            }
            for item in items
        ]

        return (
            "Tu vas produire un digest en francais, structure, concis et actionnable.\n"
            "Format strict en markdown:\n"
            "1) Resume global (5 puces max)\n"
            "2) Evenements cles (1 bloc par evenement):\n"
            "   - Faits\n"
            "   - Impact haussier probable\n"
            "   - Impact baissier probable\n"
            "   - Mise en perspective historique si possible\n"
            "3) Suivi de la watchlist:\n"
            + "".join(f"   - {name}\n" for name in WATCHLIST)
            + "4) Scenarios les plus probables a court terme (24-72h)\n"
            "5) Avertissement: ce contenu est informatif et non un conseil financier personnalise.\n\n"
            "Actualites a analyser (JSON):\n"
            f"{json.dumps(serializable_items, ensure_ascii=True)}"
        )


def _clean_summary(raw: str, max_chars: int = 300) -> str:
    text = re.sub(r"<[^>]+>", " ", raw)
    text = re.sub(r"\s+", " ", html.unescape(text)).strip()
    return text[:max_chars]
