import unittest

from build_offline_catalog import build_query, duration_in_minutes, image_metadata


class OfflineCatalogTests(unittest.TestCase):
    def test_duration_units_are_normalized_to_minutes(self):
        self.assertEqual(duration_in_minutes("245", "http://www.wikidata.org/entity/Q11574"), 4.08)
        self.assertEqual(duration_in_minutes("3.04", "http://www.wikidata.org/entity/Q7727"), 3.04)
        self.assertEqual(duration_in_minutes("1.5", "http://www.wikidata.org/entity/Q25235"), 90)

    def test_unknown_or_missing_duration_units_are_omitted(self):
        self.assertIsNone(duration_in_minutes("245", "http://www.wikidata.org/entity/Q999"))
        self.assertIsNone(duration_in_minutes("245", ""))
        self.assertIsNone(duration_in_minutes("16457", "http://www.wikidata.org/entity/Q11574", 60))

    def test_commons_image_has_a_https_url_and_credit_page(self):
        image = image_metadata(
            "movies",
            "http://commons.wikimedia.org/wiki/Special:FilePath/Example%20poster.jpg",
            {},
        )
        self.assertIn("https://commons.wikimedia.org/wiki/Special:FilePath/", image["image"])
        self.assertEqual(image["image_source"], "Wikimedia Commons")
        self.assertIn("File:Example%20poster.jpg", image["image_source_url"])

    def test_music_and_game_identifiers_provide_cover_art(self):
        music = image_metadata(
            "music",
            "",
            {"musicbrainz_release_group": "92ab3cab-3ecf-4d47-a84b-f975280033ed"},
        )
        game = image_metadata("games", "", {"steam_app_id": "340"})
        self.assertIn("coverartarchive.org/release-group/", music["image"])
        self.assertEqual(music["image_source"], "Cover Art Archive")
        self.assertIn("/steam/apps/340/header.jpg", game["image"])
        self.assertEqual(game["image_source"], "Steam")

    def test_books_without_commons_art_use_open_library_cover_lookup(self):
        image = image_metadata("books", "", {}, "The Hobbit")
        self.assertIn("/b/title/The%20Hobbit-L.jpg", image["image"])
        self.assertEqual(image["image_source"], "Open Library")
        self.assertEqual(image["image_source_url"], "https://openlibrary.org/search?q=The%20Hobbit")

    def test_queries_select_artwork_and_cover_identifiers(self):
        music_query = build_query("music", 5)
        game_query = build_query("games", 5)
        self.assertIn("?item wdt:P18 ?image", music_query)
        self.assertIn("?musicbrainz_release_group", music_query)
        self.assertIn("?steam_app_id", game_query)


if __name__ == "__main__":
    unittest.main()
