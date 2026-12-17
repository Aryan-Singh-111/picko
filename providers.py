"""Server-side live discovery adapters. Provider secrets are read only from env/.env."""
from __future__ import annotations

import base64
import json
import os
import re
import concurrent.futures
import threading
import time
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlencode, quote
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

ROOT = Path(__file__).resolve().parent
REGION = os.environ.get("PICKO_REGION", "IN").upper()
CACHE_TTL = int(os.environ.get("PICKO_CACHE_TTL", "180"))
_CACHE: dict[str, tuple[float, dict]] = {}
_CACHE_LOCK = threading.Lock()

# Load simple KEY=value config for local use. Real deployments should set environment vars.
def load_dotenv():
    path = ROOT / ".env"
    if not path.exists():
        return
    for raw in path.read_text().splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip("\"'"))

load_dotenv()
REGION = os.environ.get("PICKO_REGION", REGION).upper()

KEYS = {
    "movies": ("TMDB_API_KEY", "TMDB API key"),
    "shorts": ("YOUTUBE_API_KEY", "YouTube Data API key"),
    "events": ("TICKETMASTER_API_KEY", "Ticketmaster Discovery API key"),
}

class ProviderError(Exception):
    pass

_MUSICBRAINZ_LOCK = threading.Lock()
_MUSICBRAINZ_LAST_REQUEST = 0.0
_OPEN_LIBRARY_LOCK = threading.Lock()
_OPEN_LIBRARY_LAST_REQUEST = 0.0
_IGDB_TOKEN_LOCK = threading.Lock()
_IGDB_TOKEN = ""
_IGDB_TOKEN_EXPIRES = 0.0

def _app_user_agent():
    contact = os.environ.get("PICKO_CONTACT_EMAIL", "").strip()
    contact_part = f" ({contact})" if contact else " (+https://picko.local)"
    return f"PICKO/1.0{contact_part}"

def _json(url: str, headers: dict | None = None, timeout: int = 15, data: bytes | None = None, method: str | None = None):
    request_headers = {"Accept": "application/json", "User-Agent": "PICKO/1.0 (+https://picko.local)"}
    request_headers.update(headers or {})
    req = Request(url, data=data, headers=request_headers, method=method)
    for attempt in range(2):
        try:
            with urlopen(req, timeout=timeout) as response:
                return json.loads(response.read().decode("utf-8"))
        except HTTPError as exc:
            if exc.code == 429 and attempt == 0:
                time.sleep(1.05)
                continue
            if exc.code == 429:
                raise ProviderError("Provider request limit reached. Try again later.") from exc
            if exc.code in (401, 403):
                raise ProviderError("Provider rejected its API key or access settings.") from exc
            raise ProviderError(f"Provider returned HTTP {exc.code}.") from exc
        except (URLError, TimeoutError, json.JSONDecodeError) as exc:
            if attempt == 0:
                time.sleep(0.25)
                continue
            raise ProviderError("Provider is temporarily unavailable.") from exc
    raise ProviderError("Provider is temporarily unavailable.")

def _rate_limited_json(url, provider, minimum_interval=1.05):
    global _MUSICBRAINZ_LAST_REQUEST, _OPEN_LIBRARY_LAST_REQUEST
    lock = _MUSICBRAINZ_LOCK if provider == "musicbrainz" else _OPEN_LIBRARY_LOCK
    with lock:
        last_request = _MUSICBRAINZ_LAST_REQUEST if provider == "musicbrainz" else _OPEN_LIBRARY_LAST_REQUEST
        delay = minimum_interval - (time.monotonic() - last_request)
        if delay > 0:
            time.sleep(delay)
        if provider == "musicbrainz":
            _MUSICBRAINZ_LAST_REQUEST = time.monotonic()
        else:
            _OPEN_LIBRARY_LAST_REQUEST = time.monotonic()
        return _json(url, {"User-Agent": _app_user_agent()})

def _musicbrainz_json(url):
    return _rate_limited_json(url, "musicbrainz")

def _open_library_json(url):
    return _rate_limited_json(url, "open_library")

def _igdb_configured():
    return bool(os.getenv("IGDB_CLIENT_ID", "").strip() and os.getenv("IGDB_CLIENT_SECRET", "").strip())

def _tmdb_configured():
    return bool(os.getenv("TMDB_READ_ACCESS_TOKEN", "").strip() or os.getenv("TMDB_API_KEY", "").strip())

def _tmdb_request(path, params):
    request_params = dict(params)
    headers = {}
    token = os.getenv("TMDB_READ_ACCESS_TOKEN", "").strip()
    key = os.getenv("TMDB_API_KEY", "").strip()
    if token:
        headers["Authorization"] = f"Bearer {token}"
    elif key:
        request_params["api_key"] = key
    return _json(f"https://api.themoviedb.org/3/{path}?" + urlencode(request_params), headers)

def _cached(key, loader, refresh=False):
    now = time.time()
    with _CACHE_LOCK:
        found = _CACHE.get(key)
        if found and not refresh and now - found[0] < CACHE_TTL:
            return found[1]
    result = loader()
    result.setdefault("updated_at", datetime.now(timezone.utc).isoformat(timespec="seconds"))
    with _CACHE_LOCK:
        _CACHE[key] = (now, result)
    return result

def _invalidate_category_cache(category):
    prefixes = {
        "movies": ("movies:", "tvmaze:", "wikipedia:"),
        "music": ("music-", "musicbrainz:"),
        "games": ("games-",),
        "shorts": ("shorts:",),
        "podcasts": ("podcast-",),
        "books": ("books:",),
        "events": ("events:",),
    }.get(category, ())
    with _CACHE_LOCK:
        for key in list(_CACHE):
            if key.startswith(prefixes):
                _CACHE.pop(key, None)

def status():
    return {
        "region": REGION,
        "providers": {
            "movies": "TVmaze/Wikipedia live · TMDB credentials enable rankings and wider coverage" if not _tmdb_configured() else "TMDB live",
            "music": "Apple Music live charts · MusicBrainz metadata search",
            "games": "IGDB live" if _igdb_configured() else "Steam live · IGDB needs Twitch developer credentials",
            "shorts": "YouTube live" if os.getenv("YOUTUBE_API_KEY") else "YouTube Shorts public feeds live · API key enables trending ranks and engagement stats",
            "podcasts": "Apple Podcasts chart feed live",
            "books": "Open Library live",
            "events": "Ticketmaster live" if os.getenv("TICKETMASTER_API_KEY") else "Live event discovery links ready · key enables listings in PICKO",
        },
    }

def _movie_data(page, query):
    if not _tmdb_configured():
        # TVmaze provides real series artwork, ratings and runtime without a key.
        # Wikipedia supplies film cover art where TVmaze has no matching show.
        seeds = ["Squid Game", "Stranger Things", "The Last of Us", "Wednesday", "The Bear", "Dune: Part Two"]
        def tvmaze_record(show):
            if not show or not show.get("name"):
                return None
            image = show.get("image") or {}
            rating = (show.get("rating") or {}).get("average")
            network = show.get("network") or show.get("webChannel") or {}
            summary = re.sub(r"<[^>]+>", " ", show.get("summary") or "")
            summary = re.sub(r"\s+", " ", summary).strip()
            return {"id": f"tvmaze:{show.get('id')}", "title": show["name"],
                "image": image.get("medium") or image.get("original") or "", "rating": rating,
                "rating_source": "TVmaze", "rating_count": None,
                "runtime": f"{show.get('averageRuntime') or show.get('runtime')} min" if (show.get("averageRuntime") or show.get("runtime")) else None,
                "duration": f"{show.get('averageRuntime') or show.get('runtime')} min" if (show.get("averageRuntime") or show.get("runtime")) else None,
                "genre": ", ".join(show.get("genres") or []) or "Series", "genres": show.get("genres") or [],
                "language": show.get("language"), "year": (show.get("premiered") or "")[:4],
                "network": network.get("name"), "description": summary,
                "provider": "TVmaze", "source_url": show.get("url", ""),
                "url": show.get("url") or "https://www.justwatch.com/" + REGION.lower() + "/search?q=" + quote(show["name"]),
                "watch_url": "https://www.justwatch.com/" + REGION.lower() + "/search?q=" + quote(show["name"])}
        def find_show(title):
            try:
                rows = _cached(f"tvmaze:{title.casefold()}", lambda: {"rows": _json("https://api.tvmaze.com/search/shows?" + urlencode({"q": title}))}).get("rows", [])
                return tvmaze_record(rows[0].get("show")) if rows else None
            except ProviderError:
                return None
        def wiki_record(title):
            try:
                result = _json("https://en.wikipedia.org/api/rest_v1/page/summary/" + quote(title.replace(" ", "_")), {"Api-User-Agent": "PICKO/1.0 (content discovery)"})
                if result.get("type") == "disambiguation":
                    return None
                description = result.get("description", "") or ""
                year = next(iter(re.findall(r"\b(?:19|20)\d{2}\b", description)), "")
                return {"id": result.get("content_urls", {}).get("desktop", {}).get("page", title),
                    "title": result.get("title", title), "image": result.get("thumbnail", {}).get("source", ""),
                    "description": result.get("extract", ""), "genre": "Film / series", "genres": [], "year": year,
                    "url": "https://www.justwatch.com/" + REGION.lower() + "/search?q=" + quote(result.get("title", title)),
                    "watch_url": "https://www.justwatch.com/" + REGION.lower() + "/search?q=" + quote(result.get("title", title))}
            except ProviderError:
                return None
        if query:
            try:
                rows = _cached(f"tvmaze:{query.casefold()}", lambda: {"rows": _json("https://api.tvmaze.com/search/shows?" + urlencode({"q": query}))}).get("rows", [])
                items = [tvmaze_record(row.get("show")) for row in rows]
                items = [item for item in items if item]
            except ProviderError:
                items = []
            if not items:
                try:
                    params = {"action": "opensearch", "search": query, "limit": 20, "offset": max(0, page-1)*20, "namespace": 0, "format": "json"}
                    found = _json("https://en.wikipedia.org/w/api.php?" + urlencode(params), {"Api-User-Agent": "PICKO/1.0 (content discovery)"})
                    titles = found[1] if len(found) > 1 else []
                except ProviderError:
                    titles = []
                with ThreadPoolExecutor(max_workers=6) as pool:
                    items = [item for item in pool.map(wiki_record, titles[:20]) if item]
            has_more = False
        else:
            titles = seeds if page == 1 else []
            with ThreadPoolExecutor(max_workers=6) as pool:
                shows = list(pool.map(find_show, titles))
                films = list(pool.map(wiki_record, [title for title, show in zip(titles, shows) if not show]))
            film_by_title = {item["title"].casefold(): item for item in films if item}
            items = [show or film_by_title.get(title.casefold()) for title, show in zip(titles, shows)]
            items = [item for item in items if item]
            has_more = False
        return {"items": items, "live": bool(items), "source": "TVmaze series catalog · Wikipedia film metadata",
                "needs_key": "TMDB_READ_ACCESS_TOKEN or TMDB_API_KEY", "key_note": "A TMDB read access token or API key enables ranked movie and series trends, wider film coverage, ratings and availability.",
                "has_more": has_more, "page": page}
    params = {"language": "en-IN", "page": page, "region": REGION}
    endpoint = "trending/all/week"
    if query:
        endpoint = "search/multi"
        params["query"] = query
        params["include_adult"] = "false"
    def load():
        body = _tmdb_request(endpoint, params)
        results = []
        for v in body.get("results", []):
            if v.get("media_type") == "person":
                continue
            title = v.get("title") or v.get("name")
            if not title:
                continue
            media = v.get("media_type") or ("movie" if v.get("title") else "tv")
            image = f"https://image.tmdb.org/t/p/w500{v['poster_path']}" if v.get("poster_path") else ""
            date = v.get("release_date") or v.get("first_air_date") or ""
            results.append({"id": f"{media}:{v['id']}", "title": title, "image": image,
                "rating": v.get("vote_average"), "rating_count": v.get("vote_count"),
                "rating_source": "TMDB", "year": date[:4], "genre": media.title(),
                "description": v.get("overview", ""), "url": f"https://www.themoviedb.org/{media}/{v['id']}",
                "popularity": v.get("popularity"), "media_type": media})
        pages = min(int(body.get("total_pages", 1)), 500)
        return {"items": results, "live": True, "source": "TMDB Trending", "page": page, "total_pages": pages, "has_more": page < pages}
    return _cached(f"movies:{REGION}:{page}:{query}", load)

def _apple(category, page, query):
    country = REGION.lower()
    if category == "music":
        source = "Apple Music Top Songs"
        if query:
            url = "https://itunes.apple.com/search?" + urlencode({"term": query, "entity": "song", "country": country, "limit": 50, "offset": (page-1)*50})
            def load():
                rows = _json(url).get("results", [])
                values = [{"id": str(r.get("trackId", "")), "title": r.get("trackName", ""), "creator": r.get("artistName", ""),
                    "image": r.get("artworkUrl100", "").replace("100x100", "600x600"), "duration": _millis(r.get("trackTimeMillis")),
                    "url": r.get("trackViewUrl", ""), "rating": r.get("averageUserRating"), "rating_count": r.get("userRatingCount"),
                    "genre": r.get("primaryGenreName", "Music"), "year": str(r.get("releaseDate", ""))[:4], "price": r.get("trackPrice")}
                    for r in rows if r.get("trackName")]
                return {"items": values, "live": True, "source": "Apple Music Search", "page": page, "has_more": len(rows) == 50}
            return _cached(f"music-search:{country}:{page}:{query}", load)
        limit = 100
        if page > 1:
            return {"items": [], "live": True, "source": source, "page": page, "has_more": False}
        url = f"https://rss.marketingtools.apple.com/api/v2/{country}/music/most-played/{limit}/songs.json"
        def load():
            rows = _json(url).get("feed", {}).get("results", [])
            values = [{"id": r.get("id"), "title": r.get("name"), "creator": r.get("artistName", ""),
                "image": r.get("artworkUrl100", "").replace("100x100", "600x600"), "duration": None, "rating": None,
                "genre": (r.get("genres") or [{}])[0].get("name", "Music"), "url": r.get("url"), "rank": i+1}
                for i, r in enumerate(rows) if r.get("name")]
            ids = [item["id"] for item in values if str(item.get("id", "")).isdigit()]
            if ids:
                try:
                    lookup = _json("https://itunes.apple.com/lookup?" + urlencode({"id": ",".join(ids), "entity": "song", "country": country}))
                    by_id = {str(row.get("trackId")): row for row in lookup.get("results", []) if row.get("trackId")}
                    for item in values:
                        track = by_id.get(str(item.get("id")), {})
                        item["duration"] = _millis(track.get("trackTimeMillis"))
                        item["rating"] = track.get("averageUserRating")
                        item["rating_count"] = track.get("userRatingCount")
                        item["genre"] = track.get("primaryGenreName") or item["genre"]
                        item["year"] = str(track.get("releaseDate", ""))[:4]
                        item["price"] = track.get("trackPrice")
                except ProviderError:
                    pass
            return {"items": values, "live": True, "source": source, "page": page, "has_more": False}
        return _cached(f"music-chart:{country}", load)
    source = "Apple Podcasts Top Shows"
    if query:
        url = "https://itunes.apple.com/search?" + urlencode({"term": query, "entity": "podcast", "country": country, "limit": 50, "offset": (page-1)*50})
        def load():
            rows = _json(url).get("results", [])
            values = [{"id": str(r.get("collectionId", "")), "title": r.get("collectionName", ""), "creator": r.get("artistName", ""),
                "image": r.get("artworkUrl600") or r.get("artworkUrl100", ""), "rating": r.get("averageUserRating"),
                "rating_count": r.get("userRatingCount"), "episodes": r.get("trackCount"), "url": r.get("collectionViewUrl", ""),
                "genre": r.get("primaryGenreName", "Podcast")}
                for r in rows if r.get("collectionName")]
            return {"items": values, "live": True, "source": "Apple Podcasts Search", "page": page, "has_more": len(rows) == 50}
        return _cached(f"podcast-search:{country}:{page}:{query}", load)
    if page > 1:
        return {"items": [], "live": True, "source": source, "page": page, "has_more": False}
    url = f"https://rss.marketingtools.apple.com/api/v2/{country}/podcasts/top/100/podcasts.json"
    def load():
        rows = _json(url).get("feed", {}).get("results", [])
        values = [{"id": r.get("id"), "title": r.get("name"), "creator": r.get("artistName", ""),
            "image": r.get("artworkUrl100", "").replace("100x100", "600x600"), "rating": None, "rating_count": None,
            "url": r.get("url"), "genre": (r.get("genres") or [{}])[0].get("name", "Podcast"), "rank": i+1}
            for i, r in enumerate(rows) if r.get("name")]
        ids = [item["id"] for item in values if str(item.get("id", "")).isdigit()]
        if ids:
            try:
                lookup = _json("https://itunes.apple.com/lookup?" + urlencode({"id": ",".join(ids), "entity": "podcast", "country": country}))
                by_id = {str(row.get("collectionId")): row for row in lookup.get("results", []) if row.get("collectionId")}
                for item in values:
                    show = by_id.get(str(item.get("id")), {})
                    item["rating"] = show.get("averageUserRating")
                    item["rating_count"] = show.get("userRatingCount")
                    item["episodes"] = show.get("trackCount")
                    item["description"] = show.get("longDescription") or show.get("description")
                    item["genre"] = show.get("primaryGenreName") or item["genre"]
            except ProviderError:
                pass
        return {"items": values, "live": True, "source": source, "page": page, "has_more": False}
    return _cached(f"podcast-chart:{country}", load)

def _millis(value):
    return f"{round(value / 60000)} min" if isinstance(value, (int, float)) else None

def _steam(page, query):
    cc = REGION.lower()
    if query:
        url = "https://store.steampowered.com/api/storesearch/?" + urlencode({"term": query, "l": "en", "cc": cc, "page": page})
        source = "Steam Store Search"
        def load():
            body = _json(url)
            rows = body.get("items", [])
            values = [{"id": str(r.get("id")), "title": r.get("name"), "image": r.get("tiny_image", ""),
                "url": f"https://store.steampowered.com/app/{r.get('id')}/", "price": (r.get("price") or {}).get("final_formatted"),
                "genre": "Game"} for r in rows if r.get("id") and r.get("name")]
            return {"items": values, "live": True, "source": source, "page": page, "has_more": len(rows) >= 10}
        return _cached(f"games-search:{cc}:{page}:{query}", load)
    if page > 1:
        return {"items": [], "live": True, "source": "Steam Top Sellers", "page": page, "has_more": False}
    url = "https://store.steampowered.com/api/featuredcategories/?" + urlencode({"cc": cc, "l": "en"})
    def load():
        body = _json(url)
        chart_names = (("top_sellers", "Top Sellers"), ("new_releases", "New Releases"), ("specials", "On Sale"), ("coming_soon", "Coming Soon"))
        values, seen = [], set()
        hardware = {"steam frame", "steam machine", "steam deck"}
        for chart, label in chart_names:
            for rank, row in enumerate(body.get(chart, {}).get("items", []), 1):
                title = row.get("name", "")
                app_id = row.get("id")
                if not app_id or not title or row.get("type") != 0 or title.casefold() in hardware or str(app_id) in seen:
                    continue
                seen.add(str(app_id))
                values.append({"id": str(app_id), "title": title, "image": row.get("large_capsule_image") or row.get("header_image", ""),
                    "url": f"https://store.steampowered.com/app/{app_id}/", "price": row.get("final_price_formatted"),
                    "genre": label, "chart": label, "rank": rank})
        def enrich_game(item):
            try:
                details = _json("https://store.steampowered.com/api/appdetails/?" + urlencode({"appids": item["id"], "cc": cc, "l": "en"})).get(item["id"], {}).get("data", {})
                genres = [value.get("description") for value in details.get("genres", []) if value.get("description")]
                tags = [value.get("description") for value in details.get("categories", []) if value.get("description")]
                item["genres"] = genres
                item["tags"] = tags
                item["platforms"] = [name.upper() for name, enabled in (details.get("platforms") or {}).items() if enabled]
                item["genre"] = ", ".join(genres[:3]) or item["genre"]
                item["description"] = details.get("short_description", "")
                item["metacritic"] = (details.get("metacritic") or {}).get("score")
                item["price"] = (details.get("price_overview") or {}).get("final_formatted") or item.get("price")
            except ProviderError:
                pass
            return item
        with ThreadPoolExecutor(max_workers=4) as pool:
            values[:12] = list(pool.map(enrich_game, values[:12]))
        return {"items": values, "live": True, "source": "Steam Store charts · top sellers, new releases and specials", "page": page, "has_more": False}
    return _cached(f"games-chart:{cc}", load)

def _igdb_token():
    global _IGDB_TOKEN, _IGDB_TOKEN_EXPIRES
    client_id = os.environ.get("IGDB_CLIENT_ID", "").strip()
    client_secret = os.environ.get("IGDB_CLIENT_SECRET", "").strip()
    if not client_id or not client_secret:
        return ""
    with _IGDB_TOKEN_LOCK:
        if _IGDB_TOKEN and time.time() < _IGDB_TOKEN_EXPIRES - 60:
            return _IGDB_TOKEN
        form = urlencode({"client_id": client_id, "client_secret": client_secret, "grant_type": "client_credentials"}).encode()
        token = _json("https://id.twitch.tv/oauth2/token", {"Content-Type": "application/x-www-form-urlencoded"},
                      data=form, method="POST")
        access_token = token.get("access_token")
        if not access_token:
            raise ProviderError("Twitch did not return an IGDB access token.")
        _IGDB_TOKEN = access_token
        _IGDB_TOKEN_EXPIRES = time.time() + int(token.get("expires_in", 3600))
        return _IGDB_TOKEN

def _igdb(page, query):
    client_id = os.environ["IGDB_CLIENT_ID"].strip()
    access_token = _igdb_token()
    fields = "id,name,slug,summary,first_release_date,rating,rating_count,aggregated_rating,cover.image_id,genres.name,platforms.name,game_modes.name"
    statements = []
    if query:
        safe_query = " ".join(query.split()).replace("\\", "\\\\").replace('"', '\\"')
        statements.append(f'search "{safe_query}";')
    statements.append(f"fields {fields};")
    statements.append("where category = 0;")
    if not query:
        statements.append("sort rating_count desc;")
    statements.extend((f"limit 50;", f"offset {(page-1)*50};"))
    body = " ".join(statements).encode()
    headers = {"Client-ID": client_id, "Authorization": f"Bearer {access_token}", "Content-Type": "text/plain"}
    url = "https://api.igdb.com/v4/games"

    def load():
        rows = _json(url, headers, data=body, method="POST")
        values = []
        for game in rows:
            title = game.get("name")
            if not title:
                continue
            cover = (game.get("cover") or {}).get("image_id")
            image = f"https://images.igdb.com/igdb/image/upload/t_cover_big/{cover}.jpg" if cover else ""
            release_time = game.get("first_release_date")
            try:
                year = datetime.fromtimestamp(release_time, timezone.utc).year if isinstance(release_time, (int, float)) else ""
            except (OSError, OverflowError, ValueError):
                year = ""
            genres = [value.get("name") for value in game.get("genres", []) if value.get("name")]
            platforms = [value.get("name") for value in game.get("platforms", []) if value.get("name")]
            game_modes = [value.get("name") for value in game.get("game_modes", []) if value.get("name")]
            rating = game.get("rating")
            rating = round(rating / 10, 1) if isinstance(rating, (int, float)) else None
            slug = game.get("slug")
            values.append({
                "id": str(game.get("id", "")),
                "title": title,
                "image": image,
                "url": f"https://www.igdb.com/games/{slug}" if slug else "https://www.igdb.com/",
                "rating": rating,
                "rating_count": game.get("rating_count"),
                "year": year,
                "genre": ", ".join(genres) or "Game",
                "genres": genres,
                "platforms": platforms,
                "game_modes": game_modes,
                "description": game.get("summary", ""),
                "provider": "IGDB",
            })
        return {"items": values, "live": True, "source": "IGDB Games",
                "page": page, "has_more": len(rows) == 50}

    return _cached(f"games-igdb:{REGION}:{page}:{query.casefold()}", load)

def _shorts(page, query, cursor=""):
    key = os.environ.get("YOUTUBE_API_KEY")
    if not key:
        # YouTube exposes a public RSS feed per channel. UUSH is the channel's
        # Shorts-only uploads playlist; use a small mix of major global and Indian
        # publishers until an API key enables broad ranked search and view counts.
        channels = [
            ("UCX6OQ3DkcsbYNE6H8uQQuVA", "MrBeast"),
            ("UCq-Fj5jknLsUf-MWSy4_brA", "T-Series"),
            ("UCZ-Q5SB3WIiSnFmY26UblHg", "Shorts India"),
        ]
        def channel_items(channel):
            channel_id, label = channel
            url = "https://www.youtube.com/feeds/videos.xml?" + urlencode({"playlist_id": "UUSH" + channel_id[2:]})
            try:
                request = Request(url, headers={"User-Agent": "PICKO/1.0 (+https://picko.local)", "Accept": "application/atom+xml, application/xml"})
                with urlopen(request, timeout=12) as response:
                    root = ET.fromstring(response.read())
                atom = "{http://www.w3.org/2005/Atom}"
                yt = "{http://www.youtube.com/xml/schemas/2015}"
                media = "{http://search.yahoo.com/mrss/}"
                rows = []
                for entry in root.findall(atom + "entry"):
                    video_id = entry.findtext(yt + "videoId")
                    title = entry.findtext(atom + "title", "")
                    if not video_id or not title or (query and query.casefold() not in (title + " " + label).casefold()):
                        continue
                    group = entry.find(media + "group")
                    thumb = group.find(media + "thumbnail") if group is not None else None
                    published = entry.findtext(atom + "published", "")
                    rows.append({"id": video_id, "title": title, "creator": label,
                        "image": thumb.get("url", "") if thumb is not None else f"https://i.ytimg.com/vi/{video_id}/hqdefault.jpg",
                        "date": published[:10], "url": f"https://www.youtube.com/shorts/{video_id}", "genre": "YouTube Short"})
                return rows
            except (HTTPError, URLError, TimeoutError, ET.ParseError):
                return []
        with ThreadPoolExecutor(max_workers=3) as pool:
            rows = [row for batch in pool.map(channel_items, channels) for row in batch]
        rows.sort(key=lambda row: row.get("date", ""), reverse=True)
        return {"items": rows[:50], "live": bool(rows), "source": "YouTube Shorts · current public creator feeds",
                "needs_key": "YOUTUBE_API_KEY", "key_note": "A YouTube API key adds all-channel search, trending ranks, view counts and likes.",
                "search_url": "https://www.youtube.com/results?search_query=" + quote((query or "trending") + " shorts"),
                "has_more": False, "page": page}
    country = REGION
    headers = {}
    if query:
        params = {"part": "snippet", "type": "video", "videoDuration": "short", "order": "viewCount", "regionCode": country,
            "maxResults": 50, "q": query + " #shorts", "key": key}
        if cursor:
            params["pageToken"] = cursor
        search = _json("https://www.googleapis.com/youtube/v3/search?" + urlencode(params))
        ids = [r.get("id", {}).get("videoId") for r in search.get("items", [])]
        if not ids:
            return {"items": [], "live": True, "source": "YouTube Shorts search", "page": page, "has_more": bool(search.get("nextPageToken"))}
        detail_url = "https://www.googleapis.com/youtube/v3/videos?" + urlencode({"part": "snippet,contentDetails,statistics", "id": ",".join(ids), "key": key})
        body = _json(detail_url)
        source = "YouTube Shorts Search"
    else:
        params = {"part": "snippet,contentDetails,statistics", "chart": "mostPopular", "regionCode": country, "maxResults": 50, "key": key}
        if cursor:
            params["pageToken"] = cursor
        body = _json("https://www.googleapis.com/youtube/v3/videos?" + urlencode(params))
        source = "YouTube Most Popular · short videos"
        search = body
    values = []
    for r in body.get("items", []):
        snippet = r.get("snippet", {})
        details = r.get("contentDetails", {})
        seconds = _iso_duration(details.get("duration", ""))
        if not query and seconds > 180:
            continue
        stats = r.get("statistics", {})
        video_id = r.get("id")
        thumb = snippet.get("thumbnails", {}).get("high") or snippet.get("thumbnails", {}).get("medium") or snippet.get("thumbnails", {}).get("default") or {}
        values.append({"id": video_id, "title": snippet.get("title", ""), "creator": snippet.get("channelTitle", ""),
            "image": thumb.get("url", ""), "duration": _seconds(seconds), "views": stats.get("viewCount"), "likes": stats.get("likeCount"),
            "url": f"https://www.youtube.com/watch?v={video_id}", "genre": "Short video"})
    return {"items": values, "live": True, "source": source, "page": page, "has_more": bool(search.get("nextPageToken")), "next_page_token": search.get("nextPageToken")}

def _iso_duration(value):
    m = re.fullmatch(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", value or "")
    return (int(m[1] or 0)*3600 + int(m[2] or 0)*60 + int(m[3] or 0)) if m else 0

def _seconds(n):
    return f"{n//60}:{n%60:02d}" if n else None

def _musicbrainz(page, query):
    params = {"query": query, "dismax": "true", "fmt": "json", "limit": 50, "offset": (page-1)*50}
    url = "https://musicbrainz.org/ws/2/recording?" + urlencode(params)

    def load():
        body = _musicbrainz_json(url)
        values = []
        for recording in body.get("recordings", []):
            title = recording.get("title")
            if not title:
                continue
            credits = []
            for credit in recording.get("artist-credit", []):
                if isinstance(credit, str):
                    credits.append(credit)
                else:
                    artist = credit.get("artist") or {}
                    name = credit.get("name") or artist.get("name")
                    if name:
                        credits.append(name)
            releases = recording.get("releases") or []
            release = releases[0] if releases else {}
            release_id = release.get("id")
            tags = [tag.get("name") for tag in recording.get("tags", []) if tag.get("name")]
            language = (release.get("text-representation") or {}).get("language")
            first_release = recording.get("first-release-date") or release.get("date") or ""
            recording_id = recording.get("id", "")
            values.append({
                "id": recording_id,
                "title": title,
                "creator": " & ".join(credits),
                "image": f"https://coverartarchive.org/release/{release_id}/front-250" if release_id else "",
                "duration": _millis(recording.get("length")),
                "genre": tags[0] if tags else "Music",
                "genres": tags,
                "language": language,
                "year": first_release[:4],
                "url": f"https://musicbrainz.org/recording/{recording_id}" if recording_id else "",
                "rating": None,
                "rating_count": None,
                "provider": "MusicBrainz",
            })
        count = int(body.get("count", 0) or 0)
        return {"items": values, "live": True, "source": "MusicBrainz Recording Search",
                "page": page, "has_more": page*50 < count}

    return _cached(f"musicbrainz:{page}:{query.casefold()}", load)

def _books(page, query):
    q = query or "subject:fiction"
    fields = "key,title,author_name,first_publish_year,cover_i,ratings_average,ratings_count,number_of_pages_median,edition_count,subject,language"
    params = {"q": q, "sort": "readinglog" if not query else "editions", "limit": 20, "offset": (page-1)*20, "fields": fields}
    url = "https://openlibrary.org/search.json?" + urlencode(params)
    def load():
        body = _open_library_json(url)
        docs = body.get("docs", [])
        language_names = {
            "eng": "English", "spa": "Spanish", "hin": "Hindi", "jpn": "Japanese", "kor": "Korean",
            "dut": "Dutch", "nld": "Dutch", "fre": "French", "fra": "French", "ger": "German",
            "deu": "German", "ita": "Italian", "pol": "Polish", "por": "Portuguese", "rus": "Russian",
            "chi": "Chinese", "zho": "Chinese", "ara": "Arabic", "swe": "Swedish",
            "heb": "Hebrew", "ukr": "Ukrainian", "fin": "Finnish", "rum": "Romanian", "ron": "Romanian",
            "cat": "Catalan", "tur": "Turkish",
        }
        values = [{"id": d.get("key"), "title": d.get("title", ""), "creator": (d.get("author_name") or [""])[0],
            "image": f"https://covers.openlibrary.org/b/id/{d['cover_i']}-L.jpg" if d.get("cover_i") else "",
            "rating": d.get("ratings_average"), "rating_count": d.get("ratings_count"), "year": d.get("first_publish_year"),
            "pages": d.get("number_of_pages_median"), "language": language_names.get((d.get("language") or [""])[0], (d.get("language") or [""])[0]),
            "genre": (d.get("subject") or ["Book"])[0], "subjects": d.get("subject", []), "url": f"https://openlibrary.org{d.get('key', '')}",
            "editions": d.get("edition_count")} for d in docs if d.get("title")]
        total = min(int(body.get("numFound", 0)), 10000)
        return {"items": values, "live": True, "source": "Open Library · reading activity", "page": page, "total": total,
            "has_more": (page*20) < total}
    return _cached(f"books:{page}:{query}", load)

def _events(page, query):
    key = os.environ.get("TICKETMASTER_API_KEY")
    if not key:
        term = quote(query or "events")
        return {"items": [], "live": False, "source": "Live event discovery", "needs_key": "TICKETMASTER_API_KEY",
                "destinations": [{"name": "BookMyShow", "url": "https://in.bookmyshow.com/explore/events"},
                    {"name": "District", "url": "https://www.district.in/events"},
                    {"name": "YouTube Live", "url": "https://www.youtube.com/results?search_query=" + term + "+live+events"}],
                "has_more": False, "page": page}
    params = {"apikey": key, "countryCode": REGION, "page": page-1, "size": 50, "sort": "relevance,desc", "locale": "*"}
    if query: params["keyword"] = query
    url = "https://app.ticketmaster.com/discovery/v2/events.json?" + urlencode(params)
    def load():
        body = _json(url)
        embedded = body.get("_embedded", {})
        values=[]
        for e in embedded.get("events", []):
            images = sorted(e.get("images", []), key=lambda x: (x.get("width",0), x.get("height",0)), reverse=True)
            venue = ((e.get("_embedded", {}).get("venues") or [{}])[0])
            price = e.get("priceRanges", [{}])[0]
            date = e.get("dates", {}).get("start", {})
            values.append({"id": e.get("id"), "title": e.get("name"), "creator": e.get("promoter", {}).get("name", ""),
                "image": images[0].get("url", "") if images else "", "url": e.get("url"), "date": date.get("localDate"),
                "time": date.get("localTime"), "venue": venue.get("name", ""), "city": (venue.get("city") or {}).get("name", ""),
                "price": price.get("min"), "currency": price.get("currency", ""), "genre": (e.get("classifications") or [{}])[0].get("segment", {}).get("name", "Event")})
        pages = body.get("page", {})
        return {"items": values, "live": True, "source": "Ticketmaster Discovery", "page": page,
            "total": pages.get("totalElements", 0), "has_more": page < pages.get("totalPages",1)}
    return _cached(f"events:{REGION}:{page}:{query}", load)

def discover(category, page=1, query="", refresh=False, cursor=""):
    page = max(1, min(int(page or 1), 500))
    query = (query or "").strip()[:160]
    if refresh:
        _invalidate_category_cache(category)
    try:
        if category == "movies": result = _movie_data(page, query)
        elif category == "music":
            if query:
                try:
                    result = _musicbrainz(page, query)
                except ProviderError as exc:
                    result = _apple("music", page, query)
                    result["warning"] = f"MusicBrainz unavailable; using Apple Music Search. {exc}"
            else:
                result = _apple("music", page, query)
        elif category == "podcasts": result = _apple(category, page, query)
        elif category == "games":
            result = _igdb(page, query) if _igdb_configured() else _steam(page, query)
            if not _igdb_configured():
                result["provider_note"] = "Configure IGDB_CLIENT_ID and IGDB_CLIENT_SECRET to use IGDB; Steam is the current fallback."
        elif category == "shorts": result = _shorts(page, query, cursor)
        elif category == "books": result = _books(page, query)
        elif category == "events": result = _events(page, query)
        else: return {"error": "Unknown category"}, 404
        result.setdefault("region", REGION)
        return result, 200
    except ProviderError as exc:
        return {"items": [], "live": False, "source": "Provider temporarily unavailable", "error": str(exc), "page": page, "has_more": False}, 200

def details(category, item_id):
    try:
        if category == "movies" and _tmdb_configured():
            media, _, value = item_id.partition(":")
            if media not in ("movie", "tv") or not value.isdigit():
                return {"error": "Invalid movie or series id"}, 400
            body = _tmdb_request(f"{media}/{value}", {"language": "en-IN"})
            runtime = body.get("runtime") or ((body.get("episode_run_time") or [None])[0])
            watch_body = _tmdb_request(f"{media}/{value}/watch/providers", {})
            watch = watch_body.get("results", {}).get(REGION, {})
            watch_providers = []
            for group in ("flatrate", "rent", "buy"):
                watch_providers.extend(p.get("provider_name") for p in watch.get(group, []) if p.get("provider_name"))
            return {"runtime": f"{runtime} min" if runtime else None, "genres": [g.get("name") for g in body.get("genres", [])],
                    "certification": None, "overview": body.get("overview"), "rating": body.get("vote_average"),
                    "rating_count": body.get("vote_count"), "watch_providers": list(dict.fromkeys(watch_providers)),
                    "watch_url": watch.get("link"), "provider": "TMDB"}, 200
        if category == "games" and item_id.isdigit():
            app = item_id
            cc = REGION.lower()
            app_data = _json(f"https://store.steampowered.com/api/appdetails?{urlencode({'appids': app, 'cc': cc, 'l': 'en'})}").get(app, {}).get("data", {})
            reviews = _json(f"https://store.steampowered.com/appreviews/{app}?json=1&num_per_page=0&purchase_type=all")
            summary = reviews.get("query_summary", {})
            release = app_data.get("release_date", {}).get("date")
            price = app_data.get("price_overview", {}).get("final_formatted")
            return {"developer": ", ".join(app_data.get("developers", [])), "publisher": ", ".join(app_data.get("publishers", [])),
                    "release": release, "price": price, "metacritic": (app_data.get("metacritic") or {}).get("score"),
                    "rating_text": summary.get("review_score_desc"), "rating_count": summary.get("total_reviews"),
                    "provider": "Steam Store reviews"}, 200
        if category == "books" and re.fullmatch(r"/works/OL\d+W", item_id):
            body = _open_library_json("https://openlibrary.org" + item_id + ".json")
            description = body.get("description", "")
            if isinstance(description, dict):
                description = description.get("value", "")
            return {"description": description, "subjects": body.get("subjects", [])[:8],
                    "first_publish_date": body.get("first_publish_date"), "provider": "Open Library"}, 200
        if category in ("music", "podcasts") and item_id.isdigit():
            entity = "song" if category == "music" else "podcast"
            body = _json("https://itunes.apple.com/lookup?" + urlencode({"id": item_id, "entity": entity, "country": REGION.lower()}))
            value = next((r for r in body.get("results", []) if r.get("wrapperType") in ("track", "collection")), {})
            return {"duration": _millis(value.get("trackTimeMillis")), "episodes": value.get("trackCount") if category == "podcasts" else None,
                    "rating": value.get("averageUserRating"), "rating_count": value.get("userRatingCount"),
                    "description": value.get("longDescription") or value.get("description"), "provider": "Apple/iTunes"}, 200
        return {}, 200
    except ProviderError as exc:
        return {"error": str(exc)}, 502

def search_all(query):
    query = (query or "").strip()[:160]
    if not query:
        return {"error": "Enter a search term", "items": []}, 400
    categories = ("movies", "music", "games", "shorts", "podcasts", "books", "events")
    with ThreadPoolExecutor(max_workers=7) as pool:
        futures = {category: pool.submit(discover, category, 1, query, False) for category in categories}
        groups = []
        for category in categories:
            result, _ = futures[category].result()
            if result.get("items"):
                groups.append({"category": category, "source": result.get("source"), "items": result["items"][:5]})
    return {"query": query, "groups": groups, "count": sum(len(group["items"]) for group in groups), "region": REGION}, 200
