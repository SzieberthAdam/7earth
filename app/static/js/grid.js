// Keeps images on the character grid: each figure is padded to a whole number of lines.
// Add ?grid to the address to see the grid.
(function () {
  if (/[?&]grid\b/.test(location.search)) document.documentElement.classList.add("show-grid");
  function lineHeight() {
    return parseFloat(getComputedStyle(document.documentElement).lineHeight) || 20;
  }
  function snap(img) {
    var fig = img.closest("figure") || img.parentElement;
    if (!fig || !img.complete) return;
    var lh = lineHeight();
    fig.style.paddingBottom = "0";
    var h = img.getBoundingClientRect().height;
    var rest = Math.ceil(h / lh) * lh - h;
    fig.style.paddingBottom = rest + "px";
  }
  function all() {
    document.querySelectorAll("figure img, p img").forEach(function (img) {
      if (img.complete) snap(img); else img.addEventListener("load", function () { snap(img); });
    });
  }
  document.addEventListener("DOMContentLoaded", all);
  window.addEventListener("resize", all);
})();
