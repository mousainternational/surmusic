// © 2026 Mousa International Software House. All rights reserved.
// "Radio by country": a turning globe with a green dot on every country that has radio. Tap a dot to hear that country.
(function () {
  "use strict";
  var D2R = Math.PI / 180, world = null, countries = null, loading = null, points = [];

  function load() {
    if (loading) return loading;
    loading = Promise.all([
      fetch("/static/js/world.json", { credentials: "same-origin" }).then(function (r) { return r.json(); }),
      fetch("/menu/flags", { credentials: "same-origin" }).then(function (r) { return r.text(); }),
      fetch("/api/globe/points", { credentials: "same-origin" }).then(function (r) { return r.json(); }).catch(function () { return { p: [] }; })
    ]).then(function (res) {
      points = (res[2].p || []).map(function (q) {
        var lo = q[1] * D2R, la = q[0] * D2R;
        return { lat: q[0], lon: q[1], n: q[2], sl: Math.sin(lo), cl: Math.cos(lo), sp: Math.sin(la), cp: Math.cos(la), r: 1.5 + Math.min(2.2, Math.log(q[2] + 1) * 0.7), sx: 0, sy: 0, vis: false };
      });
      world = res[0];
      var doc = new DOMParser().parseFromString(res[1], "text/html"), list = [], byCode = {};
      doc.querySelectorAll("a.flag-tile").forEach(function (a) {
        var n = a.querySelector(".flag-name"), c = (a.getAttribute("data-code") || "").toUpperCase();
        var o = { code: c, name: n ? n.textContent.trim() : "", href: a.getAttribute("href"), x: 0, y: 0, ok: false };
        list.push(o); if (c) byCode[c] = o;
      });
      var polys = [];
      world.forEach(function (k) {
        var best = null, ba = -1;
        k.p.forEach(function (poly) {
          var pts = poly[0], a = 0, cx = 0, cy = 0, minx = 999, maxx = -999, miny = 999, maxy = -999, i, j;
          for (i = 0, j = pts.length - 2; i < pts.length; j = i, i += 2) {
            if (Math.abs(pts[i] - pts[j]) > 180) continue;
            var cr = pts[j] * pts[i + 1] - pts[i] * pts[j + 1];
            a += cr; cx += (pts[j] + pts[i]) * cr; cy += (pts[j + 1] + pts[i + 1]) * cr;
            minx = Math.min(minx, pts[i]); maxx = Math.max(maxx, pts[i]); miny = Math.min(miny, pts[i + 1]); maxy = Math.max(maxy, pts[i + 1]);
          }
          var area = Math.abs(a / 2);
          if (area > ba) { ba = area; best = Math.abs(a) > 1e-6 ? [cx / (3 * a), cy / (3 * a)] : [(minx + maxx) / 2, (miny + maxy) / 2]; }
        });
        var o = byCode[k.c];
        if (o && best && best[0] >= -180 && best[0] <= 180 && best[1] >= -90 && best[1] <= 90) { o.lon = best[0]; o.lat = best[1]; o.ok = true; }
        polys.push(k);
      });
      countries = list;
      return true;
    });
    return loading;
  }

  function inside(pts, lon, lat) {
    var hit = false, i, j;
    for (i = 0, j = pts.length - 2; i < pts.length; j = i, i += 2) {
      var xi = pts[i], yi = pts[i + 1], xj = pts[j], yj = pts[j + 1];
      if (Math.abs(xi - xj) > 180) continue;
      if ((yi > lat) !== (yj > lat) && lon < ((xj - xi) * (lat - yi)) / (yj - yi) + xi) hit = !hit;
    }
    return hit;
  }

  function Globe(box) {
    var cv = box.querySelector(".globe-cv"), stage = box.querySelector(".globe-stage"), ctx = cv.getContext("2d");
    var info = box.querySelector(".globe-info"), pick = box.querySelector(".globe-pick");
    var size = 300, dpr = 1, zoom = 1, rotLon = 70, rotLat = 20, vx = 0, vy = 0, dragging = false, moved = false;
    var zoomGoal = 0, sel = null, ptrs = {}, nptr = 0, pinch0 = 0, zoom0 = 1, selected = "", target = null, running = true, spin = 0.12;
    var token = 0;

    countries.slice().sort(function (a, b) { return a.name.localeCompare(b.name); }).forEach(function (c) {
      var o = document.createElement("option"); o.value = c.code || c.href; o.textContent = c.name; pick.appendChild(o);
    });

    function fit() {
      var r = stage.getBoundingClientRect();
      size = Math.max(180, Math.floor(Math.min(r.width, r.height || r.width)));
      dpr = Math.min(window.devicePixelRatio || 1, 2);
      cv.width = size * dpr; cv.height = size * dpr; cv.style.width = size + "px"; cv.style.height = size + "px";
    }
    function proj(lon, lat, s0, c0, sp0, cp0) {
      var lo = lon * D2R, la = lat * D2R, sl = Math.sin(lo), cl = Math.cos(lo), sp = Math.sin(la), cp = Math.cos(la);
      var sd = sl * c0 - cl * s0, cd = cl * c0 + sl * s0;
      return { x: cp * sd, y: cp0 * sp - sp0 * cp * cd, z: sp0 * sp + cp0 * cp * cd };
    }
    function ring(pts, c, R, s0, c0, sp0, cp0) {
      for (var i = 0; i < pts.length; i += 2) {
        var p = proj(pts[i], pts[i + 1], s0, c0, sp0, cp0), x = p.x, y = p.y;
        if (p.z < 0) { var m = Math.hypot(x, y) || 1; x /= m; y /= m; }
        if (i === 0) ctx.moveTo(c + x * R, c - y * R); else ctx.lineTo(c + x * R, c - y * R);
      }
      ctx.closePath();
    }
    function draw(t) {
      if (!running) return;
      var R = (size / 2 - 6) * zoom, c = size / 2;
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0); ctx.clearRect(0, 0, size, size);
      var s0 = Math.sin(rotLon * D2R), c0 = Math.cos(rotLon * D2R), sp0 = Math.sin(rotLat * D2R), cp0 = Math.cos(rotLat * D2R);
      var halo = ctx.createRadialGradient(c, c, R * 0.95, c, c, R * 1.18);
      halo.addColorStop(0, "rgba(90,160,255,.45)"); halo.addColorStop(1, "rgba(90,160,255,0)");
      ctx.fillStyle = halo; ctx.fillRect(0, 0, size, size);
      var sea = ctx.createRadialGradient(c - R * 0.35, c - R * 0.4, R * 0.1, c, c, R);
      sea.addColorStop(0, "#2d5aa8"); sea.addColorStop(1, "#0b1a46");
      ctx.beginPath(); ctx.arc(c, c, R, 0, 7); ctx.fillStyle = sea; ctx.fill();
      ctx.save(); ctx.beginPath(); ctx.arc(c, c, R, 0, 7); ctx.clip();
      ctx.beginPath();
      world.forEach(function (k) { if (k.c !== selected) k.p.forEach(function (p) { ring(p[0], c, R, s0, c0, sp0, cp0); }); });
      ctx.fillStyle = "#3f8a63"; ctx.fill();
      if (!dragging) { ctx.strokeStyle = "rgba(255,255,255,.28)"; ctx.lineWidth = 0.6; ctx.stroke(); }
      if (selected) {
        ctx.beginPath();
        world.forEach(function (k) { if (k.c === selected) k.p.forEach(function (p) { ring(p[0], c, R, s0, c0, sp0, cp0); }); });
        ctx.fillStyle = "#ff5c93"; ctx.fill(); ctx.strokeStyle = "#fff"; ctx.lineWidth = 1.4; ctx.stroke();
      }
      // shade: the edge of the ball is darker, like a real sphere
      var sh = ctx.createRadialGradient(c - R * 0.3, c - R * 0.35, R * 0.4, c, c, R);
      sh.addColorStop(0, "rgba(0,0,0,0)"); sh.addColorStop(1, "rgba(0,10,40,.5)");
      ctx.fillStyle = sh; ctx.beginPath(); ctx.arc(c, c, R, 0, 7); ctx.fill();
      // a dot for every place that has radio (bigger = more stations)
      var pulse = (Math.sin(t / 420) + 1) / 2, k, o;
      for (k = 0; k < points.length; k++) {
        o = points[k]; o.vis = false;
        var sd = o.sl * c0 - o.cl * s0, cd = o.cl * c0 + o.sl * s0, z = sp0 * o.sp + cp0 * o.cp * cd;
        if (z < 0.08) continue;
        o.sx = c + o.cp * sd * R; o.sy = c - (cp0 * o.sp - sp0 * o.cp * cd) * R; o.vis = true;
        var rr = o.r * Math.min(1.8, 0.7 + zoom * 0.25);
        ctx.beginPath(); ctx.arc(o.sx, o.sy, rr, 0, 7); ctx.fillStyle = "#37d67a"; ctx.fill();
      }
      if (sel && sel.vis) {
        ctx.beginPath(); ctx.arc(sel.sx, sel.sy, 7 + pulse * 5, 0, 7); ctx.strokeStyle = "rgba(255,225,77," + (0.9 - pulse * 0.5) + ")"; ctx.lineWidth = 2; ctx.stroke();
        ctx.beginPath(); ctx.arc(sel.sx, sel.sy, 4.5, 0, 7); ctx.fillStyle = "#ffe14d"; ctx.fill();
      }
      ctx.restore();
      ctx.beginPath(); ctx.arc(c, c, R, 0, 7); ctx.strokeStyle = "rgba(160,200,255,.5)"; ctx.lineWidth = 1.5; ctx.stroke();
      if (zoomGoal) { zoom += (zoomGoal - zoom) * 0.1; if (Math.abs(zoomGoal - zoom) < 0.02) zoomGoal = 0; }
      if (target) {
        var dl = ((target.lon - rotLon + 540) % 360) - 180, da = target.lat - rotLat;
        rotLon += dl * 0.12; rotLat += da * 0.12;
        if (Math.abs(dl) < 0.2 && Math.abs(da) < 0.2) target = null;
      } else if (!dragging) {
        rotLon += vx + (Math.abs(vx) < 0.05 && !selected ? spin / zoom : 0); rotLat = Math.max(-80, Math.min(80, rotLat + vy));
        vx *= 0.94; vy *= 0.94;
      }
      requestAnimationFrame(draw);
    }

    function at(px, py) {
      var R = (size / 2 - 6) * zoom, c = size / 2, best = null, bd = 14, i;
      for (i = 0; i < points.length; i++) {
        var o = points[i]; if (!o.vis) continue;
        var d = Math.hypot(o.sx - px, o.sy - py) - o.r * 0.5; if (d < bd) { bd = d; best = o; }
      }
      if (best) return { dot: best };
      var x = (px - c) / R, y = (c - py) / R, r2 = x * x + y * y; if (r2 > 1) return null;
      var z = Math.sqrt(1 - r2), p0 = rotLat * D2R;
      var lat = Math.asin(z * Math.sin(p0) + y * Math.cos(p0)) / D2R;
      var lon = rotLon + Math.atan2(x, z * Math.cos(p0) - y * Math.sin(p0)) / D2R, L = ((lon + 540) % 360) - 180;
      for (i = 0; i < world.length; i++) for (var j = 0; j < world[i].p.length; j++) {
        if (inside(world[i].p[j][0], L, lat)) {
          var code = world[i].c;
          for (var m = 0; m < countries.length; m++) if (countries[m].code === code) return { country: countries[m] };
          return null;
        }
      }
      return null;
    }

    function flag(o) {
      var fl = info.querySelector(".globe-flag"); fl.textContent = "";
      if (o && o.code) { var im = document.createElement("img"); im.alt = ""; im.width = 28; im.height = 21; im.src = "https://flagcdn.com/w40/" + o.code.toLowerCase() + ".png"; im.referrerPolicy = "no-referrer"; fl.appendChild(im); }
    }
    function chooseCountry(o) {                    // a country (from the list or a tap on its land): fly there
      if (!o) return;
      pick.value = o.code || o.href; selected = o.code; sel = null; ++token;
      if (o.ok) target = { lon: o.lon, lat: o.lat };
      zoomGoal = Math.max(zoom, 2.6);
      info.hidden = false; info.querySelector(".globe-name").textContent = o.name; flag(o);
      info.querySelector(".globe-open").href = o.href;
      var box = info.querySelector(".globe-list"); box.textContent = "";
      var my = token;
      fetch(o.href, { credentials: "same-origin" }).then(function (r) { return r.text(); }).then(function (h) {
        if (my !== token) return;
        var d = new DOMParser().parseFromString(h, "text/html"), ul = d.querySelector("main ul.stations");
        if (ul) { while (ul.children.length > 12) ul.removeChild(ul.lastChild); box.textContent = ""; box.appendChild(ul); }
      }).catch(function () { /* the Open radio button still works */ });
    }
    function chooseDot(o) {                        // a place: show the stations of this place, play right here
      sel = o; selected = ""; var my = ++token;
      target = { lon: o.lon, lat: o.lat }; zoomGoal = Math.max(zoom, 3);
      info.hidden = false;
      info.querySelector(".globe-name").textContent = "…"; flag(null);
      var box = info.querySelector(".globe-list"); box.textContent = "";
      fetch("/globe/stations?lat=" + o.lat + "&lon=" + o.lon, { credentials: "same-origin" }).then(function (r) { return r.text(); }).then(function (h) {
        if (my !== token) return;
        box.innerHTML = h;
        var li = box.querySelector("li.st[data-station]"), st = {};
        try { st = JSON.parse(li.getAttribute("data-station")); } catch (e) { /* no details */ }
        var place = [st.state, st.country].filter(Boolean);
        if (place.length === 2 && place[0] === place[1]) place.pop();
        info.querySelector(".globe-name").textContent = place.join(", ") || "Radio";
        var open = info.querySelector(".globe-open"), c = null;
        for (var i = 0; i < countries.length; i++) if (countries[i].name === st.country) c = countries[i];
        open.hidden = !c; if (c) { open.href = c.href; flag(c); }
      }).catch(function () { box.textContent = ""; });
    }

    stage.addEventListener("pointerdown", function (e) {
      if (e.target.closest("button, a")) return;
      stage.setPointerCapture(e.pointerId); ptrs[e.pointerId] = { x: e.clientX, y: e.clientY }; nptr++;
      dragging = true; vx = vy = 0; target = null;
      if (nptr === 1) moved = false;
      if (nptr === 2) { var k = Object.keys(ptrs); pinch0 = Math.hypot(ptrs[k[0]].x - ptrs[k[1]].x, ptrs[k[0]].y - ptrs[k[1]].y) || 1; zoom0 = zoom; moved = true; }
    });
    stage.addEventListener("pointermove", function (e) {
      var p = ptrs[e.pointerId]; if (!p) return;
      var dx = e.clientX - p.x, dy = e.clientY - p.y; p.x = e.clientX; p.y = e.clientY;
      if (nptr >= 2) { var k = Object.keys(ptrs); zoom = Math.max(0.8, Math.min(9, zoom0 * (Math.hypot(ptrs[k[0]].x - ptrs[k[1]].x, ptrs[k[0]].y - ptrs[k[1]].y) / pinch0))); return; }
      if (Math.abs(dx) + Math.abs(dy) > 1) moved = true;
      var f = 120 / (size * zoom);
      rotLon -= dx * f; rotLat = Math.max(-80, Math.min(80, rotLat + dy * f)); vx = -dx * f * 0.9; vy = dy * f * 0.9;
    });
    function up(e) {
      if (!ptrs[e.pointerId]) return;
      delete ptrs[e.pointerId]; nptr--;
      if (nptr === 1) { pinch0 = 0; return; }
      if (nptr > 0) return;
      dragging = false;
      if (!moved && e.type === "pointerup") { var r = cv.getBoundingClientRect(); var h = at(e.clientX - r.left, e.clientY - r.top); if (h && h.dot) chooseDot(h.dot); else if (h && h.country) chooseCountry(h.country); }
    }
    stage.addEventListener("pointerup", up); stage.addEventListener("pointercancel", up);
    stage.addEventListener("wheel", function (e) { e.preventDefault(); zoom = Math.max(0.8, Math.min(9, zoom * (e.deltaY < 0 ? 1.1 : 0.9))); }, { passive: false });
    box.querySelector(".globe-in").addEventListener("click", function () { zoom = Math.min(9, zoom * 1.3); });
    box.querySelector(".globe-out").addEventListener("click", function () { zoom = Math.max(0.8, zoom / 1.3); zoomGoal = 0; });
    pick.addEventListener("change", function () {
      for (var i = 0; i < countries.length; i++) if ((countries[i].code || countries[i].href) === pick.value) { chooseCountry(countries[i]); break; }
    });
    window.addEventListener("resize", fit, { passive: true });
    fit(); requestAnimationFrame(draw);
    this.stop = function () { running = false; };
    box.visibleDots = function () { return points.filter(function (o) { return o.vis; }).map(function (o) { return [o.sx, o.sy]; }); };
  }

  function start() {
    document.querySelectorAll("[data-globe]").forEach(function (box) {
      if (box.getAttribute("data-on") || !box.offsetParent) return;
      box.setAttribute("data-on", "1");
      load().then(function () { new Globe(box); }).catch(function () { box.removeAttribute("data-on"); });
    });
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start); else start();
  window.addEventListener("resize", start, { passive: true });
})();
