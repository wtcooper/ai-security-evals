// Filters for the research feed and the benchmark table. No dependencies.
(function () {
  // Research: one kind and one modality at a time; "" means all.
  var state = { kind: "", mod: "" };
  var items = document.querySelectorAll(".item[data-kind]");
  function applyFeed() {
    items.forEach(function (el) {
      var okK = !state.kind || el.dataset.kind === state.kind;
      var okM = !state.mod || (" " + el.dataset.mod + " ").indexOf(" " + state.mod + " ") >= 0;
      el.hidden = !(okK && okM);
    });
    document.querySelectorAll("details.briefs").forEach(function (d) {
      var filtered = state.kind || state.mod;
      var any = d.querySelectorAll(".item:not([hidden])").length;
      d.hidden = filtered && !any;
      if (filtered && any) d.open = true;
    });
    document.querySelectorAll("section.week").forEach(function (s) {
      s.hidden = !s.querySelector(".item:not([hidden])");
    });
  }
  ["kind", "mod"].forEach(function (key) {
    var btns = document.querySelectorAll("[data-filter-" + key + "]");
    btns.forEach(function (b) {
      b.addEventListener("click", function () {
        state[key] = b.getAttribute("data-filter-" + key);
        btns.forEach(function (x) { x.classList.toggle("on", x === b); });
        applyFeed();
      });
    });
  });

  // Benchmarks table.
  var rows = document.querySelectorAll("table.bench tbody tr");
  if (!rows.length) return;
  var selects = document.querySelectorAll(".table-filters select");
  var search = document.querySelector("[data-search]");
  var count = document.querySelector("[data-count]");
  function applyTable() {
    var shown = 0;
    var q = (search.value || "").toLowerCase();
    rows.forEach(function (r) {
      var ok = true;
      selects.forEach(function (s) { if (s.value && r.dataset[s.dataset.col] !== s.value) ok = false; });
      if (ok && q && r.textContent.toLowerCase().indexOf(q) < 0) ok = false;
      r.hidden = !ok;
      if (ok) shown++;
    });
    count.textContent = shown + " of " + rows.length;
  }
  selects.forEach(function (s) { s.addEventListener("change", applyTable); });
  search.addEventListener("input", applyTable);
  applyTable();
})();
