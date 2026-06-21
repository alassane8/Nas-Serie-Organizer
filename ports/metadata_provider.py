from __future__ import annotations

from abc import ABC, abstractmethod

from domain.episode import Episode


class MetadataProvider(ABC):
    @abstractmethod
    def search_episode(self, show: str, season: int, episode: int) -> Episode | None:
        """Identifie une série + un épisode, ou renvoie None."""
        raise NotImplementedError
