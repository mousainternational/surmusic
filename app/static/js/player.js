// Sur Music — web radio player. Lives in the fixed bar at the bottom and survives in-site navigation.
(function () {
  "use strict";
  var $ = function (id) { return document.getElementById(id); };
  var audio = $("pl-audio");
  var bar = $("player");
  if (!audio || !bar) return;

  var state = {
    station: null,      // currently selected station
    list: [],           // stations of the list it came from (for next / previous)
    category: "",
    favIds: new Set(),
    loggedIn: false,
    locked: bar.getAttribute("data-locked") === "1"   // sign-in required to listen
  };
  var beatTimer = null;
  var STATUS = {
    idle: "", loading: "Connecting…", playing: "LIVE · Playing now", paused: "Paused",
    slow: "The connection is very slow — press Play to try again, or Next for another station",
    error: "This station is offline right now — press Next",
    removed: "This station is no longer available on Sur Music — press Next"
  };

  // ---------- helpers ----------
  function csrf() {
    var m = document.querySelector("meta[name=csrf-token]");
    return m ? m.content : "";
  }
  function api(method, url, body) {
    return fetch(url, {
      method: method, credentials: "same-origin",
      headers: { "Content-Type": "application/json", "X-CSRF-Token": csrf() },
      body: body ? JSON.stringify(body) : undefined
    }).then(function (r) { return r.ok ? r.json() : Promise.reject(r.status); });
  }
  function local(key, value) {
    try {
      if (value === undefined) return JSON.parse(localStorage.getItem(key) || "null");
      localStorage.setItem(key, JSON.stringify(value));
    } catch (e) { return null; }
  }
  function stationFrom(li) {
    try { return JSON.parse(li.getAttribute("data-station")); } catch (e) { return null; }
  }
  function listStations(ul) {
    return Array.prototype.map.call(ul.querySelectorAll(":scope > li.st:not([data-clone])"), stationFrom).filter(Boolean);
  }

  // ---------- slow connection help ----------
  // A radio stream that has not started after 12 s gets one quiet second try; after 35 s we stop and say so plainly.
  var conn = navigator.connection || navigator.mozConnection;
  if (conn && (conn.saveData || /^(slow-2g|2g)$/.test(conn.effectiveType || ""))) document.documentElement.classList.add("slow-net");
  var dogSlow = 0, dogGive = 0, retried = false, slowMsg = false;
  function clearDog() { clearTimeout(dogSlow); clearTimeout(dogGive); dogSlow = dogGive = 0; slowMsg = false; }
  function startDog() {
    clearDog(); retried = false;
    dogSlow = setTimeout(function () {
      if (bar.getAttribute("data-state") !== "loading") return;
      slowMsg = true; $("pl-status").textContent = "Slow connection — still trying…";
      var src = audio.getAttribute("src");
      if (!retried && src) { retried = true; audio.src = src; var p = audio.play(); if (p && p.catch) p.catch(function () {}); }
    }, 12000);
    dogGive = setTimeout(function () {
      if (bar.getAttribute("data-state") !== "loading") return;
      audio.pause(); audio.removeAttribute("src"); audio.load();
      stopBeats(true); setState("slow");
    }, 35000);
  }
  window.addEventListener("online", function () {        // the network came back: try the same station again
    var st = bar.getAttribute("data-state");
    if ((st === "error" || st === "slow") && state.station) play(state.station);
  });

  // ---------- UI ----------
  // The banner player (home) and the strip at the top of every other page: same buttons, same state
  function setNow(t) { document.querySelectorAll(".gb-now").forEach(function (n) { n.textContent = t; }); }
  function syncTop(s) {
    s = s || bar.getAttribute("data-state") || "idle";
    document.querySelectorAll(".gb-player").forEach(function (g) {
      g.setAttribute("data-state", s);
      var m = g.querySelector(".gb-main"); if (m) m.setAttribute("aria-label", (s === "playing" || s === "loading") ? "Pause" : "Play");
    });
    var ts = document.getElementById("tp-status"); if (ts) ts.textContent = (s === "idle" || s === "playing") ? "" : (STATUS[s] || "");
  }
  function fitTop() { var h = document.querySelector(".site-header"); if (h) document.documentElement.style.setProperty("--hdr-h", (h.offsetWidth > window.innerWidth * 0.6 ? h.offsetHeight : 0) + "px"); }
  window.addEventListener("resize", fitTop); fitTop();
  document.addEventListener("page:load", function () { fitTop(); syncTop(); setNow(state.station ? "♪ " + state.station.name : "Press play to listen"); });
  function setState(s) {
    bar.setAttribute("data-state", s);
    syncTop(s);
    if (s === "loading") { if (!dogSlow && !dogGive) startDog(); } else { clearDog(); }
    var st = $("pl-status");
    st.textContent = "";
    if (s === "playing") {
      var eq = document.createElement("span");
      eq.className = "eq"; eq.innerHTML = "<i></i><i></i><i></i>";
      st.appendChild(eq);
    }
    if (STATUS[s]) {                                   // screen readers hear the station name too
      var who = document.createElement("span"); who.className = "sr";
      who.textContent = $("pl-name").textContent + ": ";
      st.appendChild(who);
    }
    var mine = state.station && state.station.local;
    st.appendChild(document.createTextNode((s === "loading" && slowMsg) ? "Slow connection — still trying…"
      : (mine && s === "playing" ? "Playing from your device" : mine && s === "error" ? "This file cannot be played here — press Next" : (STATUS[s] || ""))));
    if (s === "playing" && state.track) {
      var tr = document.createElement("span"); tr.className = "trk"; tr.textContent = " · ♪ " + state.track;
      st.appendChild(tr);
    }
    $("pl-play").setAttribute("aria-label", (s === "playing" || s === "loading") ? "Pause" : "Play");
    if ("mediaSession" in navigator) {
      navigator.mediaSession.playbackState = s === "playing" ? "playing" : (s === "paused" ? "paused" : "none");
    }
  }
  // ---------- the song that is on air (read from the stream's own title information, every 30 seconds) ----------
  var trackTimer = null;
  function showTrack(title) {
    title = title || "";
    if (/%[0-9A-Fa-f]{2}/.test(title)) { try { title = decodeURIComponent(title.replace(/\+/g, " ")); } catch (e) { title = ""; } }
    if (/https?:\/\/|www\./i.test(title)) title = "";
    state.track = title;
    var st = $("pl-status"), old = st.querySelector(".trk");
    if (old) old.remove();
    if (state.track && bar.getAttribute("data-state") === "playing") {
      var tr = document.createElement("span"); tr.className = "trk"; tr.textContent = " · ♪ " + state.track;
      st.appendChild(tr);
    }
    var n = $("np-status"); if (n) n.textContent = st.textContent;
  }
  function pollTrack() {
    clearTimeout(trackTimer);
    var cur = state.station;
    if (!cur || cur.local || bar.getAttribute("data-state") !== "playing") return;
    api("POST", "/api/nowplaying", { station: cur }).then(function (r) {
      if (state.station === cur) showTrack(r && r.title);
    }, function () { /* no song name: just keep playing */ }).then(function () {
      if (state.station === cur) trackTimer = setTimeout(pollTrack, 30000);
    });
  }
  function renderNow() {
    var s = state.station;
    setNow(s ? "♪ " + s.name : "Press play to listen");
    $("pl-name").textContent = s ? s.name : "Pick a station to start listening";
    var t = $("pl-thumb");
    t.innerHTML = "";
    if (s && s.favicon) {
      var img = document.createElement("img");
      img.src = s.favicon; img.alt = ""; img.referrerPolicy = "no-referrer";
      img.addEventListener("error", function () { img.remove(); t.textContent = "♪"; });
      t.appendChild(img);
    } else { t.textContent = "♪"; }
    var fav = $("pl-fav");
    var on = !!(s && state.favIds.has(s.uuid));
    fav.classList.toggle("on", on);
    fav.setAttribute("aria-pressed", on ? "true" : "false");
    fav.setAttribute("aria-label", on ? "Remove from favourites" : "Add to favourites");
    markLists();
  }
  function markLists() {
    var cur = state.station ? state.station.uuid : null;
    var playing = bar.getAttribute("data-state");
    document.querySelectorAll("li.st").forEach(function (li) {
      var uuid = li.getAttribute("data-uuid");
      li.classList.toggle("playing", uuid === cur && (playing === "playing" || playing === "loading"));
      var f = li.querySelector(".st-fav");
      if (f) {
        var on = state.favIds.has(uuid);
        f.classList.toggle("on", on);
        f.setAttribute("aria-pressed", on ? "true" : "false");
      }
    });
  }

  // ---------- sign-in box ----------
  function showGate(station) {
    var gate = document.getElementById("login-gate");
    var back = location.pathname + location.search;
    if (station) local("sm-pending", { station: station, category: state.category, path: back });
    if (!gate) { location.href = "/login?next=" + encodeURIComponent(back); return; }
    var q = "?next=" + encodeURIComponent(back);
    document.getElementById("gate-signup").href = "/signup" + q;
    document.getElementById("gate-login").href = "/login" + q;
    if (station) document.getElementById("gate-title").textContent = "Sign in to listen to " + station.name;
    gate.hidden = false;
    document.getElementById("gate-signup").focus();
  }
  function hideGate() { var g = document.getElementById("login-gate"); if (g) g.hidden = true; }
  document.addEventListener("click", function (e) {
    if (e.target.id === "gate-close" || e.target.id === "login-gate") hideGate();
  });
  document.addEventListener("keydown", function (e) { if (e.key === "Escape") hideGate(); });

  // ---------- listening check-ins (Admin → Live now) ----------
  function beat(stop, keepalive) {
    var s = state.station;
    if (!s && !stop) return;
    if (s && s.local && !stop) return;                       // the visitor's own file: nothing is reported
    fetch("/api/heartbeat", {
      method: "POST", credentials: "same-origin", keepalive: !!keepalive,
      headers: { "Content-Type": "application/json", "X-CSRF-Token": csrf() },
      body: JSON.stringify(stop ? { stop: true } : { station_name: s.name, category: state.category || "" })
    }).catch(function () {});
  }
  function startBeats() { stopBeats(false); beat(false); beatTimer = setInterval(function () { beat(false); }, 60000); }
  function stopBeats(sendStop) {
    if (beatTimer) { clearInterval(beatTimer); beatTimer = null; if (sendStop) beat(true); }
  }
  window.addEventListener("pagehide", function () { if (beatTimer) beat(true, true); });

  // ---------- playback ----------
  function resolveUrl(station) {
    if (station.url) return Promise.resolve(station.url);
    return api("POST", "/api/stream", { station: station }).then(function (r) { return r.url; });
  }
  // The first press after a quiet time can fail while the free server is still waking up: try once more after a short wait.
  function resolveUrlRetry(station) {
    return resolveUrl(station).catch(function (status) {
      if (status === 401 || status === 410) throw status;
      return new Promise(function (done) { setTimeout(done, 4000); }).then(function () { return resolveUrl(station); });
    });
  }
  // A podcast episode or talk has a position: pausing keeps it, and play carries on from there (live radio has no position, so it reconnects).
  function isEpisode(st) { return !!(st && st.url && /(^|,)\s*podcast\s*(,|$)/i.test(st.tags || "")); }
  function resumeEpisode(station) {
    if (!isEpisode(station) || !state.station || state.station.uuid !== station.uuid || !audio.getAttribute("src") || !audio.paused) return false;
    if (bar.getAttribute("data-state") !== "paused") return false;
    setState("loading");
    var p = audio.play();
    if (p && p.catch) p.catch(function (err) { if (err && err.name !== "AbortError") setState("error"); });
    return true;
  }
  var autoStart = false, tapArmed = false;
  // The browser would not start sound by itself: the first tap or key press anywhere (not on a channel or the player's own buttons) starts the chosen channel.
  function armFirstTap(station) {
    if (tapArmed) return; tapArmed = true;
    var go = function (e) {
      if (e.target && e.target.closest && e.target.closest(".st, .st-play, .pr-card, [data-gb], .gb-player, #player, #pl-play")) { off(); return; }
      off();
      if (state.station === station && bar.getAttribute("data-state") !== "playing") play(station);
    };
    var off = function () { document.removeEventListener("click", go, true); document.removeEventListener("keydown", go, true); };
    document.addEventListener("click", go, true); document.addEventListener("keydown", go, true);
  }
  function play(station, list, category) {
    if (!station) return;
    if (resumeEpisode(station)) return;
    if (list && list.length) state.list = list;
    if (!state.list.length || !state.list.some(function (s) { return s.uuid === station.uuid; })) {
      // e.g. a station restored after sign-in: use the list on this page that contains it (or the first list)
      var li = document.querySelector('li.st[data-uuid="' + (window.CSS && CSS.escape ? CSS.escape(station.uuid) : station.uuid) + '"]');
      var ul = li ? li.parentElement : document.querySelector("main ul.stations");
      if (ul) { state.list = listStations(ul); if (!category && ul.dataset.cat) state.category = ul.dataset.cat; }
    }
    // a station chosen from a list takes THAT list's type (or none): never the type of an earlier list
    // (a Quran station played from search used to be counted as "Bollywood")
    if (list && list.length) state.category = category || "";
    else state.category = category || state.category;
    if (state.locked && !station.local) { showGate(station); return; }
    if (state.station && state.station.uuid !== station.uuid) stopBeats(false);
    state.station = station;
    state.track = ""; clearTimeout(trackTimer);
    if (!station.local) { local("sm-last", { station: station, category: state.category }); rememberRecent(station); }
    renderNow();
    clearDog();
    setState("loading");
    resolveUrlRetry(station).then(function (url) {
      if (state.station !== station) return;               // user already picked another station
      if (!(station.local ? /^blob:/ : /^https:\/\//).test(url || "")) { setState("error"); return; }
      audio.src = url;
      audio.volume = Number($("pl-vol").value);
      var p = audio.play();
      var wasAuto = autoStart; autoStart = false;
      if (p && p.catch) p.catch(function (err) {
        if (wasAuto && err && err.name === "NotAllowedError") {      // the browser does not allow sound before a tap: the channel stays chosen, one tap on Play starts it
          if (state.station === station) { audio.removeAttribute("src"); audio.load(); setState("paused"); markLists(); setNow("\u266a " + station.name + " \u2014 tap Play"); armFirstTap(station); }
          return;
        }
        if (err && err.name !== "AbortError") setState("error");
      });
    }, function (status) {
      if (status === 401) { state.locked = true; setState("idle"); showGate(station); }
      else if (status === 410) { forgetRemoved(station); }
      else { setState("error"); }
    });
    if ("mediaSession" in navigator) {
      try {
        navigator.mediaSession.metadata = new MediaMetadata({
          title: station.name, artist: station.local ? "My music" : "Sur Music · Live radio", album: station.country || "",
          artwork: station.favicon ? [{ src: station.favicon, sizes: "96x96" }] : []
        });
      } catch (e) { /* older browsers */ }
    }
    state.toCount = station.local ? null : station;      // counted when the sound really starts ("playing" below)
  }
  function countPlay() {
    var station = state.toCount;
    if (!station || station !== state.station) return;
    state.toCount = null;
    api("POST", "/api/play", { station: station, category: state.category }).catch(function (status) {
      if (status === 410 && state.station === station) forgetRemoved(station);
    });
  }
  // A station the site owner removed (e.g. at the station owner's request): stop it and forget it in this browser.
  function forgetRemoved(station) {
    if (state.station === station) {
      audio.pause(); audio.removeAttribute("src"); audio.load();
      stopBeats(true);
      setState("removed");
    }
    try {
      local("sm-favs", (local("sm-favs") || []).filter(function (s) { return s && s.uuid !== station.uuid; }));
      var last = local("sm-last");
      if (last && last.station && last.station.uuid === station.uuid) localStorage.removeItem("sm-last");
    } catch (e) { /* ignore */ }
    state.list = state.list.filter(function (s) { return s.uuid !== station.uuid; });
  }
  function pause() {
    if (isEpisode(state.station) && audio.getAttribute("src")) {       // keep the place in the episode
      audio.pause(); stopBeats(true); setState("paused"); markLists();
      return;
    }
    audio.pause(); audio.removeAttribute("src"); audio.load();
    stopBeats(true);
    setState("paused"); markLists();
  }
  function toggle() {
    var s = bar.getAttribute("data-state");
    if (s === "playing" || s === "loading") { pause(); return; }
    if (state.station) { play(state.station); return; }
    // Home, Radio, Podcasts and Near me: Play always starts the most popular channel of the visitor's own country,
    // and Back / Next walk through that country's channels. Other pages play their own list.
    var first = document.querySelector("#gbanner, .rc-sec") ? null : document.querySelector("ul.stations li.st:not([data-clone])");
    if (first) play(stationFrom(first), listStations(first.parentElement), first.parentElement.dataset.cat);
    else withLocal(function (list) { play(list[0], list, ""); });      // nothing on this page: the top channel of the visitor's own country
  }
  function step(dir) {
    if (!state.list.length) { toggle(); return; }       // nothing chosen yet: start the first station on the page
    var i = state.list.findIndex(function (s) { return state.station && s.uuid === state.station.uuid; });
    var next = state.list[(i + dir + state.list.length) % state.list.length];
    play(next);
  }

  audio.addEventListener("playing", function () { skips = 0; countPlay(); setState("playing"); pollTrack(); markLists(); if (!beatTimer) startBeats(); });
  audio.addEventListener("waiting", function () { if (audio.src) setState("loading"); });
  var skips = 0;
  audio.addEventListener("error", function () {
    if (!audio.getAttribute("src")) return;
    stopBeats(true); setState("error"); markLists();
    if (skips < 3 && state.list.length > 1) {               // a dead station: quietly try the next one in the list
      skips++;
      var dead = state.station;
      setTimeout(function () { if (state.station === dead && bar.getAttribute("data-state") === "error") step(1); }, 1500);
    }
  });
  audio.addEventListener("ended", function () {           // a file from the visitor's own device: go on with the list
    var st = state.station;
    if (!st || !st.local) return;
    var h = window.SurPlayer && window.SurPlayer.onEnded;
    if (h && h(st)) return;
    step(1);
  });
  audio.addEventListener("stalled", function () { if (!audio.paused) setState("loading"); });

  window.SurPlayer = {                                    // used by /my-music: the visitor's own files play in this same player
    audio: audio, onEnded: null,
    playLocal: function (list, i) { if (list && list[i]) play(list[i], list, ""); },
    setList: function (list) { state.list = list; },
    pause: function () { pause(); }
  };
  $("pl-play").addEventListener("click", toggle);
  // Home banner: one big Play (starts the top channel of the visitor's own country), Back and Next
  var localList = null;
  function withLocal(go) {
    if (localList && localList.length) { go(localList); return; }
    setNow("Finding channels…");
    fetch("/api/local-top", { credentials: "same-origin" }).then(function (r) { return r.json(); }).then(function (d) {
      localList = (d && d.stations) || [];
      if (!localList.length) { setNow("No channel found right now. Please try again."); return; }
      go(localList);
    }, function () { setNow("No internet. Please try again."); });
  }
  // Home and Radio: as soon as the page opens the visitor's own country's top channel is chosen and started
  // (browsers that refuse sound before a tap keep it chosen, so one tap on Play starts it).
  if (document.querySelector("#gbanner, .rc-sec")) {
    var kick = function () {
      if (state.station || bar.getAttribute("data-state") === "playing") return;
      withLocal(function (list) { if (state.station) return; autoStart = true; play(list[0], list, ""); });
    };
    var later = function () { setTimeout(kick, 1500); };           // after the page is drawn and its pictures are loading: never slows the first view
    if (document.readyState === "complete") later(); else window.addEventListener("load", later);
  }
  document.addEventListener("click", function (e) {                    // side menu "Surprise me": a random channel of the visitor's country
    if (!e.target.closest("[data-surprise]")) return;
    withLocal(function (list) { var i = Math.floor(Math.random() * list.length); play(list[i], list, ""); });
  });
  document.addEventListener("click", function (e) {
    var b = e.target.closest("[data-gb]");
    if (!b) return;
    var dir = b.getAttribute("data-gb") === "next" ? 1 : b.getAttribute("data-gb") === "prev" ? -1 : 0;
    if (state.station) { if (dir) step(dir); else toggle(); return; }
    withLocal(function (list) { var i = dir < 0 ? list.length - 1 : 0; play(list[i], list, ""); });
  });
  $("pl-next").addEventListener("click", function () { step(1); });
  $("pl-prev").addEventListener("click", function () { step(-1); });
  $("pl-vol").addEventListener("input", function (e) { audio.volume = Number(e.target.value); local("sm-volume", audio.volume); });

  // Keyboard shortcuts (for everyone, and a big help for blind and low-vision listeners):
  // K = play/pause · N = next · B = previous · M = mute · + / - = volume · F = favourite · S = sleep timer · / = search
  // * Work on any keyboard layout (Urdu, Arabic, Hindi...): the physical key is used (e.code), not the letter typed.
  // * Alt+Shift+K/N/B/M/S also work, for screen readers (NVDA, JAWS) that keep single letters for themselves.
  document.addEventListener("keydown", function (e) {
    if (e.ctrlKey || e.metaKey || e.defaultPrevented) return;
    var t = e.target, tag = (t && t.tagName) || "";
    var combo = e.altKey && e.shiftKey;
    var typing = /^(INPUT|TEXTAREA|SELECT)$/.test(tag) || (t && t.isContentEditable);
    if (typing && !combo) return;
    var code = e.code || "", k = (e.key || "").toLowerCase(), vol = $("pl-vol");
    var letter = /^Key[A-Z]$/.test(code) ? code.slice(3).toLowerCase() : k;
    if (code === "Slash" || k === "/") letter = "/";
    if (k === "+" || k === "=" || code === "NumpadAdd") letter = "+";              // single keys for volume: + and -
    else if (k === "-" || k === "_" || code === "Minus" || code === "NumpadSubtract") letter = "-";
    if (e.altKey && !e.shiftKey && (k === "arrowup" || k === "arrowdown")) {
      vol.value = Math.min(1, Math.max(0, Number(vol.value) + (k === "arrowup" ? 0.1 : -0.1)));
      vol.dispatchEvent(new Event("input"));
      say("Volume " + Math.round(Number(vol.value) * 100) + " percent");
      e.preventDefault(); return;
    }
    if (e.altKey && !combo) return;
    if (e.shiftKey && !combo && letter !== "/" && letter !== "+" && letter !== "-") return;     // "/" and "+" need Shift on some keyboards
    if (letter === "k") { toggle(); announce(); e.preventDefault(); }
    else if (letter === "n") { step(1); announce(); e.preventDefault(); }
    else if (letter === "b") { step(-1); announce(); e.preventDefault(); }
    else if (letter === "+" || letter === "-") {
      vol.value = Math.min(1, Math.max(0, Number(vol.value) + (letter === "+" ? 0.1 : -0.1)));
      vol.dispatchEvent(new Event("input"));
      say("Volume " + Math.round(Number(vol.value) * 100) + " percent");
      e.preventDefault();
    }
    else if (letter === "f" && !combo) {
      if (state.station) { toggleFav(state.station); setTimeout(function () { say(state.favIds.has(state.station.uuid) ? "Saved to favourites" : "Removed from favourites"); }, 200); }
      else say("No station to save.");
      e.preventDefault();
    }
    else if (letter === "s" && !combo) { var sb = $("pl-sleep"); if (sb) sb.click(); e.preventDefault(); }
    else if (letter === "m") { audio.muted = !audio.muted; say(audio.muted ? "Muted" : "Sound on"); e.preventDefault(); }
    else if (letter === "/" || (combo && letter === "s")) {
      var boxes = document.querySelectorAll("main input[type=search], input[type=search]"), q = null;
      for (var i = 0; i < boxes.length && !q; i++) if (boxes[i].offsetParent !== null) q = boxes[i];
      e.preventDefault();
      if (q) { q.focus(); say("Search"); }
      else if (window.SurNav) window.SurNav("/search");
    }
  });
  function announce() {                       // tell screen-reader users what happened
    setTimeout(function () {
      var s = bar.getAttribute("data-state"), name = state.station ? state.station.name : "";
      if (s === "playing" || s === "loading") say((s === "loading" ? "Loading " : "Playing ") + name);
      else if (state.station) say("Paused " + name);
      else say("No station on this page. Press slash to search.");
    }, 150);
  }
  function say(text) {
    var box = document.getElementById("sr-announce");
    if (!box) return;
    box.textContent = "";
    setTimeout(function () { box.textContent = text; }, 30);
  }
  $("pl-fav").addEventListener("click", function () { if (state.station) toggleFav(state.station); });

  // ---------- share: the station that is playing (or the site) with a link ----------
  function stationUrl(st) {
    var slug = String(st.name || "station").toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-+|-+$/g, "").slice(0, 60) || "station";
    return location.origin + "/station/" + st.uuid + "/" + slug;
  }
  function shareNow() {
    var st = state.station && !state.station.local ? state.station : null, url = st ? stationUrl(st) : location.origin + "/";
    var text = st ? "Listen to " + st.name + " live, free:" : "Listen to free live radio from all over the world:";
    if (navigator.share) {
      navigator.share({ title: st ? st.name : "Sur Music", text: text, url: url }).catch(function () { /* closed by the user */ });
    } else {
      window.open("https://wa.me/?text=" + encodeURIComponent(text + " " + url), "_blank", "noopener");
    }
  }
  $("pl-share").addEventListener("click", shareNow);

  // ---------- play on a speaker or TV (Chromecast, AirPlay): the buttons show only when the browser finds one ----------
  (function () {
    var found = false, on = false, pick = null;
    function sync() {
      document.querySelectorAll("[data-cast]").forEach(function (b) { b.hidden = !found; b.setAttribute("aria-pressed", on ? "true" : "false"); });
    }
    if (window.WebKitPlaybackTargetAvailabilityEvent && audio.webkitShowPlaybackTargetPicker) {       // Safari: AirPlay
      audio.addEventListener("webkitplaybacktargetavailabilitychanged", function (e) { found = e.availability === "available"; sync(); });
      audio.addEventListener("webkitcurrentplaybacktargetiswirelesschanged", function () { on = !!audio.webkitCurrentPlaybackTargetIsWireless; sync(); });
      pick = function () { audio.webkitShowPlaybackTargetPicker(); };
    } else if (audio.remote && audio.remote.watchAvailability) {                                       // Chrome, Edge: Cast
      audio.remote.watchAvailability(function (yes) { found = !!yes; sync(); }).catch(function () { /* not possible here: stays hidden */ });
      audio.remote.addEventListener("connect", function () { on = true; sync(); });
      audio.remote.addEventListener("disconnect", function () { on = false; sync(); });
      pick = function () { audio.remote.prompt().catch(function () { /* closed, or this stream cannot be sent */ }); };
    }
    if (!pick) return;
    document.addEventListener("page:load", sync);
    document.addEventListener("click", function (e) { if (e.target.closest && e.target.closest("[data-cast]")) pick(); });
  })();

  if ("mediaSession" in navigator) {
    try {
      navigator.mediaSession.setActionHandler("play", toggle);
      navigator.mediaSession.setActionHandler("pause", pause);
      navigator.mediaSession.setActionHandler("nexttrack", function () { step(1); });
      navigator.mediaSession.setActionHandler("previoustrack", function () { step(-1); });
    } catch (e) { /* unsupported action */ }
  }

  // ---------- favourites ----------
  function localFavs() { return local("sm-favs") || []; }
  function toggleFav(st) {
    if (st.local) return;                                  // a file on the visitor's own device
    var on = state.favIds.has(st.uuid);
    if (state.loggedIn) {
      var req = on ? api("DELETE", "/api/favorites/" + encodeURIComponent(st.uuid))
                   : api("POST", "/api/favorites", { station: st });
      req.catch(function () { /* revert on failure */ if (on) state.favIds.add(st.uuid); else state.favIds.delete(st.uuid); renderNow(); });
    } else {
      var favs = localFavs().filter(function (f) { return f.uuid !== st.uuid; });
      if (!on) favs.unshift(st);
      local("sm-favs", favs.slice(0, 200));
    }
    if (on) state.favIds.delete(st.uuid); else state.favIds.add(st.uuid);
    renderNow();
  }

  function renderLocalFavs() {
    var box = document.getElementById("local-favs");
    if (!box) return;
    var favs = localFavs();
    box.innerHTML = "";
    if (!favs.length) {
      var p = document.createElement("div"); p.className = "empty card";
      p.textContent = box.getAttribute("data-empty"); box.appendChild(p); return;
    }
    var ul = document.createElement("ul"); ul.className = "stations"; ul.setAttribute("data-cat", "favorites");
    favs.forEach(function (st) { ul.appendChild(buildItem(st)); });
    box.appendChild(ul);
  }
  var COLORS = 7;
  function thumbClass(name) { var h = 0; for (var i = 0; i < name.length; i++) h = (h * 31 + name.charCodeAt(i)) % 360; return "c" + (h % COLORS); }
  function buildItem(st) {
    var li = document.createElement("li"); li.className = "st";
    li.setAttribute("data-station", JSON.stringify(st)); li.setAttribute("data-uuid", st.uuid);
    var b = document.createElement("button"); b.className = "st-play"; b.type = "button"; b.setAttribute("aria-label", "Play " + st.name);
    var th = document.createElement("span"); th.className = "thumb " + thumbClass(st.name || "?"); th.setAttribute("data-letter", (st.name || "?").charAt(0).toUpperCase());
    if (st.favicon) { var im = document.createElement("img"); im.src = st.favicon; im.alt = ""; im.loading = "lazy"; im.referrerPolicy = "no-referrer"; th.appendChild(im); }
    var tx = document.createElement("span"); tx.className = "st-text";
    var n = document.createElement("span"); n.className = "st-name"; n.textContent = st.name;
    var m = document.createElement("span"); m.className = "st-meta"; m.textContent = [st.country, st.tags].filter(Boolean).join(" · ");
    tx.appendChild(n); tx.appendChild(m);
    var eq = document.createElement("span"); eq.className = "st-eq"; eq.innerHTML = "<i></i><i></i><i></i>";
    b.appendChild(th); b.appendChild(tx); b.appendChild(eq);
    var f = document.createElement("button"); f.className = "st-fav"; f.type = "button"; f.textContent = "★"; f.setAttribute("aria-label", "Save " + st.name + " to favourites");
    li.appendChild(b); li.appendChild(f);
    return li;
  }

  // ---------- list clicks (event delegation works for swapped pages too) ----------
  document.addEventListener("click", function (e) {
    var fav = e.target.closest(".st-fav");
    if (fav) {
      var st = stationFrom(fav.closest("li.st"));
      if (st) toggleFav(st);
      if (document.getElementById("local-favs") && !state.loggedIn) renderLocalFavs();
      return;
    }
    var btn = e.target.closest(".st-play");
    if (btn) {
      var li = btn.closest("li.st"), ul = li.parentElement;
      var station = stationFrom(li);
      if (state.station && station && station.uuid === state.station.uuid &&
          (bar.getAttribute("data-state") === "playing" || bar.getAttribute("data-state") === "loading")) { pause(); return; }
      play(station, listStations(ul), ul.getAttribute("data-cat"));
      // open the station's own page; in-site navigation keeps the music playing
      var href = li.getAttribute("data-href");
      if (href && !state.locked && location.pathname !== href && window.SurNav) window.SurNav(href);
      return;
    }
    var first = e.target.closest("[data-play-first]");
    if (first) {
      var ul2 = document.querySelector("main ul.stations");
      var li2 = ul2 && ul2.querySelector("li.st");
      if (li2) play(stationFrom(li2), listStations(ul2), ul2.getAttribute("data-cat"));
    }
  });
  // "Listen" buttons on pages that name a station (e.g. the Pakistan FM table) but are not a station list:
  // look the station up, start it, and open its own page.
  document.addEventListener("click", function (e) {
    var a = e.target.closest("[data-play-q]");
    if (!a || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    e.preventDefault();
    if (a.getAttribute("aria-busy") === "true") return;
    var q = a.getAttribute("data-play-q"), cc = (a.getAttribute("data-play-country") || "").toLowerCase();
    var words = (a.getAttribute("data-play-match") || q).toLowerCase().replace(/[^a-z0-9. ]+/g, " ").split(/\s+/).filter(Boolean);
    a.setAttribute("aria-busy", "true");
    fetch("/api/search?q=" + encodeURIComponent(q), { credentials: "same-origin" })
      .then(function (r) { return r.json(); })
      .then(function (data) {
        var list = (data && data.stations) || [], best = null, top = -1;
        list.forEach(function (st) {
          if (!st || !st.url) return;
          var name = (st.name || "").toLowerCase(), pts = 0;
          words.forEach(function (w) { if (name.indexOf(w) !== -1) pts += 2; });
          if (cc && (st.country || "").toLowerCase().indexOf(cc) !== -1) pts += 3;
          if (pts > top) { top = pts; best = st; }
        });
        if (best) {
          var href = best.href; delete best.href;
          play(best, [best], "");
          // like the station lists: start it, then open its own page (in-site, so the music keeps playing)
          if (href && !state.locked && location.pathname !== href && window.SurNav) window.SurNav(href);
        }
        else location.href = a.getAttribute("href") || "/search?q=" + encodeURIComponent(q);
      })
      .catch(function () { location.href = a.getAttribute("href") || "/search?q=" + encodeURIComponent(q); })
      .then(function () { a.removeAttribute("aria-busy"); });
  }, true);
  // broken station logos → show the coloured letter instead
  document.addEventListener("error", function (e) {
    var t = e.target;
    if (t && t.tagName === "IMG" && t.closest(".thumb")) t.remove();
  }, true);

  // ---------- start-up ----------
  // ---------- recently played (this browser only): shown on the home page so people can carry on in one tap ----------
  function rememberRecent(station) {
    try {
      var list = (local("sm-recent") || []).filter(function (x) { return x && x.uuid !== station.uuid; });
      list.unshift(station);
      local("sm-recent", list.slice(0, 8));
    } catch (e) { /* storage full or blocked */ }
  }
  function renderRecent() {
    var box = document.getElementById("recent-box"), ul = document.getElementById("recent-list");
    if (!box || !ul) return;
    var list = local("sm-recent") || [];
    ul.textContent = "";
    list.forEach(function (st) {
      if (!st || !st.uuid || !st.name) return;
      var li = document.createElement("li"); li.className = "st";
      li.setAttribute("data-station", JSON.stringify(st)); li.setAttribute("data-uuid", st.uuid);
      var b = document.createElement("button"); b.type = "button"; b.className = "st-play";
      b.setAttribute("aria-label", "Play " + st.name);
      var th = document.createElement("span"); th.className = "thumb"; th.setAttribute("data-letter", st.name.charAt(0).toUpperCase());
      var tx = document.createElement("span"); tx.className = "st-text";
      var nm = document.createElement("span"); nm.className = "st-name"; nm.textContent = st.name;
      var mt = document.createElement("span"); mt.className = "st-meta"; mt.textContent = [st.country, st.tags].filter(Boolean).join(" · ");
      tx.appendChild(nm); tx.appendChild(mt); b.appendChild(th); b.appendChild(tx); li.appendChild(b); ul.appendChild(li);
    });
    box.hidden = !ul.children.length;
  }
  function onPage() { renderLocalFavs(); renderRecent(); markLists(); }
  document.addEventListener("page:load", onPage);
  // A podcast opened by a tap on its picture plays its newest episode straight away (not when going Back).
  document.addEventListener("page:load", function () {
    if (document.documentElement.getAttribute("data-nav") !== "click" || !/^\/podcasts\/\d+\/?$/.test(location.pathname) || /order=old/.test(location.search)) return;
    var first = document.querySelector("main [data-play-first]"), ul = document.querySelector("main ul.stations"), li = ul && ul.querySelector("li.st");
    if (first && li) play(stationFrom(li), listStations(ul), ul.getAttribute("data-cat"));
  });

  // Sleep timer: each press goes off -> 15 -> 30 -> 60 -> 90 minutes -> off; the radio then stops by itself.
  (function () {
    var btn = $("pl-sleep"); if (!btn) return;
    var opts = [0, 15, 30, 60, 90], at = 0, timer = null, tag = $("pl-sleep-t"), live = $("pl-sleep-live");
    function show(msg) {
      var m = opts[at];
      btn.setAttribute("aria-label", "Sleep timer: " + (m ? m + " minutes" : "off") + ". Press to change.");
      btn.setAttribute("aria-pressed", m ? "true" : "false");
      if (tag) tag.textContent = m ? m + "m" : "";
      if (live) live.textContent = msg;
    }
    btn.addEventListener("click", function () {
      clearTimeout(timer); at = (at + 1) % opts.length;
      var m = opts[at];
      if (m) timer = setTimeout(function () { at = 0; pause(); show("Sleep timer finished. The radio has stopped."); }, m * 60000);
      show(m ? "Sleep timer set. The radio will stop in " + m + " minutes." : "Sleep timer off.");
    });
    show("");
  })();

  renderRecent();
  var vol = local("sm-volume");
  if (typeof vol === "number") { $("pl-vol").value = vol; audio.volume = vol; }
  var last = local("sm-last");
  // Home and Radio start fresh: Play fetches the most popular channel of the visitor's own country, not the last one heard
  if (last && last.station && !document.querySelector("#gbanner, .rc-sec")) { state.station = last.station; state.category = last.category || ""; }
  var pending = state.locked ? null : local("sm-pending");
  if (pending && pending.station) {
    state.station = pending.station; state.category = pending.category || "";
    local("sm-pending", null);
  }
  localFavs().forEach(function (f) { state.favIds.add(f.uuid); });
  renderNow();
  setState("idle");
  onPage();

  fetch("/api/me", { credentials: "same-origin" }).then(function (r) { return r.json(); }).then(function (me) {
    state.locked = !!me.gate && !me.user;
    if (!me.user) return;
    state.loggedIn = true;
    state.favIds = new Set(me.favorites || []);
    var pending = localFavs();
    if (pending.length) {  // move browser favourites into the account once
      api("POST", "/api/favorites/import", { stations: pending }).then(function () {
        pending.forEach(function (f) { state.favIds.add(f.uuid); });
        local("sm-favs", []);
        renderNow();
      }).catch(function () {});
    }
    renderNow();
  }).catch(function () {});
})();

/* A long station name stays on one line and slides to and fro, like the news ticker */
(function () {
  var el = document.getElementById("pl-name");
  if (!el) return;
  var busy = false;
  function fit() {
    busy = true;
    el.classList.remove("pl-marq");
    el.style.removeProperty("--pl-shift");
    var over = el.scrollWidth - el.clientWidth;
    if (over > 4) {
      el.style.setProperty("--pl-shift", "-" + (over + 12) + "px");
      el.style.setProperty("--pl-dur", Math.max(6, Math.round(over / 25)) + "s");
      el.classList.add("pl-marq");
    }
    setTimeout(function () { busy = false; }, 0);
  }
  new MutationObserver(function () { if (!busy) fit(); }).observe(el, { childList: true, characterData: true, subtree: true });
  window.addEventListener("resize", fit);
  fit();
})();
