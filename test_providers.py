import os
import unittest
from unittest.mock import patch
from urllib.parse import urlparse

import providers


class ProviderAdapterTests(unittest.TestCase):
    def setUp(self):
        with providers._CACHE_LOCK:
            providers._CACHE.clear()

    def test_tmdb_read_token_uses_authorization_header_not_url(self):
        token = "test-read-token"
        with patch.dict(os.environ, {"TMDB_READ_ACCESS_TOKEN": token, "TMDB_API_KEY": "legacy-key"}), \
             patch.object(providers, "_json", return_value={"results": []}) as request:
            providers._tmdb_request("trending/all/week", {"page": 1})

        url, headers = request.call_args.args
        self.assertNotIn(token, url)
        self.assertNotIn("api_key", urlparse(url).query)
        self.assertEqual(headers["Authorization"], f"Bearer {token}")

    def test_tmdb_api_key_remains_supported_without_read_token(self):
        with patch.dict(os.environ, {"TMDB_READ_ACCESS_TOKEN": "", "TMDB_API_KEY": "legacy-key"}), \
             patch.object(providers, "_json", return_value={"results": []}) as request:
            providers._tmdb_request("trending/all/week", {"page": 1})

        url, headers = request.call_args.args
        self.assertIn("api_key=legacy-key", url)
        self.assertEqual(headers, {})

    def test_musicbrainz_maps_recording_metadata_and_cover_art(self):
        response = {
            "count": 1,
            "recordings": [{
                "id": "recording-id",
                "title": "Example Song",
                "length": 245000,
                "first-release-date": "2024-06-01",
                "artist-credit": [{"name": "Example Artist"}],
                "tags": [{"name": "pop"}],
                "releases": [{"id": "release-id"}],
            }],
        }
        with patch.object(providers, "_musicbrainz_json", return_value=response):
            result = providers._musicbrainz(1, "example")

        item = result["items"][0]
        self.assertEqual(result["source"], "MusicBrainz Recording Search")
        self.assertEqual(item["creator"], "Example Artist")
        self.assertEqual(item["genre"], "pop")
        self.assertEqual(item["duration"], "4 min")
        self.assertEqual(item["image"], "https://coverartarchive.org/release/release-id/front-250")

    def test_music_search_falls_back_to_apple_when_musicbrainz_is_unavailable(self):
        apple_result = {"items": [{"title": "Example Song"}], "source": "Apple Music Search"}
        with patch.object(providers, "_musicbrainz", side_effect=providers.ProviderError("offline")), \
             patch.object(providers, "_apple", return_value=apple_result):
            result, status = providers.discover("music", 1, "example")

        self.assertEqual(status, 200)
        self.assertEqual(result["source"], "Apple Music Search")
        self.assertIn("MusicBrainz unavailable", result["warning"])

    def test_igdb_maps_rating_platforms_and_cover(self):
        row = {
            "id": 7,
            "name": "Example Game",
            "slug": "example-game",
            "rating": 85,
            "rating_count": 20,
            "first_release_date": 1704067200,
            "cover": {"image_id": "cover-id"},
            "genres": [{"name": "Adventure"}],
            "platforms": [{"name": "PC"}],
            "game_modes": [{"name": "Single player"}],
        }
        with patch.dict(os.environ, {"IGDB_CLIENT_ID": "test-client", "IGDB_CLIENT_SECRET": "test-secret"}), \
             patch.object(providers, "_igdb_token", return_value="test-token"), \
             patch.object(providers, "_json", return_value=[row]):
            result = providers._igdb(1, "")

        item = result["items"][0]
        self.assertEqual(result["source"], "IGDB Games")
        self.assertEqual(item["rating"], 8.5)
        self.assertEqual(item["platforms"], ["PC"])
        self.assertEqual(item["game_modes"], ["Single player"])
        self.assertEqual(item["image"], "https://images.igdb.com/igdb/image/upload/t_cover_big/cover-id.jpg")

    def test_games_without_igdb_credentials_use_steam_fallback(self):
        steam_result = {"items": [], "source": "Steam Store Search"}
        with patch.object(providers, "_igdb_configured", return_value=False), \
             patch.object(providers, "_steam", return_value=steam_result):
            result, status = providers.discover("games", 1, "example")

        self.assertEqual(status, 200)
        self.assertEqual(result["source"], "Steam Store Search")
        self.assertIn("IGDB_CLIENT_ID", result["provider_note"])

    def test_open_library_maps_language_and_subjects(self):
        response = {"docs": [{
            "key": "/works/OL1W",
            "title": "Example Book",
            "author_name": ["Example Author"],
            "language": ["eng"],
            "subject": ["Fantasy", "Adventure"],
        }], "numFound": 1}
        with patch.object(providers, "_open_library_json", return_value=response):
            result = providers._books(1, "example")

        item = result["items"][0]
        self.assertEqual(item["language"], "English")
        self.assertEqual(item["subjects"], ["Fantasy", "Adventure"])


if __name__ == "__main__":
    unittest.main()
