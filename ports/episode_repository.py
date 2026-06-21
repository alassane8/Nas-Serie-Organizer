from __future__ import annotations

from abc import ABC, abstractmethod

from domain.episode import Episode


class EpisodeRepository(ABC):
    @abstractmethod
    def get(self, key: str) -> Episode | None:
        """Renvoie l'épisode déjà enregistré pour cette clé, ou None."""
        raise NotImplementedError

    @abstractmethod
    def save(self, episode: Episode) -> None:
        """Enregistre (ou met à jour) un épisode dans le catalogue."""
        raise NotImplementedError
