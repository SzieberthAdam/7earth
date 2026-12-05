// Keeps images on the character grid: each figure is padded to a whole number of lines.
// Fills the rail of the front page to the height of the lead story.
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

  // The rail beside the lead story: under each teaser the start of its article, ended at a sentence, never in the
  // middle of one.  Of all the ways to end each text at a sentence (or to leave it out), the one that fills the most
  // lines without running past the lead wins; of equally full ones, the most even.  What is left stays below the
  // last "Read" link.

  // Each sentence end of a body: after how many lines it falls, and where (paragraph, character).
  var END = /[.!?…][”’"')\]]*(?=\s+[“‘"(\[]?[A-Z0-9À-ſ]|\s*$)/g;
  function charRange(p, at) {
    // The character at offset ``at`` of the text of paragraph ``p``, as a Range.
    var walk = document.createTreeWalker(p, NodeFilter.SHOW_TEXT), n, pos = 0;
    while ((n = walk.nextNode())) {
      if (at < pos + n.data.length) {
        var r = document.createRange();
        r.setStart(n, at - pos);
        r.setEnd(n, at - pos + 1);
        return r;
      }
      pos += n.data.length;
    }
    return null;
  }
  function sentenceEnds(body, lh) {
    var top = body.getBoundingClientRect().top, out = {};
    body.querySelectorAll("p").forEach(function (p, pi) {
      var text = p.textContent.replace(/\s+$/, ""), m;
      END.lastIndex = 0;
      while ((m = END.exec(text))) {
        var at = m.index + m[0].length - 1, r = charRange(p, at);
        if (m[0].length === 0) END.lastIndex++;
        if (!r) continue;
        var rects = r.getClientRects();
        var lines = Math.ceil(((rects.length ? rects[rects.length - 1] : r.getBoundingClientRect()).bottom - top) / lh - 0.01);
        if (lines > 0) out[lines] = [pi, at];  // the last sentence ending on that line
      }
    });
    return out;
  }
  // Everything after a sentence end goes: the body then ends with that sentence.
  function cutAfter(body, end) {
    var p = body.querySelectorAll("p")[end[0]], r = charRange(p, end[1]);
    var rest = document.createRange();
    rest.setStart(r.endContainer, r.endOffset);
    rest.setEndAfter(body.lastChild);
    rest.deleteContents();
  }

  // One choice per body: -1 leaves it out (and frees its line of space), any other number is its height in lines.
  function bestFit(options, lines) {
    var best = null;
    (function walk(i, picked, used) {
      if (used > lines) return;
      if (i === options.length) {
        var shown = picked.filter(function (x) { return x > 0; });
        var spread = shown.length ? Math.max.apply(null, shown) - Math.min.apply(null, shown) : 0;
        if (!best || used > best.used || (used === best.used && spread < best.spread))
          best = { picked: picked.slice(), used: used, spread: spread };
        return;
      }
      options[i].forEach(function (h) { picked.push(h); walk(i + 1, picked, used + h); picked.pop(); });
    })(0, [], 0);
    return best;
  }

  function fillRail() {
    var root = document.documentElement;
    var lead = document.querySelector("main.front .lead"), rail = document.querySelector("main.front .rail");
    if (!lead || !rail) return;
    var bodies = Array.prototype.slice.call(rail.querySelectorAll(".teaser .body"));
    var lh = lineHeight();
    root.classList.add("fill-rail");
    bodies.forEach(function (b) {
      if (b.full === undefined) b.full = b.innerHTML;  // the whole text, for every new layout
      b.innerHTML = b.full;
      b.style.display = "";
      b.style.height = "auto";
    });
    var ends = bodies.map(function (b) { return sentenceEnds(b, lh); });
    var options = ends.map(function (e) { return [-1].concat(Object.keys(e).map(Number)); });
    bodies.forEach(function (b) { b.style.height = "0px"; });
    var beside = Math.abs(rail.getBoundingClientRect().top - lead.getBoundingClientRect().top) < lh;
    var free = beside ? lead.lastElementChild.getBoundingClientRect().bottom - rail.lastElementChild.getBoundingClientRect().bottom : 0;
    // Measured with every body at height 0 and its line of space above it.
    var fit = beside ? bestFit(options, Math.floor(free / lh + 0.01)) : null;
    if (!fit || !fit.picked.some(function (h) { return h > 0; })) {
      root.classList.remove("fill-rail");
      bodies.forEach(function (b) { b.style.height = ""; b.style.display = ""; b.innerHTML = b.full; });
      return;
    }
    bodies.forEach(function (b, i) {
      var h = fit.picked[i];
      b.style.display = h > 0 ? "" : "none";
      b.style.height = h > 0 ? h * lh + "px" : "";
      if (h > 0) cutAfter(b, ends[i][h]);
    });
  }

  function layout() { all(); fillRail(); }
  document.addEventListener("DOMContentLoaded", function () {
    layout();
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(layout);
  });
  window.addEventListener("resize", layout);
})();
