import SplitType from 'split-type';
import { gsap } from 'gsap';
import { isRM, onWidthChange } from './lib.js';

const registry = [];
/** Split an element into masked lines + chars. Re-splits on width change (end state). */
export function splitChars(el, { type = 'lines,words,chars' } = {}) {
  const make = () => {
    const s = new SplitType(el, { types: type, tagName: 'span' });
    (s.lines || []).forEach((l) => { l.style.display = 'block'; l.style.overflow = 'hidden'; l.style.paddingBottom = '.1em'; l.style.marginBottom = '-.1em'; });
    return s;
  };
  const rec = { el, s: make(), shown: false };
  registry.push(rec);
  return rec;
}
export function revealChars(rec, { delay = 0, stagger = 0.018, duration = 1.1, from = 'bottom' } = {}) {
  const chars = rec.s.chars || rec.s.words;
  rec.shown = true;
  if (isRM()) return gsap.set(chars, { yPercent: 0 });
  return gsap.fromTo(chars, { yPercent: 118, rotate: from === 'bottom' ? 6 : 0 }, { yPercent: 0, rotate: 0, duration, stagger, delay, ease: 'expo.out' });
}
onWidthChange(() => {
  registry.forEach((r) => {
    if (!r.el.isConnected) return;
    r.s.revert();
    r.s = new SplitType(r.el, { types: 'lines,words,chars', tagName: 'span' });
    (r.s.lines || []).forEach((l) => { l.style.display = 'block'; l.style.overflow = 'hidden'; l.style.paddingBottom = '.1em'; l.style.marginBottom = '-.1em'; });
    if (!r.shown) gsap.set(r.s.chars, { yPercent: 118 });
  });
});
