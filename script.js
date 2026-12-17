const $ = (id) => document.getElementById(id);
const PICKO_MOODS = [
  { id:"chill", name:"Chill", subtitle:"Calm & Unwind" },
  { id:"cozy", name:"Cozy", subtitle:"Warm & Easy" },
  { id:"balanced", name:"Balanced", subtitle:"Fresh & Uplift" },
  { id:"hype", name:"Hype", subtitle:"Bold & Bright" },
  { id:"thrill", name:"Thrill", subtitle:"High Energy" }
];
function getPickoMoodLevel() {
  const key = localStorage.getItem("picko_selected_mood");
  const saved = PICKO_MOODS.findIndex(mood => mood.id === key);
  if (saved >= 0) return saved + 1;
  const legacy = Number(localStorage.getItem("picko-mood"));
  return Number.isFinite(legacy) && legacy >= 0 && legacy <= 4 ? legacy + 1 : 3;
}
function setPickoMoodLevel(level) {
  const safeLevel = Math.max(1, Math.min(5, Math.round(Number(level) || 3)));
  const mood = PICKO_MOODS[safeLevel - 1];
  localStorage.setItem("picko_selected_mood", mood.id);
  localStorage.setItem("picko-mood", String(safeLevel - 1));
  document.dispatchEvent(new CustomEvent("picko:mood-change", { detail: { level: safeLevel, mood } }));
  return mood;
}
window.PICKO_MOODS = PICKO_MOODS;
window.getPickoMoodLevel = getPickoMoodLevel;
window.setPickoMoodLevel = setPickoMoodLevel;
const CATEGORY_ART = {
  movies: { icon:"movies-and-series-icon.svg", illustration:"movies-and-series.svg" },
  music: { icon:"music-icon.svg", illustration:"music.svg" },
  games: { icon:"games-icon.svg", illustration:"games.svg" },
  shorts: { icon:"short-videos-icon.svg", illustration:"short-videos-icon.svg" },
  podcasts: { icon:"podcasts-icon.svg", illustration:"podcasts.svg" },
  books: { icon:"books-icon.svg", illustration:"books.svg" },
  events: { icon:"events-icon.svg", illustration:"events-icon.svg" }
};
function offlineMood(category, genres) {
  const text = genres.join(" ").toLowerCase();
  if (category === "movies" || category === "shorts") {
    if (/horror/.test(text)) return "Spooky";
    if (/comedy/.test(text)) return category === "movies" ? "Laugh" : "Happy";
    if (/thriller|action|crime|adventure/.test(text)) return "Thrilling";
    if (/romance|drama/.test(text)) return category === "movies" ? "Emotional" : "Thoughtful";
    return "Relaxed";
  }
  if (category === "music") {
    if (/romance|love/.test(text)) return "Romantic";
    if (/pop|dance|disco/.test(text)) return "Happy";
    if (/rock|metal/.test(text)) return "Thrill";
    if (/ambient|classical|jazz/.test(text)) return "Calm";
  }
  if (category === "books") {
    if (/romance/.test(text)) return "Romantic";
    if (/mystery|thriller|horror/.test(text)) return "Thrilling";
    if (/philosophy|history|science|biography/.test(text)) return "Thoughtful";
    return "Cozy";
  }
  if (category === "podcasts") return "Curious";
  if (category === "games") return "Thrilling";
  return "";
}
function offlineCatalogItem(category, record) {
  const genres = record.genres || [];
  const genre = genres.join(", ");
  const duration = record.duration_minutes ? `${record.duration_minutes} min` : "";
  const pages = record.pages ? `${record.pages} pp` : "";
  const creator = record.creator || "";
  const language = record.language || "";
  const mood = offlineMood(category, genres);
  const live = {
    ...record,
    id: `wikidata:${record.id}`,
    local: true,
    source: "Wikidata CC0",
    genre,
    genres,
    mood,
    language,
    creator,
    author: category === "books" ? creator : "",
    platforms: record.platforms || [],
    duration,
    runtime: duration,
    pages: record.pages || null,
    year: record.year || null,
    image: record.image || ""
  };
  let item;
  if (category === "movies") item = [record.title, mood, genre, language, duration, "", "", "Movie"];
  else if (category === "music") item = [record.title, mood, genre, language, duration, creator];
  else if (category === "games") item = [record.title, mood, genre, (record.platforms || []).join(", "), "", "", creator];
  else if (category === "shorts") item = [record.title, mood, genre, language, duration, creator];
  else if (category === "podcasts") item = [record.title, mood, genre, language, duration, creator];
  else item = [record.title, mood, genre, language, pages, creator];
  item.live = live;
  return item;
}
for (const [category, records] of Object.entries(window.OFFLINE_CATALOG || {})) {
  if (!DATA[category] || !Array.isArray(records)) continue;
  const byTitle = new Map(DATA[category].items.map(item => [String(item[0]).toLocaleLowerCase(), item]));
  for (const record of records) {
    if (!record?.title || !record?.id) continue;
    const localItem = offlineCatalogItem(category, record);
    const existing = byTitle.get(record.title.toLocaleLowerCase());
    if (existing) existing.live = {...localItem.live, localSeed:true};
    else {
      DATA[category].items.push(localItem);
      byTitle.set(record.title.toLocaleLowerCase(), localItem);
    }
  }
}
const categoryIcon = (key) => `<img src="artwork/categories/${CATEGORY_ART[key].icon}" alt="" aria-hidden="true">`;
const escapeHTML = (value) => String(value ?? "").replace(/[&<>"']/g, char => ({"&":"&amp;","<":"&lt;",">":"&gt;","\"":"&quot;","'":"&#39;"}[char]));
const safeImageUrl = (value) => {
  const url = String(value || "");
  if (/^(https:\/\/|artwork\/)/i.test(url)) return url;
  try { const parsed = new URL(url, document.baseURI); return parsed.origin === location.origin && /^https?:$/.test(parsed.protocol) ? parsed.href : ""; }
  catch { return ""; }
};
function fallbackImageFor(category, index, d = DATA[category]) {
  const candidate = d?.images?.[index] || d?.images?.[0] || "";
  if (candidate.startsWith("artwork/")) return candidate;
  if (category === "books") return "artwork/categories/books.svg";
  if (category === "events") return "artwork/categories/events-icon.svg";
  return `artwork/categories/${CATEGORY_ART[category]?.illustration || "books.svg"}`;
}
function assignImage(img, url) {
  if (!img || !url) return;
  const fallback = img.dataset.fallback || img.getAttribute("src") || "";
  if (!img.dataset.fallback) img.dataset.fallback = fallback;
  const fallbackURL = fallback ? new URL(fallback, document.baseURI).href : "";
  const target = safeImageUrl(url);
  if (!target) { if (fallbackURL) img.src = fallbackURL; return; }
  const targetURL = new URL(target, document.baseURI).href;
  img.onerror = () => img.classList.add("image-unavailable");
  if (fallbackURL) img.src = fallbackURL;
  if (targetURL === fallbackURL) return;
  if (!/^https:\/\//i.test(target)) { img.src = targetURL; return; }
  if (img.dataset.pendingImage === targetURL || img.dataset.loadedImage === targetURL) return;
  img.dataset.pendingImage = targetURL;
  const candidate = new Image();
  candidate.onload = () => {
    if (img.dataset.pendingImage !== targetURL) return;
    img.dataset.loadedImage = targetURL;
    img.dataset.pendingImage = "";
    img.classList.remove("image-unavailable");
    img.src = targetURL;
  };
  candidate.onerror = () => { if (img.dataset.pendingImage === targetURL) img.dataset.pendingImage = ""; };
  candidate.src = targetURL;
}

function homeImageMeta(item, category) {
  const live = item?.live || item || {};
  const parts = [];
  if (live.meta) parts.push(live.meta);
  else if (Number(live.rating) > 0) parts.push(`★ ${Number(live.rating).toFixed(1)}`);
  else if (live.metacritic) parts.push(`Metacritic ${live.metacritic}`);
  else if (live.rank) parts.push(live.chart ? `${live.chart} #${live.rank}` : `Chart #${live.rank}`);
  else if (live.views) parts.push(`${Number(live.views).toLocaleString()} views`);
  const time = live.runtime || live.duration;
  if (time) parts.push(time);
  else if (live.pages) parts.push(`${live.pages} pages`);
  else if (live.episodes) parts.push(`${live.episodes} episodes`);
  else if (live.price) parts.push(live.price);
  else if (live.year) parts.push(live.year);
  else if (live.date) parts.push(live.date);
  if (!parts.length && live.creator) parts.push(live.creator);
  if (!parts.length && live.network) parts.push(live.network);
  if (!parts.length && category === "books" && live.pages) parts.push(`${live.pages} pages`);
  return parts.join(" · ");
}

const HOME_FEATURES = {
  movies: [
    { title:"Stranger Things", label:"Stranger Things", image:DATA.movies.images[2], meta:"Netflix · Trending series" },
    { title:"Squid Game", label:"Squid Game", image:DATA.movies.images[0], meta:"Netflix · Global hit" }
  ],
  music: [
    { title:"Bairan", label:"Bairan", image:DATA.music.images[1], meta:"India · Haryanvi hit" },
    { title:"Kesariya", label:"Kesariya", image:DATA.music.images[3], meta:"India · Bollywood hit" }
  ],
  games: [
    { title:"Grand Theft Auto VI", label:"GTA 6", image:DATA.games.images[6], meta:"Rockstar · Open world", url:"https://www.rockstargames.com/VI" },
    { title:"Call of Duty 4: Modern Warfare", label:"Call of Duty", image:DATA.games.images[7], meta:"FPS · PC / Console", url:"https://store.steampowered.com/app/7940/Call_of_Duty_4_Modern_Warfare/" }
  ],
  books: [
    { title:"Atomic Habits", label:"Atomic Habits", image:DATA.books.images[1], meta:"James Clear · Bestseller" },
    { title:"Rich Dad Poor Dad", label:"Rich Dad Poor Dad", image:DATA.books.images[6], meta:"Robert Kiyosaki · Personal finance" }
  ],
  events: [
    { title:"Live music", label:"Live music", image:DATA.events.images[0], meta:"Concerts · India" },
    { title:"Comedy night", label:"Comedy night", image:DATA.events.images[1], meta:"Stand-up · India" }
  ]
};

function toast(message) {
  const el = $("toast");
  if (!el) return;
  el.textContent = message;
  el.classList.add("show");
  clearTimeout(toast.timer);
  toast.timer = setTimeout(() => el.classList.remove("show"), 2200);
}

function linkFor(d, title) {
  if (title?.live?.watch_url && /^https:\/\//i.test(title.live.watch_url)) return title.live.watch_url;
  const itemTitle = Array.isArray(title) ? title[0] : (title?.live?.title || title);
  const query = encodeURIComponent(itemTitle || "");
  if (d.name === "Movies & Series") return `https://www.justwatch.com/in/search?q=${query}`;
  if (title?.live?.url && /^https:\/\//i.test(title.live.url)) return title.live.url;
  if (d.name === "Music") return `https://music.youtube.com/search?q=${query}`;
  if (d.name === "Podcasts") return `https://open.spotify.com/search/${query}`;
  if (d.name === "Short Videos") return `https://www.youtube.com/results?search_query=${query}+shorts`;
  if (d.name === "Books") return `https://openlibrary.org/search?q=${query}`;
  if (d.name === "Events") return "https://in.bookmyshow.com/explore/events";
  if (d.name === "Games") {
    const official = {
      "Grand Theft Auto V": "https://www.rockstargames.com/gta-v",
      "Grand Theft Auto VI": "https://www.rockstargames.com/VI",
      "Minecraft": "https://www.minecraft.net/",
      "Roblox": "https://www.roblox.com/",
      "Fortnite": "https://www.fortnite.com/",
      "Counter-Strike 2": "https://www.counter-strike.net/",
      "EA Sports FC 26": "https://www.ea.com/games/ea-sports-fc/fc-26",
      "Call of Duty 4: Modern Warfare": "https://store.steampowered.com/app/7940/Call_of_Duty_4_Modern_Warfare/"
    };
    if (official[itemTitle]) return official[itemTitle];
  }
  return d.url.includes("search") || d.url.includes("search_query")
    ? d.url + encodeURIComponent(itemTitle)
    : d.url;
}

function discoveryLinks(category, item) {
  const title = Array.isArray(item) ? item[0] : item;
  const query = encodeURIComponent(title || "");
  const catalog = {
    movies: [["JustWatch", `https://www.justwatch.com/in/search?q=${query}`], ["IMDb", `https://www.imdb.com/find/?q=${query}`], ["YouTube trailers", `https://www.youtube.com/results?search_query=${query}+trailer`], ...(item?.live?.source === "Wikidata CC0" && item.live.source_url ? [["Wikidata", item.live.source_url]] : item?.live?.provider === "TVmaze" && item.live.source_url ? [["TVmaze", item.live.source_url]] : [])],
    music: [["Spotify", `https://open.spotify.com/search/${query}`], ["YouTube Music", `https://music.youtube.com/search?q=${query}`], ["Apple Music", item?.live?.url || `https://music.apple.com/search?term=${query}`]],
    games: [["Steam", item?.live?.url || `https://store.steampowered.com/search/?term=${query}`], ["Poki", `https://poki.com/search?q=${query}`], ["CrazyGames", `https://www.crazygames.com/search?query=${query}`], ["Playhop", `https://playhop.com/search?query=${query}`], ["Google Play", `https://play.google.com/store/search?q=${query}&c=games`]],
    shorts: [["YouTube", item?.live?.url || `https://www.youtube.com/results?search_query=${query}+shorts`], ["YouTube Shorts", `https://www.youtube.com/results?search_query=${query}+%23shorts`]],
    podcasts: [["Spotify", `https://open.spotify.com/search/${query}`], ["YouTube", `https://www.youtube.com/results?search_query=${query}+podcast`], ["Apple Podcasts", item?.live?.url || `https://podcasts.apple.com/search?term=${query}`]],
    books: [["Open Library", item?.live?.url || `https://openlibrary.org/search?q=${query}`], ["Google Play Books", `https://play.google.com/store/search?q=${query}&c=books`], ["Project Gutenberg", `https://www.gutenberg.org/ebooks/search/?query=${query}`]],
    events: [["BookMyShow", "https://in.bookmyshow.com/explore/events"], ["District", "https://www.district.in/events"], ["YouTube Live", `https://www.youtube.com/results?search_query=${query}+live+events`]]
  };
  const key = document.body.dataset.category || Object.keys(DATA).find(k => DATA[k] === category) || "movies";
  const links = [...(catalog[key] || [])];
  if (item?.live?.image_source_url) links.push([`Image source: ${item.live.image_source || "provider"}`, item.live.image_source_url]);
  return links.filter(([,url], index, all) => /^https:\/\//.test(url) && all.findIndex(pair => pair[1] === url) === index);
}

function savePick(title) {
  const key = "picko-watchlist";
  const saved = JSON.parse(localStorage.getItem(key) || "[]");
  if (!saved.includes(title)) {
    localStorage.setItem(key, JSON.stringify([...saved, title]));
    toast(`${title} saved to your watchlist`);
    const category = document.body.dataset.category;
    if (category) trackActivity(category, title, "save");
  } else {
    toast(`${title} is already saved`);
  }
}

function trackActivity(category, title, action = "select") {
  fetch("/api/track", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ category, title, action }) }).catch(() => {});
}

if ($("cards")) {
  $("cards").innerHTML = Object.entries(DATA).map(([key, d], index) => {
    const homeColors = ["#f8d9df","#ead4ed","#f8e9cc","#fdddcf","#d3ebee","#f6e5d2","#eeddef"];
    const metadata = ["Featured series","India trending hits","Featured games","Popular Shorts","Popular Shows","Reader favorites","Event photos · India"];
    const labels = ["Roll Movies","Roll Playlist","Roll Games","Roll Shorts","Roll Podcast","Roll Reads","Roll Events"];
    const featured = HOME_FEATURES[key];
    let imageList = featured ? featured.map(item => item.image) : d.images.slice(0, 2);
    if (key === "books" && !featured) imageList = [d.images[0],d.images[1]];
    if (key === "events" && !featured) imageList = [d.images[2],d.images[3]];
    const ornament = CATEGORY_ART[key].illustration;
    let preview;
    if (key === "shorts" || key === "events") {
      const titles = key === "shorts" ? d.items.slice(0,3).map(item => item[0]) : featured?.map(item => item.label) || ["Sufi Night","Open-Air Cinema"];
      const urls = key === "shorts" ? d.images.slice(0,3) : imageList;
      preview = `<div class="previews previews-strip ${key}">${urls.map((src,i)=>`<div class="home-thumb"><img src="${src}" data-fallback="${escapeHTML(fallbackImageFor(key,key === "events" ? i+2 : i,d))}" alt="${titles[i]}" loading="lazy"><span class="thumb-play">${key === "shorts" ? "▶" : ""}</span>${key === "events" ? `<span class="thumb-label">${titles[i]}</span>` : ""}</div>`).join("")}<span class="card-ornament" aria-hidden="true"><img src="artwork/categories/${ornament}" alt="" loading="lazy"></span></div>`;
    } else {
      preview = `<div class="previews"><div class="home-thumb-row">${imageList.map((src,i)=>`<div class="home-thumb-box"><img class="home-thumb" src="${src}" data-fallback="${escapeHTML(fallbackImageFor(key,i,d))}" alt="${escapeHTML(featured?.[i]?.label || d.items[i]?.[0] || `${d.name} featured ${i+1}`)}" loading="lazy"></div>`).join("")}</div><span class="card-ornament" aria-hidden="true"><img src="artwork/categories/${ornament}" alt="" loading="lazy"></span></div>`;
    }
    const featuredMeta = featured ? homeImageMeta(featured[0], key) : metadata[index];
    const chooseLabel = labels[index].replace(/^Roll /, "Browse ");
    return `<a class="category-card category-card-${key}" style="--card:${d.color};--card-bg:${homeColors[index]}" href="${key}.html">
      <h2>${d.name}</h2><span class="cat-icon">${categoryIcon(key)}</span>
      ${preview}
      <div class="card-meta"><span>${escapeHTML(featuredMeta || metadata[index])}</span><button type="button" data-roll-category="${key}" data-roll-label="${labels[index]}" data-choose-label="${chooseLabel}">${labels[index]}</button></div>
    </a>`;
  }).join("");
  $("cards").querySelectorAll("img[data-fallback]").forEach(img => {
    assignImage(img, img.getAttribute("src"));
  });

  $("rollCombo").addEventListener("click", () => {
    const keys = Object.keys(DATA);
    const key = keys[Math.floor(Math.random() * keys.length)];
    const items = DATA[key].items;
    const item = items[Math.floor(Math.random() * items.length)];
    localStorage.setItem("picko-mode", "roll");
    const button = $("rollCombo"); button.classList.add("rolling"); button.disabled = true;
    setTimeout(() => location.href = `${key}.html?search=${encodeURIComponent(item[0])}`, 560);
  });
  $("cards").addEventListener("click", event => {
    const button = event.target.closest("[data-roll-category]");
    if (!button) return;
    event.preventDefault();
    const key = button.dataset.rollCategory;
    const choose = localStorage.getItem("picko-mode") === "choose";
    const destination = choose
      ? `${key}.html`
      : `${key}.html?search=${encodeURIComponent(DATA[key].items[Math.floor(Math.random() * DATA[key].items.length)][0])}`;
    button.classList.add("rolling"); button.disabled = true;
    setTimeout(() => location.href = destination, 420);
  });
  function setHomeMode(mode) {
    const choose = mode === "choose";
    localStorage.setItem("picko-mode", choose ? "choose" : "roll");
    $("chooseMode").classList.toggle("active", choose);
    $("rollMode").classList.toggle("active", !choose);
    $("modeDescription").textContent = choose
      ? "Browse a category and choose a pick yourself."
      : "Roll a random pick from any category.";
    document.querySelectorAll("[data-roll-category]").forEach(button => {
      button.textContent = choose ? button.dataset.chooseLabel : button.dataset.rollLabel;
    });
  }
  setHomeMode(localStorage.getItem("picko-mode") || "roll");
  $("moodRange").addEventListener("input", event => {
    const mood = setPickoMoodLevel(Number(event.target.value) + 1);
    document.body.dataset.vibe = event.target.value;
    if ($("moodValue")) { $("moodValue").textContent = `Chill to Thrill · ${mood.name}`; event.target.setAttribute("aria-valuetext", mood.name); }
    if ($("moodHintName")) $("moodHintName").textContent = mood.name;
    event.target.style.setProperty("--mood-progress", `${Number(event.target.value) * 25}%`);
    document.querySelectorAll(".slider-dots i").forEach((dot,index)=>dot.classList.toggle("active",index===Math.round(Number(event.target.value)*1.5)));
  });
  $("moodRange").value = String(getPickoMoodLevel() - 1);
  $("moodRange").dispatchEvent(new Event("input"));
  const eveningCombos = [
    { movie:"Stranger Things", playlist:"Blinding Lights · The Weeknd", food:"Masala popcorn" },
    { movie:"Squid Game", playlist:"Korean thriller soundtrack mix", food:"Spicy popcorn" },
    { movie:"The Bear", playlist:"Late-night jazz playlist", food:"Garlic bread" },
    { movie:"Dune: Part Two", playlist:"Cinematic ambient mix", food:"Chilli-lime popcorn" }
  ];
  let lastEveningCombo = -1;
  $("watch-list").addEventListener("click", event => {
    if (event.target.closest(".evening")) {
      let index = Math.floor(Math.random() * eveningCombos.length);
      if (eveningCombos.length > 1 && index === lastEveningCombo) index = (index + 1 + Math.floor(Math.random() * (eveningCombos.length - 1))) % eveningCombos.length;
      lastEveningCombo = index;
      const combo = eveningCombos[index];
      const description = `🎞 ${combo.movie} · 🎧 ${combo.playlist} · 🍿 ${combo.food}`;
      $("eveningCombo").textContent = description;
      localStorage.setItem("picko-evening-combo", JSON.stringify(combo));
      toast(`Tonight: ${combo.movie} · ${combo.playlist} · ${combo.food}`);
    }
  });
  $("chooseMode").addEventListener("click", (event) => {
    setHomeMode(event.currentTarget.id === "chooseMode" ? "choose" : "roll");
  });
  $("rollMode").addEventListener("click", (event) => {
    setHomeMode(event.currentTarget.id === "rollMode" ? "roll" : "choose");
  });
  Object.entries(DATA).forEach(([key, data]) => {
    const params = new URLSearchParams({category:key, page:"1"});
    fetch(`/api/discover?${params}`).then(r => r.ok ? r.json() : null).catch(error => ({error})).then(result => {
      const card = document.querySelector(`.category-card-${key}`);
      if (!card) return;
      const media = card.querySelectorAll(".home-thumb-box img, .previews-strip .home-thumb img");
      const featured = HOME_FEATURES[key];
      if (!result?.items?.length && !featured) {
        card.querySelector(".card-meta span").textContent = result?.needs_key ? "Live source needs a key · showing local picks" : "Local catalog · offline-ready";
        card.title = result?.needs_key ? `${result.source} · ${result.key_note || `${result.needs_key} enables in-app live results`}` : result?.error ? `The live API is unreachable. Local picks are shown. ${result.error.message || ""}` : (result?.error || "No live results returned");
      }
      const localPicks = data.items.slice(0, media.length).map((entry,index) => ({
        title: entry[0],
        genre: entry[2],
        year: entry.live?.year || (/^(18|19|20)\d{2}$/.test(String(entry[4])) ? entry[4] : ""),
        creator: entry.live?.creator,
        image: entry.live?.image || (entry.live?.local ? `artwork/categories/${CATEGORY_ART[key].illustration}` : fallbackImageFor(key,index,data))
      }));
      const picks = featured || (result?.items?.length ? result.items : localPicks);
      picks.slice(0, media.length).forEach((item,index) => {
        const img = media[index];
        const image = safeImageUrl(item.image);
        if (image) assignImage(img, image);
        img.alt = item.label || item.title || data.name;
        const box = img.closest(".home-thumb-box") || img.closest(".home-thumb");
        let label = box?.querySelector(".home-cover-label, .thumb-label");
        if (box && !label) { label = document.createElement("span"); label.className = box.classList.contains("home-thumb") ? "thumb-label" : "home-cover-label"; box.append(label); }
        if (label && key !== "events") { label.textContent = item.label || item.title || ""; label.hidden = false; }
        if (box) {
          let meta = box.querySelector(".home-cover-meta");
          if (!meta) { meta = document.createElement("small"); meta.className = "home-cover-meta"; box.append(meta); }
          meta.textContent = homeImageMeta(item, key);
          meta.hidden = !meta.textContent;
        }
      });
      if (featured) {
        card.querySelector(".card-meta span").textContent = homeImageMeta(featured[0], key);
        card.title = `Featured picks · ${featured.map(item => item.label).join(" and ")}`;
      } else if (result?.items?.length) {
        card.querySelector(".card-meta span").textContent = homeImageMeta(result.items[0], key) || `Live picks · ${result.items.length}`;
        card.dataset.liveSource = result.source || "Live catalog";
        card.title = `${result.source || "Live catalog"} · Updated ${result.updated_at || "just now"}`;
      } else if (!result?.needs_key) card.querySelector(".card-meta span").textContent = "Local catalog · offline-ready";
      if (["movies","music","games"].includes(key)) {
        const trend = document.querySelector(`.trending-chip a[data-category="${key}"]`);
        const lead = picks[0];
        if (trend && lead) {
          const targetUrl = lead.url || linkFor(data, lead.title);
          if (/^https:\/\//i.test(targetUrl || "")) trend.href = targetUrl;
          const thumb = trend.querySelector("img");
          const liveImage = safeImageUrl(lead.image);
          if (thumb && liveImage) assignImage(thumb, liveImage);
          trend.querySelector("em").textContent = lead.label || lead.title || data.name;
        }
      }
    });
  });
}

if ($("picks")) {
  const type = new URLSearchParams(location.search).get("type") || document.body.dataset.category;
  const d = DATA[type] || DATA.movies;
  const key = type in DATA ? type : "movies";
  const seedItems = d.items.slice();
  const fallbackForItem = (item, index) => {
    if (item?.live?.local && !item.live.localSeed) return `artwork/categories/${CATEGORY_ART[key].illustration}`;
    if (key !== "movies") return fallbackImageFor(key, index, d);
    const seedIndex = seedItems.findIndex(seed => seed[0].toLowerCase() === String(item?.[0] || "").toLowerCase());
    return seedIndex >= 0 ? fallbackImageFor(key, seedIndex, d) : "artwork/categories/movies-and-series.svg";
  };
  document.body.dataset.category = key;
  let shown = d.items.slice();
  let selectedIndex = 0;
  let liveNextPage = 1;
  let liveHasMore = false;
  let liveCursor = "";
  let liveRegion = "IN";
  let visiblePicks = 6;
  const liveQuery = new URLSearchParams(location.search).get("search") || "";
  document.documentElement.style.setProperty("--c", d.color);
  document.body.style.setProperty("--c", d.color);
  $("categoryTitle").textContent = d.name;
  $("categoryIcon").innerHTML = categoryIcon(key);
  $("resultsTitle").textContent = d.name === "Books" ? "Your Library Picks" : d.name === "Movies & Series" ? "Choose a Pick" : `${d.name} Picks`;
  const categoryArt = document.createElement("img");
  categoryArt.className = "category-art";
  categoryArt.src = `artwork/categories/${CATEGORY_ART[key].illustration}`;
  categoryArt.alt = "";
  categoryArt.setAttribute("aria-hidden", "true");
  $("resultsTitle").insertAdjacentElement("beforebegin", categoryArt);

  $("categoryChips").innerHTML = Object.entries(DATA).map(([k, item]) =>
    `<button type="button" class="category-chip ${k === key ? "active" : ""}" data-key="${k}">${item.name}</button>`
  ).join("");
  $("categoryChips").querySelectorAll("button").forEach(button => {
    button.addEventListener("click", () => location.href = `${button.dataset.key}.html`);
  });

  const facetValues = (item, label) => {
    const live = item.live || {};
    const staticItem = !live.id || live.localSeed;
    if (/mood/i.test(label)) return [live.mood, ...(staticItem ? [item[1]] : [])].filter(Boolean);
    if (/activity/i.test(label)) return [live.activity].filter(Boolean);
    if (/genre|topic|event type|play style/i.test(label)) {
      const genres = live.genres?.length ? live.genres : [live.genre];
      return [...genres, ...(live.game_modes || []), ...(live.subjects || []), ...(live.tags || []), ...(staticItem && !live.local ? [item[2]] : [])].filter(Boolean);
    }
    if (/language/i.test(label)) return [live.language, ...(staticItem ? [item[3]] : [])].filter(Boolean);
    if (/artist|host|creator|author|company/i.test(label)) return [live.creator, live.author, live.publisher, live.network, ...(staticItem ? [item[5]] : [])].filter(Boolean);
    if (/who.s watching/i.test(label)) return live.audience || [];
    if (/city/i.test(label)) return [live.city, ...(staticItem ? [item[3]] : [])].filter(Boolean);
    if (/streaming service/i.test(label)) return [...(live.watch_providers || []), live.network, ...(staticItem ? [item[6]] : [])].filter(Boolean);
    if (/device/i.test(label)) return live.platforms?.length ? live.platforms : (staticItem ? [item[3]] : []);
    if (/price|budget/i.test(label)) {
      const rawPrice = live.price ?? (staticItem ? item[4] : null);
      if (rawPrice == null || rawPrice === "") return [];
      const text = String(rawPrice).toLowerCase();
      if (/\bfree\b/.test(text)) return ["Free"];
      const amount = typeof rawPrice === "number" ? rawPrice : Number(text.replace(/[^\d.]/g, ""));
      if (!Number.isFinite(amount)) return [];
      return amount === 0 ? ["Free"] : /budget/i.test(label) ? [amount < 500 ? "Under ₹500" : "₹500+"] : ["Paid"];
    }
    if (/runtime|length|free time|pages/i.test(label)) return [live.runtime, live.duration, live.pages, ...(staticItem ? [item[4]] : [])].filter(value => value != null && value !== "");
    if (/release era/i.test(label)) return [live.year, ...(staticItem ? [item[5]] : [])].filter(Boolean);
    if (/age rating/i.test(label)) return [live.certification].filter(Boolean);
    if (/date/i.test(label)) return [live.date].filter(Boolean);
    return [];
  };
  const activeFilters = (ignoreLabel = "") => [...document.querySelectorAll(".filter-options")].map(group => ({
    label: group.dataset.label,
    value: group.querySelector("button.active")?.textContent,
    isDefault: group.querySelector("button.active") === group.querySelector("button") || group.querySelector("button.active")?.textContent.startsWith("Any ")
  })).filter(option => option.value && !option.isDefault && option.label !== ignoreLabel);
  const filterMatches = (item, label, value) => {
    const live = item.live || {};
    const values = facetValues(item, label).map(entry => String(entry).toLowerCase());
    const text = [item[0], item[1], item[2], item[3], item[4], item[5], live.description, live.genre, ...(live.genres || []), ...(live.tags || []), ...(live.subjects || []), live.creator, live.author, live.network, live.city, live.language, live.status].filter(Boolean).join(" ").toLowerCase();
    const wanted = value.toLowerCase();
    if (/genre|topic|event type|play style/i.test(label)) return values.some(entry => entry.includes(wanted) || wanted.includes(entry));
    if (/who.s watching/i.test(label)) {
      if ((live.audience || []).some(entry => String(entry).toLowerCase() === wanted)) return true;
      const genres = [live.genre, ...(live.genres || []), item[2]].filter(Boolean).join(" ").toLowerCase();
      if (wanted === "solo") return true;
      if (wanted === "family") return /^(g|pg|tv-y|tv-g|tv-pg)(-|$)/i.test(live.certification || "") || /family|animation|kids/.test(genres);
      if (wanted === "date night") return /romance|romantic|comedy/.test(genres);
      if (wanted === "friends") return /action|adventure|comedy|sports|co-op/.test(genres);
      return false;
    }
    if (/language|artist|host|creator|author|company|city|streaming service|device|age rating/i.test(label)) return values.some(entry => entry.includes(wanted));
    if (/release era/i.test(label)) return wanted === "new releases" ? Number(live.year) >= new Date().getFullYear()-2 : wanted === "classics" ? Number(live.year) > 0 && Number(live.year) < new Date().getFullYear()-10 : values.some(entry => entry.includes(wanted));
    if (/mood/i.test(label)) {
      if (values.some(entry => entry === wanted)) return true;
      const moods = {happy:"comedy funny feel-good upbeat joyful", calm:"calm relaxing gentle peaceful", relaxed:"calm relaxing gentle peaceful", cozy:"cozy warm feel-good", thrill:"thriller action suspense horror crime", thrilling:"thriller action suspense horror crime", emotional:"drama romance family", thoughtful:"documentary biography drama"};
      return (moods[wanted] || wanted).split(" ").some(term => text.includes(term));
    }
    if (/activity/i.test(label)) {
      const activities = {work:"focus concentration ambient classical instrumental", workout:"energetic upbeat dance metal workout", drive:"road trip driving upbeat pop", relax:"calm relaxing slow acoustic ambient"};
      return (activities[wanted] || wanted).split(" ").some(term => text.includes(term));
    }
    if (/runtime|length|free time|pages/i.test(label)) {
      const quantity = value => {
        const source = String(value || "").toLowerCase();
        const hours = Number((source.match(/(\d+(?:\.\d+)?)\s*(?:h|hr|hour)/) || [])[1] || 0);
        const minutes = Number((source.match(/(\d+(?:\.\d+)?)\s*(?:m|min)/) || [])[1] || 0);
        if (hours || minutes && /h|hr|hour/.test(source)) return hours * 60 + minutes;
        return Number((source.match(/\d+(?:\.\d+)?/) || [])[0]) || 0;
      };
      const source = live.runtime || live.duration || live.pages || (!live.id || live.localSeed ? item[4] : "") || "";
      const amount = quantity(source);
      if (!amount) return text.includes(wanted);
      const threshold = quantity(wanted) || 90;
      if (/under/i.test(wanted)) return amount < threshold;
      if (/over|\+|400/i.test(wanted)) return amount >= (quantity(wanted) || 120);
      const range = wanted.match(/(\d+)\s*[–-]\s*(\d+)/);
      return range ? amount >= Number(range[1]) && amount <= Number(range[2]) : text.includes(wanted);
    }
    if (/price|budget/i.test(label)) {
      const rawPrice = live.price ?? (!live.id || live.localSeed ? item[4] : null);
      const hasPrice = rawPrice != null && rawPrice !== "";
      const amount = hasPrice ? (typeof rawPrice === "number" ? rawPrice : Number(String(rawPrice).replace(/[^\d.]/g, ""))) : NaN;
      if (wanted === "free") return values.includes("free") || hasPrice && amount === 0;
      if (wanted === "paid") return values.includes("paid") || hasPrice && Number.isFinite(amount) && amount > 0;
      if (/under\s*₹?500/i.test(wanted)) return hasPrice && Number.isFinite(amount) && amount > 0 && amount < 500;
      if (/₹?500\+|500\s*and\s*up/i.test(wanted)) return hasPrice && Number.isFinite(amount) && amount >= 500;
      return false;
    }
    if (/date/i.test(label)) return wanted.includes("tonight") ? live.date === new Date().toISOString().slice(0,10) : text.includes(wanted);
    return text.includes(wanted);
  };
  const optionHasMatches = (label, option) => {
    if (/^any\b/i.test(option)) return true;
    const otherFilters = activeFilters(label);
    return d.items.some(item => otherFilters.every(filter => filterMatches(item, filter.label, filter.value)) && filterMatches(item, label, option));
  };
  const renderFilters = () => {
    const previous = new Map([...document.querySelectorAll(".filter-options")].map(group => [group.dataset.label, group.querySelector("button.active")?.textContent]));
    $("filters").innerHTML = d.filters.map(([label, baseOptions], groupIndex) => {
      const dynamicCounts = new Map();
      d.items.flatMap(item => facetValues(item, label)).map(String).filter(Boolean).forEach(value => dynamicCounts.set(value, (dynamicCounts.get(value) || 0) + 1));
      const dynamic = [...dynamicCounts.keys()].filter(value => !baseOptions.some(option => option.toLowerCase() === value.toLowerCase())).sort((a, b) => dynamicCounts.get(b) - dynamicCounts.get(a)).slice(0, 40);
      const options = [...baseOptions, ...dynamic];
      const selectedOption = previous.get(label);
      const selected = selectedOption && options.includes(selectedOption) && optionHasMatches(label, selectedOption) ? selectedOption : options[0];
      return `<details class="filter-group" ${groupIndex < 4 ? "open" : ""}><summary>${label}</summary><div class="filter-options" data-label="${escapeHTML(label)}">${options.map((option, i) =>
        `<button type="button" class="${option === selected ? "active" : ""}" data-filter="${escapeHTML(label)}" ${optionHasMatches(label, option) || option === selected ? "" : "disabled title=\"No local catalog records match this option with the current filters\""}>${escapeHTML(option)}</button>`).join("")}</div></details>`;
    }).join("");
  };
  renderFilters();
  const updateFilterAvailability = () => {
    document.querySelectorAll(".filter-options").forEach(group => {
      const label = group.dataset.label;
      group.querySelectorAll("button").forEach(button => {
        const available = /^any\b/i.test(button.textContent) || button.classList.contains("active") || optionHasMatches(label, button.textContent);
        button.disabled = !available;
        button.title = available ? "" : "No local catalog records match this option with the current filters";
      });
    });
  };
  const filterPanel = document.querySelector(".filter-panel");
  const filterActions = document.querySelector(".filter-actions");
  const filterToggle = document.createElement("button");
  filterToggle.type = "button";
  filterToggle.className = "filter-toggle";
  filterToggle.id = "filterToggle";
  filterToggle.innerHTML = `<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 5h16l-6.2 7.1v5.4l-3.6 1.8v-7.2L4 5Z"/></svg><span>Filters</span>`;
  filterToggle.setAttribute("aria-controls", "filterPanel");
  filterToggle.setAttribute("aria-expanded", "false");
  document.querySelector(".results-heading > div:last-child").prepend(filterToggle);
  filterPanel.id = "filterPanel";
  filterPanel.setAttribute("aria-hidden", "true");
  const panelTitle = filterPanel.querySelector(".panel-title");
  const closeFilters = document.createElement("button");
  closeFilters.type = "button";
  closeFilters.className = "filter-close";
  closeFilters.setAttribute("aria-label", "Close filters");
  closeFilters.textContent = "×";
  panelTitle.append(closeFilters);
  const applyFilters = document.createElement("button");
  applyFilters.type = "button";
  applyFilters.className = "apply-filters";
  applyFilters.textContent = "Apply filters";
  filterActions.prepend(applyFilters);
  const filterBackdrop = document.createElement("button");
  filterBackdrop.type = "button";
  filterBackdrop.className = "filter-backdrop";
  filterBackdrop.setAttribute("aria-label", "Close filters");
  document.body.append(filterBackdrop);
  const updateFilterCount = () => {
    const count = [...document.querySelectorAll(".filter-options")].filter(group => {
      const selected = group.querySelector("button.active");
      return selected && selected !== group.querySelector("button");
    }).length;
    filterToggle.querySelector("span").textContent = count ? `Filters (${count})` : "Filters";
    applyFilters.textContent = count ? `Apply filters (${count})` : "Apply filters";
  };
  const setFilterDrawer = (open, returnFocus = true) => {
    document.body.classList.toggle("filters-open", open);
    filterPanel.setAttribute("aria-hidden", String(!open));
    filterToggle.setAttribute("aria-expanded", String(open));
    if (open) closeFilters.focus();
    else if (returnFocus) filterToggle.focus();
  };
  filterToggle.addEventListener("click", () => setFilterDrawer(true));
  closeFilters.addEventListener("click", () => setFilterDrawer(false));
  filterBackdrop.addEventListener("click", () => setFilterDrawer(false));
  document.addEventListener("keydown", event => {
    if (event.key === "Escape" && document.body.classList.contains("filters-open")) setFilterDrawer(false);
  });
  updateFilterCount();

  function renderDetails(index) {
    const item = shown[index];
    if (!item) {
      $("details").classList.add("empty");
      $("details").innerHTML = `<p>No picks match these filters. Clear a filter or try another value.</p>`;
      return;
    }
    $("details").classList.remove("empty");
    const fallbackImage = fallbackForItem(item, index);
    const image = safeImageUrl(item.live?.image || fallbackImage);
    const title = item[0];
    const mood = item[1];
    const genre = item[2];
    const language = item[3];
    const duration = item.live?.duration || (item.live?.pages ? `${item.live.pages} pages` : "");
    const live = item.live || {};
    const extra = live.creator || live.author || (live.local ? "" : item[5]);
    const rating = live.rating != null ? `★ ${Number(live.rating).toFixed(1)}${["books","music","podcasts"].includes(key) ? "/5" : "/10"}` : live.rating_text || (live.metacritic ? `Metacritic ${live.metacritic}/100` : "");
    const ratingSource = live.rating_source || live.provider || "";
    const audience = live.rating_count ? `${Number(live.rating_count).toLocaleString()} ratings` : live.views ? `${Number(live.views).toLocaleString()} views` : "";
    const chart = live.rank ? `${live.chart || "Chart"} #${live.rank}` : "";
    const ratingFacts = [audience, live.likes ? `${Number(live.likes).toLocaleString()} likes` : "", chart].filter(Boolean).join(" · ");
    const detailsFacts = [...new Set([
      mood, genre, language, duration, extra, live.year, live.date, live.time, live.runtime,
      live.episodes ? `${live.episodes} episodes` : "", live.watch_providers?.join(", "),
      live.venue, live.city, live.developer, live.publisher,
      live.price != null ? `${live.currency || ""}${live.price}` : "",
      live.local ? `Metadata: ${live.source}` : ""
    ].filter(Boolean))];
    const about = live.description || (!live.id
      ? "Open a connected platform below to browse current videos, listings, and availability."
      : `A ${String(genre).toLowerCase()} pick for a ${String(mood).toLowerCase()} mood. Check its details, save it for later, or let PICKO choose another one.`);
    $("details").className = "detail-panel";
    $("details").innerHTML = `
      <span class="detail-kicker">SELECTED PICK · Current Roll</span>
      <div class="detail-cover"><img class="detail-art" src="${escapeHTML(fallbackImage)}" data-image="${escapeHTML(image)}" data-fallback="${escapeHTML(fallbackImage)}" alt="${escapeHTML(title)} artwork"></div>
      <h2>${escapeHTML(title)}</h2>
      <div class="detail-rating-row">
        <strong class="detail-rating">${escapeHTML(rating || "Rating unavailable")}</strong>
        <span>${escapeHTML([ratingSource, ratingFacts].filter(Boolean).join(" · "))}</span>
      </div>
      <div class="detail-meta">${detailsFacts.map(fact => `<span>${escapeHTML(fact)}</span>`).join('<i aria-hidden="true">·</i>')}</div>
      <section class="detail-about">
        <h3>About</h3>
        <p>${escapeHTML(about)}</p>
      </section>
      <div class="detail-actions">
        <a class="start-action" href="${escapeHTML(linkFor(d, item))}" target="_blank" rel="noopener">▶ Start now</a>
        <button type="button" id="detailSave">♢ Save to Watchlist</button>
        <button type="button" id="detailRate">★ Rate this pick</button>
      </div>
      <div class="provider-links"><span>Explore on</span>${discoveryLinks(key, item).map(([label,url]) => `<a href="${escapeHTML(url)}" target="_blank" rel="noopener">${escapeHTML(label)}</a>`).join("")}</div>`;
    $("details").querySelectorAll(".detail-art").forEach(img => assignImage(img, img.dataset.image || img.src));
    $("detailSave").addEventListener("click", () => savePick(title));
    if (live.id && !live.local && !live.details_loaded && ["movies", "games", "music", "podcasts", "books"].includes(key)) {
      live.details_loaded = true;
      fetch(`/api/details?category=${encodeURIComponent(key)}&id=${encodeURIComponent(live.id)}`).then(r => r.ok ? r.json() : null).then(info => {
        if (!info || shown[selectedIndex] !== item) return;
        Object.assign(item.live, info);
        renderDetails(selectedIndex);
      }).catch(() => {});
    }
    $("detailRate").addEventListener("click", (event) => {
      const rating = Number(prompt(`Rate ${title} from 1 to 5:`));
      if (!Number.isInteger(rating) || rating < 1 || rating > 5) return;
      const ratings = JSON.parse(localStorage.getItem("picko-ratings") || "{}");
      ratings[title] = rating;
      localStorage.setItem("picko-ratings", JSON.stringify(ratings));
      event.currentTarget.textContent = `★ Rated ${rating}/5`;
      toast("Your rating was saved on this device");
    });
  }

  function renderPicks() {
    if (!shown.length) {
      $("picks").innerHTML = `<div class="empty-results">No picks match these filters. Clear a filter or try another value.</div>`;
      const moreButton = $("loadMorePicks");
      if (moreButton) moreButton.hidden = true;
      return;
    }
    $("picks").innerHTML = shown.slice(0, visiblePicks).map((item, index) => {
      const fallbackImage = fallbackForItem(item, index);
      const image = safeImageUrl(item.live?.image || fallbackImage);
      const rating = item.live?.rating != null ? `★ ${Number(item.live.rating).toFixed(1)}` : item.live?.rating_text || (item.live?.metacritic ? `Metacritic ${item.live.metacritic}` : "");
      const metric = item.live?.views ? `${Number(item.live.views).toLocaleString()} views` : item.live?.rank ? `${item.live.chart || "Chart"} #${item.live.rank}` : item.live?.year || "";
      const meta = [item[1], item[2], item.live?.creator || item.live?.author || item.live?.venue || item[3], rating, metric,
        item.live?.duration || (item.live?.pages ? `${item.live.pages} pages` : "")].filter(Boolean).join(" · ");
      return `<article class="pick-card ${index === selectedIndex ? "selected" : ""}" data-index="${index}">
        <div class="pick-image">
          <img class="pick-art" src="${escapeHTML(fallbackImage)}" data-image="${escapeHTML(image)}" data-fallback="${escapeHTML(fallbackImage)}" alt="${escapeHTML(item[0])} artwork" loading="lazy">
          <button type="button" class="pick-tag" aria-label="Roll for next suggestion" title="Roll for next suggestion">↻</button>
        </div>
        <div class="pick-info">
          <h3>${escapeHTML(item[0])}</h3>
          <p>${escapeHTML(meta)}</p>
          <button type="button" data-open="${index}">View details</button>
        </div>
      </article>`;
    }).join("");
    $("picks").querySelectorAll(".pick-art").forEach(img => assignImage(img, img.dataset.image || img.src));
    $("picks").querySelectorAll("[data-open]").forEach(button => {
      button.addEventListener("click", () => {
        selectedIndex = Number(button.dataset.open);
        trackActivity(key, shown[selectedIndex][0], "select");
        renderPicks();
        renderDetails(selectedIndex);
      });
    });
    $("picks").querySelectorAll(".pick-tag").forEach((button, index) => {
      button.addEventListener("click", () => {
        const next = (index + 1) % shown.length;
        [shown[index], shown[next]] = [shown[next], shown[index]];
        renderPicks();
        renderDetails(index);
      });
    });
    const moreButton = $("loadMorePicks");
    if (moreButton) moreButton.hidden = !(liveHasMore || visiblePicks < shown.length);
  }

  let seenStorageKey = `picko-seen:${key}`;
  const itemIdentity = item => String(item.live?.id || item[0]).toLocaleLowerCase();
  const readSeenItems = () => {
    try {
      const saved = JSON.parse(localStorage.getItem(seenStorageKey) || "[]");
      return new Set(Array.isArray(saved) ? saved : []);
    } catch {
      localStorage.removeItem(seenStorageKey);
      return new Set();
    }
  };
  const saveSeenItems = seen => localStorage.setItem(seenStorageKey, JSON.stringify([...seen]));
  const shuffleItems = items => {
    for (let i = items.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      [items[i], items[j]] = [items[j], items[i]];
    }
    return items;
  };
  function refreshPicks({rotate = false} = {}) {
    const active = activeFilters();
    const moodLevel = Number(localStorage.getItem("picko-mood") || 2);
    const preferredMood = moodLevel < 2 ? ["calm","relaxed","cozy"] : moodLevel > 2 ? ["thrill","thrilling","adventure"] : [];
    const query = liveQuery.toLowerCase();
    const pool = d.items.filter(item => {
      const searchable = [item[0], item[1], item[2], item[3], item[4], item[5], item.live?.creator, item.live?.author, item.live?.genre, ...(item.live?.genres || [])].filter(Boolean).join(" ").toLowerCase();
      return (!query || searchable.includes(query)) && active.every(filter => filterMatches(item, filter.label, filter.value));
    });
    const moodSorted = pool.slice().sort((a, b) =>
      Number(preferredMood.some(mood => `${a[1]} ${a[2]} ${a.live?.genre || ""} ${a.live?.description || ""}`.toLowerCase().includes(mood))) -
      Number(preferredMood.some(mood => `${b[1]} ${b[2]} ${b.live?.genre || ""} ${b.live?.description || ""}`.toLowerCase().includes(mood))));
    seenStorageKey = `picko-seen:${key}`;
    if (rotate) {
      const seen = readSeenItems();
      let unseen = moodSorted.filter(item => !seen.has(itemIdentity(item)));
      if (!unseen.length && moodSorted.length) {
        seen.clear();
        unseen = moodSorted;
      }
      shown = shuffleItems(unseen);
      visiblePicks = Math.min(6, shown.length);
      shown.slice(0, visiblePicks).forEach(item => seen.add(itemIdentity(item)));
      saveSeenItems(seen);
    } else {
      shown = moodSorted;
      visiblePicks = Math.min(6, shown.length);
    }
    selectedIndex = 0;
    renderPicks();
    renderDetails(0);
    if ($("dataStatus") && !$("dataStatus").classList.contains("unavailable")) {
      $("dataStatus").textContent = `${pool.length} local and cached picks match · showing ${visiblePicks}`;
    }
  }

  $("resetFilters").addEventListener("click", () => {
    document.querySelectorAll(".filter-options").forEach(group => {
      group.querySelectorAll("button").forEach((button, i) => button.classList.toggle("active", i === 0));
    });
    updateFilterAvailability();
    refreshPicks({rotate:true});
    updateFilterCount();
    setFilterDrawer(false);
    toast("Filters reset");
  });
  $("filters").addEventListener("click", (event) => {
    if (!event.target.matches(".filter-options button")) return;
    if (event.target.disabled) return;
    event.target.parentElement.querySelectorAll("button").forEach(b => b.classList.remove("active"));
    event.target.classList.add("active");
    updateFilterAvailability();
    updateFilterCount();
  });
  applyFilters.addEventListener("click", () => {
    setFilterDrawer(false);
    refreshPicks({rotate:true});
    toast("Filters applied to the local catalog");
  });
  $("refreshPicks").addEventListener("click", () => refreshPicks({rotate:true}));
  $("rollDie").addEventListener("click", () => {
    selectedIndex = Math.floor(Math.random() * shown.length);
    renderPicks();
    renderDetails(selectedIndex);
  });
  $("surpriseMe").addEventListener("click", () => refreshPicks({rotate:true}));
  $("pickByVibe").addEventListener("click", () => {
    const mood = document.querySelector('.filter-options button.active');
    if (mood) { refreshPicks({rotate:true}); selectedIndex = 0; setFilterDrawer(false); toast(`Picks matched to ${mood.textContent.toLowerCase()} vibes`); }
  });
  $("chooseRoll").addEventListener("click", () => {
    const rolled = $("chooseRoll").classList.toggle("rolled");
    $("chooseRoll").innerHTML = rolled ? "⚄ <span>Roll Mode On</span>" : "◇ <span>Choose vs. Roll</span>";
    toast(rolled ? "Roll mode is on" : "Choose a pick or roll the die");
    localStorage.setItem("picko-mode", rolled ? "roll" : "choose");
    if (rolled && shown.length) {
      selectedIndex = Math.floor(Math.random() * shown.length);
      renderPicks(); renderDetails(selectedIndex);
      trackActivity(key, shown[selectedIndex][0], "select");
    }
  });

  const trendIds = [0, 1, 2, 3, 4, 5];
  const renderStrip = (id, ids, counts = {}) => {
    $(id).querySelector("div").innerHTML = ids.map(i => {
      const item = d.items[i % d.items.length];
      const count = counts[item[0]] || 0;
      const fallbackImage = fallbackForItem(item, i % d.images.length);
      const image = safeImageUrl(item.live?.image || fallbackImage);
      return `<div class="mini-pick"><div><img class="mini-art" src="${escapeHTML(fallbackImage)}" data-image="${escapeHTML(image)}" data-fallback="${escapeHTML(fallbackImage)}" alt="" loading="lazy"></div><span>${escapeHTML(item[0])}${count ? ` · ${count} picks` : ""}</span></div>`;
    }).join("");
    $(id).querySelectorAll(".mini-art").forEach(img => assignImage(img, img.dataset.image || img.src));
  };
  renderStrip("trendingStrip", trendIds);
  renderStrip("classicStrip", [5, 1, 0, 4, 2, 3]);
  async function fetchLive({page=1, append=false, query=liveQuery}={}) {
    const params = new URLSearchParams({category:key, page:String(page)});
    if (query) params.set("q", query);
    if (append && liveCursor) params.set("cursor", liveCursor);
    const status = $("dataStatus");
    if (status) status.textContent = "Updating live catalog…";
    try {
      const response = await fetch(`/api/discover?${params}`);
      const result = await response.json();
      if (!response.ok) throw new Error(result.error || "Live catalog unavailable");
      const tmdbCredit = $("tmdb-credit");
      if (tmdbCredit) tmdbCredit.hidden = key !== "movies" || !/TMDB/i.test(result.source || "");
      if (!result.items?.length) {
        if (status) {
          const localCount = d.items.filter(item => item.live?.local || !item.live?.id).length;
          status.textContent = `LOCAL CATALOG · ${localCount} records${result.needs_key ? " · live key not configured" : ""}`;
          status.title = result.error || result.key_note || result.source || "Offline catalog available";
          status.classList.toggle("needs-key", !!result.needs_key);
          status.classList.remove("unavailable");
        }
        if (!append && shown[0]) trackActivity(key, shown[0][0], "view");
        return false;
      }
      const liveItems = result.items.map(record => {
        const genres = Array.isArray(record.genres) ? record.genres.join(", ") : record.genre || d.name;
        const platformText = Array.isArray(record.platforms) ? record.platforms.join(", ") : "";
        const value = [record.title, record.mood || "Trending", genres, record.language || record.city || platformText, record.runtime || record.duration || record.pages || record.year || "", record.creator || record.author || record.venue || ""];
        value.live = record;
        return value;
      });
      const localItems = d.items.filter(item => item.live?.local || !item.live?.id);
      const queryText = query.trim().toLowerCase();
      const matchingLocalItems = queryText ? localItems.filter(item =>
        [item[0], item[1], item[2], item[3], item[4], item[5], item.live?.creator, item.live?.author, item.live?.genre, ...(item.live?.genres || [])]
          .filter(Boolean).join(" ").toLowerCase().includes(queryText)) : localItems;
      const mergedItems = [];
      const titles = new Set();
      for (const item of [...liveItems, ...(append ? d.items : matchingLocalItems)]) {
        const title = String(item[0] || "").trim();
        const normalizedTitle = title.toLocaleLowerCase();
        if (!title || titles.has(normalizedTitle)) continue;
        titles.add(normalizedTitle);
        mergedItems.push(item);
      }
      d.items = mergedItems;
      liveHasMore = !!result.has_more;
      liveCursor = result.next_page_token || "";
      liveRegion = result.region || liveRegion;
      liveNextPage = append ? page : 1;
      renderFilters();
      updateFilterCount();
      if (append) {
        refreshPicks({rotate:true});
      } else if (queryText && !shown.length) refreshPicks({rotate:true});
      selectedIndex = 0;
      if (status) {
        const localCount = d.items.filter(item => item.live?.local || !item.live?.id).length;
        status.textContent = `LOCAL CATALOG · ${localCount} records · live source: ${result.source}`;
        status.title = [result.provider_note, result.warning, result.updated_at].filter(Boolean).join(" · ") || "Offline catalog with optional live data";
        status.classList.toggle("needs-key", !!result.needs_key);
        status.classList.remove("unavailable");
      }
      renderPicks();
      if (append) renderDetails(0);
      renderStrip("trendingStrip", d.items.slice(0,6).map((_,i)=>i));
      if (!append && shown[0]) trackActivity(key, shown[0][0], "view");
      return true;
    } catch (error) {
      if (!append && shown[0]) trackActivity(key, shown[0][0], "view");
      if (status) {
        const localFile = location.protocol === "file:";
        status.textContent = localFile ? "Offline catalog · live providers require the local server" : "Offline catalog · live provider unavailable";
        status.title = localFile ? "Run python3 server.py in the project folder, then open http://localhost:8000 to enable live providers and activity tracking." : `API request failed: ${error?.message || "unknown error"}. Check that python3 server.py is running at this address.`;
        status.classList.add("unavailable");
      }
      return false;
    }
  }
  $("loadMorePicks")?.addEventListener("click", async () => {
    if (visiblePicks < shown.length) {
      const previousVisible = visiblePicks;
      visiblePicks = Math.min(shown.length, visiblePicks + 6);
      const seen = readSeenItems();
      shown.slice(previousVisible, visiblePicks).forEach(item => seen.add(itemIdentity(item)));
      saveSeenItems(seen);
      renderPicks();
    } else if (liveHasMore) {
      const button = $("loadMorePicks"); button.disabled = true; button.textContent = "Loading…";
      await fetchLive({page:liveNextPage+1, append:true});
      button.disabled = false; button.textContent = "Load more";
    }
  });
  refreshPicks({rotate:true});
  fetchLive({page:1, query:liveQuery});
}

// Header actions work on every page, including when the server API is offline.
function updateProfile(name) {
  document.querySelectorAll(".profile-btn span").forEach(avatar => avatar.textContent = (name || "G").slice(0,1).toUpperCase());
}
try { updateProfile(JSON.parse(localStorage.getItem("picko-user") || "{}").name); } catch {}
document.querySelectorAll("#guestBtn").forEach(button => button.addEventListener("click", () => {
  localStorage.setItem("picko-user", JSON.stringify({ name: "Guest", mode: "guest" }));
  updateProfile("Guest");
  toast("You’re continuing as a guest. Your saved picks stay on this device.");
}));
document.querySelectorAll("#loginBtn").forEach(button => button.addEventListener("click", () => {
  const name = prompt("Enter a display name to create your PICKO profile on this device:");
  if (!name?.trim()) return;
  localStorage.setItem("picko-user", JSON.stringify({ name: name.trim(), mode: "local" }));
  updateProfile(name.trim());
  toast(`Welcome, ${name.trim()}!`);
}));
document.querySelectorAll("#globalSearch").forEach(input => input.addEventListener("keydown", async event => {
  if (event.key !== "Enter" || !input.value.trim()) return;
  const query = input.value.trim().toLowerCase();
  const found = Object.entries(DATA).flatMap(([category, data]) => data.items.filter(item => item.some(value => String(value).toLowerCase().includes(query))).map(item => ({ category, title: item[0] })))[0];
  if (found) location.href = `${found.category}.html?search=${encodeURIComponent(found.title)}`;
  else if (document.body.dataset.category) location.href = `${document.body.dataset.category}.html?search=${encodeURIComponent(input.value.trim())}`;
  else {
    input.disabled = true;
    try {
      const response = await fetch(`/api/search?q=${encodeURIComponent(input.value.trim())}`);
      const result = await response.json();
      const group = result.groups?.[0];
      if (group?.items?.length) location.href = `${group.category}.html?search=${encodeURIComponent(input.value.trim())}`;
      else toast(`No live matches found for “${input.value.trim()}”`);
    } catch { toast("Live search is unavailable. Start PICKO with python3 server.py."); }
    finally { input.disabled = false; }
  }
}));
document.querySelectorAll("#groupRoll").forEach(button => button.addEventListener("click", async () => {
  const dialog = $("groupDialog");
  if (!dialog) return;
  const id = Math.random().toString(36).slice(2, 9);
  $("groupInvite").value = `${location.origin}${location.pathname}?group=${id}`;
  $("groupRoll").classList.add("group-open");
  dialog.showModal();
}));
$("closeGroup")?.addEventListener("click", () => { $("groupDialog").close(); $("groupRoll").classList.remove("group-open"); });
$("groupDialog")?.addEventListener("close", () => $("groupRoll")?.classList.remove("group-open"));
$("copyGroup")?.addEventListener("click", async () => {
  try { await navigator.clipboard.writeText($("groupInvite").value); toast("Invite link copied"); }
  catch { $("groupInvite").select(); document.execCommand("copy"); toast("Invite link copied"); }
});
$("startGroup")?.addEventListener("click", () => {
  const categories = Object.keys(DATA);
  const key = categories[Math.floor(Math.random() * categories.length)];
  const groupId = new URL($("groupInvite").value).searchParams.get("group");
  location.href = `${key}.html?group=${encodeURIComponent(groupId)}`;
});
document.querySelectorAll(".profile-btn").forEach(button => button.addEventListener("click", () => {
  if (!$("profileDialog")) { toast("Use Log in or Continue as Guest to set up your profile"); return; }
  let user = {}; try { user = JSON.parse(localStorage.getItem("picko-user") || "{}"); } catch {}
  $("profileGreeting").textContent = user.name ? `Hello, ${user.name}` : "Your PICKO profile";
  $("profileDialog").showModal();
}));
$("closeProfile")?.addEventListener("click", () => $("profileDialog").close());
$("profileGuest")?.addEventListener("click", () => {
  localStorage.setItem("picko-user", JSON.stringify({ name:"Guest", mode:"guest" })); updateProfile("Guest");
  $("profileDialog").close(); toast("You’re continuing as a guest");
});

if ($("watchlistItems")) {
  const titles = JSON.parse(localStorage.getItem("picko-watchlist") || "[]");
  const items = Object.entries(DATA).flatMap(([key, data]) => data.items.filter(item => titles.includes(item[0])).map((item) => ({ key, data, item })));
  $("watchlistItems").innerHTML = items.length ? items.map(({ key, data, item }) => {
    const image = data.images[data.items.indexOf(item)];
    return `<article class="saved-pick"><img src="${image}" alt=""><div><h2>${item[0]}</h2><p>${data.name} · ${item[2]} · ${item[4]}</p><a href="${key}.html">Explore category</a><button type="button" data-remove="${item[0]}">Remove</button></div></article>`;
  }).join("") : `<p class="empty-watchlist">Your watchlist is empty. Save a pick to keep it here.</p>`;
  $("watchlistItems").addEventListener("click", event => {
    const button = event.target.closest("[data-remove]"); if (!button) return;
    const next = titles.filter(title => title !== button.dataset.remove); localStorage.setItem("picko-watchlist", JSON.stringify(next)); location.reload();
  });
}
