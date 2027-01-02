// Measures words, actions, cut text and button reactions on a rendered page. Returns values only.
window.premiumProbe = function () {
  const vw = innerWidth, vh = innerHeight;
  const words = (s) => (s || '').trim().split(/\s+/).filter((w) => /[\p{L}\p{N}]/u.test(w)).length;
  const shown = (e) => {
    const r = e.getBoundingClientRect();
    return r.width > 2 && r.height > 2 && e.checkVisibility({ opacityProperty: false, visibilityProperty: true });
  };
  const inFirst = (e) => {
    const r = e.getBoundingClientRect();
    const top = r.top + scrollY;
    return top < vh && top + r.height > 0 && r.left < vw && r.right > 0;
  };
  const name = (e) => e.tagName.toLowerCase() + (e.id ? '#' + e.id : '') + (e.classList[0] ? '.' + e.classList[0] : '');
  const reading = [...document.querySelectorAll('h1,h2,h3,h4,p,li,blockquote,dd')].filter(
    (e) => shown(e) && !e.closest('nav,footer,table,pre,[aria-hidden=true],[role=dialog],button,label') &&
      !e.querySelector('h1,h2,h3,h4,p,li,blockquote,dd'));
  const blocks = reading.map((e) => ({ words: words(e.innerText), text: e.innerText.trim().slice(0, 80), first: inFirst(e), at: name(e) }));
  const button = (e) => {
    if (e.matches('button,[role=button],input[type=submit]')) return true;
    const s = getComputedStyle(e);
    const filled = !/rgba\(0, 0, 0, 0\)|transparent/.test(s.backgroundColor) || s.backgroundImage !== 'none';
    return e.matches('a[href]') && (filled || parseFloat(s.borderTopWidth) > 0) && parseFloat(s.paddingLeft) >= 8;
  };
  const buttons = [...document.querySelectorAll('a[href],button,[role=button],input[type=submit]')].filter(
    (e) => shown(e) && !e.disabled && e.getAttribute('aria-disabled') !== 'true' && button(e));
  buttons.forEach((e, i) => e.setAttribute('data-premium-i', i));
  const cut = [...document.querySelectorAll('body *')].filter((e) => {
    if (!shown(e) || e.clientWidth < 8 || e.matches('input,textarea,select')) return false;
    if (![...e.childNodes].some((n) => n.nodeType === 3 && n.textContent.trim())) return false;
    const s = getComputedStyle(e);
    if (!/hidden|clip/.test(s.overflowX + s.overflowY)) return false;
    const clamp = s.webkitLineClamp && s.webkitLineClamp !== 'none';
    return e.scrollWidth > e.clientWidth + 1 || (clamp && e.scrollHeight > e.clientHeight + 2);
  }).map((e) => ({ at: name(e), text: e.innerText.trim().slice(0, 60), full_text_available: !!(e.title || e.closest('[title]')) }));
  return {
    first_screen_words: blocks.filter((b) => b.first).reduce((n, b) => n + b.words, 0),
    total_words: blocks.reduce((n, b) => n + b.words, 0),
    longest: blocks.reduce((a, b) => (b.words > a.words ? b : a), { words: 0, text: '' }),
    buttons: buttons.length,
    button_in_first_screen: buttons.some((e) => inFirst(e) && !e.closest('nav')),
    cut_text: cut.slice(0, 12),
    sideways_overflow_px: Math.max(0, document.documentElement.scrollWidth - vw),
    page_height: document.documentElement.scrollHeight,
  };
};
window.premiumLook = function (i) {
  const el = document.querySelector(`[data-premium-i="${i}"]`);
  if (!el) return null;
  const P = ['backgroundColor', 'backgroundImage', 'backgroundPosition', 'backgroundSize', 'color', 'transform', 'translate', 'scale',
    'boxShadow', 'borderColor', 'opacity', 'textDecorationLine', 'textDecorationColor', 'textDecorationThickness', 'textUnderlineOffset', 'filter', 'width'];
  return [el, ...[...el.querySelectorAll('*')].slice(0, 20)].flatMap((e) =>
    [null, '::before', '::after'].map((x) => { const s = getComputedStyle(e, x); return P.map((p) => s[p]).join('|'); })).join('\n');
};
