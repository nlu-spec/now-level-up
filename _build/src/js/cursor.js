import { gsap } from 'gsap';
import { qs, finePointer, isRM } from './lib.js';

export function initCursor() {
  const cur = qs('.cur'); if (!cur || !finePointer() || isRM()) return;
  document.body.classList.add('has-cur');
  const label = qs('.cur__ring span', cur);
  const dot = qs('.cur__dot', cur); const ring = qs('.cur__ring', cur);
  const dx = gsap.quickTo(dot, 'x', { duration: 0.08, ease: 'power3' });
  const dy = gsap.quickTo(dot, 'y', { duration: 0.08, ease: 'power3' });
  const rx = gsap.quickTo(ring, 'x', { duration: 0.5, ease: 'power3' });
  const ry = gsap.quickTo(ring, 'y', { duration: 0.5, ease: 'power3' });
  let first = true;
  window.addEventListener('pointermove', (e) => {
    if (e.pointerType !== 'mouse') return;
    if (first) { gsap.set([dot, ring], { x: e.clientX, y: e.clientY }); first = false; }
    dx(e.clientX); dy(e.clientY); rx(e.clientX); ry(e.clientY);
  }, { passive: true });
  document.addEventListener('pointerover', (e) => {
    const t = e.target.closest('[data-cursor], a, button, summary, input, textarea, label');
    cur.classList.remove('is-link', 'is-view');
    if (!t) return;
    const kind = t.getAttribute('data-cursor');
    if (kind) { cur.classList.add('is-view'); label.textContent = kind; } else cur.classList.add('is-link');
  });
  document.addEventListener('pointerleave', () => gsap.to(cur, { opacity: 0, duration: 0.2 }));
  document.addEventListener('pointerenter', () => gsap.to(cur, { opacity: 1, duration: 0.2 }));
}
