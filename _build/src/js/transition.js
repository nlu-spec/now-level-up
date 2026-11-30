import { gsap } from 'gsap';
import { qs, isRM } from './lib.js';

const KEY = 'nlu-t';
let busy = false;

/** Resolves once the arrival reveal is done (or immediately). */
export function arrival() {
  const pt = qs('.pt'); if (!pt) return Promise.resolve();
  let flag = null;
  try { flag = sessionStorage.getItem(KEY); sessionStorage.removeItem(KEY); } catch (e) { /* ignore */ }
  if (flag !== '1' || isRM()) { return Promise.resolve(); }
  gsap.set(pt, { clipPath: 'inset(0% 0% 0% 0%)' });
  gsap.set(qs('img', pt), { opacity: 1 });
  return new Promise((res) => {
    gsap.timeline({ onComplete: () => { gsap.set(pt, { clipPath: 'inset(100% 0 0 0)' }); res(); } })
      .to(qs('img', pt), { opacity: 0, scale: 0.8, duration: 0.3, ease: 'power2.in' })
      .to(pt, { clipPath: 'inset(0% 0% 100% 0%)', duration: 0.85, ease: 'expo.inOut' }, 0.1);
  });
}

export function initTransitions() {
  const pt = qs('.pt'); if (!pt) return;
  const root = document.documentElement;
  document.addEventListener('click', (e) => {
    if (e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    const a = e.target.closest('a[href]'); if (!a) return;
    if (a.target && a.target !== '_self') return;
    if (a.hasAttribute('download') || a.hasAttribute('data-no-transition')) return;
    const href = a.getAttribute('href');
    if (!href || href.startsWith('#') || /^(mailto:|tel:|javascript:)/i.test(href)) return;
    const u = new URL(a.href, location.href);
    if (u.origin !== location.origin) return;
    if (u.pathname === location.pathname && u.search === location.search) return; // same page / hash
    if (/\.(pdf|zip|png|jpe?g|svg|webp|xml|txt)$/i.test(u.pathname)) return;
    if (isRM()) return; // plain navigation
    e.preventDefault();
    if (busy) return; busy = true;
    root.classList.add('is-nav');
    try { sessionStorage.setItem(KEY, '1'); } catch (err) { /* ignore */ }
    gsap.set(qs('img', pt), { opacity: 0, scale: 0.8 });
    gsap.timeline({ onComplete: () => { location.href = u.href; } })
      .fromTo(pt, { clipPath: 'inset(100% 0% 0% 0%)' }, { clipPath: 'inset(0% 0% 0% 0%)', duration: 0.7, ease: 'expo.inOut' })
      .to(qs('img', pt), { opacity: 1, scale: 1, duration: 0.35, ease: 'power3.out' }, 0.35);
    setTimeout(() => { location.href = u.href; }, 2200); // safety net
  });
  // back/forward cache: restore a usable page
  window.addEventListener('pageshow', (ev) => {
    if (ev.persisted) { busy = false; root.classList.remove('is-nav'); gsap.set(pt, { clipPath: 'inset(100% 0 0 0)' }); }
  });
}
