// Пошук і фільтри сторінки вакансій. Дані вже в HTML; скрипт лише ховає картки.
(function () {
  var form = document.getElementById("job-filters");
  var list = document.getElementById("job-list");
  var countEl = document.getElementById("job-count");
  var emptyEl = document.getElementById("job-empty");
  var hotBand = document.getElementById("hot-band");
  var restBand = document.getElementById("rest-band");
  if (!form || !list) return;

  var jobs = Array.prototype.slice.call(list.querySelectorAll(".job"));
  var total = jobs.length;
  var qInput = document.getElementById("q");
  var dirInput = document.getElementById("dir");
  var rankInput = document.getElementById("rank");
  var payInput = document.getElementById("pay");
  var kindInput = document.getElementById("kind");
  var sortInput = document.getElementById("sort");
  var hotInput = document.getElementById("hot");
  var knownPay = { "100000": 1, "300000": 1, "500000": 1 };
  var knownKind = { "бойова": 1, "забезпечення": 1 };

  function norm(value) {
    return String(value || "")
      .toLowerCase()
      .replace(/['’`ʼ′ʹ´]/g, "")
      .replace(/ё/g, "е")
      .replace(/[^\p{L}\p{N}]+/gu, " ")
      .replace(/\s+/g, " ")
      .trim();
  }

  function stem(token) {
    var endings = ["ями", "ами", "ою", "ею", "ів", "ій", "ий", "ах", "ях", "ом", "ем", "ім", "а", "я", "у", "ю", "і", "и", "е"];
    var i;
    for (i = 0; i < endings.length; i++) {
      if (token.length - endings[i].length >= 4 && token.slice(-endings[i].length) === endings[i]) {
        return token.slice(0, -endings[i].length);
      }
    }
    return token;
  }

  function matchesQuery(blob, query) {
    if (!query) return true;
    var tokens = query.split(" ").filter(function (token) { return token.length >= 2; });
    var i;
    for (i = 0; i < tokens.length; i++) {
      var token = tokens[i];
      if (blob.indexOf(token) !== -1) continue;
      var rooted = stem(token);
      if (rooted !== token && rooted.length >= 4 && blob.indexOf(rooted) !== -1) continue;
      return false;
    }
    return true;
  }

  function plural(n) {
    var mod10 = n % 10;
    var mod100 = n % 100;
    if (mod10 === 1 && mod100 !== 11) return "тип посади";
    if (mod10 >= 2 && mod10 <= 4 && (mod100 < 12 || mod100 > 14)) return "типи посад";
    return "типів посад";
  }

  function read() {
    var pay = payInput.value;
    var kind = kindInput.value;
    return {
      q: norm(qInput.value).slice(0, 80),
      dir: dirInput.value,
      rank: rankInput.value,
      pay: knownPay[pay] ? pay : "",
      kind: knownKind[kind] ? kind : "",
      hot: hotInput.checked,
      sort: sortInput.value === "pay" ? "pay" : "priority"
    };
  }

  function isDefault(state) {
    return !state.q && !state.dir && !state.rank && !state.pay && !state.kind && !state.hot && state.sort === "priority";
  }

  function match(job, state) {
    if (state.hot && job.dataset.hot !== "1") return false;
    if (state.dir && job.dataset.dir !== state.dir) return false;
    if (state.rank && job.dataset.rank !== state.rank) return false;
    if (state.kind && job.dataset.kind !== state.kind) return false;
    if (state.pay && Number(job.dataset.pay) > Number(state.pay)) return false;
    return matchesQuery(job.dataset.q || "", state.q);
  }

  function writeUrl(state) {
    var params = new URLSearchParams();
    if (state.q) params.set("q", state.q);
    if (state.dir) params.set("dir", state.dir);
    if (state.rank) params.set("rank", state.rank);
    if (state.pay) params.set("pay", state.pay);
    if (state.kind) params.set("kind", state.kind);
    if (state.hot) params.set("hot", "1");
    if (state.sort === "pay") params.set("sort", "pay");
    var next = location.pathname + (params.toString() ? "?" + params.toString() : "") + location.hash;
    var current = location.pathname + location.search + location.hash;
    if (next !== current) history.replaceState(null, "", next);
  }

  function apply(pushUrl) {
    var state = read();
    var shown = 0;
    var defaults = isDefault(state);
    jobs.sort(function (a, b) {
      if (state.sort === "pay") {
        var diff = Number(b.dataset.pay) - Number(a.dataset.pay);
        if (diff) return diff;
      }
      return Number(a.dataset.order) - Number(b.dataset.order);
    });
    if (defaults) {
      hotBand.hidden = false;
      restBand.hidden = false;
      list.appendChild(hotBand);
      jobs.forEach(function (job) {
        if (job.dataset.hot === "1") list.appendChild(job);
      });
      list.appendChild(restBand);
      jobs.forEach(function (job) {
        job.hidden = false;
        shown += 1;
        if (job.dataset.hot !== "1") list.appendChild(job);
      });
    } else {
      hotBand.hidden = true;
      restBand.hidden = true;
      jobs.forEach(function (job) {
        var ok = match(job, state);
        job.hidden = !ok;
        if (ok) shown += 1;
        list.appendChild(job);
      });
    }
    countEl.textContent = "Показано " + shown + " " + plural(shown) + " із " + total;
    emptyEl.hidden = shown !== 0;
    if (pushUrl) writeUrl(state);
  }

  function fillFromUrl() {
    var params = new URLSearchParams(location.search);
    qInput.value = (params.get("q") || "").slice(0, 80);
    setSelect(dirInput, params.get("dir") || "");
    setSelect(rankInput, params.get("rank") || "");
    setSelect(payInput, knownPay[params.get("pay") || ""] ? params.get("pay") : "");
    setSelect(kindInput, knownKind[params.get("kind") || ""] ? params.get("kind") : "");
    setSelect(sortInput, params.get("sort") === "pay" ? "pay" : "priority");
    hotInput.checked = params.get("hot") === "1";
  }

  function setSelect(select, value) {
    var i;
    select.value = "";
    for (i = 0; i < select.options.length; i++) {
      if (select.options[i].value === value) {
        select.value = value;
        return;
      }
    }
  }

  form.addEventListener("submit", function (event) {
    event.preventDefault();
    apply(true);
  });
  form.addEventListener("input", function () { apply(true); });
  form.addEventListener("change", function () { apply(true); });
  form.addEventListener("reset", function () {
    window.setTimeout(function () { apply(true); }, 0);
  });
  document.querySelectorAll("[data-suggest]").forEach(function (button) {
    button.addEventListener("click", function () {
      form.reset();
      qInput.value = button.getAttribute("data-suggest") || "";
      apply(true);
      qInput.focus();
    });
  });
  window.addEventListener("popstate", function () {
    fillFromUrl();
    apply(false);
  });

  fillFromUrl();
  apply(false);
})();
