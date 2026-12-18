// The site's behaviour, no dependencies: header menus, tabs, folding sections, the research and
// benchmark filters, the table of contents that follows the reader, and the ⌘K search palette.
(function () {
  "use strict";
  var $ = function (sel, root) { return (root || document).querySelector(sel); };
  var $$ = function (sel, root) { return Array.prototype.slice.call((root || document).querySelectorAll(sel)); };
  var params = new URLSearchParams(location.search);
  function setParam(key, value) {
    if (value) params.set(key, value); else params.delete(key);
    var q = params.toString();
    history.replaceState(null, "", location.pathname + (q ? "?" + q : "") + location.hash);
  }

  // ------------------------------------------------------------ header

  var burger = $("[data-burger]");
  var mobile = $("#mobile-nav");
  if (burger && mobile) {
    burger.addEventListener("click", function () {
      var open = mobile.hidden;
      mobile.hidden = !open;
      burger.setAttribute("aria-expanded", String(open));
      burger.setAttribute("aria-label", open ? "Close menu" : "Open menu");
    });
  }
  $$("[data-dropdown]").forEach(function (dd) {
    var btn = $("button", dd), menu = $(".menu", dd);
    function set(open) { menu.hidden = !open; btn.setAttribute("aria-expanded", String(open)); }
    btn.addEventListener("click", function () { set(menu.hidden); });
    document.addEventListener("pointerdown", function (ev) { if (!dd.contains(ev.target)) set(false); });
    dd.addEventListener("keydown", function (ev) { if (ev.key === "Escape") { set(false); btn.focus(); } });
    $$("a", menu).forEach(function (a) { a.addEventListener("click", function () { set(false); }); });
  });
  document.addEventListener("keydown", function (ev) {
    if (ev.key === "Escape" && mobile && !mobile.hidden) { mobile.hidden = true; burger.setAttribute("aria-expanded", "false"); }
  });
  if (mobile) $$("a", mobile).forEach(function (a) { a.addEventListener("click", function () { mobile.hidden = true; }); });

  // ------------------------------------------------------------ tabs

  var tabsets = [];
  $$("[data-tabs]").forEach(function (box) {
    var tabs = $$('[role="tab"]', box).filter(function (t) { return t.closest("[data-tabs]") === box; });
    function select(tab, focus) {
      tabs.forEach(function (t) {
        var on = t === tab;
        t.setAttribute("aria-selected", String(on));
        t.tabIndex = on ? 0 : -1;
        var panel = document.getElementById(t.getAttribute("aria-controls"));
        if (panel) panel.classList.toggle("on", on);
      });
      if (focus) tab.focus();
      box.dispatchEvent(new CustomEvent("tabchange"));
    }
    tabs.forEach(function (t, i) {
      t.addEventListener("click", function () { select(t); });
      t.addEventListener("keydown", function (ev) {
        var d = { ArrowRight: 1, ArrowDown: 1, ArrowLeft: -1, ArrowUp: -1 }[ev.key];
        if (ev.key === "Home") d = -i; else if (ev.key === "End") d = tabs.length - 1 - i;
        if (d === undefined) return;
        ev.preventDefault();
        select(tabs[(i + d + tabs.length) % tabs.length], true);
      });
    });
    select(tabs.filter(function (t) { return t.getAttribute("aria-selected") === "true"; })[0] || tabs[0]);
    $$("[data-go]", box).forEach(function (b) {
      b.addEventListener("click", function () {
        var tab = tabs.filter(function (t) { return t.getAttribute("aria-controls") === b.dataset.go; })[0];
        if (tab) { select(tab, true); box.scrollIntoView({ block: "nearest" }); }
      });
    });
    tabsets.push({ box: box, tabs: tabs, select: select });
  });
  // A link to a panel (#step-3, #sf-agent) opens that tab.
  function openTabFor(id) {
    for (var i = 0; i < tabsets.length; i++) {
      var tab = tabsets[i].tabs.filter(function (t) { return t.getAttribute("aria-controls") === id; })[0];
      if (tab) { tabsets[i].select(tab); return tabsets[i].box; }
    }
    return null;
  }

  // ------------------------------------------------------------ copy buttons

  $$("[data-copy]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var box = btn.closest("[data-tabs]") || btn.parentNode;
      var pre = $('[role="tabpanel"].on pre', box) || $("pre", box);
      if (!pre || !navigator.clipboard) return;
      navigator.clipboard.writeText(pre.textContent).then(function () {
        btn.textContent = "Copied";
        setTimeout(function () { btn.textContent = "Copy"; }, 1500);
      });
    });
  });

  // ------------------------------------------------------------ folding

  function setFold(btn, open) {
    var target = document.getElementById(btn.getAttribute("aria-controls"));
    if (!target) return;
    if (open) target.removeAttribute("data-off"); else target.setAttribute("data-off", "");
    btn.setAttribute("aria-expanded", String(open));
    var label = open ? btn.dataset.labelOpen : btn.dataset.labelClosed;
    if (!label) label = open ? "Hide the list" : "Show the list";
    btn.firstChild.nodeValue = label + " ";
  }
  $$("[data-fold]").forEach(function (btn) {
    btn.addEventListener("click", function () { setFold(btn, btn.getAttribute("aria-expanded") !== "true"); });
  });

  // ------------------------------------------------------------ guide: table of contents

  var toc = $("[data-toc]");
  if (toc && "IntersectionObserver" in window) {
    var links = $$("a", toc);
    var sections = links.map(function (a) { return document.getElementById(a.hash.slice(1)); }).filter(Boolean);
    var visible = {};
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) { visible[en.target.id] = en.isIntersecting; });
      var current = sections.filter(function (s) { return visible[s.id]; })[0];
      if (!current) return;
      links.forEach(function (a) {
        var on = a.hash === "#" + current.id;
        a.classList.toggle("on", on);
        if (on && window.innerWidth <= 1000) a.scrollIntoView({ block: "nearest", inline: "nearest" });
      });
    }, { rootMargin: "-120px 0px -55% 0px" });
    sections.forEach(function (s) { io.observe(s); });
  }

  // ------------------------------------------------------------ research feed

  var feed = $("[data-feed]"), modSel = null, repoBox = null;
  if (feed) {
    var state = { kind: params.get("kind") || "", mod: params.get("modality") || "", repo: params.get("repo") === "1" };
    var kindBtns = $$("[data-kind-filter] [data-kind]");
    modSel = $("[data-mod-filter]");
    repoBox = $("[data-repo-filter]");
    if (modSel) modSel.value = state.mod;
    if (repoBox) repoBox.checked = state.repo;
    var rows = $$("[data-section] li[data-kind]");
    function matches(el) {
      return (!state.kind || el.dataset.kind === state.kind) &&
        (!state.mod || (" " + el.dataset.mod + " ").indexOf(" " + state.mod + " ") >= 0) &&
        (!state.repo || el.dataset.repo === "1");
    }
    function applyFeed() {
      var filtered = !!(state.kind || state.mod || state.repo);
      kindBtns.forEach(function (b) { b.setAttribute("aria-pressed", String(b.dataset.kind === state.kind)); });
      rows.forEach(function (el) { el.hidden = !matches(el); });
      $$("[data-section]", feed).forEach(function (sec) {
        var all = $$("li[data-kind]", sec), shown = all.filter(function (el) { return !el.hidden; });
        var count = $("[data-count]", sec);
        if (count) count.textContent = filtered ? shown.length + " of " + all.length + " match" : count.dataset.total + (sec.id === "latest" ? " items filed" : "");
        var none = $("[data-no-match]", sec);
        if (none) none.hidden = !filtered || shown.length > 0;
        if (sec.id !== "latest") sec.hidden = filtered && shown.length === 0;
        var briefs = $("[data-briefs]", sec);
        if (briefs) {
          var bShown = $$("li[data-kind]", briefs).filter(function (el) { return !el.hidden; }).length;
          briefs.hidden = filtered && bShown === 0;
          if (filtered && bShown) setFold($("[data-fold]", briefs), true);
        }
        var heads = $(".body > .items", sec);
        if (heads) heads.hidden = filtered && !$$("li[data-kind]", heads).some(function (el) { return !el.hidden; });
        if (filtered && shown.length && sec.id !== "latest") setFold($(".head [data-fold]", sec), true);
      });
    }
    kindBtns.forEach(function (b) {
      b.addEventListener("click", function () { state.kind = b.dataset.kind; setParam("kind", state.kind); applyFeed(); });
    });
    if (modSel) modSel.addEventListener("change", function () { state.mod = modSel.value; setParam("modality", state.mod); applyFeed(); });
    if (repoBox) repoBox.addEventListener("change", function () { state.repo = repoBox.checked; setParam("repo", state.repo ? "1" : ""); applyFeed(); });
    applyFeed();
  }

  // ------------------------------------------------------------ benchmarks

  var bench = $("[data-bench]"), toggleRow = null;
  if (bench) {
    var bRows = $$("tr.row", bench);
    var selects = $$("select[data-col]", bench);
    var search = $("[data-search]", bench);
    var countEl = $("[data-count]", bench);
    var surfaceTabs = $$('[role="tab"]', bench);
    var surface = params.get("surface") || "";
    search.value = params.get("q") || "";
    selects.forEach(function (s) { s.value = params.get(s.dataset.col) || ""; });
    toggleRow = function (tr, open) {
      var detail = document.getElementById("d-" + tr.dataset.id);
      if (open === undefined) open = detail.hasAttribute("data-off");
      if (open) detail.removeAttribute("data-off"); else detail.setAttribute("data-off", "");
      tr.classList.toggle("open", open);
      $(".toggle", tr).setAttribute("aria-expanded", String(open));
    };
    bRows.forEach(function (tr) {
      tr.addEventListener("click", function (ev) {
        if (ev.target.closest("a")) return;
        toggleRow(tr);
      });
    });
    function applyTable() {
      var shown = 0, q = search.value.trim().toLowerCase();
      surfaceTabs.forEach(function (t) { t.setAttribute("aria-selected", String(t.dataset.surface === surface)); });
      bRows.forEach(function (r) {
        var ok = !surface || r.dataset.surface === surface;
        selects.forEach(function (s) { if (s.value && r.dataset[s.dataset.col] !== s.value) ok = false; });
        if (ok && q) {
          var text = (r.textContent + " " + document.getElementById("d-" + r.dataset.id).textContent).toLowerCase();
          ok = q.split(/\s+/).every(function (w) { return text.indexOf(w) >= 0; });
        }
        r.hidden = !ok;
        document.getElementById("d-" + r.dataset.id).hidden = !ok;
        if (ok) shown++;
      });
      var filtered = !!(surface || q || selects.some(function (s) { return s.value; }));
      countEl.textContent = shown + " of " + bRows.length;
      $("[data-empty]", bench).hidden = shown > 0;
      $$("[data-reset]", bench).forEach(function (b) { b.hidden = !filtered; });
      $$("[data-reset]", bench)[1].hidden = false;
    }
    surfaceTabs.forEach(function (t, i) {
      t.addEventListener("click", function () { surface = t.dataset.surface; setParam("surface", surface); applyTable(); });
      t.addEventListener("keydown", function (ev) {
        var d = { ArrowRight: 1, ArrowLeft: -1 }[ev.key];
        if (!d) return;
        var next = surfaceTabs[(i + d + surfaceTabs.length) % surfaceTabs.length];
        next.focus(); next.click();
      });
    });
    selects.forEach(function (s) { s.addEventListener("change", function () { setParam(s.dataset.col, s.value); applyTable(); }); });
    search.addEventListener("input", function () { setParam("q", search.value.trim()); applyTable(); });
    $$("[data-reset]", bench).forEach(function (b) {
      b.addEventListener("click", function () {
        surface = ""; search.value = "";
        selects.forEach(function (s) { s.value = ""; setParam(s.dataset.col, ""); });
        setParam("surface", ""); setParam("q", "");
        applyTable();
      });
    });
    applyTable();
  }

  // ------------------------------------------------------------ landing on an anchor

  function land() {
    var id = decodeURIComponent(location.hash.slice(1));
    if (!id) return;
    var el = document.getElementById(id);
    if (!el) return;
    var box = openTabFor(id);
    if (el.matches && el.matches("li.item")) {
      if (feed && el.hidden) {
        // The filter hides it: clear the filter rather than land on nothing.
        $$("[data-kind-filter] [data-kind]")[0].click();
        if (modSel) { modSel.value = ""; modSel.dispatchEvent(new Event("change")); }
        if (repoBox && repoBox.checked) { repoBox.checked = false; repoBox.dispatchEvent(new Event("change")); }
      }
      var sec = el.closest("[data-section]");
      var fold = sec && $(".head [data-fold]", sec);
      if (fold) setFold(fold, true);
      var briefs = el.closest("[data-briefs]");
      if (briefs) setFold($("[data-fold]", briefs), true);
      el.classList.add("flash");
      setTimeout(function () { el.classList.remove("flash"); }, 1600);
    }
    if (el.matches && el.matches("tr.row")) {
      if (el.hidden) $$("[data-reset]")[0].click();
      toggleRow(el, true);
      var scroller = el.closest(".table-scroll");
      if (scroller) {
        scroller.scrollIntoView({ block: "start" });
        window.scrollBy(0, -80);
        scroller.scrollTop = el.offsetTop - 48;
        return;
      }
    }
    (box && el.getAttribute("role") === "tabpanel" ? box : el).scrollIntoView({ block: "start" });
  }
  window.addEventListener("hashchange", land);
  if (location.hash) requestAnimationFrame(land);

  // ------------------------------------------------------------ search palette (⌘K)

  var index = null, palette = null, results = [], sel = 0;
  function loadIndex() {
    if (index) return Promise.resolve(index);
    return fetch("search.json").then(function (r) { return r.json(); }).then(function (d) {
      index = d.map(function (x) {
        x._title = x.title.toLowerCase();
        x._all = (x.title + " " + x.text + " " + (x.extra || "") + " " + x.t).toLowerCase();
        return x;
      });
      return index;
    });
  }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
  function score(x, words) {
    var s = 0;
    for (var i = 0; i < words.length; i++) {
      if (x._all.indexOf(words[i]) < 0) return -1;
      if (x._title.indexOf(words[i]) >= 0) s += x._title.indexOf(words[i]) === 0 ? 4 : 2;
    }
    if (x.t.indexOf("Guide") === 0 || x.t.indexOf("Step") === 0) s += 1;
    return s;
  }
  function render() {
    var list = $("ul", palette), none = $(".none", palette);
    var q = $("input", palette).value.trim().toLowerCase();
    if (!index) { list.innerHTML = ""; return; }
    var words = q ? q.split(/\s+/) : [];
    results = words.length
      ? index.map(function (x) { return [score(x, words), x]; }).filter(function (p) { return p[0] >= 0; })
          .sort(function (a, b) { return b[0] - a[0]; }).slice(0, 40).map(function (p) { return p[1]; })
      : index.filter(function (x) { return x.t.indexOf("Guide") === 0; }).concat(index.filter(function (x) { return x.href.indexOf("research.html") === 0; }).slice(0, 6));
    sel = Math.min(sel, Math.max(results.length - 1, 0));
    none.hidden = results.length > 0;
    list.innerHTML = results.map(function (x, i) {
      return '<li role="option" id="sr-' + i + '" aria-selected="' + (i === sel) + '"><a href="' + esc(x.href) + '">' +
        '<span class="ty">' + esc(x.t) + '</span><span class="ti">' + esc(x.title) + '</span>' +
        (x.text ? '<span class="sn">' + esc(x.text) + '</span>' : "") + "</a></li>";
    }).join("");
    $("input", palette).setAttribute("aria-activedescendant", results.length ? "sr-" + sel : "");
  }
  function move(d) {
    if (!results.length) return;
    sel = (sel + d + results.length) % results.length;
    $$("li", palette).forEach(function (li, i) { li.setAttribute("aria-selected", String(i === sel)); });
    var cur = $("#sr-" + sel, palette);
    if (cur) cur.scrollIntoView({ block: "nearest" });
    $("input", palette).setAttribute("aria-activedescendant", "sr-" + sel);
  }
  var lastFocus = null;
  function openSearch() {
    if (palette) return;
    lastFocus = document.activeElement;
    palette = document.createElement("div");
    palette.className = "palette-bg";
    palette.innerHTML = '<div class="palette" role="dialog" aria-modal="true" aria-label="Search">' +
      '<div class="q"><svg width="15" height="15" viewBox="0 0 16 16" aria-hidden="true"><circle cx="7" cy="7" r="4.5" fill="none" stroke="currentColor" stroke-width="1.6"/><path d="M10.5 10.5 L14 14" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></svg>' +
      '<input type="search" placeholder="Search the guide, benchmarks and research" role="combobox" aria-expanded="true" aria-controls="sr-list" aria-autocomplete="list"><span class="kbd">Esc</span></div>' +
      '<ul id="sr-list" role="listbox"></ul><p class="none" hidden>Nothing matches.</p>' +
      '<p class="hint"><span><span class="kbd">↑</span> <span class="kbd">↓</span> to move</span><span><span class="kbd">Enter</span> to open</span></p></div>';
    document.body.appendChild(palette);
    var input = $("input", palette);
    palette.addEventListener("pointerdown", function (ev) { if (ev.target === palette) closeSearch(); });
    palette.addEventListener("click", function (ev) { if (ev.target.closest("a")) closeSearch(true); });
    input.addEventListener("input", function () { sel = 0; render(); });
    input.addEventListener("keydown", function (ev) {
      if (ev.key === "ArrowDown") { ev.preventDefault(); move(1); }
      else if (ev.key === "ArrowUp") { ev.preventDefault(); move(-1); }
      else if (ev.key === "Enter" && results[sel]) { ev.preventDefault(); var href = results[sel].href; closeSearch(true); location.href = href; }
      else if (ev.key === "Escape") { ev.preventDefault(); closeSearch(); }
    });
    input.focus();
    sel = 0;
    loadIndex().then(render, function () { $(".none", palette).hidden = false; $(".none", palette).textContent = "Search could not load."; });
  }
  function closeSearch(navigating) {
    if (!palette) return;
    palette.remove();
    palette = null;
    if (!navigating && lastFocus) lastFocus.focus();
  }
  $$("[data-open-search]").forEach(function (b) { b.addEventListener("click", openSearch); });
  document.addEventListener("keydown", function (ev) {
    var typing = /^(INPUT|TEXTAREA|SELECT)$/.test(document.activeElement.tagName);
    if ((ev.metaKey || ev.ctrlKey) && ev.key.toLowerCase() === "k") { ev.preventDefault(); palette ? closeSearch() : openSearch(); }
    else if (ev.key === "/" && !typing && !palette) { ev.preventDefault(); openSearch(); }
  });
})();
