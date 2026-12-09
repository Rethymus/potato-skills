/* potato · 暖窗 Warm Pane — 交互层
   分工：CSS 负责所有视觉状态（data-* 属性驱动），这里只负责「量」和「切换状态」。
   每种效果都在 motion.html 登记，且必须有降级路径。 */

(function () {
  "use strict";

  var doc = document;
  var root = doc.documentElement;
  var reduce = matchMedia("(prefers-reduced-motion: reduce)");
  var $ = function (s, r) { return (r || doc).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || doc).querySelectorAll(s)); };
  var clamp = function (v, a, b) { return v < a ? a : v > b ? b : v; };

  /* ── 1. 主题 ──────────────────────────────────────────────────────── */

  var KEY = "potato:theme";

  function stored() {
    try { return localStorage.getItem(KEY); } catch (e) { return null; }
  }
  function paint(t) {
    root.setAttribute("data-theme", t);
    // 移动端浏览器地址栏的颜色：从 --bg 现读，不在 JS 里再抄一份色值
    var m = $('meta[name="theme-color"]');
    if (m) {
      var bg = getComputedStyle(root).getPropertyValue("--bg").trim();
      if (bg) m.setAttribute("content", bg);
    }
    $$("[data-theme-btn]").forEach(function (b) {
      b.setAttribute("aria-pressed", t === "light" ? "true" : "false");
      b.setAttribute("aria-label", t === "light" ? "切到深色" : "切到浅色");
    });
  }

  // ?theme=light / ?theme=dark：给截图与分享用，深链优先于本地偏好
  var forced = /[?&]theme=(light|dark)\b/.exec(location.search);
  paint(forced ? forced[1]
        : stored() || (matchMedia("(prefers-color-scheme: light)").matches ? "light" : "dark"));

  function ring(x, y) {
    if (reduce.matches) return;
    var r = doc.createElement("div");
    r.className = "pour-ring";
    r.style.setProperty("--pour-x", x + "px");
    r.style.setProperty("--pour-y", y + "px");
    doc.body.appendChild(r);
    r.addEventListener("animationend", function () { r.remove(); });
    setTimeout(function () { if (r.isConnected) r.remove(); }, 1200);
  }

  function toggleTheme(ev) {
    var next = root.getAttribute("data-theme") === "light" ? "dark" : "light";
    try { localStorage.setItem(KEY, next); } catch (e) {}

    var btn = ev && ev.currentTarget;
    if (!btn) btn = $("[data-theme-btn]");
    var r = btn.getBoundingClientRect();
    var x = r.left + r.width * 0.5;
    var y = r.top + r.height * 0.5;

    if (!doc.startViewTransition || reduce.matches) { paint(next); return; }

    root.style.setProperty("--pour-x", x + "px");
    root.style.setProperty("--pour-y", y + "px");
    root.setAttribute("data-pour", "1");
    ring(x, y);

    var t = doc.startViewTransition(function () { paint(next); });
    t.finished.finally(function () { root.removeAttribute("data-pour"); });
  }

  doc.addEventListener("click", function (e) {
    var b = e.target.closest("[data-theme-btn]");
    if (b) { e.preventDefault(); toggleTheme({ currentTarget: b }); }
  });

  /* ── 2. 跨页：从点下去的位置泼出去 ────────────────────────────────── */

  var POUR = "potato:pour";

  function savePour(e) {
    var a = e.target.closest("a[href]");
    if (!a) return;
    if (e.metaKey || e.ctrlKey || e.shiftKey || e.button !== 0) return;
    var href = a.getAttribute("href");
    if (!href || /^(https?:|mailto:|#)/.test(href)) return;
    try {
      sessionStorage.setItem(POUR, JSON.stringify({
        x: Math.round(e.clientX || innerWidth / 2),
        y: Math.round(e.clientY || innerHeight / 2)
      }));
    } catch (err) {}
  }
  doc.addEventListener("click", savePour, true);

  addEventListener("pagereveal", function () {
    var raw;
    try { raw = sessionStorage.getItem(POUR); sessionStorage.removeItem(POUR); } catch (e) { return; }
    if (!raw) return;
    var p;
    try { p = JSON.parse(raw); } catch (e) { return; }
    root.style.setProperty("--pour-x", p.x + "px");
    root.style.setProperty("--pour-y", p.y + "px");
    root.setAttribute("data-pour", "1");
    ring(p.x, p.y);
    setTimeout(function () { root.removeAttribute("data-pour"); }, 900);
  });

  /* ── 3. 顶栏玻璃化 ────────────────────────────────────────────────── */

  var head = $(".site-head");
  var lastStuck = null;
  function stick() {
    var on = (scrollY || pageYOffset) > 6 ? "1" : "0";
    if (head && on !== lastStuck) { head.setAttribute("data-stuck", on); lastStuck = on; }
  }

  /* ── 4. 导航滑块 ──────────────────────────────────────────────────── */

  function pillOf(nav) {
    var p = nav.querySelector(".nav-pill");
    if (!p) { p = doc.createElement("span"); p.className = "nav-pill"; nav.appendChild(p); }
    return p;
  }

  function movePill(nav, target) {
    var p = pillOf(nav);
    if (!target) { p.setAttribute("data-on", "0"); nav.removeAttribute("data-pill"); return; }
    var w = target.offsetWidth;
    if (!w) { requestAnimationFrame(function () { movePill(nav, target); }); return; }
    p.style.width = w + "px";
    p.style.transform = "translateX(" + target.offsetLeft + "px)";
    p.setAttribute("data-on", "1");
    nav.setAttribute("data-pill", "1");
  }

  function initNavPill(nav) {
    if (!nav) return;
    var links = $$("a", nav);
    var active = nav.querySelector('[aria-current="page"]');
    // 首次落位不过渡，避免从 0 宽长出来；随后再放开过渡
    nav.setAttribute("data-fresh", "1");
    movePill(nav, active || links[0]);
    requestAnimationFrame(function () {
      requestAnimationFrame(function () { nav.removeAttribute("data-fresh"); });
    });
    links.forEach(function (a) {
      a.addEventListener("pointerenter", function () { movePill(nav, a); });
      a.addEventListener("focus", function () { movePill(nav, a); });
    });
    nav.addEventListener("pointerleave", function () { movePill(nav, active || links[0]); });
    nav.addEventListener("focusout", function () {
      setTimeout(function () {
        if (!nav.contains(doc.activeElement)) movePill(nav, active || links[0]);
      }, 40);
    });
  }

  $$("[data-nav]").forEach(initNavPill);

  /* ── 5. 章节轨 ────────────────────────────────────────────────────── */

  function initRail(rail) {
    var track = $(".rail-track", rail);
    var fill = $(".rail-fill", rail);
    var thumb = $(".rail-thumb", rail);
    var tip = $(".rail-tip", rail);
    var chapters = $$("[data-chapter]");
    if (!track || !chapters.length) return;

    chapters.forEach(function (s, i) {
      var t = doc.createElement("a");
      t.className = "rail-tick";
      t.href = "#" + (s.id || "c" + i);
      t.setAttribute("data-label", s.getAttribute("data-chapter") || ("0" + (i + 1)));
      t.setAttribute("data-idx", i);
      t.addEventListener("click", function (e) {
        e.preventDefault();
        jump(s);
      });
      track.appendChild(t);
    });

    function maxScroll() { return Math.max(1, doc.documentElement.scrollHeight - innerHeight); }

    function layout() {
      var h = track.offsetHeight;
      var max = maxScroll();
      $$(".rail-tick", track).forEach(function (t, i) {
        var s = chapters[i];
        if (!s) return;
        var top = s.getBoundingClientRect().top + (scrollY || pageYOffset);
        var y = clamp(Math.round((top / max) * h), 0, h);
        t.style.top = y + "px";
      });
      paintRail();
    }

    var here = -1;
    function paintRail() {
      var h = track.offsetHeight;
      var p = clamp((scrollY || pageYOffset) / maxScroll(), 0, 1);
      if (fill) fill.style.height = (p * h).toFixed(1) + "px";
      if (thumb) thumb.style.top = (p * h).toFixed(1) + "px";
      var idx = 0;
      var probe = (scrollY || pageYOffset) + innerHeight * 0.34;
      chapters.forEach(function (s, i) {
        var top = s.getBoundingClientRect().top + (scrollY || pageYOffset);
        if (top <= probe) idx = i;
      });
      if (idx !== here) {
        here = idx;
        $$(".rail-tick", track).forEach(function (t, i) {
          if (i === idx) t.setAttribute("data-here", "1");
          else t.removeAttribute("data-here");
        });
      }
    }

    function jump(s) {
      var y = s.getBoundingClientRect().top + (scrollY || pageYOffset) - 72;
      scrollTo({ top: y, behavior: reduce.matches ? "auto" : "smooth" });
    }

    var dragging = false;
    function fromY(cy) {
      var r = track.getBoundingClientRect();
      var p = clamp((cy - r.top) / r.height, 0, 1);
      var y = p * maxScroll();
      var prev = root.style.scrollBehavior;
      root.style.scrollBehavior = "auto";
      scrollTo(0, y);
      root.style.scrollBehavior = prev || "";
      if (tip) {
        var i = 0;
        chapters.forEach(function (s, k) {
          var top = s.getBoundingClientRect().top + (scrollY || pageYOffset);
          if (top <= y + 4) i = k;
        });
        tip.textContent = chapters[i].getAttribute("data-chapter") || "";
        var tr = track.getBoundingClientRect();
        tip.style.top = clamp(cy - tr.top - 10, 0, tr.height) + "px";
      }
    }

    track.addEventListener("pointerdown", function (e) {
      if (e.target.closest(".rail-tick")) return;
      dragging = true;
      rail.setAttribute("data-drag", "1");
      track.setPointerCapture && track.setPointerCapture(e.pointerId);
      fromY(e.clientY);
      e.preventDefault();
    });
    track.addEventListener("pointermove", function (e) {
      if (dragging) fromY(e.clientY);
    });
    var stop = function () {
      dragging = false;
      rail.removeAttribute("data-drag");
    };
    track.addEventListener("pointerup", stop);
    track.addEventListener("pointercancel", stop);

    addEventListener("resize", layout, { passive: true });
    layout();
    setTimeout(layout, 400);
    setTimeout(layout, 1200);
    return paintRail;
  }

  var rails = $$("[data-rail]").map(initRail);

  /* ── 6. 滚动统一调度 ──────────────────────────────────────────────── */

  var ticking = false;
  function onScroll() {
    if (ticking) return;
    ticking = true;
    requestAnimationFrame(function () {
      stick();
      rails.forEach(function (f) { if (f) f(); });
      ticking = false;
    });
  }
  addEventListener("scroll", onScroll, { passive: true });
  addEventListener("resize", function () { onScroll(); }, { passive: true });
  onScroll();

  /* ── 7. 磁吸 + 聚光 ───────────────────────────────────────────────── */

  // 磁吸：位移 = 方向 × 6px × 距场衰减。不是跟随鼠标，是「被吸住」。
  function magnet(el) {
    var PULL = 6;
    var pad = 30;
    function move(e) {
      if (e.pointerType === "touch" || reduce.matches) return;
      var r = el.getBoundingClientRect();
      var dx = e.clientX - (r.left + r.width / 2);
      var dy = e.clientY - (r.top + r.height / 2);
      var ex = Math.abs(dx) - r.width / 2;
      var ey = Math.abs(dy) - r.height / 2;
      var out = Math.max(ex, ey, 0);
      var s = 1 - Math.min(1, out / pad);
      var ux = dx / Math.max(r.width / 2, 1);
      var uy = dy / Math.max(r.height / 2, 1);
      el.style.transform = "translate(" + (ux * PULL * s).toFixed(2) + "px," +
                           (uy * PULL * s).toFixed(2) + "px)";
    }
    function reset() { el.style.transform = ""; }
    el.addEventListener("pointermove", move);
    el.addEventListener("pointerleave", reset);
    el.addEventListener("blur", reset);
  }

  $$("[data-magnet]").forEach(magnet);

  // 聚光：卡片与主按钮跟随指针写 --mx/--my
  doc.addEventListener("pointermove", function (e) {
    if (reduce.matches) return;
    var t = e.target.closest(".card, .btn, .fx");
    if (!t) return;
    var r = t.getBoundingClientRect();
    t.style.setProperty("--mx", ((e.clientX - r.left) / r.width * 100).toFixed(1) + "%");
    t.style.setProperty("--my", ((e.clientY - r.top) / r.height * 100).toFixed(1) + "%");
  }, { passive: true });

  /* ── 8. 滑杆：填充比例 + 读数 + 吉祥物反应 ────────────────────────── */

  function bindRange(input) {
    var out = input.getAttribute("data-out") ? $(input.getAttribute("data-out")) : null;
    var unit = input.getAttribute("data-unit") || "";
    var apply = input.getAttribute("data-apply");
    function upd() {
      var min = +input.min || 0;
      var max = +input.max || 100;
      var p = ((+input.value - min) / (max - min)) * 100;
      input.style.setProperty("--fill", p.toFixed(1) + "%");
      if (out) out.textContent = input.value + unit;
      if (apply) {
        var host = $(apply);
        if (host) host.style.setProperty("--user-blur", input.value + unit);
      }
    }
    input.addEventListener("input", upd);
    upd();
  }
  $$("input[type=range]").forEach(bindRange);

  var specimen = $(".specimen");
  var blurInput = $("#blur");
  var spud = $("[data-spud]");

  if (specimen && blurInput) {
    blurInput.addEventListener("input", function () {
      specimen.style.setProperty("--glass-blur", blurInput.value + "px");
      var sat = (1.1 + blurInput.value / 42).toFixed(2);
      specimen.style.setProperty("--glass-sat", sat);
      var s2 = $("[data-read-sat]");
      if (s2) s2.textContent = sat;
      var v = +blurInput.value;
      var tier = v < 8 ? "thin" : v < 26 ? "regular" : "thick";
      $$("[data-read-tier]").forEach(function (el) { el.textContent = tier; });
    });
    blurInput.addEventListener("pointerdown", function () { if (spud) spud.setAttribute("data-mood", "squint"); });
    addEventListener("pointerup", function () {
      if (spud && spud.getAttribute("data-mood") === "squint") spud.setAttribute("data-mood", "idle");
    });
  }

  /* ── 9. 计数 ──────────────────────────────────────────────────────── */

  function countUp(el) {
    var to = +el.getAttribute("data-count");
    if (isNaN(to)) return;
    if (reduce.matches) { el.textContent = String(to); return; }
    var t0 = 0;
    var dur = 820;
    function frame(t) {
      if (!t0) t0 = t;
      var p = Math.min(1, (t - t0) / dur);
      var e = 1 - Math.pow(1 - p, 3);
      el.textContent = String(Math.round(to * e));
      if (p < 1) requestAnimationFrame(frame);
    }
    requestAnimationFrame(frame);
    // 兜底：rAF 被节流或标签页切走时，也必须停在终值，不能停在 0
    setTimeout(function () { el.textContent = String(to); }, dur + 400);
  }

  // 首屏已在视野里的直接给终值：让页面先闪 820ms 的 0 是缺陷，不是动效
  var counters = $$("[data-count]");
  var later = [];
  counters.forEach(function (el) {
    var r = el.getBoundingClientRect();
    if (r.top < innerHeight && r.bottom > 0) el.textContent = el.getAttribute("data-count");
    else later.push(el);
  });

  if ("IntersectionObserver" in window && later.length) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (en) {
        if (!en.isIntersecting) return;
        countUp(en.target);
        io.unobserve(en.target);
      });
    }, { rootMargin: "0px 0px -12% 0px" });
    later.forEach(function (el) { io.observe(el); });
  }

  /* ── 10. 复制 ─────────────────────────────────────────────────────── */

  function textOf(btn) {
    var sel = btn.getAttribute("data-copy");
    var host = btn.closest(".utter, .codebox, .fx, .copybar") || doc;
    var node = sel ? $(sel, host) : $("pre, .utter p, .src", host);
    return node ? (node.innerText || node.textContent || "").trim() : "";
  }

  doc.addEventListener("click", function (e) {
    var btn = e.target.closest("[data-copy]");
    if (!btn) return;
    var txt = textOf(btn);
    if (!txt) return;
    var done = function () {
      var old = btn.textContent;
      btn.setAttribute("data-done", "1");
      btn.textContent = "已复制";
      setTimeout(function () { btn.removeAttribute("data-done"); btn.textContent = old; }, 1600);
    };
    if (navigator.clipboard && isSecureContext) {
      navigator.clipboard.writeText(txt).then(done, fallback);
    } else fallback();

    function fallback() {
      var ta = doc.createElement("textarea");
      ta.value = txt;
      ta.style.position = "fixed";
      ta.style.opacity = "0";
      doc.body.appendChild(ta);
      ta.select();
      try { doc.execCommand("copy"); done(); } catch (err) {}
      ta.remove();
    }
  });

  /* ── 11. 薯仔 ─────────────────────────────────────────────────────── */

  var LINES = [
    "先复述目标。我复述对了吗？",
    "证据在哪？跑过没有？",
    "状态住在哪？说清楚再动手。",
    "这条检查会变红吗？不会就是没有。",
    "别加第二个工作流。",
    "改完跑 harness_check.py。",
    "删掉比加上更难，也更值钱。"
  ];
  var said = 0;

  if (spud) {
    var pupils = $$("[data-pupil]", spud);
    var eyes = $$("[data-eye]", spud);
    var bubble = $("[data-bubble]", spud);
    var btn = $("[data-spud-btn]", spud);
    var tracking = false;
    var raf = 0;
    var px = innerWidth / 2, py = innerHeight / 2;

    function track() {
      raf = 0;
      eyes.forEach(function (e, i) {
        var p = pupils[i];
        if (!p) return;
        var r = e.getBoundingClientRect();
        var cx = r.left + r.width / 2;
        var cy = r.top + r.height / 2;
        var dx = px - cx;
        var dy = py - cy;
        var d = Math.hypot(dx, dy) || 1;
        var max = 1.7;
        var s = Math.min(1, d / 120);
        p.style.transform = "translate(" + (dx / d * max * s).toFixed(2) + "px," +
                            (dy / d * max * s).toFixed(2) + "px)";
      });
    }

    // 休眠/苏醒：指针离薯仔 < 260px 才升起来，否则沉下去只露半颗
    function wake(e) {
      var r = spud.getBoundingClientRect();
      var near = Math.hypot(e.clientX - (r.left + r.width / 2),
                            e.clientY - (r.top + r.height / 2)) < 260;
      if (near) spud.setAttribute("data-wake", "1");
      else spud.removeAttribute("data-wake");
    }

    addEventListener("pointermove", function (e) {
      px = e.clientX; py = e.clientY;
      wake(e);
      if (reduce.matches) return;
      if (!tracking) { tracking = true; }
      if (!raf) raf = requestAnimationFrame(track);
    }, { passive: true });

    // 眨眼：随机 3–7 秒；减少动态时不做
    (function blink() {
      if (reduce.matches) return;
      setTimeout(function () {
        if (!doc.hidden) {
          spud.setAttribute("data-blink", "1");
          setTimeout(function () { spud.removeAttribute("data-blink"); }, 110);
        }
        blink();
      }, 3000 + Math.random() * 4000);
    })();

    function say(txt, ms) {
      if (!bubble) return;
      bubble.textContent = txt;
      spud.setAttribute("data-say", "1");
      spud.setAttribute("data-mood", "happy");
      clearTimeout(say._t);
      say._t = setTimeout(function () {
        spud.removeAttribute("data-say");
        spud.setAttribute("data-mood", "idle");
      }, ms || 4200);
    }

    if (btn) {
      btn.addEventListener("click", function () {
        say(LINES[said % LINES.length]);
        said++;
      });
      btn.addEventListener("pointerenter", function () {
        if (spud.getAttribute("data-say") !== "1") {
          bubble.textContent = "点我";
          spud.setAttribute("data-say", "1");
        }
      });
      btn.addEventListener("pointerleave", function () {
        if (spud.getAttribute("data-mood") !== "happy") spud.removeAttribute("data-say");
      });
    }
  }

  /* ── 12. 演示用磁吸按钮（同一套逻辑，独立实例） ───────────────────── */

  $$(".demo-magnet").forEach(function (el) {
    el.addEventListener("pointermove", function (e) {
      if (e.pointerType === "touch" || reduce.matches) return;
      var r = el.getBoundingClientRect();
      var dx = e.clientX - (r.left + r.width / 2);
      var dy = e.clientY - (r.top + r.height / 2);
      el.style.setProperty("--pull-x", (dx * 0.18).toFixed(1) + "px");
      el.style.setProperty("--pull-y", (dy * 0.18).toFixed(1) + "px");
    });
    el.addEventListener("pointerleave", function () {
      el.style.setProperty("--pull-x", "0px");
      el.style.setProperty("--pull-y", "0px");
    });
  });

  /* ── 13. 演示用导航 pill ──────────────────────────────────────────── */

  $$(".demo-nav").forEach(function (nav) {
    var p = doc.createElement("span");
    p.className = "nav-pill";
    p.setAttribute("data-on", "1");
    nav.appendChild(p);
    var links = $$("a", nav);
    var active = nav.querySelector('[aria-current="page"]') || links[0];
    function place(el) {
      p.style.width = el.offsetWidth + "px";
      p.style.transform = "translateX(" + el.offsetLeft + "px)";
    }
    if (active) place(active);
    links.forEach(function (a) {
      a.addEventListener("pointerenter", function () { place(a); });
      a.addEventListener("click", function (e) { e.preventDefault(); place(a); });
    });
    nav.addEventListener("pointerleave", function () { if (active) place(active); });
  });

  /* ── 14. 页面标题的视图过渡名（每页唯一） ─────────────────────────── */

  var h1 = $("h1");
  if (h1 && !h1.style.getPropertyValue("view-transition-name")) {
    h1.style.viewTransitionName = "page-title";
  }
})();
