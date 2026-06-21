from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime

from domain.filename import sanitize_name


@dataclass
class Episode:
    series_id: int
    series_name: str
    series_year: str | None
    season: int
    episode: int
    name: str | None = None
    air_date: date | None = None
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)

    @property
    def key(self) -> str:
        """Clé unique pour le catalogue : '1969:S03E01'."""
        return f"{self.series_id}:S{self.season:02d}E{self.episode:02d}"

    @property
    def series_folder(self) -> str:
        """Dossier de la série : '24 (2001)'."""
        year = self.series_year or "Unknown"
        return sanitize_name(f"{self.series_name} ({year})")

    @property
    def season_folder(self) -> str:
        """Dossier de saison reconnu par Jellyfin : 'Season 03'."""
        return f"Season {self.season:02d}"

    @property
    def episode_basename(self) -> str:
        """Nom de fichier (sans extension) : '24 (2001) S03E01'."""
        return sanitize_name(f"{self.series_folder} S{self.season:02d}E{self.episode:02d}")

    def touch(self) -> None:
        self.updated_at = datetime.now()
