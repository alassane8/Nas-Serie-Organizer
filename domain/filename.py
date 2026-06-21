from __future__ import annotations

import re

_JUNK_PATTERN = re.compile(
    r"\b("
    r"2160p|1080p|720p|480p|4k|uhd|"
    r"bluray|blu-ray|brrip|bdrip|dvdrip|webrip|web-?dl|hdrip|hdtv|remux|"
    r"x264|x265|h\.?264|h\.?265|hevc|xvid|divx|"
    r"aac|ac3|dts|"
    r"multi|truefrench|french|vostfr|vostf|vf|vff|vof|vo|subfrench|english|pepito"
    r")\b",
    re.IGNORECASE,
)

_EPISODE_PATTERNS = (
    re.compile(r"[Ss](\d{1,2})[ ._-]?[Ee](\d{1,2})"),
    re.compile(r"\b(\d{1,2})x(\d{2})\b"),
)

_STANDALONE_NUMBER = re.compile(r"(?<![A-Za-z0-9])(\d{1,4})(?![A-Za-z0-9])")


def _clean(text: str) -> str:
    text = re.sub(r"[._]", " ", text)
    text = re.sub(r"[\[\](){}]", " ", text)
    text = _JUNK_PATTERN.sub(" ", text)
    return re.sub(r"\s+", " ", text).strip()


def _looks_like_year(n: int) -> bool:
    return 1900 <= n <= 2099


def parse_episode_filename(stem: str) -> tuple[str, int, int] | None:
    """
    Extrait (nom de série, saison, épisode). Renvoie None si rien d'exploitable.

    Exemples :
      '24.S03E01.FRENCH.DVDRiP.XViD-PEPiTO' -> ('24', 3, 1)
      'Breaking.Bad.S05E14.1080p'           -> ('Breaking Bad', 5, 14)
      'Yu-Gi-Oh! Zexal - 61'                -> ('Yu-Gi-Oh! Zexal', 1, 61)
      "Yu-Gi-Oh 5D's 32 vostfr"             -> ("Yu-Gi-Oh 5D's", 1, 32)
    """
    text = re.sub(r"[._]", " ", stem)

    for pattern in _EPISODE_PATTERNS:
        match = pattern.search(text)
        if match:
            season = int(match.group(1))
            episode = int(match.group(2))
            show = _clean(text[: match.start()]).strip(" -_")
            if show:
                return show, season, episode

    cleaned = _clean(text)
    candidates = [
        m for m in _STANDALONE_NUMBER.finditer(cleaned)
        if not _looks_like_year(int(m.group(1)))
    ]
    if candidates:
        last = candidates[-1]
        episode = int(last.group(1))
        show = cleaned[: last.start()].strip(" -_")
        if show:
            return show, 1, episode

    return None


def sanitize_name(name: str) -> str:
    """Retire les caractères interdits pour un nom de dossier/fichier."""
    cleaned = re.sub(r'[<>:"/\\|?*\x00]', "", name)
    return re.sub(r"\s+", " ", cleaned).strip()