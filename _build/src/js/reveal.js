import { gsap } from 'gsap';
import { ScrollTrigger } from 'gsap/ScrollTrigger';
import { qs, qsa, isRM } from './lib.js';
import { splitChars, revealChars } from './split.js';

/** Generic, scroll-triggered reveals used by every page. */
export function initReveals(scope = document) {
  if (isRM()) { qsa('.rv', scope).forEach((e) => { e.style.opacity = 1; e.style.transform = 'none'; }); return; }

  // block fade-ups, batched so many elements share one trigger
  ScrollTrigger.batch(qsa('.rv', scope), {
    start: 'top 90%', once: true,
    onEnter: (els) => gsap.to(els, { opacity: 1, y: 0, duration: 1.1, ease: 'expo.out', stagger: 0.08, overwrite: true }),
  });

  // headline char reveals
  qsa('[data-split]', scope).forEach((el) => {
    const rec = splitChars(el); gsap.set(rec.s.chars, { yPercent: 118 });
    ScrollTrigger.create({ trigger: el, start: 'top 88%', once: true, onEnter: () => revealChars(rec, { stagger: 0.014, duration: 1 }) });
    el.style.visibility = 'visible';
  });

  // masked image reveals + inner parallax
  qsa('[data-clip]', scope).forEach((el) => {
    gsap.fromTo(el, { clipPath: 'inset(0 0 100% 0)' }, { clipPath: 'inset(0 0 0% 0)', duration: 1.3, ease: 'expo.inOut', scrollTrigger: { trigger: el, start: 'top 88%', once: true } });
    const im = qs('img', el);
    if (im) gsap.fromTo(im, { scale: 1.25 }, { scale: 1, ease: 'none', scrollTrigger: { trigger: el, start: 'top bottom', end: 'bottom top', scrub: true } });
  });

  // lines that draw
  qsa('.rule[data-draw]', scope).forEach((el) => {
    gsap.fromTo(el, { scaleX: 0 }, { scaleX: 1, ease: 'none', scrollTrigger: { trigger: el, start: 'top 92%', end: 'top 55%', scrub: true } });
  });

  // parallax layers
  qsa('[data-speed]', scope).forEach((el) => {
    const sp = parseFloat(el.dataset.speed) || 0.1;
    gsap.to(el, { yPercent: sp * 100, ease: 'none', scrollTrigger: { trigger: el.parentElement, start: 'top bottom', end: 'bottom top', scrub: true } });
  });

  // number counters
  qsa('[data-count]', scope).forEach((el) => {
    const end = parseFloat(el.dataset.count); const o = { v: 0 };
    ScrollTrigger.create({ trigger: el, start: 'top 90%', once: true, onEnter: () => gsap.to(o, { v: end, duration: 1.8, ease: 'power3.out', onUpdate: () => { el.textContent = Math.round(o.v).toLocaleString('en-US'); } }) });
  });
}
