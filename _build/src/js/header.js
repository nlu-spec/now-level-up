import { gsap } from 'gsap';
import { ScrollTrigger } from 'gsap/ScrollTrigger';
import { qs, qsa, finePointer, isRM } from './lib.js';
import { lenis, stopScroll, startScroll } from './smooth.js';

export function initHeader() {
  const hdr = qs('.hdr'); if (!hdr) return;
  const root = document.documentElement;
  const mega = qs('.mega'); const trigger = qs('[data-mega]');
  const burger = qs('.burger'); const mnav = qs('.mnav');
  const inertTargets = qsa('main, .ftr');

  /* ---- scroll-responsive header ---- */
  let last = 0;
  const onScroll = (y) => {
    hdr.classList.toggle('is-solid', y > 40);
    if (!root.classList.contains('menu-open') && !mega?.classList.contains('is-open')) {
      hdr.classList.toggle('is-hidden', y > last && y > 240);
    }
    last = y;
  };
  if (lenis) lenis.on('scroll', ({ scroll }) => onScroll(scroll));
  else window.addEventListener('scroll', () => onScroll(window.scrollY), { passive: true });
  onScroll(window.scrollY);
  // reveal header when scrolling up anywhere (keyboard focus too)
  hdr.addEventListener('focusin', () => hdr.classList.remove('is-hidden'));

  /* ---- header colour over light sections ---- */
  qsa('.sec--paper, .work').forEach((el) => {
    ScrollTrigger.create({ trigger: el, start: 'top 40px', end: 'bottom 40px', onToggle: (s) => hdr.classList.toggle('on-paper', s.isActive) });
  });

  /* ---- mega menu ---- */
  const setMega = (open) => {
    if (!mega || !trigger) return;
    mega.classList.toggle('is-open', open);
    trigger.setAttribute('aria-expanded', String(open));
    if (open) hdr.classList.remove('is-hidden');
  };
  if (trigger && mega) {
    trigger.addEventListener('click', () => setMega(trigger.getAttribute('aria-expanded') !== 'true'));
    let t;
    if (finePointer()) {
      const li = trigger.parentElement;
      const hold = () => clearTimeout(t);
      const leave = () => { t = setTimeout(() => setMega(false), 220); };
      [li, mega].forEach((e) => { e.addEventListener('mouseenter', () => { hold(); setMega(true); }); e.addEventListener('mouseleave', leave); });
    }
    document.addEventListener('click', (e) => { if (!e.target.closest('.mega, [data-mega]')) setMega(false); });
    document.addEventListener('keydown', (e) => { if (e.key === 'Escape') { setMega(false); closeMenu(); } });
    mega.addEventListener('click', (e) => { if (e.target.closest('a')) setMega(false); });
  }

  /* ---- mobile overlay ---- */
  function openMenu() {
    root.classList.add('menu-open'); burger.setAttribute('aria-expanded', 'true'); burger.setAttribute('aria-label', 'Close menu');
    stopScroll(); inertTargets.forEach((n) => n.setAttribute('inert', ''));
    mnav.removeAttribute('aria-hidden'); hdr.classList.remove('is-hidden');
    qsa('.mnav__list .mi').forEach((m, i) => { m.style.transitionDelay = `${0.28 + i * 0.07}s`; });
  }
  function closeMenu() {
    if (!root.classList.contains('menu-open')) return;
    root.classList.remove('menu-open'); burger.setAttribute('aria-expanded', 'false'); burger.setAttribute('aria-label', 'Open menu');
    startScroll(); inertTargets.forEach((n) => n.removeAttribute('inert')); mnav.setAttribute('aria-hidden', 'true');
    qsa('.mnav__list .mi').forEach((m) => { m.style.transitionDelay = '0s'; });
  }
  burger?.addEventListener('click', () => (root.classList.contains('menu-open') ? closeMenu() : openMenu()));
  qsa('.mnav [data-quote]').forEach((a) => a.addEventListener('click', () => closeMenu()));
  qs('.mnav [data-sub]')?.addEventListener('click', (e) => {
    const b = e.currentTarget; const sub = b.nextElementSibling; const open = !sub.classList.contains('is-open');
    sub.classList.toggle('is-open', open); b.setAttribute('aria-expanded', String(open));
  });
  // closing when viewport grows to desktop
  window.matchMedia('(min-width:1024px)').addEventListener('change', (e) => { if (e.matches) closeMenu(); });
  window.addEventListener('pageshow', () => closeMenu());

  /* ---- nav current page ---- */
  const path = location.pathname.replace(/index\.html$/, '');
  qsa('.nav a[href], .mnav a[href]').forEach((a) => {
    const h = a.getAttribute('href').replace(/index\.html$/, '');
    if (h === path || (h.length > 1 && h !== '/' && path.startsWith(h) && h.endsWith('/'))) a.setAttribute('aria-current', 'page');
  });

  /* ---- magnetic buttons ---- */
  if (finePointer() && !isRM()) {
    qsa('[data-magnetic]').forEach((el) => {
      const xt = gsap.quickTo(el, 'x', { duration: 0.6, ease: 'power3' });
      const yt = gsap.quickTo(el, 'y', { duration: 0.6, ease: 'power3' });
      el.addEventListener('mousemove', (e) => { const r = el.getBoundingClientRect(); xt((e.clientX - r.left - r.width / 2) * 0.3); yt((e.clientY - r.top - r.height / 2) * 0.35); });
      el.addEventListener('mouseleave', () => { xt(0); yt(0); });
    });
  }
}
