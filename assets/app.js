(function () {
  var d = document, root = d.documentElement, WA = root.getAttribute("data-wa");
  root.classList.remove("no-js");

  // Header + mobile bar + hero sunset on scroll
  var hdr = d.querySelector(".hdr"), bar = d.querySelector(".mbar"), hero = d.querySelector(".hero"), tick = false;
  function onScroll() {
    var y = window.scrollY, h = hero ? hero.offsetHeight : 600;
    hdr && hdr.classList.toggle("solid", y > 40);
    bar && bar.classList.toggle("on", y > h * 0.6);
    if (hero) hero.style.setProperty("--p", Math.min(y / h, 1).toFixed(3));
    tick = false;
  }
  window.addEventListener("scroll", function () { if (!tick) { tick = true; requestAnimationFrame(onScroll); } }, { passive: true });
  onScroll();

  // Mobile nav
  var burger = d.querySelector(".burger");
  burger && burger.addEventListener("click", function () {
    var open = d.body.classList.toggle("nav-open");
    burger.setAttribute("aria-expanded", open);
  });
  d.querySelectorAll(".nav a").forEach(function (a) {
    a.addEventListener("click", function () { d.body.classList.remove("nav-open"); burger && burger.setAttribute("aria-expanded", "false"); });
  });

  // Stars in hero
  var st = d.querySelector(".stars");
  if (st) for (var i = 0; i < 40; i++) {
    var s = d.createElement("i");
    s.style.cssText = "left:" + (Math.random() * 100) + "%;top:" + (Math.random() * 100) + "%;animation-delay:" + (Math.random() * 3) + "s;opacity:" + (0.4 + Math.random() * 0.6);
    st.appendChild(s);
  }

  // Reveal + count-up
  function count(el) {
    var to = +el.dataset.count, suf = el.dataset.suffix || "", t0 = null;
    function step(t) {
      t0 = t0 || t; var p = Math.min((t - t0) / 1600, 1), v = Math.round(to * (1 - Math.pow(1 - p, 3)));
      el.textContent = v.toLocaleString("en-IN") + suf;
      if (p < 1) requestAnimationFrame(step);
    }
    requestAnimationFrame(step);
  }
  if ("IntersectionObserver" in window) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        if (!e.isIntersecting) return;
        e.target.classList.add("in");
        if (e.target.dataset.count) count(e.target);
        io.unobserve(e.target);
      });
    }, { threshold: 0.15, rootMargin: "0px 0px -40px 0px" });
    d.querySelectorAll(".rv,.tl,[data-count]").forEach(function (el) { io.observe(el); });
  } else d.querySelectorAll(".rv,.tl").forEach(function (el) { el.classList.add("in"); });

  // Filter tabs
  d.querySelectorAll(".tabs button").forEach(function (b) {
    b.addEventListener("click", function () {
      var f = b.dataset.f;
      b.parentNode.querySelectorAll("button").forEach(function (x) { x.setAttribute("aria-selected", x === b); });
      (b.closest(".wrap") || d).querySelectorAll("[data-kind]").forEach(function (c) {
        c.hidden = f !== "all" && (" " + c.dataset.kind + " ").indexOf(" " + f + " ") < 0;
      });
    });
  });

  // Gallery lightbox
  var lb = d.querySelector("dialog.lb");
  if (lb && lb.showModal) {
    var lbImg = lb.querySelector("img"), lbCap = lb.querySelector("figcaption"), cur = 0, list = [];
    var show = function (i) {
      cur = (i + list.length) % list.length;
      var a = list[cur];
      lbImg.src = a.getAttribute("href"); lbImg.alt = a.querySelector("img").alt;
      lbCap.textContent = a.dataset.cap + "  ·  " + (cur + 1) + " / " + list.length;
    };
    d.querySelectorAll("a.gi").forEach(function (a) {
      a.addEventListener("click", function (ev) {
        ev.preventDefault();
        list = [].filter.call(d.querySelectorAll("a.gi"), function (x) { return !x.hidden; });
        show(list.indexOf(a)); lb.showModal();
      });
    });
    lb.querySelector(".lb-x").onclick = function () { lb.close(); };
    lb.querySelector(".lb-p").onclick = function () { show(cur - 1); };
    lb.querySelector(".lb-n").onclick = function () { show(cur + 1); };
    lb.addEventListener("click", function (ev) { if (ev.target === lb) lb.close(); });
    lb.addEventListener("keydown", function (ev) {
      if (ev.key === "ArrowLeft") show(cur - 1);
      if (ev.key === "ArrowRight") show(cur + 1);
    });
    var sx = null;
    lb.addEventListener("touchstart", function (ev) { sx = ev.touches[0].clientX; }, { passive: true });
    lb.addEventListener("touchend", function (ev) {
      if (sx === null) return;
      var dx = ev.changedTouches[0].clientX - sx; sx = null;
      if (Math.abs(dx) > 50) show(cur + (dx < 0 ? 1 : -1));
    });
  }

  // FAQ search
  var fq = d.getElementById("fq");
  if (fq) {
    var none = d.querySelector(".fnone");
    fq.addEventListener("input", function () {
      var q = fq.value.trim().toLowerCase(), any = false;
      d.querySelectorAll(".fcat").forEach(function (g) {
        var hit = false;
        g.querySelectorAll("details").forEach(function (x) {
          var m = !q || x.textContent.toLowerCase().indexOf(q) > -1;
          x.hidden = !m; if (m) { hit = true; x.classList.add("in"); }
          if (q && m) x.open = true; else if (!q) x.open = false;
        });
        g.hidden = !hit; any = any || hit;
      });
      none.hidden = any;
    });
  }

  // "Book" buttons preselect the cruise in the form
  var sel = d.getElementById("f-cruise");
  d.querySelectorAll("[data-book]").forEach(function (b) {
    b.addEventListener("click", function () { if (sel) sel.value = b.dataset.book; });
  });

  // Date: no past dates
  var dt = d.getElementById("f-date");
  if (dt) { var n = new Date(); n.setMinutes(n.getMinutes() - n.getTimezoneOffset()); dt.min = n.toISOString().slice(0, 10); }

  // Form -> WhatsApp
  var form = d.getElementById("book-form");
  form && form.addEventListener("submit", function (e) {
    e.preventDefault();
    var f = form.elements, msg =
      "Hello Cruise Goa! I'd like to book:\n" +
      "Cruise: " + f.cruise.value + "\n" +
      "Date: " + f.date.value + "\n" +
      "Guests: " + f.guests.value + "\n" +
      "Name: " + f.name.value + "\n" +
      "Phone: " + f.phone.value +
      (f.msg.value ? "\nNote: " + f.msg.value : "");
    window.open("https://wa.me/" + WA + "?text=" + encodeURIComponent(msg), "_blank", "noopener");
  });

  var yr = d.getElementById("yr"); if (yr) yr.textContent = new Date().getFullYear();
})();

// Home hero: cruise dock swaps background, headline word and badge
(function () {
  var hh = document.querySelector(".hh");
  if (!hh) return;
  var cards = hh.querySelectorAll(".hh-card"), word = hh.querySelector(".hh-word"), badge = hh.querySelector(".hh-badge .t");
  var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches, timer;
  function show(card) {
    if (card.classList.contains("on")) return;
    var k = card.getAttribute("data-k");
    cards.forEach(function (c) {
      var on = c === card;
      c.classList.toggle("on", on);
      c.querySelector(".hh-tab").setAttribute("aria-pressed", on);
    });
    hh.querySelectorAll(".hh-bg").forEach(function (b) {
      var on = b.getAttribute("data-k") === k, im = b.querySelector("img");
      if (on && im.loading === "lazy") im.loading = "eager";
      b.classList.toggle("on", on);
    });
    function swap() { word.textContent = card.getAttribute("data-w"); badge.textContent = card.getAttribute("data-b"); word.classList.remove("out"); }
    if (reduce) swap(); else { word.classList.add("out"); setTimeout(swap, 300); }
  }
  cards.forEach(function (c) {
    c.querySelector(".hh-tab").addEventListener("click", function () { show(c); reveal(c); start(); });
  });
  function reveal(c) {
    var dk = c.parentNode;
    if (dk.scrollWidth <= dk.clientWidth) return;
    var pad = parseFloat(getComputedStyle(dk).paddingLeft) || 0;
    dk.scrollTo({ left: dk.scrollLeft + c.getBoundingClientRect().left - dk.getBoundingClientRect().left - pad, behavior: reduce ? "auto" : "smooth" });
  }
  // Auto-slide on every screen; a tap restarts the clock, hover/focus pauses it
  var paused = false;
  function start() {
    clearInterval(timer);
    if (reduce) return;
    timer = setInterval(function () {
      if (paused || document.hidden || window.scrollY > hh.offsetHeight * 0.5) return;
      var i = [].indexOf.call(cards, hh.querySelector(".hh-card.on")), n = cards[(i + 1) % cards.length];
      show(n); reveal(n);
    }, 5000);
  }
  var dock = hh.querySelector(".hh-dock");
  if (window.matchMedia("(hover: hover)").matches) {
    dock.addEventListener("mouseenter", function () { paused = true; });
    dock.addEventListener("mouseleave", function () { paused = false; });
  }
  dock.addEventListener("focusin", function (e) { try { paused = e.target.matches(":focus-visible"); } catch (x) {} });
  dock.addEventListener("focusout", function () { paused = false; });
  start();
})();
