from __future__ import annotations

import shutil
import logging
from pathlib import Path
from typing import Iterator

from ports.episode_storage import EpisodeStorage

logger = logging.getLogger(__name__)


class FileSystemStorage(EpisodeStorage):
    def __init__(self, series_folder: Path, video_extensions: frozenset[str]):
        self._series_folder = series_folder
        self._video_extensions = video_extensions

    def is_video(self, path: Path) -> bool:
        return path.is_file() and path.suffix.lower() in self._video_extensions

    def iter_episodes(self) -> Iterator[Path]:
        """Parcourt récursivement le dossier Series pour trouver les vidéos en vrac.

        Un fichier déjà rangé (déjà dans un dossier « Season NN » au bon nom) est
        ignoré pour éviter de le retraiter sans cesse.
        """
        if not self._series_folder.exists():
            logger.error("Dossier des séries introuvable : %s", self._series_folder)
            return
        for path in self._series_folder.rglob("*"):
            if self.is_video(path) and not self._already_sorted(path):
                yield path

    def _already_sorted(self, path: Path) -> bool:
        """Vrai si le fichier semble déjà rangé par nos soins.

        Heuristique : il est dans un dossier « Season NN » et son nom commence
        déjà par le nom du dossier série parent (donc déjà renommé). On évite
        ainsi de retraiter en boucle ce qui est en place.
        """
        parent = path.parent
        series_dir = parent.parent
        return (
            parent.name.lower().startswith("season ")
            and path.stem.startswith(series_dir.name)
        )

    def organize(self, source: Path, series_folder: str, season_folder: str, basename: str) -> Path:
        target_dir = self._series_folder / series_folder / season_folder
        target_dir.mkdir(parents=True, exist_ok=True)

        target = target_dir / f"{basename}{source.suffix.lower()}"
        target = self._unique_destination(target)

        shutil.move(str(source), str(target))
        logger.info("Déplacé : %s -> %s", source.name, target)
        return target

    @staticmethod
    def _unique_destination(target: Path) -> Path:
        if not target.exists():
            return target
        stem, suffix, parent = target.stem, target.suffix, target.parent
        counter = 1
        while True:
            candidate = parent / f"{stem} ({counter}){suffix}"
            if not candidate.exists():
                return candidate
            counter += 1
