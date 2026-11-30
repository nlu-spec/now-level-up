"""Shared chrome: <head>, header, mega menu, mobile nav, footer, quote dialog."""
import html, json

SITE = 'https://nowlevelup.in'
EMAIL = 'nowlevelup00@gmail.com'
PHONE_DISPLAY = '+91 97016 02493'
PHONE_TEL = '+919701602493'
ADDRESS = ('A-201, Legend Residency, Somajiguda,', 'Hyderabad, Telangana 500082.')

DESIGN = [
    ('UI Design', '/design/ui-design-services.html'), ('UI Development', '/design/ui-development-services.html'),
    ('UI Guidelines', '/design/ui-guideline.html'), ('Design System', '/design/website-design-system.html'),
    ('UX Design', '/design/ux-design-services.html'), ('User Research', '/design/ux-research.html'),
    ('UX Consultancy', '/design/ux-consultancy.html'), ('UX Writing', '/design/ux-writing.html'),
    ('Animations', '/design/ux-animation-services.html'), ('Iconography', '/design/iconography-services.html'),
    ('Illustrations', '/design/illustrations-services.html'),
]
MARKETING = [
    ('SEO', '/marketing/seo-services.html'), ('Email Marketing', '/marketing/email-marketing.html'),
    ('Digital Branding', '/marketing/digital-branding-services.html'), ('PPC Campaign', '/marketing/ppc-campaign.html'),
    ('AEO', '/marketing/answer-engine-optimisation.html'), ('Graphic Design', '/marketing/graphic-designing.html'),
    ('Content Marketing', '/marketing/content-marketing.html'), ('AI Content Creation', '/marketing/ai-content-services.html'),
    ('Social Media Marketing', '/marketing/social-media-marketing-services.html'), ('App Store Optimization', '/marketing/app-store-optimization.html'),
    ('Content Writing', '/marketing/content-writing-services.html'), ('Video Marketing', '/marketing/video-marketing-services.html'),
    ('Branding', '/marketing/branding-services.html'),
]
ECOM = ['Marketplace Services', 'eCommerce Website Creation', 'Portfolio Management', 'Marketing & Promotions']
SOCIALS = [  # existing links from the original footer, preserved as-is (see audit notes)
    ('https://www.facebook.com/leo9studio', '/img/soc1.svg', 'Facebook'), ('https://www.linkedin.com/company/leo9-design/', '/img/soc2.svg', 'LinkedIn'),
    ('https://www.instagram.com/leo9.design/', '/img/soc3.svg', 'Instagram'), ('https://www.dribbble.com/Leo9', '/img/soc4.svg', 'Dribbble'),
    ('https://x.com/leo9_design', '/img/soc5.svg', 'X'),
]
ARROW = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="square" aria-hidden="true"><path d="M7 17 17 7M8 7h9v9"/></svg>'
ARROW_R = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="square" aria-hidden="true"><path d="M4 12h16M14 6l6 6-6 6"/></svg>'
ARROW_L = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="square" aria-hidden="true"><path d="M20 12H4M10 6l-6 6 6 6"/></svg>'

esc = html.escape


def head(path, title, desc, keywords='', ld=None, og_type='website', home=False):
    url = SITE + ('/' if path == '/index.html' else path)
    ld_blocks = ''.join(f'<script type="application/ld+json">{j}</script>' for j in (ld or []))
    return f'''<!DOCTYPE html>
<html lang="en" class="no-js" data-theme="dark">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
{f'<meta name="keywords" content="{esc(keywords)}">' if keywords else ''}
<link rel="canonical" href="{esc(url)}">
<meta name="theme-color" content="#09090b">
<meta property="og:type" content="{og_type}"><meta property="og:site_name" content="Now Level Up">
<meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}"><meta property="og:url" content="{esc(url)}">
<meta property="og:image" content="{SITE}/android-chrome-192x192.png">
<meta name="twitter:card" content="summary"><meta name="twitter:title" content="{esc(title)}"><meta name="twitter:description" content="{esc(desc)}">
<link rel="icon" type="image/svg+xml" href="/now-level-up.svg">
<link rel="icon" type="image/png" sizes="32x32" href="/fevicon-logo.png"><link rel="icon" type="image/png" sizes="16x16" href="/fevicon-logo.png">
<link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png"><link rel="manifest" href="/site.webmanifest">
<link rel="mask-icon" href="/safari-pinned-tab.svg" color="#ff4433"><link rel="shortcut icon" href="/fevicon-logo">
<link rel="preload" href="/fonts/satoshi/Satoshi-Black.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/fonts/inter/inter-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<script>
(function(d){{var c=d.documentElement;c.className=c.className.replace('no-js','js');
try{{if(matchMedia('(prefers-reduced-motion: reduce)').matches)c.classList.add('rm');if(sessionStorage.getItem('nlu-seen'))c.classList.add('seen')}}catch(e){{}}
setTimeout(function(){{if(!window.__nlu)c.classList.add('js-failed')}},6000)}})(document);
</script>
<link rel="stylesheet" href="/assets/css/nlu.css">
{ld_blocks}
</head>'''


def header():
    des = ''.join(f'<li><a href="{h}">{esc(t)}</a></li>' for t, h in DESIGN)
    mkt = ''.join(f'<li><a href="{h}">{esc(t)}</a></li>' for t, h in MARKETING)
    eco = ''.join(f'<li><a href="/ecommerce/">{esc(t)}</a></li>' for t in ECOM)
    m_des = ''.join(f'<a href="{h}">{esc(t)}</a>' for t, h in DESIGN)
    m_mkt = ''.join(f'<a href="{h}">{esc(t)}</a>' for t, h in MARKETING)
    return f'''<a class="skip" href="#main">Skip to content</a>
<header class="hdr" role="banner"><div class="wrap hdr__in" style="max-width:none">
  <a class="logo" href="/" aria-label="Now Level Up — home"><img src="/assets/img/nlu-mark-96.webp" width="40" height="40" alt=""><span>Now Level Up</span></a>
  <nav aria-label="Primary"><ul class="nav">
    <li><a href="/our-work/">Work</a></li>
    <li><button class="nav__t" type="button" data-mega aria-expanded="false" aria-controls="mega">Services <svg viewBox="0 0 10 10" aria-hidden="true"><path d="M1 3l4 4 4-4" fill="none" stroke="currentColor" stroke-width="1.6"/></svg></button></li>
    <li><a href="/clients.html">Clients</a></li>
    <li><a href="/about-us.html">About</a></li>
    <li><a href="/contact-us.html">Contact</a></li>
  </ul></nav>
  <div style="display:flex;align-items:center;gap:12px">
    <button type="button" class="btn hdr__cta" data-quote data-magnetic><span>Get a Quote</span>{ARROW}</button>
    <button class="burger" type="button" aria-label="Open menu" aria-expanded="false" aria-controls="mnav"><i></i><i></i></button>
  </div>
</div></header>
<div class="mega" id="mega" role="region" aria-label="Services"><div class="mega__in">
  <div class="mega__col"><h3><a href="/design/">Design.</a></h3><p>Handcraft the user experience.</p><ul>{des}</ul></div>
  <div class="mega__col"><h3><a href="/marketing/">Marketing.</a></h3><p>Creative strategies for brands.</p><ul>{mkt}</ul></div>
  <div class="mega__col"><h3><a href="/ecommerce/">E-commerce.</a></h3><p>Launch &amp; grow on marketplaces.</p><ul>{eco}</ul></div>
</div></div>
<div class="mnav" id="mnav" aria-hidden="true" role="dialog" aria-label="Menu">
  <ul class="mnav__list">
    <li class="ml"><span class="mi"><a href="/our-work/">Work</a></span></li>
    <li class="ml"><span class="mi"><button type="button" data-sub aria-expanded="false">Services</button>
      <div class="mnav__sub"><div>
        <h4><a href="/design/">Design</a></h4>{m_des}
        <h4><a href="/marketing/">Marketing</a></h4>{m_mkt}
        <h4><a href="/ecommerce/">E-commerce</a></h4><a href="/ecommerce/">Marketplace &amp; growth</a>
      </div></div></span></li>
    <li class="ml"><span class="mi"><a href="/clients.html">Clients</a></span></li>
    <li class="ml"><span class="mi"><a href="/about-us.html">About</a></span></li>
    <li class="ml"><span class="mi"><a href="/contact-us.html">Contact</a></span></li>
  </ul>
  <div class="mnav__foot">
    <a href="mailto:{EMAIL}">{EMAIL}</a><a href="tel:{PHONE_TEL}">IND: {PHONE_DISPLAY}</a>
    <button type="button" class="btn" data-quote><span>Get a Quote</span>{ARROW}</button>
  </div>
</div>
<div class="pt" aria-hidden="true"><img src="/assets/img/nlu-mark-192.webp" width="64" height="64" alt=""></div>
<div class="cur" aria-hidden="true"><div class="cur__ring"><span></span></div><div class="cur__dot"></div></div>
<div class="noise" aria-hidden="true"></div>'''


def stage(kind='home'):
    return '<div class="stage" aria-hidden="true"></div><div class="stage-fallback" aria-hidden="true"><img src="/assets/img/nlu-mark-192.webp" width="192" height="192" alt=""></div>'


def footer():
    des = ''.join(f'<li><a href="{h}">{esc(t)}</a></li>' for t, h in [('Design', '/design/'), ('Neuromarketing', '/marketing/'), ('Digital Marketing', '/marketing/digital-marketing/'), ('E-commerce', '/ecommerce/')])
    soc = ''.join(f'<a href="{h}" target="_blank" rel="noopener" aria-label="{n}"><img src="{i}" alt="" width="18" height="18" loading="lazy"></a>' for h, i, n in SOCIALS)
    return f'''<footer class="ftr" role="contentinfo">
  <div class="ftr__g">
    <div class="ftr__brand"><a class="logo" href="/"><img src="/assets/img/nlu-mark-96.webp" width="40" height="40" alt=""><span style="display:inline">Now Level Up</span></a>
      <p>Build. Launch. Grow. Level Up.</p><div class="soc">{soc}</div></div>
    <div><h4>Services</h4><ul>{des}</ul></div>
    <div><h4>About</h4><ul><li><a href="/about-us.html">About Us</a></li><li><a href="/clients.html">Clients</a></li></ul></div>
    <div><h4>Quick Links</h4><ul><li><a href="/our-work/">Work</a></li><li><a href="/contact-us.html">Reach Us</a></li><li><a href="/sitemap/">Site Map</a></li></ul></div>
    <div><h4>Contact</h4><address>{ADDRESS[0]}<br>{ADDRESS[1]}<br><a href="mailto:{EMAIL}">{EMAIL}</a><br><a href="tel:{PHONE_TEL}">IND: {PHONE_DISPLAY}</a></address></div>
  </div>
  <div class="ftr__big" aria-hidden="true">Now Level Up</div>
  <div class="ftr__legal"><span>© Now Level Up. All rights reserved 2026</span>
    <ul><li><a href="/privacy-policy/">Privacy Policy</a></li><li><a href="/terms-of-use/">Terms of Use</a></li><li><a href="/refund-policy/">Refund Policy</a></li><li><a href="/copyrights-policy/">Copyrights Policy</a></li></ul></div>
</footer>
<dialog class="qd" aria-label="Request a quote"><div class="qd__shell"><div class="qd__card">
  <button type="button" class="qd__x" aria-label="Close"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M5 5l14 14M19 5L5 19"/></svg></button>
  <div class="qd__prog" aria-hidden="true"><i></i><i></i><i></i><i></i><i></i></div>
  <form novalidate>
    <section class="qd__step"><h2>What services would you like to opt?</h2>
      <div class="opts">{''.join(f'<label class="opt"><input type="checkbox" name="svc" value="{v}"><span>{v}</span></label>' for v in ['UI-UX', 'Branding', 'Development', 'Marketing', 'All Services'])}</div>
      <p class="svc-err" hidden style="color:#ff8d82;margin-top:12px">Please select at least one service.</p>
      <div class="qd__nav"><span></span><button type="button" class="btn" data-next="svc"><span>Continue</span>{ARROW_R}</button></div></section>
    <section class="qd__step"><h2>How do you want to work?</h2>
      <div class="opts">{''.join(f'<label class="opt"><input type="radio" name="work" value="{v}"><span>{v}</span></label>' for v in ['Project', 'Retainer', 'Hourly'])}</div></section>
    <section class="qd__step"><h2>Project description</h2>
      <div class="fld"><label for="qDesc" class="sr-only">Project description</label><textarea id="qDesc" rows="5" placeholder="Tell us a little about what you’re building"></textarea></div>
      <div class="qd__nav"><span></span><button type="button" class="btn" data-next="desc"><span>Continue</span>{ARROW_R}</button></div></section>
    <section class="qd__step"><h2>What is your budget? (in INR)</h2>
      <div class="opts">{''.join(f'<label class="opt"><input type="radio" name="budget" value="{v}"><span>{v}</span></label>' for v in ['₹27,000 - ₹35,000', '₹36,000 - ₹50,000', 'Above ₹55,000'])}</div></section>
    <section class="qd__step"><h2>Hi! Tell us who you are</h2>
      <div class="fld2"><div class="fld" data-req><label for="qName">Hi! I am</label><input id="qName" type="text" autocomplete="name" placeholder="eg. Andy"><span class="err">Please fill out this field</span></div>
      <div class="fld" data-req><label for="qEmail">Reach me at</label><input id="qEmail" type="email" autocomplete="email" placeholder="eg. hello@gmail.com"><span class="err">Please fill a valid email id</span></div></div>
      <div class="fld2"><div class="fld" data-req><label for="qCountry">Country Name</label><input id="qCountry" type="text" list="qCountries" autocomplete="country-name" placeholder="eg. India"><datalist id="qCountries"></datalist><span class="err">Please fill a valid country name</span></div>
      <div class="fld"><label for="qMobile">Mobile No. <span class="cc" style="color:#fff">+91</span></label><input id="qMobile" type="tel" inputmode="tel" autocomplete="tel-national" placeholder="98765 43210"></div></div>
      <div class="qd__nav"><span></span><button type="submit" class="btn"><span>Send</span>{ARROW}</button></div>
      <p class="qd__note">Sending opens WhatsApp with your details pre-filled, as on our previous site.</p><p class="qd__status" role="status" aria-live="polite"></p></section>
    <div class="qd__nav" style="margin-top:8px"><button type="button" class="link-u" data-back style="visibility:hidden">← Back</button></div>
  </form></div></div></dialog>
<script type="module" src="/assets/js/main.js"></script>
</body></html>'''
