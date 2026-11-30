"""Content extractor: reads original NLU pages and returns an ordered block list.
The original pages are the source of truth - text is carried over verbatim."""
import re, html
from bs4 import BeautifulSoup, NavigableString, Tag

SRC = '/home/claude/nlu-src/now-level-up'
SKIP_CLASSES = ('breadcrumbs', 'serv-back', 'serv-ban-right', 'quote', 'deskHeader', 'deskFooter', 'contactBtn',
                'sectDetRefHeight', 'serv-detail-trigger-pt', 'h-work-pt', 'darkModeComponent')
JUNK_TEXT = {'design a quote', 'design a quote.', '-->', 'home', ''}
HOSTS = ('leo9studio.com', 'leo9design.blr1.cdn.digitaloceanspaces.com')


def clean_text(t):
    t = html.unescape(re.sub(r'\s+', ' ', t)).strip()
    t = t.replace('Now Level Up.com', 'nowlevelup.com')
    return t


import posixpath
CURRENT = ['']
def fix_href(h):
    if not h:
        return None
    h = h.strip()
    if h.startswith(('javascript', '#', 'mailto', 'tel')):
        return h if h.startswith(('mailto', 'tel')) else None
    h = h.replace('https://leo9studio.com', '').replace('https://Now Level Up.com', '').replace('https://nowlevelup.com', '').replace('https://nowlevelup.in', '')
    if not h.startswith(('http', '/')):
        h = posixpath.normpath(posixpath.join('/' + posixpath.dirname(CURRENT[0]), h))
    if h.endswith('/index.html'):
        h = h[:-10]
    if h in ('/blog.html',) or h.startswith('/technology/'):
        return None
    return h


def inline(el):
    """Sanitised inline HTML: keeps strong/em/a/br only."""
    out = []
    for c in el.children:
        if isinstance(c, NavigableString):
            if type(c).__name__ in ('Comment',):
                continue
            raw = str(c)
            core = html.escape(clean_text(raw))
            out.append((' ' if raw[:1].isspace() else '') + core + (' ' if raw[-1:].isspace() else ''))
        elif isinstance(c, Tag):
            n = c.name
            if n in ('strong', 'b'):
                out.append('<strong>' + inline(c) + '</strong>')
            elif n in ('em', 'i'):
                out.append('<em>' + inline(c) + '</em>')
            elif n == 'br':
                out.append('<br>')
            elif n == 'a':
                h = fix_href(c.get('href'))
                inner = inline(c)
                out.append(f'<a href="{html.escape(h)}">{inner}</a>' if h else inner)
            elif n in ('script', 'style', 'svg', 'img'):
                continue
            else:
                out.append(inline(c))
    s = ''.join(out)
    return re.sub(r'\s+', ' ', s).strip()


def skip(el):
    cls = ' '.join(el.get('class', [])) if el.get('class') else ''
    return any(k in cls for k in SKIP_CLASSES)


def walk(node, blocks, imgs=True):
    for c in node.children:
        if not isinstance(c, Tag):
            continue
        if c.name in ('script', 'style', 'svg', 'noscript', 'form', 'header', 'footer', 'nav', 'button', 'input', 'textarea', 'dialog'):
            continue
        if skip(c):
            continue
        cls = ' '.join(c.get('class', []))
        n = c.name
        if re.fullmatch(r'h[1-6]', n):
            t = inline(c)
            txt = clean_text(c.get_text(' '))
            if txt.lower() in JUNK_TEXT:
                continue
            if 'cs-title-two' in cls:
                blocks.append(('lead', t))
            elif 'cs-title-one' in cls:
                blocks.append(('h2', t))
            else:
                # counters: <h4><span class="counter-value" data-count="8">0</span>%</h4>
                cv = c.select_one('.counter-value')
                if cv:
                    suffix = clean_text(c.get_text(' ')).replace(clean_text(cv.get_text()), '', 1).strip()
                    blocks.append(('stat', cv.get('data-count', ''), suffix))
                else:
                    blocks.append((n, t))
        elif n == 'p':
            txt = clean_text(c.get_text(' '))
            if txt.lower() in JUNK_TEXT:
                continue
            # stat label directly after stat
            blocks.append(('p', inline(c)))
        elif n in ('ul', 'ol'):
            lis = [li for li in c.find_all('li', recursive=False)]
            if not lis:
                continue
            if all(li.find('a') and clean_text(li.get_text(' ')) == clean_text(li.find('a').get_text(' ')) for li in lis):
                blocks.append(('links', [(fix_href(li.find('a').get('href')), clean_text(li.get_text(' '))) for li in lis]))
            else:
                items = [inline(li) for li in lis if clean_text(li.get_text(' '))]
                blocks.append(('ul', items))
        elif n == 'img' and imgs:
            src = c.get('data-src') or c.get('src') or ''
            if any(h in src for h in HOSTS) and not src.endswith(('arrow-left.svg', 'quote.svg', 'stars.svg', 'stars-4.svg', 'arrow-right-white.svg', 'down-arrow-1.png')):
                blocks.append(('img', src, c.get('alt', '')))
        elif n == 'a' and not c.find(re.compile('^h[1-6]$')) and not c.find('p'):
            continue
        else:
            # div / section / a wrapper: recurse (cards in anchors are teasers: handled by recursion too)
            if n == 'a' and c.get('href'):
                # teaser card (e.g. "next case study")
                blocks.append(('teaser', fix_href(c.get('href')), clean_text(c.get_text(' '))))
                continue
            if n == 'img':
                src = c.get('data-src') or c.get('src') or ''
                if imgs and any(h in src for h in HOSTS):
                    blocks.append(('img', src, c.get('alt', '')))
                continue
            walk(c, blocks, imgs)
            for im in ([c] if False else []):
                pass


def imgs_in(node):
    out = []
    for im in node.find_all('img'):
        src = im.get('data-src') or im.get('src') or ''
        if any(h in src for h in HOSTS):
            out.append((src, im.get('alt', '')))
    return out


def head_meta(soup):
    g = lambda sel, attr='content': (soup.select_one(sel).get(attr) if soup.select_one(sel) else '')
    title = clean_text(soup.title.get_text()) if soup.title else ''
    desc = g('meta[name=description]')
    kw = g('meta[name=keywords]')
    canon = g('link[rel=canonical]', 'href')
    ld = [s.string for s in soup.find_all('script', type='application/ld+json') if s.string]
    return dict(title=title, description=clean_text(desc), keywords=kw, canonical=canon, ld=ld)


def extract(relpath):
    CURRENT[0] = relpath
    s = open(f'{SRC}/{relpath}', encoding='utf8', errors='ignore').read()
    soup = BeautifulSoup(s, 'html.parser')
    meta = head_meta(soup)
    main = soup.select_one('.mainContainer') or soup.body
    blocks = []
    walk(main, blocks)
    # dedupe consecutive identical blocks
    out = []
    for b in blocks:
        if out and out[-1] == b:
            continue
        out.append(b)
    return meta, out


if __name__ == '__main__':
    import sys
    for p in sys.argv[1:]:
        m, b = extract(p)
        print('#####', p, m['title'], '|', m['description'][:80])
        for x in b:
            print('  ', str(x)[:150])
