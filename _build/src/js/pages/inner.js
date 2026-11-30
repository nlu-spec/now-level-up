import { gsap } from 'gsap';
import { qs, qsa, isRM } from '../lib.js';
import { splitChars, revealChars } from '../split.js';

export function innerIn() {
  const h1 = qs('.ph h1');
  const tl = gsap.timeline({ defaults: { ease: 'expo.out' } });
  if (h1) {
    const rec = splitChars(h1); gsap.set(rec.s.chars, { yPercent: 118 }); h1.style.visibility = 'visible';
    tl.add(revealChars(rec, { stagger: 0.02, duration: 1.2 }), 0);
  }
  tl.fromTo(qsa('.ph [data-in]'), { opacity: 0, y: 26 }, { opacity: 1, y: 0, duration: 1.1, stagger: 0.08 }, 0.35)
    .fromTo('.hdr', { yPercent: -100 }, { yPercent: 0, duration: 1 }, 0.2);
  if (isRM()) tl.progress(1);
  return tl;
}

/** Contact-page form: same integration as the original quote flow (pre-filled WhatsApp message). No fake success. */
export async function initContactForm() {
  const form = qs('#contactForm'); if (!form) return;
  const { loadCountries, dialCode, buildWhatsApp } = await import('../quote.js');
  loadCountries(qs('#cCountries'));
  const EMAIL = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;
  qs('#cCountry').addEventListener('change', (e) => { qs('.cc', form).textContent = dialCode(e.target.value) || '+'; });
  form.addEventListener('submit', (e) => {
    e.preventDefault(); let ok = true;
    qsa('.fld[data-req]', form).forEach((f) => {
      const i = qs('input,textarea', f); const v = i.value.trim(); const bad = !v || (i.type === 'email' && !EMAIL.test(v));
      f.classList.toggle('bad', bad); if (bad) ok = false;
    });
    if (!ok) { qs('.bad input', form)?.focus(); return; }
    const g = (id) => qs(id, form).value.trim();
    const svc = qsa('input[name=service]:checked', form).map((c) => c.value).join(', ') || '-';
    const msg = ["Hi Now Level Up, I'd like to get in touch.", '', `Name: ${g('#cName')}`, `Email: ${g('#cEmail')}`, `Mobile: ${qs('.cc', form).textContent}${g('#cMobile')}`, `Country: ${g('#cCountry')}`, `Company: ${g('#cCompany') || '-'}`, `Interested in: ${svc}`, `Comments: ${g('#cComments') || '-'}`];
    const url = buildWhatsApp(msg); const status = qs('.qd__status', form);
    status.textContent = 'Opening WhatsApp with your message…';
    const w = window.open(url, '_blank', 'noopener');
    if (!w) status.innerHTML = `Your browser blocked the pop-up. <a href="${url}" target="_blank" rel="noopener" style="text-decoration:underline">Open WhatsApp</a>`;
  });
}
