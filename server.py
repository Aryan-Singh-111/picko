"""Small local API for category popularity. Stores only anonymous aggregate counts."""
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse, parse_qs
import json
import time
import threading
import providers

ROOT = Path(__file__).resolve().parent
COUNTS_FILE = ROOT / "popularity.json"
LOCK = threading.Lock()
SEEDS = {
    "movies": ["Squid Game", "The Last of Us", "Stranger Things", "Wednesday", "The Bear", "Dune: Part Two"],
    "music": ["Last Christmas", "Bairan", "Die With A Smile", "Kesariya", "Blinding Lights", "Chaleya"],
    "games": ["Grand Theft Auto V", "Minecraft", "Roblox", "Fortnite", "Counter-Strike 2", "EA Sports FC 26"],
    "shorts": ["MrBeast Challenges", "Dance Trend Shorts", "Street Food Shorts", "Tech Hacks", "Pet Moments", "2-Min Pasta"],
    "podcasts": ["Figuring Out with Raj Shamani", "The Desi Crime Podcast", "The Ranveer Show", "The Diary of a CEO", "Huberman Lab", "The Daily"],
    "books": ["Harry Potter and the Philosopher's Stone", "Atomic Habits", "The Alchemist", "The Hobbit", "1984", "Pride and Prejudice"],
    "events": ["Live Concert", "Stand-up Comedy", "Sufi Night", "Open-air Cinema", "Comic Expo", "Food Festival"],
}

def read_counts():
    try:
        return json.loads(COUNTS_FILE.read_text())
    except (OSError, json.JSONDecodeError):
        return {}

class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def send_json(self, data, status=200):
        payload = json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(payload)

    def end_headers(self):
        # Keep edited frontend files from being silently reused after a restart.
        if not urlparse(self.path).path.startswith("/api/"):
            self.send_header("Cache-Control", "no-cache")
        super().end_headers()

    def do_GET(self):
        parsed = urlparse(self.path)
        query = parse_qs(parsed.query)
        if parsed.path == "/api/status":
            return self.send_json(providers.status())
        if parsed.path == "/api/discover":
            category = query.get("category", [""])[0]
            try:
                page = int(query.get("page", ["1"])[0])
            except ValueError:
                page = 1
            result, status = providers.discover(category, page, query.get("q", [""])[0], query.get("refresh", [""])[0] == "1", query.get("cursor", [""])[0])
            return self.send_json(result, status)
        if parsed.path == "/api/search":
            result, status = providers.search_all(query.get("q", [""])[0])
            return self.send_json(result, status)
        if parsed.path == "/api/details":
            category = query.get("category", [""])[0]
            item_id = query.get("id", [""])[0]
            result, status = providers.details(category, item_id)
            return self.send_json(result, status)
        if parsed.path == "/api/trending":
            category = query.get("category", [""])[0]
            if category not in SEEDS:
                return self.send_json({"error": "Unknown category"}, 404)
            with LOCK:
                counts = read_counts().get(category, {})
            ranked = sorted(SEEDS[category], key=lambda title: (-counts.get(title, 0), SEEDS[category].index(title)))
            return self.send_json({"category": category, "items": ranked, "counts": counts, "source": "PICKO anonymous aggregate activity"})
        return super().do_GET()

    def do_POST(self):
        if urlparse(self.path).path != "/api/track":
            return self.send_json({"error": "Not found"}, 404)
        try:
            body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", "0"))))
            category, title = body.get("category"), body.get("title")
            action = body.get("action", "select")
            if category not in SEEDS or not isinstance(title, str) or not title.strip() or len(title) > 300 or action not in ("view", "select", "save"):
                return self.send_json({"error": "Invalid activity"}, 400)
            with LOCK:
                counts = read_counts()
                counts.setdefault(category, {})[title.strip()] = counts.setdefault(category, {}).get(title.strip(), 0) + 1
                COUNTS_FILE.write_text(json.dumps(counts, indent=2))
            return self.send_json({"ok": True, "count": counts[category][title.strip()], "action": action, "recordedAt": int(time.time())})
        except (ValueError, OSError):
            return self.send_json({"error": "Invalid request"}, 400)

if __name__ == "__main__":
    print("PICKO running at http://localhost:8000")
    ThreadingHTTPServer(("0.0.0.0", 8000), Handler).serve_forever()
