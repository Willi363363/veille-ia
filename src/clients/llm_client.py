from __future__ import annotations

import requests


class LLMClient:
    """Client for any OpenAI-compatible chat completions API (Groq, Open WebUI...)."""

    def __init__(self, base_url: str, api_key: str, timeout_seconds: int = 20) -> None:
        self._base_url = base_url.rstrip("/")
        self._api_key = api_key
        self._timeout_seconds = timeout_seconds

    def chat_completion(self, model: str, system_prompt: str, user_prompt: str) -> str:
        if not self._api_key:
            raise ValueError("LLM_API_KEY is missing")
        if not model:
            raise ValueError("LLM_MODEL is missing")

        response = requests.post(
            f"{self._base_url}/chat/completions",
            timeout=self._timeout_seconds,
            headers={
                "Authorization": f"Bearer {self._api_key}",
                "Content-Type": "application/json",
            },
            json={
                "model": model,
                "temperature": 0.2,
                # Reasoning models (Qwen3.5) spend part of this budget thinking before
                # answering; Open WebUI may ignore "think", so leave room for both.
                "max_tokens": 8192,
                "think": False,
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
            },
        )
        if not response.ok:
            raise RuntimeError(
                f"LLM API error {response.status_code} for model '{model}': "
                f"{response.text[:500]}"
            )
        choice = response.json()["choices"][0]
        content = (choice["message"].get("content") or "").strip()
        if not content:
            raise RuntimeError(
                f"LLM returned an empty answer for model '{model}' "
                f"(finish_reason={choice.get('finish_reason')}, "
                f"message keys={sorted(choice['message'])})"
            )
        return content
