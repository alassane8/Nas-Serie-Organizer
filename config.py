from __future__ import annotations

import os
from pathlib import Path
from dataclasses import dataclass

try:
    from dotenv import load_dotenv
    load_dotenv(Path(__file__).with_name(".env"))
except ImportError:
    pass

VIDEO_EXTENSIONS = frozenset({
    ".mkv", ".mp4", ".avi", ".mov", ".m4v", ".wmv",
    ".flv", ".ts", ".webm", ".mpg", ".mpeg", ".m2ts",
})


@dataclass(frozen=True)
class Settings:
    series_folder: Path
    tmdb_api_key: str
    tmdb_language: str
    catalog_file: Path
    video_extensions: frozenset[str]

    @classmethod
    def from_env(cls) -> "Settings":
        series_folder = Path(
            os.environ.get("SERIES_FOLDER", "/srv/dev-disk-by-uuid-XXXX/media/Series")
        )
        catalog_file = Path(
            os.environ.get("CATALOG_FILE", str(series_folder.parent / "series_catalog.json"))
        )
        return cls(
            series_folder=series_folder,
            tmdb_api_key=os.environ.get("TMDB_API_KEY", ""),
            tmdb_language=os.environ.get("TMDB_LANGUAGE", "fr-FR"),
            catalog_file=catalog_file,
            video_extensions=VIDEO_EXTENSIONS,
        )
