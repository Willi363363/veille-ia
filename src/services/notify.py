from __future__ import annotations

from abc import ABC, abstractmethod

from src.clients.discord_client import DiscordClient


class Notifier(ABC):
    @abstractmethod
    def send(self, message: str) -> None:
        raise NotImplementedError


class DiscordNotifier(Notifier):
    def __init__(self, client: DiscordClient) -> None:
        self._client = client

    def send(self, message: str) -> None:
        self._client.send_message(message)
