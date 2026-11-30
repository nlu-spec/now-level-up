# Now Level Up redesign - audit & hand-off notes

## What changed
Static HTML kept (no React). jQuery/Bootstrap/ScrollMagic/Swiper/Lottie replaced by GSAP + ScrollTrigger + Lenis + SplitType + Three.js
(bundled locally in /assets/js; Three.js loads lazily). One stylesheet: /assets/css/nlu.css. 49 pages generated, all original URLs kept
(/design.html and /design/ etc. both exist). Old css/, js/, content.html, aelp/ and marketing/digital-marketing/ (WordPress export) are untouched/unused.

## Needs your confirmation (conflicts in the source - NOT chosen arbitrarily; no project counts are shown anywhere)
- Project counts: home FAQ/SEO text 170+, Our Work 210, Clients meta 260+, Clients page 400+, E-commerce "1K+ Projects Done".
- E-commerce stats: brands 27+ / 15+ / 100+ / 200+ / 4200+; marketplaces 12+ / 25+ / 30+; 100% success rate, "India's #1" claims. Omitted. Per-platform brand counts (80+/120+/210+/60+/110+) omitted.
- Designations: Kamlesh Dixit "Management Consultant - Deloitte" (home, used) vs "India Head at Deloitte" (clients); Amit Singh "C.E.O. - Investica" vs "CEO Investica".
- Budget options in quote flow: Rs27,000-35,000 / 36,000-50,000 / Above 55,000 (gaps at 35-36k and 50-55k) - preserved as-is.
- Leftover "Leo9": body copy replaced with "Now Level Up"; social links still point to Leo9 handles (facebook/leo9studio, linkedin leo9-design, instagram leo9.design, dribbble Leo9, x leo9_design) - confirm or replace. Local file names like *_leo9_studio.svg are unchanged.
- Domain set to nowlevelup.in (canonical URLs, sitemap.xml, robots.txt, JSON-LD); contact email set to nowlevelup00@gmail.com everywhere (the old info@nowlevelup.com was replaced, including in legal pages). Original meta "Now Level Up.com" fixed.
- Original homepage had no meta description/JSON-LD; added description + Organization JSON-LD from real company details.

## Functional notes
- Contact form + quote popup: the ZIP's contact.js/contactScripts.js were missing, so there is no email backend. Both now validate and open WhatsApp
  (919701602493) pre-filled - the only integration in the source - with honest status text. For email delivery you need a backend/form service.
- Right-click/F12 blocking and zoom-blocking viewport from the old site were NOT carried over.
- Founder has no photo in the project: a typographic "SC" placeholder is used. Drop in a real photo when available.
- Case-study images, testimonial headshots and some tool icons are hotlinked from leo9studio.com / DigitalOcean (not in the ZIP). They could not be loaded
  in my test sandbox; every image has a typographic/initials fallback. Re-host them locally for reliability.
- Gangsta, Lyychee, Galacon have no case-study pages (cards link to /our-work/). Eight case studies exist: Alphabee, BMW, Hunger Pack, Nirmal Bang, Payzli, Reckrut, Rigi, Travel XP.
- Technology service chips on the home page open the quote dialog (no technology pages exist). A /technology/frontend-services.html link in the source pointed to a missing page and was removed.

## Tested (Playwright/Chromium, software WebGL)
All 49 pages at 1440 and 390 px: no JS errors, no horizontal overflow, internal links resolve. Mobile menu, quote dialog, reduced-motion and no-WebGL fallback exercised.
NOT tested: real GPUs/phones/Safari, Lighthouse/Core Web Vitals, 360-1920 intermediate widths beyond the above, live hotlinked images.
