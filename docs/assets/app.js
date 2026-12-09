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

  /* ── 7. 土豆：手写伪 3D，指针带着转 ───────────────────────────────── */

  /* ── 7. 土豆：手写伪 3D，指针带着转 ───────────────────────────────── */

  (function spud() {
    var stage = $("[data-spud-stage]");
    var cv = $("#spud3d");
    if (!stage || !cv || !cv.getContext) return;
    var ctx = cv.getContext("2d");
    if (!ctx) return;

    // 用二十面体细分，不用经纬球：经纬球有两个极点，一转到正面就会
    // 露出「线都汇到一个点」的马赛克，而且纬度环会把平光切成一圈圈。
    function icosphere(level) {
      var t = (1 + Math.sqrt(5)) / 2;
      var verts = [
        [-1, t, 0], [1, t, 0], [-1, -t, 0], [1, -t, 0],
        [0, -1, t], [0, 1, t], [0, -1, -t], [0, 1, -t],
        [t, 0, -1], [t, 0, 1], [-t, 0, -1], [-t, 0, 1]
      ];
      var faces = [
        [0, 11, 5], [0, 5, 1], [0, 1, 7], [0, 7, 10], [0, 10, 11],
        [1, 5, 9], [5, 11, 4], [11, 10, 2], [10, 7, 6], [7, 1, 8],
        [3, 9, 4], [3, 4, 2], [3, 2, 6], [3, 6, 8], [3, 8, 9],
        [4, 9, 5], [2, 4, 11], [6, 2, 10], [8, 6, 7], [9, 8, 1]
      ];
      for (var v = 0; v < verts.length; v++) {
        var p = verts[v];
        var l = Math.hypot(p[0], p[1], p[2]);
        verts[v] = [p[0] / l, p[1] / l, p[2] / l];
      }
      for (var lv = 0; lv < level; lv++) {
        var cache = {}, next = [];
        function mid(a, b) {
          var key = a < b ? a + "_" + b : b + "_" + a;
          if (cache[key] !== undefined) return cache[key];
          var p1 = verts[a], p2 = verts[b];
          var m = [p1[0] + p2[0], p1[1] + p2[1], p1[2] + p2[2]];
          var ml = Math.hypot(m[0], m[1], m[2]);
          verts.push([m[0] / ml, m[1] / ml, m[2] / ml]);
          cache[key] = verts.length - 1;
          return cache[key];
        }
        for (var f = 0; f < faces.length; f++) {
          var a = faces[f][0], b = faces[f][1], c = faces[f][2];
          var ab = mid(a, b), bc = mid(b, c), ca = mid(c, a);
          next.push([a, ab, ca], [b, bc, ab], [c, ca, bc], [ab, bc, ca]);
        }
        faces = next;
      }
      return { v: verts, f: faces };
    }

    var EYES = [                      // 芽眼：方向 + 半径 + 深度
      { yaw: 0.55, pitch: -0.30, s: 0.20, d: 0.06 },
      { yaw: 1.55, pitch: 0.40, s: 0.16, d: 0.05 },
      { yaw: -1.05, pitch: 0.12, s: 0.13, d: 0.04 },
      { yaw: 2.60, pitch: -0.12, s: 0.11, d: 0.032 }
    ];

    // 从单位方向算出土豆表面点：三轴不等 + 腰部起伏 + 芽眼凹
    function shape(d) {
      var nx = d[0], ny = d[1], nz = d[2];
      var th = Math.atan2(nz, nx), ph = Math.asin(Math.max(-1, Math.min(1, ny)));
      var r = 1
        + 0.10 * Math.sin(2 * th + 0.6) * Math.cos(1.4 * ph + 0.3)
        + 0.05 * Math.cos(3 * ph - 0.4)
        + 0.028 * Math.sin(5 * th + 2.1) * Math.cos(2 * ph);
      for (var i = 0; i < EYES.length; i++) {
        var e = EYES[i];
        var ex = Math.sin(e.yaw) * Math.cos(e.pitch);
        var ey = Math.sin(e.pitch);
        var ez = Math.cos(e.yaw) * Math.cos(e.pitch);
        var dot = nx * ex + ny * ey + nz * ez;
        if (dot > 0.55) {
          var k = (dot - 0.55) / 0.45;
          r -= e.d * k * k;
        }
      }
      return [nx * 1.24 * r, ny * 0.80 * r, nz * 1.02 * r];
    }

    var MESH = icosphere(3);                       // 20×4³ = 1280 个三角面
    var UNIT = MESH.v.map(function (d) { return d; });
    var SPOTS = [];
    for (var s0 = 0; s0 < 16; s0++) {
      // 均匀取球面方向，避免全挤在赤道
      var u = Math.random() * 2 - 1, a = Math.random() * Math.PI * 2;
      var sq = Math.sqrt(1 - u * u);
      SPOTS.push({ d: [sq * Math.cos(a), u, sq * Math.sin(a)], r: 0.02 + Math.random() * 0.022 });
    }

    var W = 0, H = 0, DPR = 1;
    function resize() {
      var r = cv.getBoundingClientRect();
      DPR = Math.min(2, window.devicePixelRatio || 1);
      W = Math.max(1, Math.round(r.width));
      H = Math.max(1, Math.round(r.height));
      cv.width = Math.round(W * DPR);
      cv.height = Math.round(H * DPR);
      ctx.setTransform(DPR, 0, 0, DPR, 0, 0);
    }

    var tYaw = -0.5, tPitch = 0.16, yaw = tYaw, pitch = tPitch;
    var spin = 0, idleAt = 0, squish = 0, bobT = Math.random() * 100;

    function palette() {
      var dark = root.getAttribute("data-theme") === "dark";
      return dark
        ? { lo: [78, 50, 21], mid: [186, 128, 64], hi: [244, 212, 160], spot: [66, 41, 17] }
        : { lo: [122, 76, 30], mid: [209, 152, 82], hi: [252, 226, 180], spot: [86, 54, 22] };
    }
    function mix(c0, c1, t) {
      return [Math.round(c0[0] + (c1[0] - c0[0]) * t),
              Math.round(c0[1] + (c1[1] - c0[1]) * t),
              Math.round(c0[2] + (c1[2] - c0[2]) * t)];
    }
    function rgb(c, a) {
      return "rgba(" + c[0] + "," + c[1] + "," + c[2] + "," + (a === undefined ? 1 : a) + ")";
    }

    var LIGHT = (function () {
      var l = [0.42, 0.74, 0.52], n = Math.hypot(l[0], l[1], l[2]);
      return [l[0] / n, l[1] / n, l[2] / n];
    })();
    var P = palette();

    function draw() {
      ctx.clearRect(0, 0, W, H);
      P = palette();

      var size = Math.min(W, H) * 0.40;
      var cx = W / 2;
      var cy = H / 2 + (reduce.matches ? 0 : Math.sin(bobT) * size * 0.04);
      var cam = 4.6;
      var sq = 1 - squish * 0.10;

      var cyw = Math.cos(yaw), syw = Math.sin(yaw);
      var cpi = Math.cos(pitch), spi = Math.sin(pitch);

      // 影子：抬得越高，影子越小越淡
      var lift = (cy - H / 2) / (size || 1);
      var shR = size * (0.78 - lift * 0.1);
      var shA = Math.max(0.06, 0.22 - lift * 0.08);
      ctx.save();
      ctx.translate(cx, H * 0.855 + lift * size * 0.5);
      ctx.scale(1, 0.2);
      var sh = ctx.createRadialGradient(0, 0, 0, 0, 0, shR);
      sh.addColorStop(0, rgb(P.spot, shA));
      sh.addColorStop(0.55, rgb(P.spot, shA * 0.45));
      sh.addColorStop(1, rgb(P.spot, 0));
      ctx.fillStyle = sh;
      ctx.beginPath();
      ctx.arc(0, 0, shR, 0, Math.PI * 2);
      ctx.fill();
      ctx.restore();

      function rot(p) {
        var x = p[0] * cyw + p[2] * syw;
        var z = -p[0] * syw + p[2] * cyw;
        var y = p[1] * cpi - z * spi;
        z = p[1] * spi + z * cpi;
        return [x, y, z];
      }

      var P3 = UNIT.map(function (d) { return rot(shape(d)); });

      // 轮廓底：三角面之间的发丝缝就算露出来，也是土豆自己的颜色
      var all = [];
      for (var i = 0; i < P3.length; i++) {
        var q = P3[i], kk = cam / (cam + q[2] * 0.9);
        all.push([cx + q[0] * size * kk, cy + q[1] * size * kk * sq]);
      }
      all.sort(function (m, n) { return m[0] - n[0] || m[1] - n[1]; });
      function crs(o, a, b) {
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]);
      }
      var lo = [], up = [];
      for (var h1 = 0; h1 < all.length; h1++) {
        while (lo.length >= 2 && crs(lo[lo.length - 2], lo[lo.length - 1], all[h1]) <= 0) lo.pop();
        lo.push(all[h1]);
      }
      for (var h2 = all.length - 1; h2 >= 0; h2--) {
        while (up.length >= 2 && crs(up[up.length - 2], up[up.length - 1], all[h2]) <= 0) up.pop();
        up.push(all[h2]);
      }
      var hull = lo.concat(up.slice(1, -1));
      // 凸包是多边形，直接填会留下一圈棱角；用中点二次曲线把它磨圆
      var hn = hull.length;
      function mid(a, b) { return [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2]; }
      var start = mid(hull[hn - 1], hull[0]);
      ctx.beginPath();
      ctx.moveTo(start[0], start[1]);
      for (var h3 = 0; h3 < hn; h3++) {
        var cur = hull[h3], nx2 = hull[(h3 + 1) % hn], m2 = mid(cur, nx2);
        ctx.quadraticCurveTo(cur[0], cur[1], m2[0], m2[1]);
      }
      ctx.closePath();
      ctx.fillStyle = rgb(mix(P.lo, P.mid, 0.6));
      ctx.fill();

      // 面：按深度排序，远的先画
      var order = [];
      for (var f = 0; f < MESH.f.length; f++) {
        var t3 = MESH.f[f];
        var a0 = P3[t3[0]], a1 = P3[t3[1]], a2 = P3[t3[2]];
        order.push([(a0[2] + a1[2] + a2[2]) / 3, t3]);
      }
      order.sort(function (m, n) { return m[0] - n[0]; });

      for (var o = 0; o < order.length; o++) {
        var tri = order[o][1];
        var v0 = P3[tri[0]], v1 = P3[tri[1]], v2 = P3[tri[2]];

        var nx = (v0[0] + v1[0] + v2[0]) / 3;
        var ny = (v0[1] + v1[1] + v2[1]) / 3;
        var nz = (v0[2] + v1[2] + v2[2]) / 3;
        var nl = Math.hypot(nx, ny, nz) || 1;
        nx /= nl; ny /= nl; nz /= nl;

        // 朗伯 + 一点点天光方向修正，避免背光面死黑
        var lam = nx * LIGHT[0] + ny * LIGHT[1] + nz * LIGHT[2];
        var t = Math.max(0, Math.min(1, lam * 0.52 + 0.5));
        var col = t < 0.5 ? mix(P.lo, P.mid, t * 2) : mix(P.mid, P.hi, (t - 0.5) * 2);

        var k0 = cam / (cam + v0[2] * 0.9);
        var k1 = cam / (cam + v1[2] * 0.9);
        var k2 = cam / (cam + v2[2] * 0.9);

        ctx.beginPath();
        ctx.moveTo(cx + v0[0] * size * k0, cy + v0[1] * size * k0 * sq);
        ctx.lineTo(cx + v1[0] * size * k1, cy + v1[1] * size * k1 * sq);
        ctx.lineTo(cx + v2[0] * size * k2, cy + v2[1] * size * k2 * sq);
        ctx.closePath();
        var fill = rgb(col);
        ctx.fillStyle = fill;
        ctx.fill();
        // 同色描边盖住抗锯齿缝：不加这行，整个土豆是一张渔网
        ctx.strokeStyle = fill;
        ctx.lineWidth = 1;
        ctx.stroke();
      }

      // 芽眼上的斑点
      for (var s = 0; s < SPOTS.length; s++) {
        var sp = SPOTS[s];
        var pt = rot(shape(sp.d));
        if (pt[2] < 0.15) continue;
        var kk2 = cam / (cam + pt[2] * 0.9);
        ctx.beginPath();
        ctx.fillStyle = rgb(P.spot, 0.5);
        ctx.ellipse(cx + pt[0] * size * kk2, cy + pt[1] * size * kk2 * sq,
                    sp.r * size * kk2, sp.r * size * kk2 * 0.8, 0.4, 0, Math.PI * 2);
        ctx.fill();
      }

      // 高光：一小块暖光，不做塑料反光
      var g = ctx.createRadialGradient(
        cx - size * 0.32, cy - size * 0.40, 0,
        cx - size * 0.32, cy - size * 0.40, size * 0.55);
      g.addColorStop(0, rgb(P.hi, 0.42));
      g.addColorStop(1, rgb(P.hi, 0));
      ctx.fillStyle = g;
      ctx.beginPath();
      ctx.arc(cx, cy, size * 1.02, 0, Math.PI * 2);
      ctx.fill();
    }

    var visible = true, last = 0;
    function loop(t) {
      requestAnimationFrame(loop);
      if (!visible) return;
      var dt = last ? Math.min(64, t - last) : 16;
      last = t;

      if (reduce.matches) {
        yaw = -0.5; pitch = 0.16;
      } else {
        if (t - idleAt > 2600) spin += dt * 0.0002;   // 指针停久了缓缓自转
        var e = 1 - Math.pow(0.86, dt / 16);
        yaw += (tYaw + spin - yaw) * e;
        pitch += (tPitch - pitch) * e;
        bobT += dt * 0.0011;
      }
      if (squish > 0) squish = Math.max(0, squish - dt * 0.004);
      draw();
    }

    addEventListener("resize", resize);
    if ("ResizeObserver" in window) new ResizeObserver(resize).observe(cv);
    resize();

    stage.addEventListener("pointermove", function (e) {
      if (e.pointerType === "touch") return;
      var r = stage.getBoundingClientRect();
      tYaw = ((e.clientX - r.left) / r.width - 0.5) * 1.6 - 0.5;
      tPitch = ((e.clientY - r.top) / r.height - 0.5) * 0.9 + 0.16;
      idleAt = performance.now();
      stage.setAttribute("data-touched", "1");
    });
    stage.addEventListener("pointerleave", function () {
      tYaw = -0.5; tPitch = 0.16;
    });

    cv.addEventListener("keydown", function (e) {
      var k = e.key;
      if (k.indexOf("Arrow") !== 0) return;
      e.preventDefault();
      if (k === "ArrowLeft") tYaw -= 0.18;
      if (k === "ArrowRight") tYaw += 0.18;
      if (k === "ArrowUp") tPitch -= 0.14;
      if (k === "ArrowDown") tPitch += 0.14;
      tPitch = Math.max(-0.85, Math.min(0.85, tPitch));
      idleAt = performance.now();
      stage.setAttribute("data-touched", "1");
    });

    if ("IntersectionObserver" in window) {
      new IntersectionObserver(function (es) {
        visible = es[0].isIntersecting;
        last = 0;
      }, { threshold: 0.05 }).observe(cv);
    }
    doc.addEventListener("visibilitychange", function () {
      if (!doc.hidden) last = 0;
    });

    var LINES = [
      "先复述目标。我复述对了吗？",
      "证据在哪？跑过没有？",
      "状态住在哪？说清楚再动手。",
      "这条检查会变红吗？不会就是没有。",
      "别加第二个工作流。",
      "改完跑 harness_check.py。",
      "删掉比加上更难，也更值钱。"
    ];
    var said = 0, bubble = $("[data-bubble]", stage), hideT = 0;
    cv.addEventListener("click", function () {
      squish = 1;
      stage.setAttribute("data-touched", "1");
      if (!bubble) return;
      bubble.textContent = LINES[said % LINES.length];
      said++;
      stage.setAttribute("data-say", "1");
      clearTimeout(hideT);
      hideT = setTimeout(function () { stage.removeAttribute("data-say"); }, 4200);
    });

    requestAnimationFrame(loop);
  })();
})();
