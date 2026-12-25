(function () {
  var SITE = "https://1mb160ombr.army/";

  function absUrl(path) {
    if (!path) return SITE;
    if (/^https?:\/\//i.test(path)) return path;
    return SITE + String(path).replace(/^\//, "");
  }

  function copyWithFallback(text) {
    return new Promise(function (resolve, reject) {
      var area = document.createElement("textarea");
      area.value = text;
      area.setAttribute("readonly", "");
      area.style.position = "fixed";
      area.style.top = "0";
      area.style.left = "0";
      area.style.width = "1px";
      area.style.height = "1px";
      area.style.opacity = "0";
      document.body.appendChild(area);
      area.focus();
      area.select();
      area.setSelectionRange(0, text.length);
      var ok = false;
      try { ok = document.execCommand("copy"); } catch (err) { ok = false; }
      document.body.removeChild(area);
      ok ? resolve() : reject(new Error("copy failed"));
    });
  }

  function copyText(text) {
    if (navigator.clipboard && navigator.clipboard.writeText) {
      return navigator.clipboard.writeText(text).catch(function () {
        return copyWithFallback(text);
      });
    }
    return copyWithFallback(text);
  }

  function bindCopy(btn) {
    if (!btn || btn.getAttribute("data-copy-bound")) return;
    btn.setAttribute("data-copy-bound", "1");
    btn.addEventListener("click", function () {
      var url = btn.getAttribute("data-copy-url") || "";
      var status = document.getElementById(btn.getAttribute("data-copy-status") || "");
      copyText(url).then(function () {
        btn.setAttribute("data-copied", "1");
        var original = btn.getAttribute("data-copy-label") || btn.textContent;
        btn.textContent = "Посилання скопійовано";
        if (status) status.textContent = "Посилання скопійовано: " + url;
        window.setTimeout(function () {
          btn.removeAttribute("data-copied");
          btn.textContent = original;
          if (status) status.textContent = "";
        }, 2200);
      }).catch(function () {
        if (status) status.textContent = "Не вдалося скопіювати. Адреса: " + url;
      });
    });
  }

  document.querySelectorAll("[data-copy-url]").forEach(bindCopy);

  var archive = document.getElementById("news-archive");
  if (!archive) return;

  function escapeHtml(value) {
    return String(value == null ? "" : value)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function formatDate(iso) {
    var parts = String(iso || "").split("-");
    if (parts.length !== 3) return iso || "";
    return parts[2] + "." + parts[1] + "." + parts[0];
  }

  function renderIssues(issues) {
    if (!issues || !issues.length) return;
    archive.innerHTML = issues.map(function (issue) {
      var tags = (issue.tags || []).map(function (tag) {
        return "<li>" + escapeHtml(tag) + "</li>";
      }).join("");
      var day = issue.dayOfWar ? " · " + escapeHtml(issue.dayOfWar) + "-та доба" : "";
      var pdf = issue.pdf
        ? '<a class="btn btn--ghost" href="' + escapeHtml(issue.pdf) + '">Завантажити PDF</a>'
        : "";
      return (
        '<article class="news-card">' +
          '<div class="news-card__meta">' +
            '<span class="news-card__date">' + escapeHtml(formatDate(issue.date)) + day + "</span>" +
            (tags ? '<ul class="news-card__tags">' + tags + "</ul>" : "") +
          "</div>" +
          "<h3><a href=\"" + escapeHtml(issue.url) + "\">" + escapeHtml(issue.title) + "</a></h3>" +
          "<p>" + escapeHtml(issue.summary) + "</p>" +
          '<div class="btns">' +
            '<a class="btn btn--gold" href="' + escapeHtml(issue.url) + '">Читати дайджест</a>' +
            pdf +
          "</div>" +
        "</article>"
      );
    }).join("");
  }

  fetch("news/index.json", { credentials: "same-origin" })
    .then(function (res) { return res.ok ? res.json() : Promise.reject(new Error("index")); })
    .then(function (data) {
      var issues = (data && data.issues) || [];
      issues.sort(function (a, b) { return String(b.date).localeCompare(String(a.date)); });
      renderIssues(issues);
      var latest = issues[0];
      if (!latest) return;
      var feature = document.getElementById("news-feature");
      if (!feature) return;
      var title = feature.querySelector("[data-feature-title]");
      var lead = feature.querySelector("[data-feature-lead]");
      var date = feature.querySelector("[data-feature-date]");
      var read = feature.querySelector("[data-feature-read]");
      var pdf = feature.querySelector("[data-feature-pdf]");
      var copy = feature.querySelector("[data-copy-url]");
      if (title && latest.title) title.textContent = latest.title;
      if (lead && latest.summary) lead.textContent = latest.summary;
      if (date) {
        date.textContent = formatDate(latest.date) + (latest.dayOfWar ? " · " + latest.dayOfWar + "-та доба" : "");
      }
      if (read && latest.url) read.setAttribute("href", latest.url);
      if (pdf && latest.pdf) pdf.setAttribute("href", latest.pdf);
      if (copy && latest.url) copy.setAttribute("data-copy-url", absUrl(latest.url));
      var list = feature.querySelector("[data-feature-highlights]");
      if (list && latest.highlights && latest.highlights.length) {
        list.innerHTML = latest.highlights.map(function (item) {
          return "<li><b>" + escapeHtml(item.label) + "</b><span>" + escapeHtml(item.text) + "</span></li>";
        }).join("");
      }
    })
    .catch(function () {
      /* Static HTML fallback stays in place for SEO and no-JS users. */
    });
})();
