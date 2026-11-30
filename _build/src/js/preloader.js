import { gsap } from 'gsap';
import { qs, qsa, isRM } from './lib.js';

/** First visit per session only. Never blocks longer than ~3s, never waits on a failing asset. */
export function preloader(extraReady = []) {
  const pre = qs('.pre');
  const root = document.documentElement;
  const done = () => { try { sessionStorage.setItem('nlu-seen', '1'); } catch (e) { /* ignore */ } pre && pre.remove(); };
  if (!pre || root.classList.contains('seen') || isRM()) { done(); return Promise.resolve(); }

  const n = qs('.pre__n'); const bar = qs('.pre__bar i');
  const state = { v: 0 };
  const word = qsa('.pre__word span');
  const intro = gsap.timeline();
  intro.to(qs('.pre__mark'), { opacity: 1, scale: 1, duration: 0.8, ease: 'expo.out' })
    .to(word, { yPercent: -110, duration: 0.9, ease: 'expo.out', stagger: 0.08 }, 0.15);

  const loaded = new Promise((r) => { if (document.readyState === 'complete') r(); else window.addEventListener('load', r, { once: true }); });
  const ready = Promise.race([
    Promise.all([loaded, document.fonts ? document.fonts.ready : Promise.resolve(), ...extraReady.map((p) => p.catch(() => {}))]),
    new Promise((r) => setTimeout(r, 2600)), // hard cap
  ]);
  const minTime = new Promise((r) => setTimeout(r, 1300));
  const tick = gsap.to(state, { v: 92, duration: 2.2, ease: 'power2.out', onUpdate: () => { n.textContent = String(Math.round(state.v)).padStart(2, '0'); bar.style.transform = `scaleX(${state.v / 100})`; } });

  return Promise.all([ready, minTime]).then(() => new Promise((res) => {
    tick.kill();
    gsap.timeline({ onComplete: () => { done(); res(); } })
      .to(state, { v: 100, duration: 0.35, ease: 'power2.out', onUpdate: () => { n.textContent = String(Math.round(state.v)); bar.style.transform = `scaleX(${state.v / 100})`; } })
      .to(word, { yPercent: -220, duration: 0.6, ease: 'expo.in', stagger: 0.04 }, '+=.05')
      .to(qs('.pre__mark'), { scale: 0.7, opacity: 0, duration: 0.4, ease: 'power2.in' }, '<')
      .to(pre, { clipPath: 'inset(0 0 100% 0)', duration: 1, ease: 'expo.inOut' }, '-=.1');
  }));
}
