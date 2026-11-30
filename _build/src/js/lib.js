export const qs = (s, c = document) => c.querySelector(s);
export const qsa = (s, c = document) => Array.from(c.querySelectorAll(s));
export const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
export const lerp = (a, b, t) => a + (b - a) * t;
export const smooth = (t) => t * t * (3 - 2 * t);
export const mq = (q) => window.matchMedia(q);
export const isRM = () => document.documentElement.classList.contains('rm');
export const finePointer = () => mq('(hover:hover) and (pointer:fine)').matches;
export function debounce(fn, ms = 150) {
  let t;
  return (...a) => { clearTimeout(t); t = setTimeout(() => fn(...a), ms); };
}
export function onWidthChange(fn, ms = 200) {
  let w = window.innerWidth;
  window.addEventListener('resize', debounce(() => {
    if (Math.abs(window.innerWidth - w) > 1) { w = window.innerWidth; fn(); }
  }, ms));
}
