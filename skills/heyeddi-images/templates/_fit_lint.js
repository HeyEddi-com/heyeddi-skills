// Runs in the page after fonts load. 1) fit: shrink any [data-fit] text until it has at most that many lines.
// 2) lint: measure the finished layout and write findings as JSON into <body data-lint>. No network, no model.
Promise.all([...document.fonts].map(f => f.load().catch(() => null))).then(() => document.fonts.ready).then(() => setTimeout(() => { try {
  const root = document.getElementById('root'), W = root.clientWidth, H = root.clientHeight, S = Math.min(W, H);
  const cfg = window.__LINT || {}, skip = new Set(cfg.skip || []);
  const css = n => getComputedStyle(document.documentElement).getPropertyValue(n).trim();
  document.querySelectorAll('[data-fit]').forEach(el => {
    const max = +el.dataset.fit; let fs = parseFloat(getComputedStyle(el).fontSize), guard = 0;
    const lines = () => Math.round(el.getBoundingClientRect().height / parseFloat(getComputedStyle(el).lineHeight));
    while (lines() > max && guard++ < 40) { fs *= 0.95; el.style.fontSize = fs + 'px'; }
  });
  const out = [], add = (level, rule, el, detail) => out.push({ level, rule, el, detail });
  const rgb = s => { const m = s.match(/[\d.]+/g); return m ? m.slice(0, 3).map(Number) : [0, 0, 0]; };
  const hex = h => { h = h.replace('#', ''); if (h.length === 3) h = [...h].map(c => c + c).join(''); return [0, 2, 4].map(i => parseInt(h.slice(i, i + 2), 16)); };
  const lum = c => { const f = v => { v /= 255; return v <= .03928 ? v / 12.92 : Math.pow((v + .055) / 1.055, 2.4); }; return .2126 * f(c[0]) + .7152 * f(c[1]) + .0722 * f(c[2]); };
  const ratio = (a, b) => { const x = lum(a), y = lum(b); return (Math.max(x, y) + .05) / (Math.min(x, y) + .05); };
  const mixc = (a, b, t) => a.map((v, i) => v + (b[i] - v) * t);
  const texts = [], walker = document.createTreeWalker(root, NodeFilter.SHOW_ELEMENT);
  for (let n = walker.currentNode; n; n = walker.nextNode()) {
    if (n.tagName === 'SCRIPT' || n.tagName === 'STYLE') continue;
    if ([...n.childNodes].some(c => c.nodeType === 3 && c.textContent.trim())) {
      const r = n.getBoundingClientRect(), cs = getComputedStyle(n);
      if (r.width > 0) texts.push({ n, r, fs: parseFloat(cs.fontSize), color: rgb(cs.fill && cs.fill !== 'none' && n instanceof SVGElement ? cs.fill : cs.color), name: (n.id || (typeof n.className === 'string' ? n.className : n.className?.baseVal) || n.tagName).split(' ')[0] });
    }
  }
  const m = (cfg.margin ?? .04);
  for (const t of texts) {
    const nm = t.name.toLowerCase();
    if (!skip.has('bounds')) {
      if (t.r.left < -1 || t.r.top < -1 || t.r.right > W + 1 || t.r.bottom > H + 1) add('error', 'clipped', nm, 'text runs outside the image');
      else if (t.r.left < W * m || t.r.right > W * (1 - m) || t.r.top < H * m || t.r.bottom > H * (1 - m)) add('warn', 'margin', nm, 'closer than ' + Math.round(m * 100) + '% to the edge');
    }
    if (!skip.has('size') && t.fs < S * .022) add('warn', 'small', nm, Math.round(t.fs) + 'px is under 2.2% of the short side');
  }
  if (!skip.has('overlap')) for (let i = 0; i < texts.length; i++) for (let j = i + 1; j < texts.length; j++) {
    const a = texts[i].r, b = texts[j].r, w = Math.min(a.right, b.right) - Math.max(a.left, b.left), h = Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top);
    if (w > 2 && h > 2 && !texts[i].n.contains(texts[j].n) && !texts[j].n.contains(texts[i].n)) add('error', 'overlap', texts[i].name.toLowerCase() + '+' + texts[j].name.toLowerCase(), 'two text blocks overlap');
  }
  if (!skip.has('tight')) for (let i = 0; i < texts.length; i++) for (let j = 0; j < texts.length; j++) {
    const a = texts[i].r, b = texts[j].r, shared = Math.min(a.right, b.right) - Math.max(a.left, b.left), gap = b.top - a.bottom;
    if (i !== j && shared > 4 && gap >= 0 && gap < Math.min(texts[i].fs, texts[j].fs) * .45 && !texts[i].n.contains(texts[j].n) && !texts[j].n.contains(texts[i].n)) add('warn', 'tight', texts[i].name.toLowerCase() + '/' + texts[j].name.toLowerCase(), 'only ' + Math.round(gap) + 'px between stacked text blocks');
  }
  if (!skip.has('hierarchy')) { const sizes = [...new Set(texts.map(t => Math.round(t.fs)))].sort((a, b) => b - a); if (sizes.length > 1 && sizes[0] / sizes[1] < 1.4) add('warn', 'hierarchy', 'type', 'largest text is only ' + (sizes[0] / sizes[1]).toFixed(2) + 'x the next size'); }
  { const sz = [...new Set(texts.map(t => Math.round(t.fs)))].sort((a, b) => b - a);
    if (sz.length > 1) { const steps = sz.slice(1).map((s, i) => sz[i] / s), gold = [1.618, 2.618, 4.236, 6.854, 11.09];
      const near = r => gold.some(g => Math.abs(r / g - 1) < .1);
      out.push({ level: 'info', rule: 'scale', el: 'type', detail: 'steps between sizes: ' + steps.map(r => r.toFixed(2)).join(', ') + (steps.every(near) ? ' (all golden)' : ' (not all on the golden scale)') }); } }
  document.body.setAttribute('data-lint', JSON.stringify({ findings: out, texts: texts.map(t => ({ name: t.name.toLowerCase(), text: (t.n.textContent || '').trim().slice(0, 24), x: t.r.left, y: t.r.top, w: t.r.width, h: t.r.height, fs: t.fs, color: t.color })) }));
} catch (e) { document.body.setAttribute('data-lint-error', String(e && e.message || e)); } }, 30));
