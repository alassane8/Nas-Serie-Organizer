from __future__ import annotations

from config import Settings
from adapters.tmdb_provider import TmdbMetadataProvider
from adapters.filesystem_storage import FileSystemStorage
from adapters.json_catalog import JsonEpisodeRepository
from application.organizer_service import OrganizerService


def build_service(settings: Settings) -> OrganizerService:
    provider = TmdbMetadataProvider(settings.tmdb_api_key, settings.tmdb_language)
    storage = FileSystemStorage(settings.series_folder, settings.video_extensions)
    repository = JsonEpisodeRepository(settings.catalog_file)
    return OrganizerService(provider, storage, repository)
