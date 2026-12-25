// Слайди презентації 160 ОМБр. Без скрипта всі слайди лишаються в потоці сторінки.
(function () {
  var root = document.querySelector("[data-brigade]");
  if (!root) return;
  var slides = Array.prototype.slice.call(root.querySelectorAll("[data-brigade-slide]"));
  var tabs = Array.prototype.slice.call(root.querySelectorAll("[data-brigade-tab]"));
  var viewport = root.querySelector("[data-brigade-viewport]");
  var count = root.querySelector("[data-brigade-count]");
  var bar = root.querySelector("[data-brigade-bar]");
  var controls = root.querySelector("[data-brigade-controls]");
  var n = slides.length;
  var index = 0;
  var timer = null;
  var hoverPaused = false;
  var focusPaused = false;
  var hiddenPaused = document.hidden;
  var reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)");
  var INTERVAL_MS = 4800;
  if (!n || !viewport) return;

  function show(next) {
    index = (next + n) % n;
    var i;
    for (i = 0; i < n; i++) {
      var on = i === index;
      slides[i].classList.toggle("is-on", on);
      slides[i].setAttribute("aria-hidden", on ? "false" : "true");
      if (tabs[i]) {
        tabs[i].setAttribute("aria-selected", on ? "true" : "false");
        tabs[i].tabIndex = on ? 0 : -1;
      }
    }
    if (count) count.textContent = (index + 1) + " / " + n;
    if (bar) bar.style.width = ((index + 1) / n * 100) + "%";
    viewport.setAttribute("aria-label", "Слайд " + (index + 1) + " з " + n);
    startTimer();
  }

  function go(step) {
    show(index + step);
  }

  function focusInside() {
    var active = document.activeElement;
    return !!(active && active !== document.body && root.contains(active));
  }

  function canAutoplay() {
    return n > 1 && !reduceMotion.matches && !hoverPaused && !focusPaused && !focusInside() && !hiddenPaused;
  }

  function stopTimer() {
    if (timer) {
      clearTimeout(timer);
      timer = null;
    }
  }

  function startTimer() {
    stopTimer();
    if (!canAutoplay()) return;
    timer = setTimeout(function () {
      if (!canAutoplay()) {
        startTimer();
        return;
      }
      go(1);
    }, INTERVAL_MS);
  }

  root.classList.add("is-ready");
  if (controls) controls.hidden = false;
  show(0);

  root.querySelector("[data-brigade-prev]").addEventListener("click", function () { go(-1); });
  root.querySelector("[data-brigade-next]").addEventListener("click", function () { go(1); });
  tabs.forEach(function (tab, i) {
    tab.addEventListener("click", function () {
      show(i);
      tab.focus();
    });
  });

  root.addEventListener("keydown", function (event) {
    var key = event.key;
    if (key === "ArrowRight") {
      event.preventDefault();
      go(1);
    } else if (key === "ArrowLeft") {
      event.preventDefault();
      go(-1);
    } else if (key === "Home") {
      event.preventDefault();
      show(0);
    } else if (key === "End") {
      event.preventDefault();
      show(n - 1);
    }
  });

  var startX = 0;
  var startY = 0;
  var tracking = false;
  viewport.addEventListener("pointerdown", function (event) {
    if (event.target.closest("a, button, input, textarea, select")) return;
    if (event.pointerType === "mouse" && event.button !== 0) return;
    tracking = true;
    startX = event.clientX;
    startY = event.clientY;
  });
  viewport.addEventListener("pointerup", function (event) {
    if (!tracking) return;
    tracking = false;
    var dx = event.clientX - startX;
    var dy = event.clientY - startY;
    if (Math.abs(dx) < 48 || Math.abs(dx) < Math.abs(dy)) return;
    go(dx < 0 ? 1 : -1);
  });
  viewport.addEventListener("pointercancel", function () { tracking = false; });

  root.addEventListener("mouseenter", function () {
    hoverPaused = true;
    stopTimer();
  });
  root.addEventListener("mouseleave", function () {
    hoverPaused = false;
    startTimer();
  });
  root.addEventListener("focusin", function () {
    focusPaused = true;
    stopTimer();
  });
  root.addEventListener("focusout", function (event) {
    if (root.contains(event.relatedTarget)) return;
    focusPaused = false;
    startTimer();
  });
  document.addEventListener("visibilitychange", function () {
    hiddenPaused = document.hidden;
    if (hiddenPaused) stopTimer();
    else startTimer();
  });
  function onMotionChange() {
    if (reduceMotion.matches) stopTimer();
    else startTimer();
  }
  if (reduceMotion.addEventListener) reduceMotion.addEventListener("change", onMotionChange);
  else if (reduceMotion.addListener) reduceMotion.addListener(onMotionChange);
})();
