/* heyeddi ink toolkit: the inking pass for code-drawn art. No dependencies, no network.
 * Browser: <script src="ink.js"></script> gives window.Ink.  Node: require("./ink.js").
 * A rough draft is made of circles and rectangles. These helpers turn a centreline, a point list
 * or a colour into the shapes an inker would draw: tapered strokes, organic outlines, hatching,
 * a colour ramp for light and shade, and a few SVG filters for edge and paper texture.
 * Every function takes a seed: the same seed gives the same drawing, so frames and renders repeat. */
(function (root) {
  "use strict";

  function rng(seed) {
    var a = (seed >>> 0) || 1;
    return function () {
      a |= 0; a = (a + 0x6d2b79f5) | 0;
      var t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }

  function r2(n) { return Math.round(n * 100) / 100; }

  /* Smooth 1D noise in [-1, 1]: three sines with seeded phases. Slow, so a line drifts instead of shaking. */
  function noise(seed) {
    var rand = rng(seed), p = [rand() * 6.28, rand() * 6.28, rand() * 6.28];
    return function (t) { return (Math.sin(t * 3.1 + p[0]) * 0.5 + Math.sin(t * 7.3 + p[1]) * 0.3 + Math.sin(t * 13.7 + p[2]) * 0.2); };
  }

  /* Catmull-Rom through the points, sampled about every `step` px. Returns [[x, y], ...]. */
  function curve(points, step) {
    step = step || 3;
    if (points.length < 3) return points.map(function (p) { return [p[0], p[1]]; });
    var out = [];
    for (var i = 0; i < points.length - 1; i++) {
      var p0 = points[Math.max(0, i - 1)], p1 = points[i], p2 = points[i + 1], p3 = points[Math.min(points.length - 1, i + 2)];
      var n = Math.max(4, Math.ceil(Math.hypot(p2[0] - p1[0], p2[1] - p1[1]) / step));
      for (var k = 0; k < n; k++) {
        var t = k / n, t2 = t * t, t3 = t2 * t;
        out.push([
          0.5 * (2 * p1[0] + (-p0[0] + p2[0]) * t + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2 + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3),
          0.5 * (2 * p1[1] + (-p0[1] + p2[1]) * t + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2 + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3)
        ]);
      }
    }
    out.push([points[points.length - 1][0], points[points.length - 1][1]]);
    return out;
  }

  /* A brush stroke along a centreline: wide in the middle, tapering to a point at both ends, with a
   * little pressure variation and drift. Returns the outline as a closed path `d`; fill it, do not stroke it.
   * opts: w (max width, 6), taper (share of length that tapers at each end, 0.3), pressure (0 to 1, 0.25),
   *       wobble (px of sideways drift, 0.6), tip (end width as a share of w, 0.08), seed (1),
   *       clean (true gives the polished finish: no pressure variation, no drift, nearly constant width unless you set taper). */
  function stroke(points, opts) {
    opts = opts || {};
    var clean = !!opts.clean;
    var w = opts.w == null ? 6 : opts.w, taper = opts.taper == null ? (clean ? 0.05 : 0.3) : opts.taper;
    var pressure = opts.pressure == null ? (clean ? 0 : 0.25) : opts.pressure, wobble = opts.wobble == null ? (clean ? 0 : 0.6) : opts.wobble;
    var tip = opts.tip == null ? (clean && opts.taper == null ? 0.9 : 0.08) : opts.tip, seed = opts.seed == null ? 1 : opts.seed;
    var pts = curve(points, 3), n = pts.length;
    if (n < 2) return "";
    var drift = noise(seed * 7 + 1), press = noise(seed * 13 + 5), acc = [0];
    for (var i = 1; i < n; i++) acc.push(acc[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]));
    var total = acc[n - 1] || 1, left = [], right = [];
    for (var j = 0; j < n; j++) {
      var a = pts[Math.max(0, j - 1)], b = pts[Math.min(n - 1, j + 1)];
      var dx = b[0] - a[0], dy = b[1] - a[1], len = Math.hypot(dx, dy) || 1, nx = -dy / len, ny = dx / len;
      var t = acc[j] / total, edge = Math.min(t, 1 - t) / Math.max(taper, 0.001);
      var shape = edge >= 1 ? 1 : tip + (1 - tip) * Math.sin((edge * Math.PI) / 2);
      var half = Math.max(0.15, (w * shape * (1 + pressure * press(t * 1.4))) / 2);
      var side = wobble * drift(t * 1.8);
      var cx = pts[j][0] + nx * side, cy = pts[j][1] + ny * side;
      left.push([cx + nx * half, cy + ny * half]);
      right.push([cx - nx * half, cy - ny * half]);
    }
    var d = "M" + r2(left[0][0]) + " " + r2(left[0][1]);
    for (var l = 1; l < n; l++) d += "L" + r2(left[l][0]) + " " + r2(left[l][1]);
    for (var m = n - 1; m >= 0; m--) d += "L" + r2(right[m][0]) + " " + r2(right[m][1]);
    return d + "Z";
  }

  /* A closed smooth path through the points (cubic Béziers), as `d`. */
  function closed(points) {
    var n = points.length;
    if (n < 3) return "";
    var d = "M" + r2(points[0][0]) + " " + r2(points[0][1]);
    for (var i = 0; i < n; i++) {
      var p0 = points[(i - 1 + n) % n], p1 = points[i], p2 = points[(i + 1) % n], p3 = points[(i + 2) % n];
      d += "C" + r2(p1[0] + (p2[0] - p0[0]) / 6) + " " + r2(p1[1] + (p2[1] - p0[1]) / 6) + " " +
        r2(p2[0] - (p3[0] - p1[0]) / 6) + " " + r2(p2[1] - (p3[1] - p1[1]) / 6) + " " + r2(p2[0]) + " " + r2(p2[1]);
    }
    return d + "Z";
  }

  /* The points of an organic ellipse: radii vary a little round the edge, so a head is not a perfect circle.
   * opts: n (points, 10), jitter (share of the radius, 0.07), rot (degrees, 0), seed (1). Returns [[x, y], ...]. */
  function blobPoints(cx, cy, rx, ry, opts) {
    opts = opts || {};
    var n = opts.n || 10, jit = opts.jitter == null ? 0.07 : opts.jitter, rot = ((opts.rot || 0) * Math.PI) / 180;
    var rand = rng(opts.seed == null ? 1 : opts.seed), pts = [];
    for (var i = 0; i < n; i++) {
      var ang = (i / n) * Math.PI * 2, k = 1 + (rand() * 2 - 1) * jit;
      var x = Math.cos(ang) * rx * k, y = Math.sin(ang) * ry * k;
      pts.push([cx + x * Math.cos(rot) - y * Math.sin(rot), cy + x * Math.sin(rot) + y * Math.cos(rot)]);
    }
    return pts;
  }

  /* An organic ellipse as a closed path `d`. Same options as blobPoints. */
  function blob(cx, cy, rx, ry, opts) { return closed(blobPoints(cx, cy, rx, ry, opts)); }

  /* An inked outline round a closed shape: a brush stroke that goes once round the points and overlaps a
   * little at the start, so the line is thick in places and thin in others. Same options as stroke. Fill it. */
  function contour(points, opts) { return stroke(points.concat(points.slice(0, 3)), opts); }

  /* Move every point a little, smoothly. Straight edges of a polygon stop being ruler-straight. */
  function wobblePoints(points, amp, seed) {
    var nx = noise((seed || 1) * 3 + 2), ny = noise((seed || 1) * 5 + 4);
    return points.map(function (p, i) { return [p[0] + amp * nx(i * 0.9), p[1] + amp * ny(i * 0.9)]; });
  }

  /* Hatching for shade: parallel lines across a polygon, each a little uneven in length.
   * opts: angle (degrees, 45), gap (px, 8), jitter (px, 1.2), seed (1). Returns one path `d` of line segments;
   * stroke it with a thin width and round caps. */
  function hatch(polygon, opts) {
    opts = opts || {};
    var ang = ((opts.angle == null ? 45 : opts.angle) * Math.PI) / 180, gap = opts.gap || 8, jit = opts.jitter == null ? 1.2 : opts.jitter;
    var rand = rng(opts.seed == null ? 1 : opts.seed), cos = Math.cos(ang), sin = Math.sin(ang);
    var rot = polygon.map(function (p) { return [p[0] * cos + p[1] * sin, -p[0] * sin + p[1] * cos]; });
    var ys = rot.map(function (p) { return p[1]; }), lo = Math.min.apply(null, ys), hi = Math.max.apply(null, ys), d = "";
    for (var y = lo + gap / 2; y < hi; y += gap) {
      var xs = [];
      for (var i = 0; i < rot.length; i++) {
        var a = rot[i], b = rot[(i + 1) % rot.length];
        if ((a[1] <= y && b[1] > y) || (b[1] <= y && a[1] > y)) xs.push(a[0] + ((y - a[1]) / (b[1] - a[1])) * (b[0] - a[0]));
      }
      xs.sort(function (p, q) { return p - q; });
      for (var k = 0; k + 1 < xs.length; k += 2) {
        var x1 = xs[k] + rand() * jit, x2 = xs[k + 1] - rand() * jit, yy = y + (rand() * 2 - 1) * jit * 0.5;
        if (x2 - x1 < 1) continue;
        d += "M" + r2(x1 * cos - yy * sin) + " " + r2(x1 * sin + yy * cos) + "L" + r2(x2 * cos - yy * sin) + " " + r2(x2 * sin + yy * cos);
      }
    }
    return d;
  }

  function toRgb(hex) {
    var h = String(hex).replace("#", "");
    if (h.length === 3) h = h[0] + h[0] + h[1] + h[1] + h[2] + h[2];
    if (!/^[0-9a-fA-F]{6}$/.test(h)) throw new Error("ink: colour must be #rgb or #rrggbb, got " + hex);
    return [parseInt(h.slice(0, 2), 16), parseInt(h.slice(2, 4), 16), parseInt(h.slice(4, 6), 16)];
  }
  function toHex(rgb) { return "#" + rgb.map(function (v) { return ("0" + Math.max(0, Math.min(255, Math.round(v))).toString(16)).slice(-2); }).join(""); }
  function mix(a, b, t) { return toHex(toRgb(a).map(function (v, i) { return v + (toRgb(b)[i] - v) * t; })); }

  /* One colour into the five an inked shape needs. Shade moves toward a cool dark, light toward a warm
   * white, so shadows are not just darker grey. Returns {highlight, light, base, shade, deep, line}. */
  function ramp(hex) {
    return {
      highlight: mix(hex, "#fff6e0", 0.62), light: mix(hex, "#fff6e0", 0.28), base: toHex(toRgb(hex)),
      shade: mix(hex, "#2a2450", 0.28), deep: mix(hex, "#1a1432", 0.55), line: mix(hex, "#120d20", 0.8)
    };
  }

  /* SVG <defs> text with three filters, ids prefixed with `prefix` (default "ink"):
   *   <prefix>-rough  edges wobble by about `rough` px (default 1.6), for hand-drawn outlines
   *   <prefix>-grain  paper grain multiplied over a shape or group, strength `grain` (default 0.12)
   *   <prefix>-soft   a soft blur for contact shadows and glows, `soft` px (default 6); its region is tall and wide so a flat shadow is not cut off
   * Filters are static: nothing animates per frame, so a render stays cheap. */
  function defs(opts) {
    opts = opts || {};
    var p = opts.prefix || "ink", rough = opts.rough == null ? 1.6 : opts.rough, grain = opts.grain == null ? 0.12 : opts.grain;
    var soft = opts.soft == null ? 6 : opts.soft, seed = opts.seed == null ? 3 : opts.seed;
    return "<defs>" +
      '<filter id="' + p + '-rough" x="-5%" y="-5%" width="110%" height="110%"><feTurbulence type="fractalNoise" baseFrequency="0.035" numOctaves="2" seed="' + seed + '" result="n"/><feDisplacementMap in="SourceGraphic" in2="n" scale="' + rough + '" xChannelSelector="R" yChannelSelector="G"/></filter>' +
      '<filter id="' + p + '-grain" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed="' + seed + '" result="g"/><feColorMatrix in="g" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 ' + grain + ' 0" result="a"/><feComposite in="a" in2="SourceGraphic" operator="in" result="m"/><feMerge><feMergeNode in="SourceGraphic"/><feMergeNode in="m"/></feMerge></filter>' +
      '<filter id="' + p + '-soft" x="-60%" y="-300%" width="220%" height="700%"><feGaussianBlur stdDeviation="' + soft + '"/></filter>' +
      "</defs>";
  }

  /* A clip path from a shape's `d`. Put shade, hatching and texture inside <g clip-path="url(#id)"> so
   * they cannot spill past the form they belong to. Returns the <clipPath> element text; put it in <defs>. */
  function clip(id, d) { return '<clipPath id="' + id + '"><path d="' + d + '"/></clipPath>'; }

  /* A smooth gradient for a form, as <linearGradient> text for <defs>: light at the top left, base in the
   * middle, shade at the bottom right, the polished way to model a form without hatching or a crescent.
   * opts: angle (degrees, 55: the direction the light travels), strength (0 to 1, 1). */
  function gradient(id, hex, opts) {
    opts = opts || {};
    var a = (((opts.angle == null ? 55 : opts.angle) * Math.PI) / 180), k = opts.strength == null ? 1 : opts.strength, r = ramp(hex);
    var x2 = 0.5 + Math.cos(a) / 2, y2 = 0.5 + Math.sin(a) / 2;
    return '<linearGradient id="' + id + '" x1="' + r2(1 - x2) + '" y1="' + r2(1 - y2) + '" x2="' + r2(x2) + '" y2="' + r2(y2) + '">' +
      '<stop offset="0" stop-color="' + mix(hex, r.light, k) + '"/><stop offset="0.5" stop-color="' + r.base + '"/><stop offset="1" stop-color="' + mix(hex, r.shade, k) + '"/></linearGradient>';
  }

  /* Exact shapes for the polished finish, as path `d`: a rectangle with round corners and an ellipse.
   * No jitter: use them for made things (a robot's body, a screen, a logo bubble) and for symmetric forms. */
  function roundRect(x, y, w, h, r) {
    r = Math.min(r, w / 2, h / 2);
    return "M" + r2(x + r) + " " + r2(y) + "H" + r2(x + w - r) + "A" + r2(r) + " " + r2(r) + " 0 0 1 " + r2(x + w) + " " + r2(y + r) + "V" + r2(y + h - r) +
      "A" + r2(r) + " " + r2(r) + " 0 0 1 " + r2(x + w - r) + " " + r2(y + h) + "H" + r2(x + r) + "A" + r2(r) + " " + r2(r) + " 0 0 1 " + r2(x) + " " + r2(y + h - r) +
      "V" + r2(y + r) + "A" + r2(r) + " " + r2(r) + " 0 0 1 " + r2(x + r) + " " + r2(y) + "Z";
  }
  function ellipse(cx, cy, rx, ry) {
    return "M" + r2(cx - rx) + " " + r2(cy) + "A" + r2(rx) + " " + r2(ry) + " 0 1 0 " + r2(cx + rx) + " " + r2(cy) + "A" + r2(rx) + " " + r2(ry) + " 0 1 0 " + r2(cx - rx) + " " + r2(cy) + "Z";
  }

  var Ink = { roundRect: roundRect, ellipse: ellipse, gradient: gradient, blobPoints: blobPoints, contour: contour, clip: clip, rng: rng, noise: noise, curve: curve, stroke: stroke, closed: closed, blob: blob, wobblePoints: wobblePoints, hatch: hatch, ramp: ramp, mix: mix, defs: defs };
  if (typeof module !== "undefined" && module.exports) module.exports = Ink;
  else root.Ink = Ink;
})(typeof window !== "undefined" ? window : this);
