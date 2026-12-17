const DATA = {
  movies: {
    name: "Movies & Series", color: "#bd1738", icon: "film", accent: "#fff0f2",
    filters: [
      ["Mood", ["Any mood","Relaxed","Thrilling","Emotional","Laugh","Spooky"]],
      ["Genre", ["Any genre","Action","Comedy","Drama","Sci-Fi","Horror","Romance","Crime","Biography","Fantasy","Documentary"]],
      ["Language", ["Any language","English","Spanish","Hindi","Japanese","Korean"]],
      ["Runtime", ["Any length","Under 90 min","90–120 min","Over 2 hours"]],
      ["Who’s Watching?", ["Any group","Solo","Date Night","Family","Friends"]],
      ["Release era", ["Any year","New releases","Classics"]],
      ["Streaming service", ["Any service","Netflix","YouTube","MX Player","Disney+"]],
      ["Age rating", ["Any rating","All ages","Teen","Mature"]]
    ],
    items: [
      ["Squid Game","Thrilling","Drama","Korean","1h 58m","2021","Netflix","TV"],
      ["The Last of Us","Thrilling","Drama","English","55m","2025","Max","TV"],
      ["Stranger Things","Thrilling","Sci-Fi","English","1h 5m","2025","Netflix","TV"],
      ["Wednesday","Spooky","Comedy","English","50m","2025","Netflix","TV"],
      ["The Bear","Emotional","Drama","English","35m","2025","Hulu / Disney+","TV"],
      ["Dune: Part Two","Thrilling","Sci-Fi","English","2h 46m","2024","Max","Movie"]
    ],
    images: ["artwork/movies/squid-game.svg","artwork/movies/the-last-of-us.svg","artwork/movies/stranger-things.svg","artwork/movies/wednesday.svg","artwork/movies/the-bear.svg","artwork/movies/dune-part-two.svg"],
    url: "https://www.youtube.com/results?search_query="
  },
  music: {
    name:"Music", color:"#8b24b8", icon:"music", accent:"#f8efff",
    filters:[["Mood",["Any mood","Happy","Calm","Thrill","Romantic"]],["Activity",["Any activity","Work","Workout","Drive","Relax"]],["Genre",["Any genre","Pop","Rock","Jazz","Electronic","R&B","Bollywood","Haryanvi"]],["Language",["Any language","English","Hindi","Haryanvi","Spanish","Korean"]],["Artist",["Any artist","Wham!","Banjaare","Lady Gaga","Arijit Singh"]]],
    items:[["Last Christmas","Happy","Pop","English","4 min","Wham!"],["Bairan","Romantic","Haryanvi","Haryanvi","4 min","Banjaare"],["Die With A Smile","Romantic","Pop","English","4 min","Lady Gaga & Bruno Mars"],["Kesariya","Romantic","Bollywood","Hindi","4 min","Arijit Singh"],["Blinding Lights","Thrill","Pop","English","4 min","The Weeknd"],["Chaleya","Happy","Bollywood","Hindi","3 min","Arijit Singh & Shilpa Rao"]],
    images:["artwork/music/last-christmas.svg","artwork/music/bairan.svg","artwork/music/die-with-a-smile.svg","artwork/music/kesariya.svg","artwork/music/blinding-lights.svg","artwork/music/chaleya.svg"],
    url:"https://open.spotify.com/search/"
  },
  games:{
    name:"Games",color:"#cf4e14",icon:"gamepad",accent:"#fff3e8",
    filters:[["Play Style",["Any style","Solo","Co-op","Competitive","Casual","Open world"]],["Genre",["Any genre","Action","Sandbox","Battle Royale","Shooter","Sports"]],["Device",["Any device","PC","Console","Mobile"]],["Players",["Any players","One","Two","Many"]],["Price",["Any price","Free","Paid"]]],
    items:[["Grand Theft Auto V","Thrilling","Action","PC / Console","Paid","35+ hr","Rockstar Games"],["Minecraft","Creative","Sandbox","PC / Console","Paid","40+ hr","Mojang"],["Roblox","Social","Sandbox","PC / Mobile","Free","Varies","Roblox"],["Fortnite","Thrilling","Battle Royale","PC / Console","Free","20 min","Epic Games"],["Counter-Strike 2","Competitive","Shooter","PC","Free","30 min","Valve"],["EA Sports FC 26","Competitive","Sports","PC / Console","Paid","Varies","EA Sports"],["Grand Theft Auto VI","Thrilling","Action · Open world","PlayStation 5 / Xbox Series X|S","Paid","2026","Rockstar Games"],["Call of Duty 4: Modern Warfare","Thrilling","Action · Shooter","PC / Console","Paid","2007","Infinity Ward"]],
    images:["artwork/games/grand-theft-auto-v.svg","artwork/games/minecraft.svg","artwork/games/roblox.svg","artwork/games/fortnite.svg","artwork/games/counter-strike-2.svg","artwork/games/ea-sports-fc-26.svg","https://www.rockstargames.com/VI/_next/static/media/poster_full.0az_iud2g3y4j.jpg?akim=1&imdensity=1&imwidth=768","https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/7940/header.jpg"],
    url:"https://poki.com/"
  },
  shorts:{
    name:"Short Videos",color:"#ce1748",icon:"play",accent:"#fff0f3",
    filters:[["Mood",["Any mood","Happy","Calm","Thrill","Creative"]],["Topic",["Any topic","Tech","Food","Comedy","Travel","Pets","Sports"]],["Language",["Any language","English","Hindi","Spanish"]],["Free time",["Any length","Under 3 min","3–5 min","5+ min"]],["Creator",["Any creator","Chef","Comedian","Athlete"]]],
    items:[["MrBeast Challenges","Thrill","Challenge","English","1 min","MrBeast"],["Dance Trend Shorts","Happy","Dance","Hindi","30 sec","Trending creators"],["Street Food Shorts","Happy","Food","Hindi","1 min","Food creators"],["Tech Hacks","Curious","Tech","English","1 min","Creator shorts"],["Pet Moments","Happy","Pets","English","1 min","Pet creators"],["2-Min Pasta","Calm","Food","English","2 min","Quick recipe"]],
    images:["artwork/shorts/mrbeast-challenges.svg","artwork/shorts/dance-trend-shorts.svg","artwork/shorts/street-food-shorts.svg","artwork/shorts/tech-hacks.svg","artwork/shorts/pet-moments.svg","artwork/shorts/2-min-pasta.svg"],
    url:"https://www.youtube.com/results?search_query="
  },
  podcasts:{
    name:"Podcasts",color:"#08786d",icon:"mic",accent:"#edfafa",
    filters:[["Topic",["Any topic","Business","True Crime","Interviews","Science","News","Education"]],["Language",["Any language","English","Hindi","Spanish"]],["Host",["Any host","Raj Shamani","Ranveer Allahbadia","Solo","Interview"]],["Length",["Any length","Under 30m","30-60m","Over 60m"]],["Series type",["Any series","Ongoing","Limited series"]]],
    items:[["Figuring Out with Raj Shamani","Curious","Business","Hindi","60m","Raj Shamani"],["The Desi Crime Podcast","Thrilling","True Crime","Hindi","45m","Aryaan Misra & Namrata Narang"],["The Ranveer Show","Curious","Interviews","Hindi","75m","Ranveer Allahbadia"],["The Diary of a CEO","Curious","Interviews","English","60m","Steven Bartlett"],["Huberman Lab","Thoughtful","Science","English","90m","Andrew Huberman"],["The Daily","Calm","News","English","25m","Michael Barbaro"]],
    images:["artwork/podcasts/figuring-out-with-raj-shamani.svg","artwork/podcasts/the-desi-crime-podcast.svg","artwork/podcasts/the-ranveer-show.svg","artwork/podcasts/the-diary-of-a-ceo.svg","artwork/podcasts/huberman-lab.svg","artwork/podcasts/the-daily.svg"],
    url:"https://open.spotify.com/search/"
  },
  books:{
    name:"Books",color:"#a85b23",icon:"book",accent:"#fff6ed",
    filters:[["Mood",["Any mood","Cozy","Thrilling","Thoughtful","Romantic"]],["Genre",["Any genre","Fiction","Mystery","Sci-Fi","Classic","Romance","Fantasy","Self-Help"]],["Language",["Any language","English","Spanish","Hindi"]],["Pages",["Any length","Under 200","200-400","400+"]],["Author",["Any author","Trending","Classic"]],["Format",["Any format","Read","Audiobook"]]],
    items:[["Harry Potter and the Philosopher's Stone","Thrilling","Fantasy","English","223 pp","J.K. Rowling"],["Atomic Habits","Thoughtful","Self-Help","English","320 pp","James Clear"],["The Alchemist","Cozy","Philosophical","English","163 pp","Paulo Coelho"],["The Hobbit","Thrilling","Fantasy","English","310 pp","J.R.R. Tolkien"],["1984","Thrilling","Dystopian","English","328 pp","George Orwell"],["Pride and Prejudice","Romantic","Classic Romance","English","432 pp","Jane Austen"],["Rich Dad Poor Dad","Thoughtful","Personal Finance","English","336 pp","Robert T. Kiyosaki"]],
    images:["https://covers.openlibrary.org/b/title/Harry%20Potter%20and%20the%20Philosopher%27s%20Stone-L.jpg","https://covers.openlibrary.org/b/title/Atomic%20Habits-L.jpg","https://covers.openlibrary.org/b/title/The%20Alchemist-L.jpg","https://covers.openlibrary.org/b/title/The%20Hobbit-L.jpg","https://covers.openlibrary.org/b/title/1984-L.jpg","https://covers.openlibrary.org/b/title/Pride%20and%20Prejudice-L.jpg","https://covers.openlibrary.org/b/title/Rich%20Dad%20Poor%20Dad-L.jpg"],
    url:"https://openlibrary.org/search?q="
  },
  events:{
    name:"Events",color:"#8f1767",icon:"ticket",accent:"#fff0fa",
    filters:[["City",["Any city","Delhi","Mumbai","Bengaluru","Chennai"]],["Company",["Any group","Solo","Friends","Family","Couple"]],["Setting",["Any setting","Indoor","Outdoor","Virtual"]],["Budget",["Any budget","Free","Under ₹500","₹500+"]],["Date",["Any date","Tonight","This weekend","Upcoming"]],["Event type",["Any type","Music","Comedy","Film","Food","Arts"]]],
    items:[["Concerts & live music","Explore","Music","India","Upcoming","BookMyShow"],["Stand-up comedy","Explore","Comedy","India","Upcoming","District"],["Film screenings","Explore","Film","India","Upcoming","BookMyShow"],["Sports events","Explore","Sports","India","Upcoming","District"],["Family & cultural events","Explore","Arts","India","Upcoming","BookMyShow"],["Live streams","Explore","Online","India","Live","YouTube"]],
    images:["https://images.unsplash.com/photo-1506157786151-b8491531f063?auto=format&fit=crop&w=700&q=85","https://images.unsplash.com/photo-1527224857830-43a7acc85260?auto=format&fit=crop&w=700&q=85","https://images.unsplash.com/photo-1492684223066-81342ee5ff30?auto=format&fit=crop&w=700&q=85","https://images.unsplash.com/photo-1485846234645-a62644f84728?auto=format&fit=crop&w=700&q=85","https://images.unsplash.com/photo-1505236858219-8359eb29e329?auto=format&fit=crop&w=700&q=85","https://images.unsplash.com/photo-1504674900247-0877df9cc836?auto=format&fit=crop&w=700&q=85"],
    url:"https://in.bookmyshow.com/"
  }
};
