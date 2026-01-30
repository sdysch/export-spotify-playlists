# spotify_export.py
import yaml
import spotipy
from spotipy.oauth2 import SpotifyOAuth
import pandas as pd
from pathlib import Path

# -------------------------------
# CONFIG
# -------------------------------
SPOTIFY_CREDS_FILE = 'credentials.yml'
OUTPUT_CSV_DIR = 'data/playlists'

# -------------------------------
# UTILITIES
# -------------------------------
def load_secrets(file_path):
    with open(file_path, 'r') as f:
        return yaml.safe_load(f)

def fetch_all_playlists(sp):
    playlists = []
    results = sp.current_user_playlists(limit=50)
    while results:
        playlists.extend(results['items'])
        if results['next']:
            results = sp.next(results)
        else:
            results = None
    return playlists

def fetch_playlist_tracks(sp, playlist_id):
    results = sp.playlist_items(playlist_id, limit=100)
    tracks = []
    while results:
        for item in results['items']:
            track = item['track']
            if track is None:
                continue
            tracks.append({
                'id': track['id'],
                'name': track['name'],
                'artist': track['artists'][0]['name'],
                'album': track['album']['name'],
                'duration_ms': track['duration_ms']
            })
        if results['next']:
            results = sp.next(results)
        else:
            results = None
    return tracks

def save_csv(df, filename):
    Path(OUTPUT_CSV_DIR).mkdir(parents=True, exist_ok=True)
    df.to_csv(Path(OUTPUT_CSV_DIR) / filename, index=False)

# -------------------------------
# MAIN
# -------------------------------
def main():
    creds = load_secrets(SPOTIFY_CREDS_FILE)['spotify']
    
    sp = spotipy.Spotify(
        auth_manager=SpotifyOAuth(
            client_id=creds['client_id'],
            client_secret=creds['client_secret'],
            redirect_uri=creds['redirect_uri'],
            scope='playlist-read-private playlist-read-collaborative'
        )
    )

    print('Fetching playlists...')
    playlists = fetch_all_playlists(sp)

    for pl in playlists:
        playlist_name = pl['name'].replace('/', '-')  # sanitize filename
        print(f'Exporting playlist: {playlist_name}')
        tracks = fetch_playlist_tracks(sp, pl['id'])
        if not tracks:
            print('  No tracks found, skipping.')
            continue

        df = pd.DataFrame(tracks)
        save_csv(df, f'{playlist_name}.csv')

    print('All playlists exported!')

if __name__ == '__main__':
    main()
