/* An eye in every password field: press it to see what you type. The field is hidden again when the form is sent. */
(function () {
  "use strict";
  var OPEN = '<path d="M2 12s3.6-6.5 10-6.5S22 12 22 12s-3.6 6.5-10 6.5S2 12 2 12z"/><circle cx="12" cy="12" r="3"/>';
  var SHUT = OPEN + '<path d="M4 4l16 16"/>';
  var set = function (el, o) { for (var k in o) el.style.setProperty(k, o[k], "important"); };
  function paint(b, i) {
    var seen = i.type === "text";
    b.innerHTML = '<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + (seen ? SHUT : OPEN) + "</svg>";
    b.setAttribute("aria-label", seen ? "Hide password" : "Show password"); b.title = seen ? "Hide password" : "Show password";
  }
  function add(i) {
    if (i.hasAttribute("data-eye") || i.type !== "password" || !i.parentNode || [].some.call(i.parentNode.children, function (x) { return x.matches('button[aria-label="Show password"]'); })) return;          // some fields have one already
    i.setAttribute("data-eye", "");
    var cs = getComputedStyle(i), p = i.parentNode, ps = getComputedStyle(p), had = document.activeElement === i;
    var room = p.clientWidth - parseFloat(ps.paddingLeft) - parseFloat(ps.paddingRight), wide = i.offsetWidth > room - 4, flex = /flex/.test(ps.display) && /row/.test(ps.flexDirection);
    var label = i.closest("label"), box = document.createElement("span"), b = document.createElement("button");
    if (label && !i.getAttribute("aria-label")) i.setAttribute("aria-label", label.textContent.trim().slice(0, 120));      // the name of the field stays without the button
    set(box, { position: "relative", display: wide || flex ? "block" : "inline-block", width: wide ? "100%" : flex ? "auto" : i.offsetWidth + "px", "max-width": "100%", margin: cs.margin, padding: "0", "box-sizing": "border-box", "vertical-align": cs.verticalAlign });
    if (flex) set(box, { flex: cs.flexGrow + " " + cs.flexShrink + " " + (cs.flexBasis === "auto" ? i.offsetWidth + "px" : cs.flexBasis), "min-width": "0" });
    p.insertBefore(box, i); box.appendChild(i); box.appendChild(b); b.type = "button"; b.className = "eye-button";
    set(i, { width: "100%", margin: "0", "padding-right": "50px", "box-sizing": "border-box" });
    set(b, { position: "absolute", right: "4px", top: "50%", transform: "translateY(-50%)", width: "42px", height: "42px", "max-height": "100%", "min-width": "0", "min-height": "0", margin: "0", padding: "0", border: "0", background: "transparent", "box-shadow": "none", color: cs.color, opacity: ".75", display: "flex", "align-items": "center", "justify-content": "center", cursor: "pointer", "border-radius": "8px" });
    paint(b, i);
    b.addEventListener("click", function (e) { e.preventDefault(); e.stopPropagation(); i.type = i.type === "password" ? "text" : "password"; paint(b, i); });
    if (had) i.focus();
  }
  var look = new IntersectionObserver(function (l) { l.forEach(function (x) { if (x.isIntersecting && x.target.offsetWidth) { look.unobserve(x.target); add(x.target); } }); });
  var find = function () { document.querySelectorAll('input[type="password"]:not([data-eye]):not([data-eye-wait])').forEach(function (i) { i.setAttribute("data-eye-wait", ""); look.observe(i); }); };
  document.addEventListener("submit", function (e) { e.target.querySelectorAll('input[data-eye][type="text"]').forEach(function (i) { i.type = "password"; paint(i.parentNode.querySelector(".eye-button"), i); }); }, true);
  var wait = 0; new MutationObserver(function () { if (!wait) wait = setTimeout(function () { wait = 0; find(); }, 60); }).observe(document.documentElement, { childList: true, subtree: true });
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", find); else find();
})();
