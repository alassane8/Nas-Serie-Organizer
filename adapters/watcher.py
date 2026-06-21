from __future__ import annotations

import time
import logging
from pathlib import Path

from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

from application.organizer_service import OrganizerService

logger = logging.getLogger(__name__)

STABLE_CHECKS = 3
CHECK_INTERVAL = 5
MAX_WAIT = 3600


def _wait_until_stable(item: Path) -> bool:
    last_size = -1
    stable_count = 0
    elapsed = 0
    while elapsed < MAX_WAIT:
        if not item.exists():
            return False
        try:
            size = item.stat().st_size
        except OSError:
            return False
        if size == last_size and size > 0:
            stable_count += 1
            if stable_count >= STABLE_CHECKS:
                return True
        else:
            stable_count = 0
        last_size = size
        time.sleep(CHECK_INTERVAL)
        elapsed += CHECK_INTERVAL
    logger.warning("Délai dépassé en attendant la fin de copie : %s", item.name)
    return False


class _Handler(FileSystemEventHandler):
    def __init__(self, service: OrganizerService):
        self._service = service

    def _handle(self, raw_path: str) -> None:
        item = Path(raw_path)
        if not self._service.accepts(item):
            return
        logger.info("Nouveau fichier détecté : %s", item.name)
        if _wait_until_stable(item):
            self._service.process_file(item)
        else:
            logger.warning("Fichier ignoré (copie incomplète) : %s", item.name)

    def on_created(self, event):
        if not event.is_directory:
            self._handle(event.src_path)

    def on_moved(self, event):
        if not event.is_directory:
            self._handle(event.dest_path)


class SeriesWatcher:
    def __init__(self, series_folder: Path, service: OrganizerService):
        self._series_folder = series_folder
        self._service = service

    def run(self) -> None:
        observer = Observer()
        observer.schedule(_Handler(self._service), str(self._series_folder), recursive=True)
        observer.start()
        logger.info("En veille — surveillance de %s ...", self._series_folder)
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            observer.stop()
        observer.join()
