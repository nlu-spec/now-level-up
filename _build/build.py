#!/usr/bin/env python3
"""Now Level Up site generator. Reads the ORIGINAL project (source of truth) and writes the redesigned site."""
import os, re, json, html, shutil, sys
from bs4 import BeautifulSoup
import chrome as C
from chrome import esc, ARROW, ARROW_R, ARROW_L, EMAIL, PHONE_TEL, PHONE_DISPLAY, ADDRESS, DESIGN, MARKETING, SITE
import extract as X

SRC = '/home/claude/nlu-src/now-level-up'
OUT = '/home/claude/nlu-redesign'
pages_written = []


def write(path, content):
    """path like '/about-us.html' or '/design/' (-> /design/index.html)"""
    fp = OUT + (path + 'index.html' if path.endswith('/') else path)
    os.makedirs(os.path.dirname(fp), exist_ok=True)
    content = content.replace('info@nowlevelup.com', EMAIL).replace('nowlevelup.com', 'nowlevelup.in')
    open(fp, 'w', encoding='utf8').write(content)
    pages_written.append(path)


def page(path, title, desc, body, *, kind='inner', stage=True, keywords='', ld=None, pre=False, data_page=None):
    dp = data_page or ('home' if kind == 'home' else 'inner')
    pre_html = ''
    if pre:
        pre_html = '''<div class="pre" role="status" aria-label="Loading"><div class="pre__in"><img class="pre__mark" src="/assets/img/nlu-mark-192.webp" width="84" height="84" alt="">
<div class="pre__word" aria-hidden="true"><span>Now</span> <span>Level</span> <span>Up</span></div><div class="pre__bar"><i></i></div></div><div class="pre__n" aria-hidden="true">00</div></div>'''
    body = brand_fix(body)
    out = C.head(path, title, desc, keywords, ld) + f'\n<body data-page="{dp}">\n{pre_html}{C.header()}\n{C.stage() if stage else ""}\n<main id="main" tabindex="-1">\n{body}\n</main>\n{C.footer()}'
    write(path, out)


def clean(t):
    return X.clean_text(t)


def brand_fix(t):
    return t.replace('Leo9', 'Now Level Up')


# --------------------------------------------------------------------------- data (all from the original site)
TESTIMONIALS = [
    ('Kamlesh Dixit', 'Management Consultant - Deloitte', 'Now Level Up is a reliable, tech savvy and creative group to work with. Their creative insights, combined with superb technical capabilities make them a great team. I would recommend Now Level Up team without hesitation.', 'kamlesh-dixit.jpg'),
    ('Amit Singh', 'C.E.O. - Investica', "Now Level Up is one of the few Design agencies that understand the financial services industry's inner workings. They're an incredible agency that “knows it”. The team Now Level Up is killing it and bringing UI/UX Designs to the forefront of a whole industry's digital transformation.", 'amit-singh.jpg'),
    ('Robb Fahrion', 'C.E.O. - FVG', 'Team Now Level Up works tirelessly to get deliverables to meet all client needs. Their organization should be trusted because they’ve continued to deliver quality over and over again.', 'client-rob.jpg'),
    ('Kapil Pershad', 'C.T.O. - Payzli', 'I think the most impressive thing is their value proposition. The entire team is quite talented and are able to bring a very level of UX and UI design to the project at very fair pricing.', 'client-kapil.jpg'),
    ('Tanay Chotani', 'C.E.O. - Travelxp.com', 'Some of the biggest advantages Now Level Up has is that design is at the core of their thinking and company.', 'client-tanay.jpg'),
    ('Ryan Denman', 'Co-Founder - Homsby', 'They delivered to us exactly what we were looking for. Now Level Up was one of the few one stop shops that was able to provide us with an end to end solution and could deliver the results we were expecting.', 'ryan-denman.jpg'),
    ('Yevgen Sokolnikov', 'C.E.O. - boodmo.com', "Thanks to Now Level Up's work, the website's long checkout time has been cut down to one minute helping the client increase its business.", 'yevgen-sokolnikov.webp'),
    ('Pradeep Kumaar', 'C.E.O. - StanVentures', 'The way they think from a user’s point of view is impressive. Great designers and will take your project as their own company project to deliver best Designs from Day One!', 'pradeep-kumaar.webp'),
]
CDN = 'https://leo9design.blr1.cdn.digitaloceanspaces.com/img/'

INDUSTRIES = ['Foodtech', 'Fintech', 'Healthtech', 'Ai Bots', 'Traveltech', 'ECom', 'Realtech', 'Edtech']

DESIGN_STEPS = [  # design.html "How we do it" — verbatim
    ('Empathise', 'We strive to be a UI UX agency that decode emotions, anticipates behaviours, and map journeys before a single line is drawn.'),
    ('Define', 'We blend behavioural insights with structured logic, ensuring that functions, workflows, and interactions feel intuitive and conversion-driven'),
    ('Ideation', 'Our UI UX design firm integrates neuromarketing principles with strategy, shaping roadmaps that don’t just align with business goals—but influence decisions.'),
    ('Prototype', 'We don’t sketch possibilities, we build them considering every prototype to be a conversation starter, a glimpse into how users will interact, and connect.'),
    ('Testing', 'As a UI and UX company that focuses on behavioural and cognitive assessments, we understand the importance of stress-testing; refining usability until it’s effortless.'),
]
MKT_STEPS = [  # marketing.html 5-step branding process — verbatim
    ('Research', 'At Now Level Up, we develop future-proof brands with meticulous research to define a business problem by assessing existing marketing collaterals.'),
    ('Positioning', 'With brands, we work to co-create the brand’s purpose, vision, platform, architecture, and brand message matrix by blending human behavioural patterns with data science.'),
    ('Creative', 'Right from creating top-notch visual to verbal identity to guidelines, from brand assets to brand sprints, we help our clients deliver value-driven brand positioning outcomes.'),
    ('Marketing', 'We create future-proof brand touchpoints and ensure seamless interaction between the brand and its users powered by security and performance.'),
    ('Management', 'We unlock scalable and accessible solutions for effortless customer interactions to help brands manage their customers’ pain points by identifying the customer experience gaps and bringing the brand closer to customers.'),
]
ECOM_STEPS = [  # ecommerce.html "How we work" — verbatim
    ('Discover', 'We audit your catalog, channels, and competition to map the fastest path to scale.'),
    ('Design', 'Storefronts, listings, and creative built with a conversion-first philosophy.'),
    ('Deploy', 'Launch across marketplaces and D2C with automation, tracking and QA in place.'),
    ('Dominate', 'Weekly growth pods, portfolio rebalancing and always-on marketing to compound results.'),
]

WORK_TONES = [('#2b1210', '#0d0d10'), ('#12142e', '#0b0b10'), ('#0f2420', '#0a0d0c'), ('#2a2010', '#0d0c0a'), ('#241230', '#0c0a0f'), ('#10222e', '#0a0c0f'), ('#2e1420', '#0f0a0c'), ('#16200f', '#0b0d0a'), ('#1f1f26', '#0b0b0d'), ('#2a150f', '#0c0b0a'), ('#101a2b', '#090a0d')]


def case_meta():
    d = json.load(open('/home/claude/nlu-build/work_data.json'))
    names = {'alphabee': 'Alphabee', 'bmw': 'BMW', 'hunger-pack': 'Hunger Pack', 'nirmal-bang': 'Nirmal Bang', 'payzli': 'Payzli', 'reckrut': 'Reckrut', 'rigi': 'Rigi', 'travel-xp': 'Travel XP'}
    short = {
        'alphabee': 'Insights to shortlist fundamentally strong stocks and invest for long-term wealth creation.',
        'bmw': 'BMW Connect makes your on-the-go lifestyle effortless.',
        'hunger-pack': 'We spiked downloads by building a super immersive startup brand.',
        'nirmal-bang': 'Engineered Investment Experience.',
        'payzli': 'Payment processing for the beauty and wellness industry.',
        'reckrut': 'Hiring & staffing solutions from Joule Consulting Pvt. Ltd.',
        'rigi': 'A user-friendly interface and seamless functionality for Rigi’s website.',
        'travel-xp': 'Customized Holiday Booking Experience.',
    }
    tags = {'alphabee': ['UI UX', 'Web', 'Mobile'], 'bmw': ['UI UX', 'Mobile'], 'hunger-pack': ['UI UX', 'Web', 'Mobile', 'Branding'], 'nirmal-bang': ['UI UX', 'Mobile', 'Branding'],
            'payzli': ['UI UX', 'Web', 'Development'], 'reckrut': ['UI UX', 'Web', 'Branding'], 'rigi': ['UI UX', 'Web', 'Mobile'], 'travel-xp': ['UI UX', 'Web', 'Mobile', 'Branding']}
    out = []
    for slug in ['alphabee', 'bmw', 'hunger-pack', 'nirmal-bang', 'payzli', 'reckrut', 'rigi', 'travel-xp']:
        out.append(dict(slug=slug, name=names[slug], desc=short[slug], tags=tags[slug], href=f'/our-work/{slug}.html', img=d[slug]['first'][0] if d[slug]['first'] else None, full=d[slug]['desc']))
    return out


CASES = case_meta()
HOME_WORK = [
    dict(name='Gangsta', desc="Men's Clothing brand", tags=['UI/UX', 'Website Development'], href='/our-work/', img='/img/work/gangsta-homescreen.png', contain=True),
    dict(name='Lyychee', desc='Jewellery Brand', tags=['UI/UX', 'Website Development'], href='/our-work/', img='/img/work/lyychee-homescreen.png', contain=True),
    dict(name='Galacon', desc='Infrastructure development brand', tags=['UI/UX', 'Website Development'], href='/our-work/', img='/img/work/galacon-homescreen.png', contain=True),
] + CASES


def work_card(i, w, lazy=True):
    c1, c2 = WORK_TONES[i % len(WORK_TONES)]
    img = ''
    if w.get('img'):
        cls = ' class="is-contain"' if w.get('contain') else ''
        img = f'<img{cls} src="{esc(w["img"])}" alt="{esc(w["name"])} project preview" loading="lazy" decoding="async" onerror="this.remove()">'
    tags = ''.join(f'<li>{esc(t)}</li>' for t in w['tags'])
    return f'''<a class="wc" href="{w['href']}" data-cursor="View" aria-label="{esc(w['name'])} — {esc(w['desc'])}">
  <div class="wc__img" data-n="{i + 1:02d}" style="--c1:{c1};--c2:{c2}"><div class="wc__bg"></div><div class="wc__logo" aria-hidden="true">{esc(w['name'])}</div>{img}</div>
  <div class="wc__meta"><div><h3>{esc(w['name'])}</h3><p>{esc(w['desc'])}</p></div><ul class="wc__tags">{tags}</ul></div></a>'''


# --------------------------------------------------------------------------- HOME
def faq_groups():
    s = BeautifulSoup(open(f'{SRC}/index.html', encoding='utf8').read(), 'html.parser')
    tabs = [t.get_text(strip=True) for t in s.select('.faq-tab')]
    groups = []
    for t, c in zip(tabs, s.select('.faq-tab-content')):
        qa = []
        for b in c.select('.blog-cl'):
            q = clean(b.select_one('h3').get_text()); a = clean(b.select_one('.bl-cont').get_text(' '))
            # project-count claim conflicts across the source site -> not repeated here (see audit notes)
            a = a.replace(' With 170+ projects delivered, our work spans', ' Our work spans').replace(', backed by a proven track record of 170+ projects delivered', ', backed by a proven track record')
            a = a.replace('backed by a proven track record of 170+ projects delivered.', 'backed by a proven track record.')
            qa.append((q, a))
        groups.append((t, qa))
    return groups


def build_home():
    cards = ''.join(work_card(i, w) for i, w in enumerate(HOME_WORK))
    end = f'<div class="wc wc--end"><p class="eyebrow">More</p><h3 class="display">We have more awesome work to show</h3><a class="btn" href="/our-work/"><span>All work</span>{ARROW}</a></div>'
    ind = ''.join(f'<span>{esc(t)}</span>' for t in INDUSTRIES * 2)
    tst = ''
    for n, d, q, img in TESTIMONIALS:
        ini = ''.join(w[0] for w in n.split()[:2])
        tst += f'<article class="tq"><blockquote>{esc(q)}</blockquote><footer><div class="av"><span aria-hidden="true">{ini}</span><img src="{CDN}{img}" alt="{esc(n)}" loading="lazy" decoding="async" onerror="this.remove()"></div><div><div class="nm">{esc(n)}</div><div class="ds">{esc(d)}</div></div></footer></article>'
    steps = {}
    for key, data in (('Design', DESIGN_STEPS), ('Marketing', MKT_STEPS), ('E-commerce', ECOM_STEPS)):
        steps[key] = ''.join(f'<div class="proc__step"><span class="k">{key} · {i + 1:02d}</span><h3 class="display">{esc(t)}</h3><p>{esc(p)}</p></div>' for i, (t, p) in enumerate(data))
    proc_sets = ''.join(f'<div class="proc__set" data-track="{k}"{"" if i == 0 else " hidden"}>{v}</div>' for i, (k, v) in enumerate(steps.items()))
    tabs = ''.join(f'<button type="button" role="tab" aria-selected="{"true" if i == 0 else "false"}">{k}</button>' for i, k in enumerate(steps))
    faq = ''
    for t, qa in faq_groups():
        faq += f'<div class="faqg"><h3 class="eyebrow" style="margin:48px 0 8px">{esc(t)}</h3><div class="faq">' + ''.join(f'<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>' for q, a in qa) + '</div></div>'
    def chip(label, href=None):
        return f'<a class="chip" href="{href}">{esc(label)}</a>' if href else f'<button type="button" class="chip" data-quote>{esc(label)}</button>'
    svc_design = ''.join([chip('UI Design', '/design/ui-design-services.html'), chip('UX Design', '/design/ux-design-services.html'), chip('UX Consultancy', '/design/ux-consultancy.html'), chip('Design System', '/design/website-design-system.html'), chip('Animation', '/design/ux-animation-services.html'), chip('Illustrations', '/design/illustrations-services.html')])
    svc_tech = ''.join(chip(t) for t in ['Web Development', 'Softwares', 'Mobile Apps', 'Web Apps', 'Front-end', 'Back-end'])
    svc_mkt = ''.join([chip('Branding', '/marketing/branding-services.html'), chip('Brand Name'), chip('Brand Guidelines'), chip('Strategy'), chip('Digital Marketing', '/marketing/digital-marketing/'), chip('S.E.O.', '/marketing/seo-services.html')])
    why = [
        ('Design craft meets behaviour science', 'We combine design craft with behavior science and neuromarketing insight, so every screen is built to look good and perform.'),
        ('Design, technology and marketing under one roof', 'Fewer handoffs, faster turnarounds, and a team that’s invested in your product’s success, not just the deliverables.'),
        ('Transparent, dedicated, outcome-led', 'Transparent communication, a dedicated in-house team, and a process built around measurable business outcomes, not just aesthetics.'),
        ('You’re part of the team', 'You’ll review work at every major milestone, from wireframes to final UI, so there are no surprises at handoff.'),
        ('Founder-led delivery', 'Every project is personally guided by founder Sai Chaitanya, ensuring expert strategy, quality execution, and dedicated support from start to finish.'),
    ]
    why_html = ''.join(f'<li><span class="n">{i + 1:02d}</span><div><h3>{esc(t)}</h3><p>{esc(p)}</p></div></li>' for i, (t, p) in enumerate(why))
    body = f'''
<section class="hero" data-pose="hero" aria-label="Introduction">
  <div class="hero__top"><p class="hero__kick" data-in>Consulting, Programming, &amp; Design</p><p class="hero__tag" data-in>We support growth<br>of your business</p></div>
  <div class="hero__h"><h1 class="display" style="visibility:hidden"><span class="row">We turn great</span><span class="row row--o"><span class="outl">ideas</span> into</span><span class="row"><em>working</em> products.</span></h1></div>
  <div class="hero__bot">
    <div><p class="hero__copy" data-in>We are a creative digital agency that blends <strong>strategy, design, and technology</strong> to deliver intelligent brand solutions. We focus on good communication and understanding your business.</p>
      <div class="hero__act" data-in style="margin-top:26px"><button type="button" class="btn" data-quote data-magnetic><span>Get a Quote</span>{ARROW}</button><a class="btn btn--ghost" href="/our-work/"><span>See our work</span></a></div></div>
    <div class="scroll-ind" data-in aria-hidden="true"><span>Scroll</span><i></i></div>
  </div>
</section>

<section class="sec intro sec--clear" data-pose="intro" aria-labelledby="intro-h">
  <div class="wrap"><p class="eyebrow" id="intro-h" style="margin-bottom:34px">Now Level Up</p>
    <p class="intro__t">As a forward-thinking digital agency, we collaborate with brands to design intuitive experiences, leverage technology, and drive meaningful business growth.</p>
    <div class="intro__meta"><span></span><div><p>Now level up is about taking action when it matters most. It’s a shift from waiting to evolving using insight, intention, and smart decisions to create meaningful progress in the present.</p><a class="link-u" style="margin-top:26px" href="/about-us.html">About us</a></div></div></div>
</section>

<section class="svc sec--clear" data-pose="svc" id="services" aria-label="Services">
  <div class="svc__pin">
    <div class="svc__head"><p class="eyebrow">Services</p><p class="svc__count"><b>01</b> / 03</p></div>
    <div class="svc__stage">
      <div class="svc__p"><span class="num">01 — Design</span><h2 class="display"><span>Design</span></h2><p class="svc__desc">Where art enthusiasts &amp; tech freaks connect via innovative ideas.</p><div class="svc__list">{svc_design}</div></div>
      <div class="svc__p"><span class="num">02 — Technology</span><h2 class="display"><span class="o">Tech</span></h2><p class="svc__desc">Web, software and mobile — front-end to back-end.</p><div class="svc__list">{svc_tech}</div></div>
      <div class="svc__p"><span class="num">03 — Marketing</span><h2 class="display"><span>Marketing</span></h2><p class="svc__desc">We deliver creative, strategic and innovative solutions to help brands.</p><div class="svc__list">{svc_mkt}</div></div>
    </div>
    <div class="svc__foot"><div class="svc__bar"><i></i></div><a class="svc__ec link-u" href="/ecommerce/">E-commerce · Launch &amp; grow on marketplaces</a></div>
  </div>
</section>

<section class="work sec--paper" data-pose="void" id="work" aria-label="Featured work">
  <div class="work__pin">
    <div class="work__head"><div><p class="eyebrow" style="margin-bottom:18px">Featured work</p><h2 class="display">Selected<br>work</h2></div><a class="link-u" href="/our-work/">All work</a></div>
    <div class="work__track">{cards}{end}</div>
    <div class="work__prog" aria-hidden="true"><i></i></div>
  </div>
</section>

<section class="ind sec--red" data-pose="void" aria-label="Industries">
  <div class="wrap ind__lab"><p class="eyebrow" style="color:var(--ink)">Industries we work in</p></div>
  <div class="ind__row" aria-hidden="true">{ind}</div><div class="ind__row ind__row--o" aria-hidden="true">{ind}</div>
  <ul class="sr-only">{''.join(f'<li>{esc(t)}</li>' for t in INDUSTRIES)}</ul>
  <div class="wrap" style="margin-top:var(--s4)"><a class="link-u" href="/clients.html">Domains we have worked for</a></div>
</section>

<section class="sec sec--clear" data-pose="why" aria-labelledby="why-h">
  <div class="wrap why__g"><div class="why__sticky"><p class="eyebrow" style="margin-bottom:22px">Why Now Level Up</p><h2 class="display" id="why-h" data-split style="visibility:hidden">Design.<br>Tech.<br><span class="red">Growth.</span></h2></div>
    <ul class="why__list">{why_html}</ul></div>
</section>

<section class="proc sec--clear" data-pose="proc" id="process" aria-label="Process">
  <div class="proc__pin">
    <div><p class="eyebrow" style="margin-bottom:18px">How we work</p><div class="proc__tabs" role="tablist" aria-label="Process">{tabs}</div></div>
    <div class="proc__stage"><div class="proc__big" aria-hidden="true">01</div>{proc_sets}</div>
    <div><div class="proc__lab"><span>Process</span><b>01 / 05</b></div><div class="proc__rail" aria-hidden="true"></div></div>
  </div>
</section>

<section class="fnd sec sec--paper" data-pose="void" aria-labelledby="fnd-h">
  <div class="wrap fnd__g">
    <div class="fnd__port" role="img" aria-label="Sai Chaitanya — founder portrait placeholder"><img class="mark" src="/assets/img/nlu-mark-96.webp" alt="" width="78" height="78"><span class="mono-sc" aria-hidden="true">SC</span></div>
    <div class="fnd__txt"><p class="eyebrow">Meet the founder</p><h2 class="display" id="fnd-h">Sai<br>Chaitanya</h2>
      <p class="q">Sai Chaitanya is the Founder of Now Level Up, a digital marketing brand focused on driving growth through strategy, creativity, and performance-led solutions.</p>
      <p class="s">Every project is personally guided by founder Sai Chaitanya, ensuring expert strategy, quality execution, and dedicated support from start to finish.</p>
      <p class="nm">Sai Chaitanya</p><p class="rl">Founder, Now Level Up</p></div>
  </div>
</section>

<section class="sec tst sec--clear" data-pose="void" aria-labelledby="tst-h">
  <div class="wrap"><div class="tst__head"><div><p class="eyebrow" style="margin-bottom:18px">Testimonials</p><h2 class="display" id="tst-h">What clients<br>say</h2></div>
    <div class="tst__ctl"><button type="button" class="rnd" data-prev aria-label="Previous testimonial">{ARROW_L}</button><button type="button" class="rnd" data-next aria-label="Next testimonial">{ARROW_R}</button></div></div></div>
  <div class="tst__vp" tabindex="0" role="region" aria-roledescription="carousel" aria-label="Client testimonials" style="padding-inline:var(--m)"><div class="tst__trk">{tst}</div></div>
  <div class="wrap"><p class="tst__n" aria-live="polite">01 / 08</p></div>
</section>

<section class="sec sec--clear" data-pose="void" aria-labelledby="faq-h"><div class="wrap" style="max-width:1100px">
  <p class="eyebrow" style="margin-bottom:18px">FAQs</p><h2 class="display h-2" id="faq-h" style="margin-bottom:10px">Good questions</h2>{faq}</div></section>

<section class="cta" data-pose="cta" aria-labelledby="cta-h">
  <div><p class="eyebrow" style="justify-content:center;margin-bottom:30px">Start a project</p>
  <h2 class="display" id="cta-h">Ready to<br><span class="o">level up?</span></h2>
  <p>Let’s create a measurable impact on your business.</p>
  <div class="cta__act"><button type="button" class="btn" data-quote data-magnetic><span>Get a Quote</span>{ARROW}</button><a class="btn btn--ghost" href="/contact-us.html"><span>Let’s talk</span></a></div></div>
</section>'''
    ld = [json.dumps({"@context": "https://schema.org", "@type": "Organization", "name": "Now Level Up", "url": SITE, "logo": SITE + "/android-chrome-192x192.png", "email": EMAIL, "telephone": "+91 97016 02493",
                      "founder": {"@type": "Person", "name": "Sai Chaitanya"},
                      "address": {"@type": "PostalAddress", "streetAddress": "A-201, Legend Residency, Somajiguda", "addressLocality": "Hyderabad", "addressRegion": "Telangana", "postalCode": "500082", "addressCountry": "IN"}})]
    page('/index.html', 'Now Level Up - Best UI UX Design Agency', 'Now Level Up is a creative digital agency that blends strategy, design and technology to deliver intelligent brand solutions — UI UX design, web & app development, branding and digital marketing.', body, kind='home', pre=True, ld=ld)



# --------------------------------------------------------------------------- shared inner-page pieces
def hero(title_html, sub='', crumbs=None, tags=None, short=False):
    cr = ''
    if crumbs:
        cr = '<ol class="crumbs" data-in>' + ''.join(f'<li><a href="{h}">{esc(t)}</a></li>' if h else f'<li aria-current="page">{esc(t)}</li>' for t, h in crumbs) + '</ol>'
    tg = ('<ul class="tags" data-in>' + ''.join(f'<li>{esc(t)}</li>' for t in tags) + '</ul>') if tags else ''
    sb = f'<p class="ph__sub" data-in>{sub}</p>' if sub else ''
    return f'<header class="ph{" ph--short" if short else ""}" data-pose="inner">{cr}<h1 class="display" style="visibility:hidden">{title_html}</h1>{sb}{tg}</header>'


def cta_band(title='Let’s create a measurable impact on your business.'):
    return f'''<section class="sec sec--paper" data-pose="void" style="padding-block:var(--s6)"><div class="wrap" style="display:flex;flex-wrap:wrap;gap:30px;justify-content:space-between;align-items:center">
<h2 class="display h-2" style="max-width:14ch" data-split>{esc(title)}</h2><div style="display:flex;gap:12px;flex-wrap:wrap"><button type="button" class="btn" data-quote><span>Get a Quote</span>{ARROW}</button><a class="btn btn--dark" href="/contact-us.html"><span>Let’s talk</span></a></div></div></section>'''


def blk(h, inner):
    return f'<section class="blk"><h2 data-split style="visibility:hidden">{h}</h2><div class="blk__b">{inner}</div></section>'


def render_section(bs):
    out = []; i = 0; n = len(bs)
    T = lambda k: bs[k][0] if k < n else None
    while i < n:
        b = bs[i]; t = b[0]
        if t == 'lead':
            out.append(f'<p class="lead-in rv">{b[1]}</p>')
        elif t == 'p' and re.fullmatch(r'\d\d', re.sub('<[^>]+>', '', b[1]).strip()) and T(i + 1) == 'h4':
            items = []
            while T(i) == 'p' and re.fullmatch(r'\d\d', re.sub('<[^>]+>', '', bs[i][1]).strip()) and T(i + 1) == 'h4':
                items.append(f'<div class="item rv"><span class="no">{re.sub("<[^>]+>", "", bs[i][1])}</span><h4>{bs[i + 1][1]}</h4></div>'); i += 2
            out.append('<div class="items">' + ''.join(items) + '</div>'); continue
        elif t == 'h3' and T(i + 1) == 'p':
            run = []
            while T(i) == 'h3' and T(i + 1) == 'p':
                run.append((bs[i][1], bs[i + 1][1])); i += 2
            if len(run) >= 2:
                out.append('<div class="faq rv">' + ''.join(f'<details><summary>{q}</summary><p>{a}</p></details>' for q, a in run) + '</div>')
            else:
                out.append(f'<h3 class="lead-in rv">{run[0][0]}</h3><p class="rv">{run[0][1]}</p>')
            continue
        elif t == 'h4' and T(i + 1) == 'p':
            run = []
            while T(i) == 'h4' and T(i + 1) == 'p':
                run.append((bs[i][1], bs[i + 1][1])); i += 2
            out.append('<div class="items">' + ''.join(f'<div class="item rv"><h4>{a}</h4><p>{b2}</p></div>' for a, b2 in run) + '</div>'); continue
        elif t == 'h4' and T(i + 1) == 'h4':
            run = []
            while T(i) == 'h4':
                run.append(bs[i][1]); i += 1
            out.append('<div class="items">' + ''.join(f'<div class="item rv"><span class="no">{k + 1:02d}</span><h4>{a}</h4></div>' for k, a in enumerate(run)) + '</div>'); continue
        elif t == 'stat':
            st = []
            while T(i) == 'stat':
                lab = ''
                if T(i + 1) == 'p': lab = bs[i + 1][1]; step = 2
                else: step = 1
                st.append(f'<div class="stat"><b><span data-count="{bs[i][1] or 0}">0</span>{esc(bs[i][2])}</b><span>{lab}</span></div>'); i += step
            out.append('<div class="stats">' + ''.join(st) + '</div>'); continue
        elif t == 'img':
            g = []
            while T(i) == 'img':
                g.append(f'<figure class="rv"><img src="{esc(bs[i][1])}" alt="{esc(bs[i][2])}" loading="lazy" decoding="async" onerror="this.closest(\'figure\').remove()"></figure>'); i += 1
            out.append('<div class="gal gal--2">' + ''.join(g) + '</div>'); continue
        elif t == 'p':
            out.append(f'<p class="rv">{b[1]}</p>')
        elif t in ('h4', 'h5', 'h6', 'h3', 'h2'):
            out.append(f'<p class="lead-in rv">{b[1]}</p>')
        elif t == 'ul':
            out.append('<ul class="rv">' + ''.join(f'<li>{x}</li>' for x in b[1]) + '</ul>')
        elif t == 'links':
            out.append('<div class="tags rv" style="margin-top:0">' + ''.join(f'<li><a class="chip" href="{h}" style="text-decoration:none">{esc(tx)}</a></li>' for h, tx in b[1] if h) + '</div>')
        i += 1
    return ''.join(out)


def sections_from(bs):
    """split block list into (heading_html, blocks) sections by h2"""
    secs = []; cur = [None, []]
    for b in bs:
        if b[0] == 'h2':
            if cur[0] is not None or cur[1]: secs.append(cur)
            cur = [b[1], []]
        else:
            cur[1].append(b)
    secs.append(cur)
    return secs


def generic_page(rel, out_path, crumbs, tag_name='Services'):
    meta, bs = X.extract(rel)
    bs = [b for b in bs if not (b[0] == 'links' and any(t == 'Home' for _, t in b[1]))]
    ti = next((k for k, b in enumerate(bs) if b[0] in ('h1', 'h6')), None)
    title = re.sub('<[^>]+>', '', bs[ti][1]) if ti is not None else meta['title'].split('|')[0].strip()
    rest = bs[:ti] + bs[ti + 1:] if ti is not None else bs
    sub = ''
    if rest and rest[0][0] in ('h2', 'h4', 'h5', 'h6', 'lead') and len(rest) > 1 and rest[1][0] not in ('p', 'ul'):
        sub = rest[0][1]; rest = rest[1:]
    secs = sections_from(rest)
    body = hero(esc(title), sub, crumbs + [(title, None)])
    for h, b in secs:
        inner = render_section(b)
        if h is None:
            if inner: body += f'<div class="wrap"><div class="blk" style="grid-template-columns:1fr"><div class="blk__b">{inner}</div></div></div>'
        else:
            body += f'<div class="wrap">{blk(h, inner)}</div>'
    body = body.replace('<div class="wrap"><section', '<div class="wrap"><section')
    body = f'<div class="sec--ink" style="position:relative;z-index:1">{body}</div>'.replace('<header class="ph"', '<header class="ph"')
    body += cta_band()
    ld = [brand_fix(j).replace('Now Level Up.com', 'nowlevelup.com') for j in meta['ld']]
    desc = brand_fix(meta['description']) or title
    page(out_path, brand_fix(meta['title']).replace('Leo9', 'Now Level Up'), desc, body, ld=ld, keywords=meta['keywords'])


def wrap_inner(h, rest):
    return f'<div class="sec--ink" style="position:relative;z-index:1">{h}<div class="wrap">{rest}</div></div>'


# --------------------------------------------------------------------------- pages
def build_about():
    body = hero('We are born to<br><span class="o">Design Experience.</span>', 'Now level up is about taking action when it matters most. It’s a shift from waiting to evolving using insight, intention, and smart decisions to create meaningful progress in the present.', [('Home', '/'), ('About Us', None)])
    vmv = ''.join(f'<div class="item rv" style="padding:34px"><span class="no">{n}</span><h3 style="font-size:clamp(2rem,4vw,3.6rem);margin-bottom:16px">{t}</h3><p style="font-size:1.1rem">{p}</p></div>' for n, t, p in [('01', 'Vision', 'To be a trusted global leader in digital growth and marketing innovation.'), ('02', 'Mission', 'To enhance and elevate human interaction'), ('03', 'Values', 'To pursue excellence through dedicated teamwork')])
    inner = blk('About Us', '<p class="lead-in rv">Now level up is about choosing progress in the present moment.</p><p class="rv">It represents a mindset of acting with purpose, embracing change, and elevating performance when it matters most. Rather than waiting for the perfect time, it focuses on making smarter decisions today to create meaningful, measurable growth for what comes next.</p>')
    inner += blk('Vision · Mission · Values', f'<div class="items" style="grid-template-columns:1fr">{vmv}</div>')
    body = wrap_inner(body, inner)
    body += '''<section class="sec sec--paper" data-pose="void"><div class="wrap fnd__g"><div class="fnd__port" role="img" aria-label="Sai Chaitanya portrait placeholder"><img class="mark" src="/assets/img/nlu-mark-96.webp" alt="" width="78" height="78"><span class="mono-sc" aria-hidden="true">SC</span></div>
<div class="fnd__txt"><p class="eyebrow">Founder</p><h2 class="display">Sai<br>Chaitanya</h2><p class="q">Sai Chaitanya is the Founder of Now Level Up, a digital marketing brand focused on driving growth through strategy, creativity, and performance-led solutions.</p><p class="nm">Sai Chaitanya</p><p class="rl">Founder, Now Level Up</p></div></div></section>'''
    body += cta_band()
    page('/about-us.html', 'Branding, Tech & Digital Marketing company | About Us', 'We specialize in designing the identity, product strategy, branding, user experience design, user interface design, technology development, digital marketing.', body)


def build_hub_design():
    cards = ''.join(f'<a class="sv rv" href="{h}"><span class="no">{i + 1:02d}</span><h3>{esc(t)}</h3><span class="ar">{ARROW}</span></a>' for i, (t, h) in enumerate(DESIGN))
    steps = ''.join(f'<div class="item rv"><span class="no">{i + 1:02d}</span><h4>{esc(t)}</h4><p>{esc(p)}</p></div>' for i, (t, p) in enumerate(DESIGN_STEPS)).replace('Define</h4>', 'Define (the Problem)</h4>')
    tools = ''.join(f'<li><img src="https://leo9studio.com/img/{n}_design_studio_in_mumbai_leo9_studio.svg" alt="" loading="lazy" onerror="this.closest(\'li\').remove()"></li>' for n in ['adobe', 'photoshop', 'illustrator', 'tool', 'tool2', 'tool3'])
    h = hero('We deliver art inspired <span class="o">by science.</span>', 'Acing user psychology makes us the best UI UX design agency.', [('Home', '/'), ('Services', None), ('Design', None)])
    inner = blk('What UI/UX design services do we offer?', '<p class="lead-in rv">At the crossroads of human behaviour, neuromarketing, and data-driven design we craft what we call the ‘blended experience’ - where logic meets intuition, and design becomes second nature.</p><p class="rv">UI UX design services that go beyond shaping interfaces; we turn simple thoughts into immersive, behaviour-driven digital visions.</p>')
    inner += f'<section class="blk" style="grid-template-columns:1fr"><div class="card-grid">{cards}</div></section>'
    inner += blk('How we do it?', '<p class="lead-in rv">Every pixel, we design with intent.</p><div class="items">' + steps + '</div>')
    inner += blk('Tools we use', f'<ul class="tools rv" style="padding:0">{tools}</ul>')
    inner += blk('Featured', f'<a class="item rv" href="/our-work/travel-xp.html" style="display:block;padding:30px"><span class="no">Travelxp</span><h3 style="font-size:2rem">Created great experience for clients looking to book holidays.</h3><p>UX-UI · Web · Mobile · Branding</p></a>')
    inner += blk('Other services', '<a class="item rv" href="/marketing/" style="display:block;padding:30px"><span class="no">Marketing.</span><h3 style="font-size:2rem">Creative strategies for brands.</h3></a>')
    body = wrap_inner(h, inner) + cta_band()
    for p in ('/design.html', '/design/', '/services/design/'):
        page(p, 'UI/UX Design Services | Trusted Design Agency | Now Level Up', 'Now Level Up one of the best UI/UX design services Company. We specialize in UI.UX Designs, UI/UX Research, and UX Consulting. User-centric, conversion-focused.', body)


def build_hub_marketing():
    cards = ''.join(f'<a class="sv rv" href="{h}"><span class="no">{i + 1:02d}</span><h3>{esc(t)}</h3><span class="ar">{ARROW}</span></a>' for i, (t, h) in enumerate(MARKETING))
    steps = ''.join(f'<div class="item rv"><span class="no">{i + 1:02d}</span><h4>{esc(t)}</h4><p>{esc(p)}</p></div>' for i, (t, p) in enumerate(MKT_STEPS))
    tools = ''.join(f'<li><img src="/img/{n}" alt="" loading="lazy"></li>' for n in ['fb_brand_identity_designers_leo9_studio.svg', 'twitter_brand_identity_designers_leo9_studio.svg', 'insta_brand_identity_designers_leo9_studio.svg', 'adsense_brand_identity_designers_leo9_studio.png', 'linkedin_brand_identity_designers_leo9_studio.svg', 'tool_brand_identity_designers_leo9_studio.svg'])
    h = hero('We design <span class="o">perceptions</span> for the brands.', 'We develop sustainable strategies for the best ‘customer experience’.', [('Home', '/'), ('Services', None), ('Neuromarketing', None)])
    inner = blk('What do we serve?', '<p class="lead-in rv">Designing brand perceptions with neuromarketing and behavioral science to enhance customer experiences.</p><p class="rv">End-to-end neuromarketing services and branding strategies of the digital world.</p>')
    inner += f'<section class="blk" style="grid-template-columns:1fr"><div class="card-grid">{cards}</div></section>'
    inner += blk('How we do it?', '<p class="lead-in rv">Our unique 5-step branding process to build a future-proof brand.</p><p class="rv">As a creative branding and digital marketing agency, we are often asked how to create a future-proof brand. There is no single proven formula. However, at Now Level Up, we adopt a crystal clear plan to build future-proof brands by following a unique 5-Step Branding Process.</p><div class="items">' + steps + '</div>')
    inner += blk('Tools we use', f'<ul class="tools rv" style="padding:0">{tools}</ul>')
    inner += blk('Featured', '<a class="item rv" href="/our-work/hunger-pack.html" style="display:block;padding:30px"><span class="no">Hunger Packs</span><h3 style="font-size:2rem">We spiked downloads by building a super immersive startup brand.</h3><p>UX-UI · Web · Mobile · Branding</p></a>')
    inner += blk('Other services', '<a class="item rv" href="/design/" style="display:block;padding:30px"><span class="no">Design.</span><h3 style="font-size:2rem">Handcraft the user experience.</h3></a>')
    body = wrap_inner(h, inner) + cta_band()
    for p in ('/marketing.html', '/marketing/'):
        page(p, 'We use Neuromarketing to Grow Your Business | Now Level Up', 'Now Level Up uses strategic online marketing for your brand to reach the right audience. We get your brand recognition that the brand deserves. Reach us today', body)


ECOM_SERVICES = [
    ('Marketplace Services', 'End-to-end onboarding, cataloging, listing optimization and account management on India\'s largest marketplaces so your brand ships from day one.', ['Seller account setup and approvals', 'Catalog creation and listing optimization', 'Ads and account management', 'Returns and logistics support', 'Monthly performance reporting']),
    ('eCommerce Website Creation', 'Conversion-first storefronts built on the platform that fits your catalog, with fast pages, clean checkout and SEO-ready structure.', ['Shopify and WooCommerce builds', 'Custom storefront development', 'Payment and shipping integration', 'Speed and SEO optimization', 'Analytics and tracking setup']),
    ('Portfolio Management', 'We treat your catalog like a portfolio measuring, optimizing and re-allocating spend to the products and channels that deliver real ROI.', ['SKU-level P&L dashboards', 'Inventory forecasting & replenishment', 'Channel-mix optimization', 'Weekly business reviews with growth pods', 'Cross-marketplace performance reporting']),
    ('Marketing & Promotions', 'Always-on performance marketing and creator partnerships that compound visibility across marketplaces and your own store.', ['Meta and Google ad campaigns', 'Influencer and creator partnerships', 'Marketplace promotions and deals', 'SEO and content for product pages', 'Retention and CRM journeys']),
]
PLATFORMS = ['Amazon Seller Services', 'Myntra Onboarding', 'Nykaa Onboarding', 'Ajio Onboarding', 'Pet Marketplaces', 'Tata Cliq Luxury Onboarding', 'Tira Beauty Onboarding', 'Pernia’s Pop-Up Shop Onboarding', 'Smytten Onboarding']


def build_ecom():
    h = hero('Build. Launch. Grow. <span class="o">Level Up.</span>', 'We help businesses build, launch, and grow their e-commerce presence with the right strategy, technology, and creative solutions. From marketplace onboarding and product listings to brand growth and performance optimization, we handle every stage of your digital commerce journey.', [('Home', '/'), ('Services', None), ('E-commerce', None)])
    svc = ''
    for i, (t, d, bl) in enumerate(ECOM_SERVICES):
        svc += blk(esc(t), f'<p class="eyebrow rv">Service · {i + 1:02d}</p><p class="lead-in rv">{esc(d)}</p><ul class="rv">' + ''.join(f'<li>{esc(x)}</li>' for x in bl) + '</ul><div class="rv"><button type="button" class="btn btn--ghost" data-quote><span>Talk to a strategist</span></button></div>')
    steps = ''.join(f'<div class="item rv"><span class="no">{i + 1:02d}</span><h4>{esc(t)}</h4><p>{esc(p)}</p></div>' for i, (t, p) in enumerate(ECOM_STEPS))
    why = [('Expert Team', 'Dedicated marketplace specialists with years of experience'), ('Growth Focus', 'Maximizing Reach Through Intelligent Digital Strategies'), ('Full Support', 'End-to-end management from listing to logistics')]
    whyh = ''.join(f'<div class="item rv"><span class="no">{i + 1:02d}</span><h4>{t}</h4><p>{p}</p></div>' for i, (t, p) in enumerate(why))
    plat = '<div class="tags rv" style="margin-top:0">' + ''.join(f'<li>{esc(t)}</li>' for t in PLATFORMS) + '</div><p class="rv">Marketplace onboarding by platform &amp; city — Pan India, Andhra Pradesh, Telangana. Local expertise for faster approvals.</p>'
    inner = svc + blk('Why choose Now Level Up?', f'<div class="items">{whyh}</div>')
    inner += blk('Mission &amp; goals', '<p class="lead-in rv">Now Level Up’s mission is to empower businesses with innovative eCommerce solutions that drive sustainable growth, stronger brands, and exceptional digital experiences.</p>')
    inner += blk('Our approach', f'<div class="items">{steps}</div>') + blk('Premium marketplaces', plat)
    inner += blk('Get started', f'<div class="ci"><div><h3>Call us</h3><a href="tel:{PHONE_TEL}">{PHONE_DISPLAY}</a></div><div><h3>Email us</h3><a href="mailto:{EMAIL}">{EMAIL}</a></div><div><h3>Our office</h3><address>Hyderabad</address></div></div>')
    body = wrap_inner(h, inner) + cta_band('Let’s drive measurable growth for your business.')
    for p in ('/ecommerce.html', '/ecommerce/'):
        page(p, 'E-Commerce & Marketplace Onboarding Services | Now Level Up', 'We help businesses build, launch, and grow their e-commerce presence with the right strategy, technology, and creative solutions — marketplace onboarding, storefronts, portfolio management and promotions.', body)


def build_work():
    cards = ''
    local = [('Tranquil farm Stays', 'img/work/work-page-img-1.png'), ('Himanshu Beads', 'img/work/work-page-img-2.png'), ('Ritu Fashions', 'img/work/work-page-img-3.png'), ('Nirbhandham', 'img/work/work-page-img-4.png'), ('Gangsta', 'img/work/work-page-img-5.png'), ('Palettes', 'img/work/work-page-img-6.png')]
    existing = {f for f in os.listdir(SRC + '/img/work')}
    items = []
    for i, c in enumerate(CASES):
        items.append(dict(name=c['name'], desc=c['desc'], tags=c['tags'], href=c['href'], img=c['img']))
    for n, p in local:
        fn = p.split('/')[-1]
        items.append(dict(name=n, desc='Website Design', tags=['UX-UI', 'Web', 'Mobile', 'Branding'], href='/our-work/', img='/' + p if fn in existing else None, contain=False))
    cards = ''.join(work_card(i, w).replace('class="wc"', 'class="wc rv" style="width:auto"') for i, w in enumerate(items))
    h = hero('Experiences designed <span class="o">for our clients.</span>', 'A selection of the products, brands and platforms we have designed and built.', [('Home', '/'), ('Work', None)], short=True)
    grid = f'<div class="wrap" style="padding-block:var(--s5) var(--s7)"><div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,420px),1fr));gap:clamp(30px,4vw,64px) var(--g)">{cards}</div></div>'
    body = f'<div class="sec--ink" style="position:relative;z-index:1">{h}{grid}</div>' + cta_band('We have more awesome work to show.')
    page('/our-work/', 'Award Winning Work | Best UI-UX Agency Now Level Up', 'Now Level Up is a Design agency and Web Design company. We are full-service digital design firm, offering UX and UI , branding, app development.', body)


def build_cases():
    for k, c in enumerate(CASES):
        meta, bs = X.extract(f'our-work/{c["slug"]}.html')
        bs = [b for b in bs if b[0] not in ('teaser',) and not (b[0] == 'links' and any(t == 'Home' for _, t in b[1])) and not (b[0] == 'h6' and 'more awesome work' in b[1])]
        first_img = next((b for b in bs if b[0] == 'img'), None)
        bi = bs.index(first_img) if first_img else 0
        rest = bs[bi + 1:] if first_img else bs[3:]
        h = hero(esc(c['name']), esc(c['full']), [('Home', '/'), ('Work', '/our-work/'), (c['name'], None)], tags=c['tags'])
        banner = ''
        if first_img:
            banner = f'<div class="wrap"><figure class="rv" style="margin:0 0 var(--s5);border-radius:8px;overflow:hidden;background:var(--graphite)"><img src="{esc(first_img[1])}" alt="{esc(first_img[2])}" loading="eager" decoding="async" style="width:100%" onerror="this.closest(\'figure\').remove()"></figure></div>'
        inner = ''
        for hh, b in sections_from(rest):
            inn = render_section(b)
            if hh is None:
                inner += inn
            else:
                inner += blk(hh, inn)
        nxt = CASES[(k + 1) % len(CASES)]
        nxt_html = f'<a class="nextc sec--paper" href="{nxt["href"]}" data-cursor="Next" data-pose="void" style="display:block;position:relative;z-index:1"><p class="eyebrow">Next project</p><h2 class="display">{esc(nxt["name"])}</h2></a>'
        body = f'<div class="sec--ink" style="position:relative;z-index:1">{h}{banner}<div class="wrap">{inner}</div></div>{nxt_html}'
        ld = [brand_fix(j) for j in meta['ld']]
        page(c['href'], brand_fix(meta['title']), brand_fix(meta['description']) or c['full'][:155], body, ld=ld)


def build_clients():
    cards = ''.join(f'<article class="tq is-on" style="flex:none;min-height:0;opacity:1;transform:none"><blockquote>{esc(q)}</blockquote><footer><div class="av"><span aria-hidden="true">{"".join(w[0] for w in n.split()[:2])}</span><img src="{CDN}{img}" alt="{esc(n)}" loading="lazy" onerror="this.remove()"></div><div><div class="nm">{esc(n)}</div><div class="ds">{esc(d)}</div></div></footer></article>' for n, d, q, img in TESTIMONIALS)
    doms = [('Automobiles', 'auto'), ('Capital', 'capital'), ('Consulting', 'consulting'), ('E-Commerce', 'ecom'), ('Education', 'education'), ('Energy', 'energy'), ('Events', 'events'), ('Food', 'food'), ('Hardware', 'hardware'), ('Healthcare', 'healthcare'), ('Hospitality', 'hospitaslity'), ('Industries', 'industries'), ('Movies', 'movies'), ('Publishing', 'publishing'), ('Real-Estate', 'realestate'), ('SAAS', 'saas'), ('Ship', 'ship'), ('Travel', 'travel')]
    dl = ''.join(f'<li><img src="/img/domain/{f}_domain_ui_design_leo9_studio.svg" alt="" loading="lazy">{esc(n)}</li>' for n, f in doms)
    h = hero('We make happy clients by <span class="o">interconnecting technology</span> with business &amp; art.', '', [('Home', '/'), ('Clients', None)], short=True)
    t = f'<section class="blk"><h2>Testimonials</h2><div class="blk__b" style="max-width:none;grid-template-columns:repeat(auto-fit,minmax(min(100%,420px),1fr));gap:14px">{cards}</div></section>'
    body = wrap_inner(h, t) + f'<section class="sec sec--paper" data-pose="void"><div class="wrap"><p class="eyebrow">Expertise</p><h2 class="display h-2" style="margin:20px 0 40px">Domains we have<br>worked for.</h2><ul class="dom">{dl}</ul></div></section>' + cta_band()
    page('/clients.html', 'Serving Global Clients | Best UI UX Design Agency - Now Level Up', 'We make happy clients by interconnecting technology, branding & user experience for businesses across the world.', body)


def build_contact():
    svc = ''.join(f'<label class="opt"><input type="checkbox" name="service" value="{v}"><span>{v}</span></label>' for v in ['UX-UI', 'Branding'])
    form = f'''<form id="contactForm" class="cform" novalidate>
<div class="fld2"><div class="fld" data-req><label for="cName">Hi! I am</label><input id="cName" type="text" autocomplete="name"><span class="err">Please fill out this field</span></div>
<div class="fld" data-req><label for="cEmail">Reach me at</label><input id="cEmail" type="email" autocomplete="email"><span class="err">Please fill valid email id</span></div></div>
<div class="fld2"><div class="fld" data-req><label for="cCountry">Country</label><input id="cCountry" type="text" list="cCountries" autocomplete="country-name"><datalist id="cCountries"></datalist><span class="err">Please fill valid Country Name</span></div>
<div class="fld" data-req><label for="cMobile">Mobile No. <span class="cc" style="color:#fff">+91</span></label><input id="cMobile" type="tel" inputmode="tel" autocomplete="tel-national"><span class="err">Please fill valid Mobile</span></div></div>
<div class="fld"><label for="cCompany">Company Name</label><input id="cCompany" type="text" autocomplete="organization"></div>
<fieldset class="fld" style="border:0;padding:0;margin:0 0 16px"><legend>I’m interested in</legend><div class="opts">{svc}</div></fieldset>
<div class="fld"><label for="cComments">Comments</label><textarea id="cComments"></textarea></div>
<button type="submit" class="btn"><span>Send</span>{ARROW}</button><p class="qd__note">Sending opens WhatsApp with your message pre-filled (the same route the previous site used for quote requests).</p><p class="qd__status" role="status" aria-live="polite"></p></form>'''
    info = f'<div class="ci"><div><h3>India</h3><address>{ADDRESS[0]}<br>{ADDRESS[1]}</address></div><div><h3>Email</h3><a href="mailto:{EMAIL}">{EMAIL}</a></div><div><h3>Call</h3><a href="tel:{PHONE_TEL}">IND: {PHONE_DISPLAY}</a></div><div><h3>Join the team</h3><a href="tel:{PHONE_TEL}">{PHONE_DISPLAY}</a></div></div>'
    h = hero('Let’s <span class="o">talk!</span>', '', [('Home', '/'), ('Contact', None)], short=True)
    body = wrap_inner(h, f'<div class="contact-g" style="padding-block:var(--s5) var(--s7)"><div>{form}</div>{info}</div>')
    page('/contact-us.html', 'Contact Now Level Up | Branding and UI UX Agency Hyderabad', 'Contact Now Level Up — branding and UI UX agency in Hyderabad. Call +91 97016 02493 or email nowlevelup00@gmail.com.', body)


def build_legal():
    for d, title in (('privacy-policy', 'Privacy Policy'), ('terms-of-use', 'Terms of Use'), ('refund-policy', 'Refund Policy'), ('copyrights-policy', 'Copyrights Policy')):
        s = BeautifulSoup(open(f'{SRC}/{d}/index.html', encoding='utf8').read(), 'html.parser')
        m = s.select_one('.mainContainer') or s.body
        for t in m.find_all(['script', 'style', 'svg', 'form', 'button']): t.decompose()
        for t in m.find_all(True):
            keep = {'href': t.get('href')} if t.name == 'a' and t.get('href') else {}
            t.attrs = keep
        inner = brand_fix(str(m)).replace('<div>', '').replace('</div>', '')
        inner = re.sub(r'^<[^>]+>|</[^>]+>$', '', inner.strip()) if inner.strip().startswith('<main') else inner
        mt = X.head_meta(s)
        h = hero(esc(title), '', [('Home', '/'), (title, None)], short=True)
        body = wrap_inner(h, f'<div class="prose" style="padding-block:var(--s5) var(--s7)">{inner}</div>')
        page(f'/{d}/', brand_fix(mt['title']), brand_fix(mt['description']) or title, body)


def build_generic():
    for f in sorted(os.listdir(SRC + '/design')):
        if f.endswith('.html') and f != 'index.html':
            generic_page(f'design/{f}', f'/design/{f}', [('Home', '/'), ('Design', '/design/')])
    for f in sorted(os.listdir(SRC + '/marketing')):
        if f.endswith('.html') and f != 'index.html':
            generic_page(f'marketing/{f}', f'/marketing/{f}', [('Home', '/'), ('Marketing', '/marketing/')])


def build_sitemaps():
    groups = [('Company', [('Home', '/'), ('About Us', '/about-us.html'), ('Clients', '/clients.html'), ('Work', '/our-work/'), ('Contact Us', '/contact-us.html')]),
              ('Design Services', [('Design', '/design/')] + DESIGN), ('Marketing Services', [('Marketing', '/marketing/'), ('Digital Marketing', '/marketing/digital-marketing/')] + MARKETING),
              ('E-commerce', [('E-commerce', '/ecommerce/')]), ('Case studies', [(c['name'], c['href']) for c in CASES]),
              ('Legal', [('Privacy Policy', '/privacy-policy/'), ('Terms of Use', '/terms-of-use/'), ('Refund Policy', '/refund-policy/'), ('Copyrights Policy', '/copyrights-policy/')])]
    inner = ''.join(blk(g, '<div class="tags rv" style="margin-top:0">' + ''.join(f'<li><a class="chip" href="{h}">{esc(t)}</a></li>' for t, h in L) + '</div>') for g, L in groups)
    h = hero('Site <span class="o">map</span>', '', [('Home', '/'), ('Site Map', None)], short=True)
    page('/sitemap/', 'Best UI UX Designing & Branding Agency | Now Level Up | Site Map', 'Now Level Up is one of the leading UI UX design agency. We specialize in Digital Marketing, Website & App Development using Behavioural science and Neuromarketing.', wrap_inner(h, inner))
    urls = [h for g, L in groups for t, h in L]
    xml = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'<url><loc>{SITE}{u}</loc></url>\n' for u in dict.fromkeys(urls)) + '</urlset>\n'
    open(OUT + '/sitemap.xml', 'w').write(xml)
    r = open(SRC + '/robots.txt').read()
    r = re.sub(r'https?://[^\s]*leo9studio\.com', SITE, r)
    open(OUT + '/robots.txt', 'w').write(r)


if __name__ == '__main__':
    build_home(); build_about(); build_hub_design(); build_hub_marketing(); build_ecom(); build_work(); build_cases(); build_clients(); build_contact(); build_legal(); build_generic(); build_sitemaps()
    print(len(pages_written), 'pages')
