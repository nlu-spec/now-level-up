import { gsap } from 'gsap';
import { ScrollTrigger } from 'gsap/ScrollTrigger';
import SplitType from 'split-type';
import { qs, qsa, clamp, smooth, mq, isRM } from '../lib.js';
import { splitChars, revealChars } from '../split.js';
import { store } from '../store.js';

/* hero entrance — runs once the preloader / arrival transition has finished */
export function heroIn() {
  const h1 = qs('.hero h1'); const rec = splitChars(h1);
  gsap.set(rec.s.chars, { yPercent: 118 });
  h1.style.visibility = 'visible';
  const tl = gsap.timeline({ defaults: { ease: 'expo.out' } });
  tl.add(revealChars(rec, { stagger: 0.022, duration: 1.3 }), 0)
    .fromTo(qsa('[data-in]'), { opacity: 0, y: 24 }, { opacity: 1, y: 0, duration: 1.1, stagger: 0.09 }, 0.5)
    .fromTo('.hdr', { yPercent: -100 }, { yPercent: 0, duration: 1 }, 0.3);
  if (isRM()) tl.progress(1);
  store.hero = 1;
  return tl;
}

export function initHome() {
  const rm = isRM();
  const mm = gsap.matchMedia();

  /* ---------- hero: scroll-scrubbed exit (kinetic) ---------- */
  if (!rm) {
    gsap.timeline({ scrollTrigger: { trigger: '.hero', start: 'top top', end: 'bottom top', scrub: true } })
      .to('.hero__h', { yPercent: -18, scale: 0.94, opacity: 0.2, ease: 'none' }, 0)
      .to('.hero__bot', { yPercent: -60, opacity: 0, ease: 'none' }, 0)
      .to('.hero__top', { yPercent: -80, opacity: 0, ease: 'none' }, 0);
  }

  /* ---------- intro: word-by-word colour scrub ---------- */
  const it = qs('.intro__t');
  if (it) {
    const s = new SplitType(it, { types: 'words', tagName: 'span' }); s.words.forEach((w) => w.classList.add('w'));
    if (!rm) {
      gsap.to(s.words, { color: '#ffffff', stagger: 0.12, ease: 'none', scrollTrigger: { trigger: it, start: 'top 80%', end: 'bottom 40%', scrub: 0.6 } });
      gsap.fromTo('.intro__t', { scale: 0.96, transformOrigin: 'left center' }, { scale: 1, ease: 'none', scrollTrigger: { trigger: it, start: 'top 95%', end: 'top 40%', scrub: true } });
    } else s.words.forEach((w) => { w.style.color = '#fff'; });
  }

  /* ---------- services: pinned, cinematic panel changes + 3D index ---------- */
  const svc = qs('.svc');
  if (svc && !rm) {
    const panels = qsa('.svc__p', svc); const n = panels.length; const bar = qs('.svc__bar i', svc); const cnt = qs('.svc__count b', svc);
    const mask = panels.map((p) => qs('h2', p));
    mm.add({ d: '(min-width: 821px)', m: '(max-width: 820px)' }, (ctx) => {
      const per = ctx.conditions.d ? 0.95 : 0.8; // viewport heights of scroll per panel
      ScrollTrigger.create({
        trigger: svc, start: 'top top', end: () => `+=${innerHeight * per * n}`, pin: qs('.svc__pin', svc), scrub: true, anticipatePin: 1, invalidateOnRefresh: true,
        onUpdate: (self) => {
          const f = self.progress * n; const idx = Math.min(n - 1, Math.floor(f));
          store.svc = clamp(f - 0.5, 0, n - 1); // objects centred on each panel's middle
          panels.forEach((p, i) => {
            const t = f - i; // -inf..inf, 0..1 while active
            const enter = i === 0 ? 1 : smooth(clamp(t / 0.22)); const exit = smooth(clamp((t - 0.78) / 0.22));
            const op = enter * (1 - exit);
            p.style.opacity = op; p.style.visibility = op > 0.01 ? 'visible' : 'hidden';
            mask[i].style.transform = `translateY(${(1 - enter) * 60 - exit * 40}px)`;
            qs('.svc__list', p).style.transform = `translateY(${(1 - enter) * 40 - exit * 30}px)`;
          });
          bar.style.transform = `scaleX(${self.progress})`; cnt.textContent = String(idx + 1).padStart(2, '0');
        },
      });
    });
  }

  /* ---------- work: pinned horizontal scroll + parallax cards ---------- */
  const work = qs('.work'); const track = qs('.work__track');
  if (work && track && !rm) {
    mm.add('(min-width: 1px)', () => {
      const dist = () => Math.max(0, track.scrollWidth - window.innerWidth + parseFloat(getComputedStyle(track).paddingInline));
      const tween = gsap.to(track, { x: () => -dist(), ease: 'none' });
      ScrollTrigger.create({
        trigger: work, start: 'top top', end: () => `+=${dist() * (innerWidth < 821 ? 1.15 : 1)}`, pin: qs('.work__pin', work), animation: tween, scrub: 0.8, anticipatePin: 1, invalidateOnRefresh: true,
        onUpdate: (s) => { store.work = s.progress; qs('.work__prog i').style.transform = `scaleX(${s.progress})`; },
      });
      qsa('.wc__img', track).forEach((box) => {
        const img = qs('img', box); if (!img) return;
        gsap.fromTo(img, { xPercent: -9 }, { xPercent: 9, ease: 'none', scrollTrigger: { trigger: box, containerAnimation: tween, start: 'left right', end: 'right left', scrub: true } });
      });
      qsa('.wc', track).forEach((c) => {
        gsap.fromTo(c, { opacity: 0.25, scale: 0.94 }, { opacity: 1, scale: 1, ease: 'none', scrollTrigger: { trigger: c, containerAnimation: tween, start: 'left 105%', end: 'left 62%', scrub: true } });
      });
    });
  }

  /* ---------- industries: kinetic rows driven by scroll ---------- */
  const rows = qsa('.ind__row');
  if (rows.length && !rm) {
    rows.forEach((r, i) => {
      gsap.fromTo(r, { xPercent: i % 2 ? -34 : 0 }, { xPercent: i % 2 ? 0 : -34, ease: 'none', scrollTrigger: { trigger: '.ind', start: 'top bottom', end: 'bottom top', scrub: 0.6 } });
    });
  }

  /* ---------- why ---------- */
  qsa('.why__list li').forEach((li) => {
    if (rm) return;
    gsap.fromTo(li, { opacity: 0.25, y: 30 }, { opacity: 1, y: 0, ease: 'none', scrollTrigger: { trigger: li, start: 'top 90%', end: 'top 55%', scrub: true } });
  });

  /* ---------- process: pinned, step-scrubbed, three tracks ---------- */
  const proc = qs('.proc');
  if (proc && !rm) initProcess(proc, mm);

  /* ---------- founder ---------- */
  if (!rm) {
    gsap.fromTo('.fnd__port', { clipPath: 'inset(0 0 100% 0)' }, { clipPath: 'inset(0 0 0% 0)', duration: 1.4, ease: 'expo.inOut', scrollTrigger: { trigger: '.fnd', start: 'top 70%', once: true } });
    gsap.fromTo('.mono-sc', { yPercent: 25, scale: 1.2 }, { yPercent: -5, scale: 1, ease: 'none', scrollTrigger: { trigger: '.fnd', start: 'top bottom', end: 'bottom top', scrub: true } });
  }

  /* ---------- testimonials ---------- */
  initTestimonials();

  /* ---------- CTA: scale-in headline ---------- */
  if (!rm) {
    gsap.fromTo('.cta h2', { scale: 0.78, opacity: 0.2 }, { scale: 1, opacity: 1, ease: 'none', scrollTrigger: { trigger: '.cta', start: 'top 85%', end: 'top 15%', scrub: true } });
  }
}

function initProcess(proc, mm) {
  const sets = qsa('.proc__set', proc); const tabs = qsa('.proc__tabs button', proc);
  const rail = qs('.proc__rail', proc); const big = qs('.proc__big', proc); const lab = qs('.proc__lab b', proc);
  let active = 0; let st = null; const progress = { p: 0 };
  const maxSteps = Math.max(...sets.map((s) => qsa('.proc__step', s).length));

  const setup = () => {
    sets.forEach((s, i) => { s.hidden = i !== active; });
    const steps = qsa('.proc__step', sets[active]); const n = steps.length;
    rail.innerHTML = steps.map(() => '<i><b></b></i>').join(''); const fills = qsa('b', rail);
    const render = (p) => {
      const f = p * n; const idx = Math.min(n - 1, Math.floor(f)); store.proc = p;
      steps.forEach((el, i) => {
        const t = f - i; const enter = i === 0 ? 1 : smooth(clamp(t / 0.25)); const exit = i === n - 1 ? 0 : smooth(clamp((t - 0.75) / 0.25));
        const op = enter * (1 - exit); el.style.opacity = op; el.style.visibility = op > 0.01 ? 'visible' : 'hidden';
        el.style.transform = `translateY(${(1 - enter) * 70 - exit * 50}px)`;
      });
      fills.forEach((b, i) => { b.style.transform = `scaleX(${clamp(f - i)})`; });
      big.textContent = String(idx + 1).padStart(2, '0'); lab.textContent = `${String(idx + 1).padStart(2, '0')} / ${String(n).padStart(2, '0')}`;
    };
    render(progress.p);
    return render;
  };
  let render = setup();
  mm.add('(min-width: 1px)', () => {
    st = ScrollTrigger.create({
      trigger: proc, start: 'top top', end: () => `+=${innerHeight * 0.9 * maxSteps}`, pin: qs('.proc__pin', proc), scrub: true, anticipatePin: 1, invalidateOnRefresh: true,
      onUpdate: (self) => { progress.p = self.progress; render(self.progress); },
    });
  });
  tabs.forEach((b, i) => b.addEventListener('click', () => {
    if (i === active) return; active = i; tabs.forEach((t, k) => t.setAttribute('aria-selected', String(k === i)));
    render = setup(); render(progress.p);
  }));
}

function initTestimonials() {
  const vp = qs('.tst__vp'); const trk = qs('.tst__trk'); if (!vp || !trk) return;
  const cards = qsa('.tq', trk); let i = 0; let x = 0; let dragging = false; let sx = 0; let sxTrk = 0; let moved = 0;
  const live = qs('.tst__n');
  const maxX = () => Math.min(0, -(trk.scrollWidth - vp.clientWidth));
  const pos = (k) => Math.max(maxX(), -(cards[k].offsetLeft));
  const go = (k, dur = 0.9) => {
    i = clamp(k, 0, cards.length - 1); x = pos(i);
    gsap.to(trk, { x, duration: isRM() ? 0 : dur, ease: 'expo.out' });
    cards.forEach((c, n) => c.classList.toggle('is-on', n === i));
    live.textContent = `${String(i + 1).padStart(2, '0')} / ${String(cards.length).padStart(2, '0')}`;
  };
  qs('[data-prev]').addEventListener('click', () => go(i - 1));
  qs('[data-next]').addEventListener('click', () => go(i + 1));
  vp.addEventListener('keydown', (e) => { if (e.key === 'ArrowRight') { go(i + 1); e.preventDefault(); } if (e.key === 'ArrowLeft') { go(i - 1); e.preventDefault(); } });
  vp.addEventListener('pointerdown', (e) => { if (e.pointerType === 'mouse' && e.button !== 0) return; dragging = true; sx = e.clientX; sxTrk = gsap.getProperty(trk, 'x'); moved = 0; });
  window.addEventListener('pointermove', (e) => {
    if (!dragging) return; const dx = e.clientX - sx; moved = Math.abs(dx);
    if (moved > 6) { vp.setPointerCapture && e.pointerId != null && 0; gsap.set(trk, { x: clamp(sxTrk + dx, maxX() - 80, 80) }); }
  });
  const end = (e) => {
    if (!dragging) return; dragging = false; const cur = gsap.getProperty(trk, 'x'); const dx = cur - sxTrk;
    if (Math.abs(dx) > 50) go(i + (dx < 0 ? 1 : -1)); else go(i, 0.6);
  };
  window.addEventListener('pointerup', end); window.addEventListener('pointercancel', end);
  window.addEventListener('resize', () => go(i, 0));
  go(0, 0);
  // keep touch swipes horizontal-only inside the viewport (vertical scroll stays native via touch-action:pan-y)
}
