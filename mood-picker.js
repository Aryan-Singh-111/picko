(() => {
  const rows = [
    { id:"chill", name:"Chill", subtitle:"Calm & Unwind", items:["Totoro","Weightless","Stardew Valley","Rainy Café","Nothing Much","Little Prince","Acoustic Night"] },
    { id:"cozy", name:"Cozy", subtitle:"Warm & Easy", items:["Walter Mitty","Kesariya","Unpacking","2-Min Pasta","99% Invisible","The Alchemist","Open Cinema"] },
    { id:"balanced", name:"Balanced", subtitle:"Fresh & Uplift", items:["The Bear","Levitating","Minecraft","60s Tech Hack","SYSK Pod","Atomic Habits","Stand-Up Live"] },
    { id:"hype", name:"Hype", subtitle:"Bold & Bright", items:["Spider-Verse","Blinding Lights","Subway Surfers","Trick Shots","Freakonomics","The Hobbit","NH7 Weekend"] },
    { id:"thrill", name:"Thrill", subtitle:"High Energy", items:["Dark Knight","Believer","Valorant","Cat vs Roomba","Crime Junkie","1984","Sunburn Fest"] }
  ];
  const cats = [
    { id:"movies",label:"Movie", category:"movies", meta:["Studio Ghibli · Film","Atmospheric · 8 min","Farming sim","Cozy café · Short","Sleep stories","Classic novella","Acoustic session"] },
    { id:"music",label:"Music",category:"music",meta:["Ambient · 8 min","Bollywood · Pop","Cozy soundtrack","Hindi pop","Curiosity · Audio","Folk · Indie","Live music"] },
    { id:"games",label:"Game",category:"games",meta:["Farming · Relaxed","Co-op · Easy","Sandbox · Creative","Quick play","Casual · Puzzle","Adventure","Arcade"] },
    { id:"shorts",label:"Short",category:"shorts",meta:["Nature · Animation","Food · Recipe","Gaming · Play","Food · Quick","Learning · Short","Book ideas","Comedy · Short"] },
    { id:"podcasts",label:"Podcast",category:"podcasts",meta:["Mindful · 32 min","Culture · Chat","Curiosity · 28 min","Food · Stories","Science · Chat","Learning · 35 min","Comedy · Live"] },
    { id:"books",label:"Book",category:"books",meta:["Fiction · Classic","Fiction · 96 pages","Easy reading","Personal growth","Nonfiction","Fantasy · Novel","Comedy · Reads"] },
    { id:"events",label:"Event",category:"events",meta:["Family · Screening","Music · Live","Gaming · Meet-up","Food · Pop-up","Talk · Live","Book · Reading","Festival · Live"] }
  ];
  const colors = {movies:"#DC2626",music:"#C026D3",games:"#EA580C",shorts:"#E11D48",podcasts:"#0D9488",books:"#B45309",events:"#7C3AED"};
  const iconPath = id => `artwork/mood-picker/icons/${id}.svg`;
  const rowsEl = document.getElementById("moodRows");
  let selectedLevel = window.getPickoMoodLevel?.() || 3;
  let rolled = new Set();
  let rollVersion = 0;
  if (!rows.some(row => row.id === localStorage.getItem("picko_selected_mood"))) window.setPickoMoodLevel?.(selectedLevel);

  const escape = value => String(value ?? "").replace(/[&<>"']/g, char => ({"&":"&amp;","<":"&lt;",">":"&gt;","\"":"&quot;","'":"&#39;"}[char]));
  const moodCues = {
    chill:/calm|relax|cozy|ambient|peaceful|acoustic|lo-fi/i,
    cozy:/cozy|warm|gentle|feel-good|romance|romantic|relax/i,
    balanced:null,
    hype:/happy|energetic|upbeat|dance|action|competitive|pop/i,
    thrill:/thrill|action|adventure|crime|horror|suspense|shoot/i
  };
  function describePick(item) {
    const live = item.live || {};
    return [...new Set([
      live.genre || live.genres?.join(", ") || item[2],
      live.language || live.platforms?.join(", ") || item[3],
      live.duration || live.runtime || item[4],
      live.creator || live.author || item[5] || item[6]
    ].filter(Boolean))].slice(0, 2).join(" · ");
  }
  function getReplacement(category, row, currentTitle) {
    const items = (DATA[category]?.items || []).filter(item => item?.[0] && item[0] !== currentTitle);
    if (!items.length) return null;
    const cue = moodCues[row.id];
    const matching = cue
      ? items.filter(item => cue.test([item[1], item[2], item[3], item.live?.mood, item.live?.genre, ...(item.live?.genres || [])].filter(Boolean).join(" ")))
      : [];
    const pool = matching.length ? matching : items;
    return pool[Math.floor(Math.random() * pool.length)];
  }
  function clearRollHighlight(version) {
    window.setTimeout(() => {
      if (version !== rollVersion) return;
      rolled = new Set();
      render();
    }, 500);
  }
  function rollRow(row, animate=true) {
    const changed = new Set();
    let count = 0;
    row.items.forEach((currentTitle, categoryIndex) => {
      const cat = cats[categoryIndex];
      const item = getReplacement(cat.category, row, currentTitle);
      if (!item) return;
      row.items[categoryIndex] = item[0];
      row.picks ||= [];
      row.picks[categoryIndex] = item;
      changed.add(`${row.id}:${cat.id}`);
      count += 1;
    });
    if (animate) {
      rolled = changed;
      render();
      const version = ++rollVersion;
      clearRollHighlight(version);
    }
    return { count, changed };
  }

  function render() {
    selectedLevel = Math.min(5, Math.max(1, selectedLevel));
    const activeIndex = selectedLevel - 1;
    rowsEl.innerHTML = rows.map((row, i) => {
      const active = i === activeIndex;
      const tiles = row.items.map((item, ci) => {
        const cat = cats[ci];
        const pick = row.picks?.[ci];
        const isRolled = rolled.has(`${row.id}:${cat.id}`);
        const title = pick?.[0] || item;
        const meta = pick ? describePick(pick) : cat.meta[i];
        return `<article class="mp-tile${isRolled ? " rolled-pick" : ""}" data-category-column="${cat.id}" style="--cat:${colors[cat.id]}">
          <div class="mp-tile-art ${cat.id}"><img src="${iconPath(cat.id)}" alt="" aria-hidden="true"><span>${cat.label}</span></div>
          <div class="mp-tile-title" title="${escape(title)}">${escape(title)}</div><div class="mp-tile-meta">${escape(meta)}</div>
          <a class="mp-pick-link" href="${cat.category}.html?search=${encodeURIComponent(title)}">Pick ${cat.label}</a>
        </article>`;
      }).join("");
      return `<section class="mp-row${active ? " is-selected" : ""}" data-mood="${row.id}" aria-label="Level ${i+1}: ${row.name}">
        <div class="mp-mood-rail"><span class="mp-level">LEVEL ${i+1} / 5</span><strong>${row.name}</strong><span class="mp-subtitle">${row.subtitle}</span><div class="mp-meter" aria-label="Intensity ${i+1} of 5">${[1,2,3,4,5].map(n=>`<i class="${n<=i+1?"on":""}"></i>`).join("")}</div>
        <button class="mp-select${active?" active":""}" type="button" data-select-mood="${i+1}">${active ? "Roll This Row" : "Select Mood"}</button></div>
        <div class="mp-tiles">${tiles}</div>${active?'<span class="mp-selected-badge">★ SELECTED FROM HOME</span>':""}
      </section>`;
    }).join("");
    const current = rows[activeIndex];
    document.getElementById("mpMoodRange").value = selectedLevel;
    const percent = ((selectedLevel - 1) / 4) * 100;
    document.getElementById("mpMoodRange").style.background = `linear-gradient(90deg,#eab308 0%,#facc15 ${percent}%,#e5e7eb ${percent}%,#e5e7eb 100%)`;
    document.getElementById("mpCurrentLabel").textContent = `LEVEL ${selectedLevel} · ${current.name.toUpperCase()}`;
    document.getElementById("activeComboLabel").textContent = `ACTIVE ${current.name.toUpperCase()} COMBO (ROW ${selectedLevel} / 5)`;
    document.getElementById("activeComboItems").textContent = current.items.join("  ·  ");
    document.querySelectorAll(".mp-row").forEach(el => { el.style.setProperty("--row-tone", `${selectedLevel}`); });
  }
  function choose(level, persist=true) {
    selectedLevel = Math.max(1, Math.min(5, Number(level) || 3));
    rolled = new Set();
    rollVersion += 1;
    if (persist) window.setPickoMoodLevel?.(selectedLevel);
    render();
  }
  function roll() {
    const mood = rows[selectedLevel - 1];
    const { count } = rollRow(mood);
    if (count) window.toast?.(`${mood.name} row refreshed · ${count} picks changed`);
    else window.toast?.("No replacement picks are available for this row");
  }

  render();
  document.addEventListener("picko:mood-change", event => choose(event.detail?.level, false));
  window.addEventListener("storage", event => { if (event.key === "picko_selected_mood" || event.key === "picko-mood") choose(window.getPickoMoodLevel?.() || 3, false); });
  document.getElementById("mpMoodRange").addEventListener("input", event => choose(event.target.value));
  rowsEl.addEventListener("click", event => {
    const button = event.target.closest("[data-select-mood]");
    if (!button) return;
    const level = Number(button.dataset.selectMood);
    if (level === selectedLevel) roll(); else choose(level);
  });
  document.getElementById("rollSelected").addEventListener("click", roll);
  document.getElementById("refreshAll").addEventListener("click", () => {
    let count = 0;
    const changed = new Set();
    rows.forEach(row => {
      const result = rollRow(row, false);
      count += result.count;
      result.changed.forEach(id => changed.add(id));
    });
    rolled = changed;
    render();
    const version = ++rollVersion;
    clearRollHighlight(version);
    window.toast?.(count ? `All mood levels refreshed · ${count} picks changed` : "No replacement picks are available");
  });
  document.getElementById("saveCombo").addEventListener("click", () => {
    const saved = JSON.parse(localStorage.getItem("picko-mood-combos") || "[]");
    const row = rows[selectedLevel-1];
    const next = [{ mood:row.id, items:row.items, savedAt:new Date().toISOString() }, ...saved.filter(combo=>combo.mood!==row.id)].slice(0,20);
    localStorage.setItem("picko-mood-combos", JSON.stringify(next));
    window.toast?.(`${row.name} combo saved on this device`);
  });
  document.getElementById("groupRoll").addEventListener("click", async () => {
    const url = new URL("index.html", location.href); url.searchParams.set("mood", rows[selectedLevel-1].id);
    try { await navigator.clipboard.writeText(url.href); window.toast?.("Mood combo invite link copied"); }
    catch { window.toast?.("Your group can open PICKO and choose the highlighted mood"); }
  });
  document.addEventListener("keydown", event => {
    if ((event.metaKey || event.ctrlKey) && event.key.toLowerCase() === "k") {
      event.preventDefault();
      document.getElementById("globalSearch")?.focus();
    }
  });
  document.querySelectorAll("[data-column-filter]").forEach(button => button.addEventListener("click", () => {
    document.querySelectorAll("[data-column-filter]").forEach(item => item.classList.toggle("selected", item===button));
    const filter = button.dataset.columnFilter;
    document.querySelectorAll("[data-category-column]").forEach(el => {
      const category = el.dataset.categoryColumn;
      el.hidden = filter !== "all" && filter !== "curated" && category !== filter;
    });
  }));
})();
