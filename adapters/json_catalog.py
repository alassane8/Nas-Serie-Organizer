from __future__ import annotations

import json
import logging
from pathlib import Path
from datetime import date, datetime

from domain.episode import Episode
from ports.episode_repository import EpisodeRepository

logger = logging.getLogger(__name__)


class JsonEpisodeRepository(EpisodeRepository):
    def __init__(self, catalog_file: Path):
        self._catalog_file = catalog_file
        self._catalog: dict[str, Episode] = self._load()

    def get(self, key: str) -> Episode | None:
        return self._catalog.get(key)

    def save(self, episode: Episode) -> None:
        self._catalog[episode.key] = episode
        self._flush()

    # --- persistance ---

    def _load(self) -> dict[str, Episode]:
        if not self._catalog_file.exists():
            return {}
        try:
            raw = json.loads(self._catalog_file.read_text(encoding="utf-8"))
            return {k: self._from_dict(v) for k, v in raw.items()}
        except (json.JSONDecodeError, KeyError, ValueError) as exc:
            logger.warning("Catalogue illisible (%s), on repart à vide.", exc)
            return {}

    def _flush(self) -> None:
        try:
            self._catalog_file.parent.mkdir(parents=True, exist_ok=True)
            data = {k: self._to_dict(v) for k, v in self._catalog.items()}
            self._catalog_file.write_text(
                json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8"
            )
        except OSError as exc:
            logger.error("Impossible d'écrire le catalogue : %s", exc)

    # --- mapping Episode <-> dict ---

    @staticmethod
    def _to_dict(ep: Episode) -> dict:
        return {
            "series_id": ep.series_id,
            "series_name": ep.series_name,
            "series_year": ep.series_year,
            "season": ep.season,
            "episode": ep.episode,
            "name": ep.name,
            "air_date": ep.air_date.isoformat() if ep.air_date else None,
            "created_at": ep.created_at.isoformat(),
            "updated_at": ep.updated_at.isoformat(),
        }

    @staticmethod
    def _from_dict(d: dict) -> Episode:
        return Episode(
            series_id=d["series_id"],
            series_name=d["series_name"],
            series_year=d.get("series_year"),
            season=d["season"],
            episode=d["episode"],
            name=d.get("name"),
            air_date=date.fromisoformat(d["air_date"]) if d.get("air_date") else None,
            created_at=datetime.fromisoformat(d["created_at"]),
            updated_at=datetime.fromisoformat(d["updated_at"]),
        )
