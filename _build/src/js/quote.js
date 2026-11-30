import { qs, qsa } from './lib.js';
import { stopScroll, startScroll } from './smooth.js';

const WA = '919701602493'; // existing quote/WhatsApp number from the original site
const EMAIL_RE = /^(([^<>()[\]\\.,;:\s@"]+(\.[^<>()[\]\\.,;:\s@"]+)*)|(".+"))@((\[[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}])|(([a-zA-Z\-0-9]+\.)+[a-zA-Z]{2,}))$/;

let countries = null;
export async function loadCountries(list) {
  if (!countries) { try { countries = await (await fetch('/countryList.json')).json(); } catch (e) { countries = []; } }
  if (list) list.innerHTML = countries.map((c) => `<option value="${c.name.replace(/"/g, '&quot;')}">`).join('');
  return countries;
}
export const dialCode = (name) => { const c = (countries || []).find((x) => x.name.toLowerCase() === (name || '').trim().toLowerCase()); return c ? c.dial_code : ''; };

export function buildWhatsApp(lines) {
  return `https://wa.me/${WA}?text=${encodeURIComponent(lines.join('\n'))}`;
}

function validate(form) {
  let ok = true;
  qsa('.fld[data-req]', form).forEach((f) => {
    const inp = qs('input,textarea', f); const v = inp.value.trim();
    const bad = !v || (inp.type === 'email' && !EMAIL_RE.test(v));
    f.classList.toggle('bad', bad); if (bad) { ok = false; inp.setAttribute('aria-invalid', 'true'); } else inp.removeAttribute('aria-invalid');
  });
  return ok;
}

/** The quote flow keeps the original behaviour: details are sent to WhatsApp (919701602493) pre-filled. */
export function initQuote() {
  const dlg = qs('dialog.qd'); if (!dlg) return;
  const steps = qsa('.qd__step', dlg); const prog = qsa('.qd__prog i', dlg);
  let idx = 0; let lastFocus = null;
  const data = { services: [], work: '', budget: '' };
  const show = (i) => {
    idx = i; steps.forEach((s, k) => s.classList.toggle('on', k === i)); prog.forEach((p, k) => p.classList.toggle('on', k <= i));
    qs('[data-back]', dlg).style.visibility = i === 0 ? 'hidden' : 'visible';
    const f = qs('input,textarea,button.btn', steps[i]); f && f.focus({ preventScroll: true });
  };
  const open = () => { lastFocus = document.activeElement; qs('form', dlg).reset(); data.services = []; show(0); qs('.qd__status', dlg).textContent = ''; loadCountries(qs('#qCountries', dlg)); dlg.showModal(); stopScroll(); };
  const close = () => { dlg.close(); };
  dlg.addEventListener('close', () => { startScroll(); lastFocus && lastFocus.focus && lastFocus.focus({ preventScroll: true }); });
  dlg.addEventListener('click', (e) => { if (e.target === dlg || e.target.classList.contains('qd__shell')) close(); });
  document.addEventListener('click', (e) => { const t = e.target.closest('[data-quote]'); if (t) { e.preventDefault(); open(); } });
  qs('.qd__x', dlg).addEventListener('click', close);
  qs('[data-back]', dlg).addEventListener('click', () => show(Math.max(0, idx - 1)));
  qs('[data-next="svc"]', dlg).addEventListener('click', () => {
    data.services = qsa('input[name=svc]:checked', dlg).map((i) => i.value);
    const err = qs('.svc-err', dlg); err.hidden = data.services.length > 0; if (data.services.length) show(1);
  });
  qsa('input[name=work]', dlg).forEach((r) => r.addEventListener('change', () => { data.work = r.value; show(2); }));
  qs('[data-next="desc"]', dlg).addEventListener('click', () => show(3));
  qsa('input[name=budget]', dlg).forEach((r) => r.addEventListener('change', () => { data.budget = r.value; show(4); }));
  qs('#qCountry', dlg).addEventListener('change', (e) => { const d = dialCode(e.target.value); qs('.cc', dlg).textContent = d || '+'; });
  qs('form', dlg).addEventListener('submit', (e) => {
    e.preventDefault(); const form = e.currentTarget; if (!validate(form)) return;
    const v = (id) => qs(id, dlg).value.trim();
    const msg = [
      "Hi Now Level Up, I'd like to request a quote.", '',
      `Name: ${v('#qName')}`, `Email: ${v('#qEmail')}`, `Mobile: ${qs('.cc', dlg).textContent}${v('#qMobile')}`, `Country: ${v('#qCountry')}`,
      `Services: ${data.services.join(', ') || '-'}`, `Work Type: ${data.work || '-'}`, `Budget: ${data.budget || '-'}`, `Project Description: ${v('#qDesc') || '-'}`,
    ];
    qs('.qd__status', dlg).textContent = 'Opening WhatsApp with your details…';
    const w = window.open(buildWhatsApp(msg), '_blank', 'noopener');
    if (!w) qs('.qd__status', dlg).innerHTML = `Your browser blocked the pop-up. <a href="${buildWhatsApp(msg)}" target="_blank" rel="noopener" style="text-decoration:underline">Open WhatsApp</a>`;
  });
}
