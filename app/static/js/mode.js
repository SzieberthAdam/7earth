// The dark and light issues of the modern pages, without a server.
// By default the page follows the browser (prefers-color-scheme). The reader's choice is kept in localStorage
// and set as data-mode on <html>; an inline script in <head> sets it before the first paint.
// ?mode=light or ?mode=dark in the address sets the choice too (the legacy light issue links back with it).
(function () {
  var root = document.documentElement;
  function store(mode) {
    try { localStorage.setItem("mode", mode); } catch (e) {}
    root.dataset.mode = mode;
  }
  function current() {
    if (root.dataset.mode) return root.dataset.mode;
    return matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light";
  }
  var asked = new URLSearchParams(location.search).get("mode");
  if (asked === "light" || asked === "dark") {
    store(asked);
    history.replaceState(null, "", location.pathname + location.hash);
  }
  function legacyLinks() {
    // The old HTML version opens in the same issue: the light one lives under /legacy/light/.
    var light = current() === "light";
    document.querySelectorAll("a.to-legacy").forEach(function (a) {
      a.href = a.getAttribute("href").replace(/^\/legacy\/(light\/)?/, light ? "/legacy/light/" : "/legacy/");
    });
  }
  document.addEventListener("DOMContentLoaded", function () {
    legacyLinks();
    document.querySelectorAll("a[data-mode]").forEach(function (a) {
      a.addEventListener("click", function (ev) {
        ev.preventDefault();
        store(a.dataset.mode);
        legacyLinks();
      });
    });
  });
})();
