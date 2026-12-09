/* potato · 交互层
   分工：CSS 管所有视觉状态（data-* 属性驱动），这里只负责「量」和「切换状态」。
   只做四件事：主题、顶栏吸附、药丸导航、进度线，外加首屏那颗会转的土豆。
   动效清单与降级路径见仓库根 DESIGN.md 第 6 节。 */

(function () {
  "use strict";

  var doc = document;
  var root = doc.documentElement;
  var reduce = matchMedia("(prefers-reduced-motion: reduce)");
  var $ = function (s, r) { return (r || doc).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || doc).querySelectorAll(s)); };

  /* ── 1. 主题 ──────────────────────────────────────────────────────── */

  var KEY = "potato:theme";

  function stored() {
    try { return localStorage.getItem(KEY); } catch (e) { return null; }
  }

  function paint(t) {
    root.setAttribute("data-theme", t);
    // 地址栏颜色从 --bg 现读，不在 JS 里再抄一份色值
    var m = $('meta[name="theme-color"]');
    if (m) {
      var bg = getComputedStyle(root).getPropertyValue("--bg").trim();
      if (bg) m.setAttribute("content", bg);
    }
    $$("[data-theme-btn]").forEach(function (b) {
      b.setAttribute("aria-pressed", t === "dark" ? "true" : "false");
      b.setAttribute("aria-label", t === "dark" ? "切到浅色" : "切到深色");
    });
  }

  // ?theme=light / ?theme=dark：给截图与分享用，深链优先于本地偏好
  var forced = /[?&]theme=(light|dark)\b/.exec(location.search);
  paint(forced ? forced[1]
        : stored() || (matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light"));

  function toggleTheme(ev) {
    var next = root.getAttribute("data-theme") === "dark" ? "light" : "dark";
    try { localStorage.setItem(KEY, next); } catch (e) {}
    var btn = (ev && ev.currentTarget) || $("[data-theme-btn]");
    var r = btn.getBoundingClientRect();
    var x = r.left + r.width / 2;
    var y = r.top + r.height / 2;

    if (!doc.startViewTransition || reduce.matches) { paint(next); return; }
    root.style.setProperty("--pour-x", x + "px");
    root.style.setProperty("--pour-y", y + "px");
    doc.startViewTransition(function () { paint(next); });
  }
  $$("[data-theme-btn]").forEach(function (b) {
    b.addEventListener("click", toggleTheme);
  });

  /* ── 2. 顶栏吸附 + 阅读进度 ───────────────────────────────────────── */

  var head = $(".site-head");
  var bar = $(".progress");
  var queued = false;

  function frame() {
    queued = false;
    var y = window.scrollY || 0;
    if (head) {
      if (y > 6) head.setAttribute("data-stuck", "1");
      else head.removeAttribute("data-stuck");
    }
    if (bar) {
      var h = doc.documentElement.scrollHeight - innerHeight;
      bar.style.transform = "scaleX(" + (h > 0 ? Math.min(1, y / h) : 0) + ")";
    }
  }
  function onScroll() {
    if (!queued) { queued = true; requestAnimationFrame(frame); }
  }
  addEventListener("scroll", onScroll, { passive: true });
  addEventListener("resize", onScroll);
  frame();

  /* ── 3. 药丸导航：宽度是量的，不是写死的 ─────────────────────────── */

  (function nav() {
    var nav = $("[data-nav]");
    if (!nav) return;
    var pill = doc.createElement("span");
    pill.className = "nav-pill";
    pill.setAttribute("aria-hidden", "true");
    nav.insertBefore(pill, nav.firstChild);

    var cur = $('a[aria-current="page"]', nav);
    var first = true;

    function place(el, animate) {
      if (!el) return;
      var r = el.getBoundingClientRect();
      if (!r.width) { requestAnimationFrame(function () { place(el, false); }); return; }
      var base = nav.getBoundingClientRect();
      if (animate && !first) nav.removeAttribute("data-fresh");
      else nav.setAttribute("data-fresh", "1");
      pill.style.width = r.width + "px";
      pill.style.transform = "translateX(" + (r.left - base.left - 4) + "px)";
      if (first) {
        first = false;
        requestAnimationFrame(function () { nav.removeAttribute("data-fresh"); });
      }
      nav.setAttribute("data-pill", "1");
    }

    place(cur, false);
    $$("a", nav).forEach(function (a) {
      a.addEventListener("pointerenter", function () { place(a, true); });
      a.addEventListener("focus", function () { place(a, true); });
    });
    nav.addEventListener("pointerleave", function () { place(cur, true); });
    addEventListener("resize", function () { place(cur, false); });
    if (doc.fonts && doc.fonts.ready) doc.fonts.ready.then(function () { place(cur, false); });
  })();

  /* ── 4. 首屏计数 ──────────────────────────────────────────────────── */

  function countUp(el) {
    var to = +el.getAttribute("data-count");
    if (isNaN(to)) return;
    if (reduce.matches) { el.textContent = String(to); return; }
    var t0 = 0, dur = 780;
    function step(t) {
      if (!t0) t0 = t;
      var p = Math.min(1, (t - t0) / dur);
      el.textContent = String(Math.round(to * (1 - Math.pow(1 - p, 3))));
      if (p < 1) requestAnimationFrame(step);
    }
    requestAnimationFrame(step);
    // 兜底：标签页被节流时也必须停在终值，不能停在 0
    setTimeout(function () { el.textContent = String(to); }, dur + 400);
  }

  var counters = $$("[data-count]");
  if (counters.length) {
    // 已经在视野里的直接给终值：进页面先闪一下 0 是缺陷，不是动效
    var vis = counters.filter(function (el) {
      var r = el.getBoundingClientRect();
      return r.top < innerHeight && r.bottom > 0;
    });
    vis.forEach(function (el) { el.textContent = el.getAttribute("data-count"); });
    var rest = counters.filter(function (el) { return vis.indexOf(el) < 0; });
    if (rest.length && "IntersectionObserver" in window) {
      var io = new IntersectionObserver(function (es) {
        es.forEach(function (e) {
          if (!e.isIntersecting) return;
          countUp(e.target);
          io.unobserve(e.target);
        });
      }, { rootMargin: "0px 0px -8% 0px" });
      rest.forEach(function (el) { io.observe(el); });
    } else {
      rest.forEach(function (el) { el.textContent = el.getAttribute("data-count"); });
    }
  }

  /* ── 5. 复制 ──────────────────────────────────────────────────────── */

  function copy(text) {
    if (navigator.clipboard && navigator.clipboard.writeText) {
      return navigator.clipboard.writeText(text);
    }
    return new Promise(function (res, rej) {
      var ta = doc.createElement("textarea");
      ta.value = text;
      ta.style.position = "fixed";
      ta.style.opacity = "0";
      doc.body.appendChild(ta);
      ta.select();
      var ok = false;
      try { ok = doc.execCommand("copy"); } catch (e) {}
      ta.remove();
      ok ? res() : rej();
    });
  }

  $$("[data-copy]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var box = btn.closest(".codebox");
      var code = box && $("code", box);
      if (!code) return;
      copy(code.innerText).then(function () {
        btn.textContent = "已复制";
        btn.setAttribute("data-done", "1");
        btn.setAttribute("data-pulse", "1");
        setTimeout(function () { btn.removeAttribute("data-pulse"); }, 200);
        setTimeout(function () {
          btn.textContent = "复制";
          btn.removeAttribute("data-done");
        }, 1600);
      }).catch(function () { btn.textContent = "手动选"; });
    });
  });

  /* ── 6. 磁吸：只给主按钮，幅度 6px ────────────────────────────────── */

  $$("[data-magnet]").forEach(function (el) {
    var raf = 0, mx = 0, my = 0;
    function apply() {
      raf = 0;
      el.style.transform = "translate(" + mx.toFixed(1) + "px," + my.toFixed(1) + "px)";
    }
    el.addEventListener("pointermove", function (e) {
      if (reduce.matches || e.pointerType === "touch") return;
      var r = el.getBoundingClientRect();
      var dx = e.clientX - (r.left + r.width / 2);
      var dy = e.clientY - (r.top + r.height / 2);
      var d = Math.hypot(dx, dy) || 1;
      var s = Math.max(0, 1 - d / (Math.max(r.width, r.height) * .9));
      mx = dx / d * 6 * s;
      my = dy / d * 6 * s;
      if (!raf) raf = requestAnimationFrame(apply);
    });
    el.addEventListener("pointerleave", function () {
      mx = 0; my = 0;
      if (!raf) raf = requestAnimationFrame(apply);
    });
  });

  /* ── 7. 土豆：整颗随指针轻微倾斜 ─────────────────────────────────── */

  (function spud() {
    var stage = $("[data-spud-stage]");
    var el = $("[data-spud-tilt]");
    if (!stage || !el) return;

    // 立体感由素材本身承担，这里只补一点点回应。
    // 角度必须小：超过 10° 就会看出「一张图在转」，而不是「一颗土豆在转」。
    var MAXY = 7, MAXX = 5;

    // 直接写目标角，平滑交给 CSS 的 transition：
    // 少一层自己的 rAF 插值，也就少一处「在别人的测试环境里不动」的隐患。
    function aim(yaw, pitch) {
      el.style.transform =
        "rotateY(" + yaw.toFixed(2) + "deg) rotateX(" + pitch.toFixed(2) + "deg)";
    }

    if (!reduce.matches) {
      stage.addEventListener("pointermove", function (e) {
        if (e.pointerType === "touch") return;
        var r = stage.getBoundingClientRect();
        if (!r.width || !r.height) return;
        aim(((e.clientX - r.left) / r.width - 0.5) * 2 * MAXY,
            -((e.clientY - r.top) / r.height - 0.5) * 2 * MAXX);
        stage.setAttribute("data-touched", "1");
      }, { passive: true });
      stage.addEventListener("pointerleave", function () { aim(0, 0); });
    }

    var LINES = [
      "先复述目标。我复述对了吗？",
      "证据在哪？跑过没有？",
      "状态住在哪？说清楚再动手。",
      "这条检查会变红吗？不会就是没有。",
      "别加第二个工作流。",
      "改完跑 harness_check.py。",
      "删掉比加上更难，也更值钱。"
    ];
    var said = 0, bubble = $("[data-bubble]", stage), hideT = 0, popT = 0;

    el.addEventListener("click", function () {
      stage.setAttribute("data-touched", "1");

      el.setAttribute("data-pop", "1");
      clearTimeout(popT);
      popT = setTimeout(function () { el.removeAttribute("data-pop"); }, 170);

      if (!bubble) return;
      bubble.textContent = LINES[said % LINES.length];
      said++;
      stage.setAttribute("data-say", "1");
      clearTimeout(hideT);
      hideT = setTimeout(function () { stage.removeAttribute("data-say"); }, 4200);
    });
  })();
})();
