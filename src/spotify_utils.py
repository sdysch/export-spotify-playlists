import spotipy 

SPOTIFY_MAX_LIMIT = 50


def fetch_liked_songs(sp, limit=SPOTIFY_MAX_LIMIT):
    results = sp.current_user_saved_tracks(limit=limit)
    tracks = []
    while results:
        for item in results['items']:
            track = item['track']
            tracks.append({
                'name': track['name'],
                'artist': ', '.join([a['name'] for a in track['artists']]),
                'album': track['album']['name'],
                'release_date': track['album']['release_date'],
                'id': track['id'],
                'added_at': item['added_at']
            })
        if results['next']:
            results = sp.next(results)
        else:
            results = None
    return tracks


def fetch_audio_features(sp, track_ids, limit=SPOTIFY_MAX_LIMIT):
    all_features = []
    for i in range(0, len(track_ids), limit):
        batch = track_ids[i:i+limit]
        try:
            features = sp.audio_features(batch)
            features = [f for f in features if f is not None]
            all_features.extend(features)
        except spotipy.SpotifyException as e:
            print(f'Skipping batch {i}-{i+limit}: {e}')
    return all_features

