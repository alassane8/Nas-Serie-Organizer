from __future__ import annotations

from abc import ABC, abstractmethod
from pathlib import Path
from typing import Iterator


class EpisodeStorage(ABC):
    @abstractmethod
    def is_video(self, path: Path) -> bool:
        raise NotImplementedError

    @abstractmethod
    def iter_episodes(self) -> Iterator[Path]:
        """Itère sur les fichiers vidéo en vrac (racine + sous-dossiers non rangés)."""
        raise NotImplementedError

    @abstractmethod
    def organize(self, source: Path, series_folder: str, season_folder: str, basename: str) -> Path:
        """Crée <série>/<saison>/ et y déplace le fichier renommé. Renvoie la cible."""
        raise NotImplementedError
