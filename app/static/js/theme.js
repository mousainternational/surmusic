// Apply the saved theme before first paint (avoids a flash of the wrong theme).
(function () {
  try {
    var t = localStorage.getItem("sm-theme");
    document.documentElement.setAttribute("data-theme", t === "light" ? "light" : "dark");   // dark like the app unless the visitor chose light
  } catch (e) { /* storage blocked: follow the system setting */ }
})();
