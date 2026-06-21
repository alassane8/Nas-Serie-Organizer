from __future__ import annotations

import logging
from datetime import datetime

import requests

from domain.episode import Episode
from ports.metadata_provider import MetadataProvider

logger = logging.getLogger(__name__)

_BASE = "https://api.themoviedb.org/3"


class TmdbMetadataProvider(MetadataProvider):
    def __init__(self, api_key: str, language: str = "fr-FR", timeout: int = 15):
        self._api_key = api_key
        self._language = language
        self._timeout = timeout

    def search_episode(self, show: str, season: int, episode: int) -> Episode | None:
        if not self._api_key:
            logger.error("TMDB_API_KEY non définie : impossible d'interroger l'API.")
            return None
        if not show:
            logger.warning("Nom de série vide après nettoyage, recherche ignorée.")
            return None

        series = self._search_tv(show)
        if series is None:
            logger.warning("Série non trouvée sur TMDB : '%s'.", show)
            return None

        series_id, series_name, series_year = series
        name, air_date = self._episode_details(series_id, season, episode)

        return Episode(
            series_id=series_id,
            series_name=series_name,
            series_year=series_year,
            season=season,
            episode=episode,
            name=name,
            air_date=air_date,
        )

    # --- appels API ---

    def _search_tv(self, show: str) -> tuple[int, str, str | None] | None:
        try:
            resp = requests.get(
                f"{_BASE}/search/tv",
                params={"api_key": self._api_key, "query": show, "language": self._language},
                timeout=self._timeout,
            )
            resp.raise_for_status()
        except requests.RequestException as exc:
            logger.error("Erreur API TMDB (search/tv) pour '%s' : %s", show, exc)
            return None

        results = resp.json().get("results", [])
        if not results:
            return None

        best = results[0]
        first_air = best.get("first_air_date") or ""
        year = first_air[:4] if len(first_air) >= 4 else None
        name = best.get("name") or best.get("original_name") or show
        return best["id"], name, year

    def _episode_details(self, series_id: int, season: int, episode: int):
        try:
            resp = requests.get(
                f"{_BASE}/tv/{series_id}/season/{season}/episode/{episode}",
                params={"api_key": self._api_key, "language": self._language},
                timeout=self._timeout,
            )
            resp.raise_for_status()
        except requests.RequestException as exc:
            logger.info("Détails épisode indisponibles (S%02dE%02d) : %s", season, episode, exc)
            return None, None

        data = resp.json()
        raw_date = data.get("air_date") or ""
        air_date = None
        if raw_date:
            try:
                air_date = datetime.strptime(raw_date, "%Y-%m-%d").date()
            except ValueError:
                pass
        return data.get("name"), air_date
