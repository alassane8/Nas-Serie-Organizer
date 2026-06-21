# Nas-Series-Organizer

Script Python qui **range automatiquement les épisodes de séries** déposés dans
le dossier `media/Series` du NAS, récupère leurs métadonnées via l'**API TMDB**,
et crée l'arborescence attendue par **Jellyfin** :

```
24.S03E01.FRENCH.DVDRiP.XViD-PEPiTO.avi
        │
        ▼
Series/24 Heures Chrono (2001)/Season 03/24 Heures Chrono (2001) S03E01.avi
```

C'est le pendant « séries » de **Nas-Film-Organizer**, avec la même architecture
hexagonale (`domain` / `ports` / `adapters` / `application`).

## Fonctionnement

1. Au démarrage, tous les épisodes en vrac sont traités (parcours récursif).
2. Le script se met **en veille** et surveille le dossier.
3. Chaque **nouveau fichier** est attendu (fin de copie), identifié, puis rangé.

Le nom de fichier est analysé pour extraire **série + saison + épisode**
(motifs `S03E01`, `3x01`...). TMDB fournit le nom officiel de la série, son
année de 1re diffusion, et le titre/date de l'épisode. Chaque épisode est
représenté par une dataclass `Episode` et mémorisé dans un catalogue JSON.

## Structure Jellyfin produite

- Un dossier par série : `Nom de la série (Année)`
- Un sous-dossier par saison : `Season NN` (reconnu par Jellyfin)
- Un fichier par épisode : `Nom de la série (Année) SNNENN.ext`

> Les fichiers déjà rangés (dans un `Season NN/` au bon nom) sont ignorés : on
> peut relancer le script sans risque de double traitement.

## Installation (Debian / OpenMediaVault)

```bash
apt update
apt install -y python3-requests python3-watchdog python3-dotenv
```

Configurer le `.env` (à placer à côté de `config.py`) :

```bash
cp .env.template .env
nano .env
```

Au minimum :

```
TMDB_API_KEY=ta_cle_de_32_caracteres
SERIES_FOLDER=/srv/dev-disk-by-uuid-XXXX/media/Series
```

Tester à la main :

```bash
python3 main.py
```

## Lancer en continu (systemd)

Créer `/etc/systemd/system/series-organizer.service` :

```ini
[Unit]
Description=Organiseur automatique des séries (TMDB) pour le NAS
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
WorkingDirectory=/chemin/vers/Nas-Series-Organizer
EnvironmentFile=/chemin/vers/Nas-Series-Organizer/.env
ExecStart=/usr/bin/python3 main.py
Restart=on-failure
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Puis :

```bash
systemctl daemon-reload
systemctl enable --now series-organizer
systemctl status series-organizer
journalctl -u series-organizer -f
```

> Après chaque modif du code : `systemctl restart series-organizer`.

## Configuration

| Variable        | Défaut                                          | Rôle                        |
|-----------------|-------------------------------------------------|-----------------------------|
| `TMDB_API_KEY`  | *(vide)*                                        | Clé API TMDB (obligatoire)  |
| `SERIES_FOLDER` | `/srv/dev-disk-by-uuid-XXXX/media/Series`       | Dossier des séries          |
| `TMDB_LANGUAGE` | `fr-FR`                                          | Langue des métadonnées      |
| `CATALOG_FILE`  | `<parent de SERIES_FOLDER>/series_catalog.json` | Catalogue des épisodes      |

## Limites connues

- L'identification repose sur le nom de fichier. Le 1er résultat TMDB de la série
  est retenu ; un nom trop approximatif peut mal matcher.
- Les épisodes multiples dans un seul fichier (`S01E01E02`) sont rangés sur le
  1er numéro d'épisode.
- Si la série ou le motif d'épisode n'est pas reconnu, le fichier est **laissé
  en place** (rien n'est supprimé).
