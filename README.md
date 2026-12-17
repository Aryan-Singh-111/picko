# PICKO: handoff brief for the next AI or developer

"Pick. Roll. Enjoy." An entertainment recommendation website for people who cannot decide.

## Owner
A beginner who knows some HTML, CSS and JavaScript. Explain in short, simple words.
Tools: VS Code, Live Server, Chrome, GitHub Pages. No framework, no build step.

## Goal
Professional, colorful, entertaining and smooth, on phones and computers.
The PNG files in `designs/` are the target look (AI-generated mockups). Match them closely.
01 is the homepage; 02 to 08 are the category pages. `logo-home.svg` and
`logo-category.svg` reproduce the two supplied logo variants; `doodles.svg` tiles
the supplied background artwork across all pages.

## Flow
Homepage > log in or guest > category > either
A) Choose: answer filters > ranked matches > select one
B) Roll: 6 suggestions (refresh for new ones) > roll die > one picked
Then details > not happy: choose or roll again > happy: "Start now" (new tab)
> save and rate > back to homepage.

## Categories: filters | details | opens on | color
- Movies and series: mood, genre, language, time, who is watching | rating, length, age, cast, trailer | MX Player, YouTube | red
- Music: mood, activity, genre, language, artist | album, length, preview | Spotify | violet and pink
- Games: play style, genre, device, players, price | rating, playtime | Poki, CrazyGames | orange
- Short videos: mood, topic, language, creator, free minutes | creator, duration | YouTube Shorts | coral
- Podcasts: topic, language, host, length, series type | host, episodes, sample | Spotify, YouTube | teal
- Books: mood, genre, language, pages, author | summary, rating, pages | Project Gutenberg, Open Library | brown
- Events: city, company, indoor/outdoor, budget, date | venue, price, timing | BookMyShow | magenta

## Homepage parts
Header (logo, menu, search, guest, log in), hero (Roll Combo, chill-to-thrill slider,
Choose/Roll switch), 7 cards, bottom bar (evening combo, group roll, trending).
The main navigation stays centered in the same header layout across Home, Explore, Mood
Picker and Watchlist. Home keeps fixed highlights for Stranger Things, Squid Game, India-
focused music, GTA 6, Call of Duty, Atomic Habits, Rich Dad Poor Dad and event photos.
The Choose/Roll switch changes category buttons between browsing and rolling a random
specific pick. Evening Combo rolls a new movie, playlist and food pairing each time.

## Mood Picker
Roll Selected Row replaces picks only in the active mood row. Refresh All replaces the
picks across all five mood rows using the local catalog.

## Category page parts
Header with category chips, a right-side filter drawer, 6 picks, selected-pick panel,
and trending/classics sections below. The page scrolls normally; the header stays at the top.

## Current behavior
The category pages share one template. Each category first renders its bundled offline
catalog, then requests live results when the Python API is available. Successful live
results are merged with (not substituted for) local records. Filters and refreshes work
on the local-and-cached pool without making another provider request; **Load more** pages
through live results when available. Picks rotate through unseen matching items per
category in this browser, then start a new cycle after the matching pool is exhausted.
Filter choices with no matching records under the other active filters are disabled.

Music charts and album art use Apple's live chart feed; typed music searches use MusicBrainz recording metadata and Cover Art Archive
artwork, with Apple Music Search as a fallback if MusicBrainz is unavailable. Podcasts
use Apple chart/search feeds. Games use IGDB when Twitch developer
credentials are configured and Steam otherwise. Books use Open Library's reading
activity/search. Movies use TVmaze series data and Wikipedia film summaries until TMDB is
configured. Shorts use YouTube's public Shorts-only channel feeds; YouTube Data API adds
wider search, popularity ranks, views and likes. Events open live event discovery links
until Ticketmaster is configured for in-app listings. Details include ratings, counts,
runtime, prices, dates or other fields only when a source supplies them. Missing data is
left blank rather than invented. Use **Load more** to page through provider results.

### Bundled offline catalog

`offline_catalog.js` contains 1,766 Wikidata metadata records released under CC0:
350 each for movies, music, games, podcasts, and books, plus 16 short films. The original
seed entries remain as supplements. Events intentionally have no static event listings
because dates and venues go stale; their seed suggestions remain available. The short-film
records are not YouTube Shorts. The snapshot contains metadata and remote image links, but
does not bundle poster files, ratings, availability, or live event details. Where available,
it links to Wikimedia Commons
images, MusicBrainz Cover Art Archive covers, Steam game artwork, and Open Library book
covers. Images are loaded from their sources and are not bundled in the project; missing
or unreachable artwork falls back to local category illustrations. Image-source links
appear in each pick's details. Some metadata and image fields are sparse.

Regenerate the snapshot with `python3 build_offline_catalog.py --limit 350`. This requires
an internet connection to Wikidata but no API key; generated files are loaded before
`script.js` on all category, homepage, Mood Picker, and Watchlist pages. Duration values
are normalized from Wikidata units to minutes; unknown units and implausible runtimes are
omitted. Internet access is also needed to display remote catalog images.

Live discovery requires running `python3 server.py` and opening **http://localhost:8000**.
Opening an HTML file directly or using VS Code Live Server/GitHub Pages serves the page
without this Python API. The bundled offline catalog remains available, but online picks,
live images, and activity collection cannot update.
Movies now use TVmaze for current series posters, ratings and runtime, plus Wikipedia for
film summaries and cover art. TMDB is still required for movie/series trend rankings and
wider film coverage. Configure `TMDB_READ_ACCESS_TOKEN` (preferred; sent in an Authorization
header) or `TMDB_API_KEY` in `.env`. YouTube Data API enables broad Shorts search and view/like counts;
Ticketmaster enables in-app event listings. IGDB requires both a Twitch Client ID and
Client Secret; the server obtains and caches an OAuth token, then falls back to Steam if
either credential is missing. Copy `.env.example` to `.env` and add credentials there;
keep `.env` private and never paste keys into browser code or chat. Details include outbound discovery links for IMDb/JustWatch,
Spotify/YouTube Music, Steam/Poki/CrazyGames/Playhop, YouTube, Google Play Books, Project
Gutenberg, BookMyShow and District. PICKO does not link to unlicensed movie or book copies.
Set `PICKO_REGION` in `.env` to change the default chart and store region (default `IN`).

Create credentials with [TMDB](https://developer.themoviedb.org/docs/authentication-application),
[Google YouTube Data API](https://developers.google.com/youtube/v3/getting-started),
[Ticketmaster Discovery](https://developer.ticketmaster.com/products-and-docs/apis/discovery-api/v2/),
and [Twitch](https://dev.twitch.tv/docs/authentication/register-app/) for IGDB.

Providers impose their own quotas and result limits, so no API can provide unlimited
results. The app caches provider results for three minutes by default and rate-limits
MusicBrainz and Open Library requests to about one per second. Add an optional
`PICKO_CONTACT_EMAIL` to `.env` so requests to those services include a reachable contact
in PICKO's User-Agent.
YouTube's default quota is 10,000 units/day, but `search.list` has a separate default
limit of 100 calls/day. Ticketmaster documents default limits of 5,000 calls/day and
5 requests/second. IGDB requires a Twitch developer app, is intended for qualifying
non-commercial use, and documents a 4-requests/second limit.
Ticketmaster's event coverage varies by country; the default India region may return no
events even when a valid key is configured.
TMDB's free API use is restricted to qualifying non-commercial projects and requires
attribution; PICKO shows its approved logo and the required notice when TMDB results are
active. MusicBrainz data is available without an API key, but its data licensing is
non-commercial and its API requires a descriptive User-Agent and one-request-per-second
limit. Open Library asks clients to identify themselves, cache results and respect its
request limits. Confirm each provider's current account, regional coverage, license and
quota terms before deploying or monetizing PICKO.

The app fetches live chart/search pages and lets visitors load more while the provider has
results; use site search to discover beyond a chart feed. Some feeds do not publish
ratings, so PICKO shows a chart rank, review score, views, or other available facts
instead of inventing a rating. Its activity API writes aggregate PICKO views, selections,
and saves to the local `popularity.json`; it does not send or combine that data with
third-party popularity. A public, multi-user activity service requires deploying the
Python API with persistent storage.

Official references: [TMDB attribution and logos](https://www.themoviedb.org/about/logos-attribution),
[MusicBrainz API](https://musicbrainz.org/doc/MusicBrainz_API),
[Open Library API usage](https://openlibrary.org/developers/api),
[IGDB API documentation](https://api-docs.igdb.com/),
[YouTube API quota](https://developers.google.com/youtube/v3/determine_quota_cost), and
[Ticketmaster Discovery API](https://developer.ticketmaster.com/products-and-docs/apis/discovery-api/v2/).

## Rules
- Legal services only (no piracy sites such as Net Mirror). "Free" varies by title.
- Do not crop posters or covers out of the mockups. Use sources such as TMDB or
  Open Library and follow their terms. Keep secret API keys out of front-end code.
- Mockup errors to fix: spelling mistakes; made-up ratings and counts; GTA V, Fortnite
  and Valorant are not Poki browser games; "Max / Prime" is not a free option.

## Run PICKO with its popularity API

Run `python3 server.py` in this folder, then open `http://localhost:8000`. The API
serves the pages and records anonymous category views, selections, and saves in
`popularity.json`. It stores aggregate counts only; watchlist and profile data stay
in the visitor's browser. `GET /api/trending?category=movies` returns the picks
ranked by activity recorded on that server.

GitHub Pages can host only the static pages, so it cannot run this API. To collect
activity from visitors online, deploy this folder and `server.py` to a Python web
host with persistent storage. The sign-in control currently creates a local PICKO
profile on that device; real account authentication needs an auth provider.
