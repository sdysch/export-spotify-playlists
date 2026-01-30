# local_match_all_formats.py
import pandas as pd
from pathlib import Path
from rapidfuzz import fuzz
import mutagen
import unicodedata
import re
import os

# -------------------------------
# CONFIG
# -------------------------------
LOCAL_MUSIC_ROOT = '~/Music'
SPOTIFY_CSV_DIR = 'data/playlists'
OUTPUT_M3U_DIR = 'data/m3u'
MATCH_THRESHOLD = 80  # fuzzy match threshold
AUDIO_EXTENSIONS = ['.mp3', '.flac', '.m4a', '.aac', '.ogg', '.wav']  # supported audio types

# -------------------------------
# UTILITIES
# -------------------------------
def normalize_string(s):
    """Lowercase, remove accents and non-alphanumeric for matching."""
    s = s.lower()
    s = unicodedata.normalize('NFKD', s).encode('ASCII', 'ignore').decode()
    s = re.sub(r'[^a-z0-9 ]', '', s)
    s = re.sub(r'\s+', ' ', s).strip()
    return s

# -------------------------------
# LOCAL MUSIC INDEXING
# -------------------------------
def build_local_library(root_dir):
    library = []
    root_dir = os.path.expanduser(root_dir)
    for path in Path(root_dir).rglob('*'):
        if path.suffix.lower() not in AUDIO_EXTENSIONS:
            continue
        try:
            audio = mutagen.File(path, easy=True)
            if audio:
                title = audio.get('title', [path.stem])[0]
                artist = audio.get('artist', [path.parent.parent.name])[0]  # fallback artist
            else:
                title = path.stem
                artist = path.parent.parent.name if path.parent.parent.is_dir() else 'Unknown'

            library.append({
                'title': normalize_string(str(title)),
                'artist': normalize_string(str(artist)),
                'path': str(path)
            })
        except Exception:
            continue
    return library

# -------------------------------
# MATCHING
# -------------------------------
def find_local_track(track_name, artist_name, library):
    track_name_norm = normalize_string(track_name)
    artist_name_norm = normalize_string(artist_name)
    best_match = None
    best_score = 0
    for song in library:
        score = (fuzz.ratio(track_name_norm, song['title']) +
                 fuzz.ratio(artist_name_norm, song['artist'])) / 2
        if score > best_score:
            best_score = score
            best_match = song
    return best_match if best_score >= MATCH_THRESHOLD else None

# -------------------------------
# EXPORT
# -------------------------------
def save_m3u(tracks, filename):
    Path(OUTPUT_M3U_DIR).mkdir(parents=True, exist_ok=True)
    with open(Path(OUTPUT_M3U_DIR) / filename, 'w', encoding='utf-8') as f:
        for t in tracks:
            f.write(t['path'] + '\n')

# -------------------------------
# MAIN
# -------------------------------
def main():
    print(f'Indexing all audio files under {LOCAL_MUSIC_ROOT} ...')
    library = build_local_library(LOCAL_MUSIC_ROOT)
    print(f'Indexed {len(library)} local tracks.')

    spotify_csv_files = list(Path(SPOTIFY_CSV_DIR).glob('*.csv'))
    print(f'Found {len(spotify_csv_files)} Spotify playlists to match.')

    for csv_file in spotify_csv_files:
        playlist_name = csv_file.stem
        print(f'\nMatching playlist: {playlist_name}')

        df = pd.read_csv(csv_file)
        matched_tracks = []
        unmatched_tracks = []

        for _, row in df.iterrows():
            match = find_local_track(row['name'], row['artist'], library)
            if match:
                matched_tracks.append(match)
            else:
                unmatched_tracks.append(f"{row['name']} - {row['artist']}")

        save_m3u(matched_tracks, f'{playlist_name}.m3u')

        print(f'Matched {len(matched_tracks)}/{len(df)} tracks.')
        if unmatched_tracks:
            print('Unmatched tracks (first 10 shown):')
            for ut in unmatched_tracks[:10]:
                print('  ', ut)
            if len(unmatched_tracks) > 10:
                print(f'  ...and {len(unmatched_tracks)-10} more')

if __name__ == '__main__':
    main()

