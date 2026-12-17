"""Build a bundled metadata catalog with available artwork URLs from Wikidata's CC0 data."""
from __future__ import annotations

import argparse
import json
import re
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote, unquote, urlencode, urlsplit
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "offline_catalog.js"
ENDPOINT = "https://query.wikidata.org/sparql"
USER_AGENT = "PICKO-offline-catalog/1.0 (metadata snapshot builder)"
DURATION_UNITS_TO_MINUTES = {
    "Q7727": 1,
    "Q11574": 1 / 60,
    "Q25235": 60,
    "Q573": 24 * 60,
}
MAX_DURATION_MINUTES = {"movies": 600, "music": 60, "shorts": 120}
IMAGE_SOURCE_PRIORITY = {
    "Open Library": 1,
    "Wikimedia Commons": 2,
    "Cover Art Archive": 3,
    "Steam": 3,
}

CATALOGS = {
    "movies": {
        "types": ["Q11424", "Q5398426"],
        "taxonomy": "P136",
        "language": "P407",
        "date": "P577",
        "duration": "P2047",
    },
    "music": {
        "types": ["Q7366"],
        "taxonomy": "P136",
        "language": "P407",
        "date": "P577",
        "duration": "P2047",
        "creator": "P175",
        "image_ids": {"musicbrainz_release_group": "P436"},
    },
    "games": {
        "types": ["Q7889"],
        "taxonomy": "P136",
        "date": "P577",
        "creator": "P178",
        "platform": "P400",
        "image_ids": {"steam_app_id": "P1733"},
    },
    "shorts": {
        "types": ["Q24869"],
        "subclasses": True,
        "taxonomy": "P136",
        "language": "P407",
        "date": "P577",
        "duration": "P2047",
        "creator": "P57",
    },
    "podcasts": {
        "types": ["Q24634210"],
        "taxonomy": "P921",
        "language": "P407",
        "creator": "P170",
    },
    "books": {
        "types": ["Q571"],
        "taxonomy": "P136",
        "language": "P407",
        "date": "P577",
        "creator": "P50",
        "pages": "P1104",
    },
}


def build_query(category: str, limit: int) -> str:
    config = CATALOGS[category]
    types = " ".join(f"wd:{qid}" for qid in config["types"])
    item_pattern = (
        "?item wdt:P31/wdt:P279* wd:Q24869; rdfs:label ?itemLabel."
        if config.get("subclasses")
        else f"VALUES ?type {{ {types} }} ?item wdt:P31 ?type; rdfs:label ?itemLabel."
    )
    fields = [
        ("taxonomy", config.get("taxonomy")),
        ("language", config.get("language")),
        ("creator", config.get("creator")),
        ("platform", config.get("platform")),
    ]
    optional_labels = "\n".join(
        f"""OPTIONAL {{
  ?item wdt:{prop} ?{name}Entity.
  ?{name}Entity rdfs:label ?{name}Label.
  FILTER(LANG(?{name}Label) = "en")
}}"""
        for name, prop in fields
        if prop
    )
    optional_values = "\n".join(
        f"OPTIONAL {{ ?item wdt:{prop} ?{name}. }}"
        for name, prop in (("date", config.get("date")),
                           ("pages", config.get("pages")))
        if prop
    )
    optional_duration = ""
    if config.get("duration"):
        optional_duration = """OPTIONAL {
  ?item p:P2047/psv:P2047 ?durationStatement.
  ?durationStatement wikibase:quantityAmount ?duration;
                     wikibase:quantityUnit ?durationUnit.
}"""
    optional_image = "OPTIONAL { ?item wdt:P18 ?image. }"
    optional_image_ids = "\n".join(
        f"OPTIONAL {{ ?item wdt:{prop} ?{name}. }}"
        for name, prop in config.get("image_ids", {}).items()
    )
    selected = " ".join(f"?{name}Label" for name, prop in fields if prop)
    selected += " " + " ".join(
        f"?{name}" for name, prop in (("date", config.get("date")),
                                      ("pages", config.get("pages")))
        if prop
    )
    if config.get("duration"):
        selected += " ?duration ?durationUnit"
    selected += " ?image"
    selected += " " + " ".join(f"?{name}" for name in config.get("image_ids", {}))
    return f"""SELECT ?item ?itemLabel {selected} WHERE {{
  {{
    SELECT ?item ?itemLabel WHERE {{
      {item_pattern}
      FILTER(LANG(?itemLabel) = "en")
    }}
    LIMIT {limit}
  }}
  {optional_labels}
  {optional_values}
  {optional_duration}
  {optional_image}
  {optional_image_ids}
}}"""


def value(row: dict, key: str) -> str:
    return row.get(key, {}).get("value", "").strip()


def numeric(value_text: str):
    if not value_text:
        return None
    match = re.search(r"-?\d+(?:\.\d+)?", value_text)
    if not match:
        return None
    number = float(match.group())
    return int(number) if number.is_integer() else number


def duration_in_minutes(amount: str, unit_uri: str, maximum=None):
    value_number = numeric(amount)
    unit_id = unit_uri.rsplit("/", 1)[-1]
    factor = DURATION_UNITS_TO_MINUTES.get(unit_id)
    if value_number is None or factor is None:
        return None
    minutes = round(value_number * factor, 2)
    return minutes if minutes > 0 and (maximum is None or minutes <= maximum) else None


def image_metadata(category: str, commons_image: str, identifiers: dict, title: str = "") -> dict:
    metadata = {}
    if commons_image.startswith((
        "http://commons.wikimedia.org/wiki/Special:FilePath/",
        "https://commons.wikimedia.org/wiki/Special:FilePath/",
    )):
        filename = unquote(urlsplit(commons_image).path.rsplit("/", 1)[-1])
        if filename:
            encoded_filename = quote(filename, safe="()_,.-")
            metadata = {
                "image": commons_image.replace("http://", "https://", 1) + "?width=600",
                "image_source": "Wikimedia Commons",
                "image_source_url": f"https://commons.wikimedia.org/wiki/File:{encoded_filename}",
            }

    if category == "music":
        release_group = identifiers.get("musicbrainz_release_group", "")
        if re.fullmatch(r"[0-9a-fA-F-]{36}", release_group):
            metadata = {
                "image": f"https://coverartarchive.org/release-group/{release_group}/front-250",
                "image_source": "Cover Art Archive",
                "image_source_url": f"https://musicbrainz.org/release-group/{release_group}",
            }
    elif category == "games":
        steam_app_id = identifiers.get("steam_app_id", "")
        if steam_app_id.isdigit():
            metadata = {
                "image": f"https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/{steam_app_id}/header.jpg",
                "image_source": "Steam",
                "image_source_url": f"https://store.steampowered.com/app/{steam_app_id}/",
            }
    elif category == "books" and title and not metadata:
        encoded_title = quote(title, safe="")
        metadata = {
            "image": f"https://covers.openlibrary.org/b/title/{encoded_title}-L.jpg?default=false",
            "image_source": "Open Library",
            "image_source_url": f"https://openlibrary.org/search?q={encoded_title}",
        }
    return metadata


def query_category(category: str, limit: int) -> list[dict]:
    url = ENDPOINT + "?" + urlencode({"query": build_query(category, limit), "format": "json"})
    request = Request(url, headers={
        "Accept": "application/sparql-results+json",
        "User-Agent": USER_AGENT,
    })
    with urlopen(request, timeout=90) as response:
        rows = json.load(response)["results"]["bindings"]

    merged = {}
    config = CATALOGS[category]
    labels = [name for name, prop in (
        ("taxonomy", config.get("taxonomy")),
        ("language", config.get("language")),
        ("creator", config.get("creator")),
        ("platform", config.get("platform")),
    ) if prop]
    for row in rows:
        qid = value(row, "item").rsplit("/", 1)[-1]
        title = value(row, "itemLabel")
        if not qid.startswith("Q") or not title:
            continue
        item = merged.setdefault(qid, {
            "id": qid,
            "title": title,
            "source": "Wikidata CC0",
            "source_url": f"https://www.wikidata.org/wiki/{qid}",
            "genres": [],
            "languages": [],
            "creators": [],
            "platforms": [],
        })
        for name in labels:
            field = "genres" if name == "taxonomy" else f"{name}s"
            label = value(row, f"{name}Label")
            if label and label not in item[field]:
                item[field].append(label)
        for name in config.get("image_ids", {}):
            identifier = value(row, name)
            if identifier:
                item[name] = identifier
        image = image_metadata(category, value(row, "image"), item, title)
        current_priority = IMAGE_SOURCE_PRIORITY.get(item.get("image_source"), 0)
        image_priority = IMAGE_SOURCE_PRIORITY.get(image.get("image_source"), 0)
        if image and image_priority > current_priority:
            item.update(image)
        for name in ("date", "pages"):
            raw = value(row, name)
            if not raw:
                continue
            if name == "date":
                year = re.search(r"\d{4}", raw)
                if year:
                    item["year"] = int(year.group())
            else:
                item["pages"] = numeric(raw)
        duration = duration_in_minutes(
            value(row, "duration"),
            value(row, "durationUnit"),
            MAX_DURATION_MINUTES.get(category),
        )
        if duration is not None:
            item["duration_minutes"] = duration

    values = list(merged.values())
    for item in values:
        if "image" not in item:
            item.update(image_metadata(category, "", item, item["title"]))
        item["genre"] = item["genres"][0] if item["genres"] else ""
        item["language"] = item["languages"][0] if item["languages"] else ""
        item["creator"] = item["creators"][0] if item["creators"] else ""
        item["platform"] = item["platforms"][0] if item["platforms"] else ""
    return values


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--limit", type=int, default=350, help="unique entity limit per category (default: 350)")
    args = parser.parse_args()
    if args.limit < 1 or args.limit > 1000:
        parser.error("--limit must be between 1 and 1000")

    catalog = {}
    for index, category in enumerate(CATALOGS):
        if index:
            time.sleep(2)
        records = query_category(category, args.limit)
        catalog[category] = records
        print(f"{category}: {len(records)} records")

    catalog["events"] = []
    catalog["generated_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    OUTPUT.write_text(
        "window.OFFLINE_CATALOG = " + json.dumps(catalog, ensure_ascii=False, separators=(",", ":")) + ";\n",
        encoding="utf-8",
    )
    print(f"Wrote {OUTPUT.name}")


if __name__ == "__main__":
    main()
