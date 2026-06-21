from __future__ import annotations

import logging
from pathlib import Path

from domain.episode import Episode
from domain.filename import parse_episode_filename
from ports.metadata_provider import MetadataProvider
from ports.episode_storage import EpisodeStorage
from ports.episode_repository import EpisodeRepository

logger = logging.getLogger(__name__)


class OrganizerService:
    def __init__(
        self,
        provider: MetadataProvider,
        storage: EpisodeStorage,
        repository: EpisodeRepository,
    ):
        self._provider = provider
        self._storage = storage
        self._repository = repository

    def accepts(self, path: Path) -> bool:
        """Méthode publique pour que le watcher teste un fichier sans toucher aux internes."""
        return self._storage.is_video(path)

    def process_file(self, path: Path) -> Episode | None:
        if not self._storage.is_video(path):
            return None

        parsed = parse_episode_filename(path.stem)
        if parsed is None:
            logger.warning("Motif d'épisode introuvable, fichier laissé en place : %s", path.name)
            return None

        show, season, episode = parsed
        logger.info("Analyse de '%s' -> série='%s', S%02dE%02d", path.name, show, season, episode)

        ep = self._provider.search_episode(show, season, episode)
        if ep is None:
            logger.warning("Épisode non identifié, fichier laissé en place : %s", path.name)
            return None

        existing = self._repository.get(ep.key)
        if existing is not None:
            ep.created_at = existing.created_at
            ep.touch()

        self._storage.organize(path, ep.series_folder, ep.season_folder, ep.episode_basename)
        self._repository.save(ep)
        return ep

    def scan_existing(self) -> None:
        for item in self._storage.iter_episodes():
            self.process_file(item)
