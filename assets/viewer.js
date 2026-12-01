/* Sheet viewer: pan (drag), zoom (wheel / pinch / buttons), fit, hash routing (#sheet-id). */
(function () {
  const stage = document.querySelector('.stage');
  if (!stage) return;
  const img = stage.querySelector('img');
  const cap = stage.querySelector('.cap');
  const links = [...document.querySelectorAll('.side a.sheet')];
  const openLink = document.getElementById('open');
  let s = 1, x = 0, y = 0;
  const apply = () => { img.style.transform = `translate(${x}px,${y}px) scale(${s})`; };
  function fit() {
    const W = stage.clientWidth, H = stage.clientHeight;
    const iw = img.naturalWidth || 1600, ih = img.naturalHeight || 1000;
    s = Math.min((W - 24) / iw, (H - 130) / ih); x = (W - iw * s) / 2; y = 64; apply();
  }
  function zoomAt(f, cx, cy) {
    const ns = Math.min(8, Math.max(0.05, s * f));
    x = cx - (cx - x) * (ns / s); y = cy - (cy - y) * (ns / s); s = ns; apply();
  }
  function show(id) {
    const a = links.find(l => l.dataset.id === id) || links[0];
    if (!a) return;
    links.forEach(l => l.removeAttribute('aria-current')); a.setAttribute('aria-current', 'page');
    img.onload = fit; img.src = a.dataset.src; img.alt = a.dataset.title;
    if (cap) cap.textContent = a.dataset.cap || '';
    if (openLink) openLink.href = a.dataset.src;
  }
  links.forEach(a => a.addEventListener('click', e => { e.preventDefault(); location.hash = a.dataset.id; }));
  window.addEventListener('hashchange', () => show(location.hash.slice(1)));
  stage.addEventListener('wheel', e => { e.preventDefault(); const r = stage.getBoundingClientRect(); zoomAt(e.deltaY < 0 ? 1.15 : 1 / 1.15, e.clientX - r.left, e.clientY - r.top); }, { passive: false });
  const pts = new Map(); let last = null, pinch = null;
  stage.addEventListener('pointerdown', e => { if (e.target.closest('.tools')) return; stage.setPointerCapture(e.pointerId); pts.set(e.pointerId, [e.clientX, e.clientY]); stage.classList.add('drag'); last = [e.clientX, e.clientY]; });
  stage.addEventListener('pointermove', e => {
    if (!pts.has(e.pointerId)) return; pts.set(e.pointerId, [e.clientX, e.clientY]);
    if (pts.size === 2) {
      const [a, b] = [...pts.values()]; const d = Math.hypot(a[0] - b[0], a[1] - b[1]);
      const r = stage.getBoundingClientRect(); const cx = (a[0] + b[0]) / 2 - r.left, cy = (a[1] + b[1]) / 2 - r.top;
      if (pinch) zoomAt(d / pinch, cx, cy); pinch = d; return;
    }
    if (last) { x += e.clientX - last[0]; y += e.clientY - last[1]; last = [e.clientX, e.clientY]; apply(); }
  });
  const up = e => { pts.delete(e.pointerId); if (pts.size < 2) pinch = null; if (!pts.size) { last = null; stage.classList.remove('drag'); } };
  stage.addEventListener('pointerup', up); stage.addEventListener('pointercancel', up);
  const c = () => [stage.clientWidth / 2, stage.clientHeight / 2];
  document.getElementById('zin').onclick = () => zoomAt(1.4, ...c());
  document.getElementById('zout').onclick = () => zoomAt(1 / 1.4, ...c());
  document.getElementById('fit').onclick = fit;
  document.addEventListener('keydown', e => {
    if (e.target.closest('input,textarea')) return;
    if (e.key === '+' || e.key === '=') zoomAt(1.25, ...c());
    else if (e.key === '-') zoomAt(0.8, ...c());
    else if (e.key === '0') fit();
    else if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
      const i = links.findIndex(l => l.hasAttribute('aria-current')); const n = links[(i + (e.key === 'ArrowDown' ? 1 : links.length - 1)) % links.length];
      if (n) { e.preventDefault(); location.hash = n.dataset.id; }
    }
  });
  new ResizeObserver(fit).observe(stage);
  show(location.hash.slice(1));
})();
