import requests
from functools import lru_cache
import urllib.parse
# from fuzzywuzzy import fuzz - Removed to reduce dependencies

class DeezerClient:
    BASE_URL = "https://api.deezer.com"

    @staticmethod
    @lru_cache(maxsize=100)
    def get_album(artist_name, album_title):
        """
        Searches for an album on Deezer.
        Returns dict with {id, link, cover} if found, else None.
        """
        try:
            # Clean up query
            query = f'artist:"{artist_name}" album:"{album_title}"'
            encoded_query = urllib.parse.quote(query)
            
            url = f"{DeezerClient.BASE_URL}/search/album?q={encoded_query}&limit=1"
            response = requests.get(url, timeout=2) # Fast timeout
            
            if response.status_code == 200:
                data = response.json()
                if data.get('data'):
                    result = data['data'][0]
                    
                    # Safety Check: Verify artist name matches reasonably well
                    # (Deezer search is usually good with "artist:" filter but double check)
                    found_artist = result.get('artist', {}).get('name', '').lower()
                    if artist_name.lower() in found_artist or found_artist in artist_name.lower():
                         return {
                             "id": result['id'],
                             "link": result['link'],
                             "cover": result.get('cover_medium')
                         }
            return None
        except Exception as e:
            print(f"Deezer API Error: {e}")
            return None
