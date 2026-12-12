#!/usr/bin/env python3
"""Turn the design-canvas pages (canvas/*.dc.html) into the static, responsive site in site/.

Run:  python3 tools/build.py
"""
import re, json, html, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))

SRC = os.path.join(ROOT, 'canvas')
OUT = os.path.join(ROOT, 'site')
BLOBS = json.load(open(os.path.join(ROOT, 'tools', 'blobnames.json')))

PAGES = {  # canvas file -> (output file, title)
    'Main': ('index.html', 'Adham Zidan · أدهم زيدان'),
    'About': ('about.html', 'About · Adham Zidan'),
    'Discography': ('discography.html', 'Discography · Adham Zidan'),
    'Music': ('music.html', 'Music · Adham Zidan'),
    'Sound': ('sound.html', 'Sound · Adham Zidan'),
    'Radio': ('radio.html', 'Radio · Adham Zidan'),
    'More': ('more.html', 'More · Adham Zidan'),
    'Hire': ('hire.html', 'Hire · Adham Zidan'),
    'Credits': ('credits.html', 'Credits · Adham Zidan'),
}
DESC = 'Adham Zidan (أدهم زيدان): composer, performer and sound sculptor. Cairo | Bern | Berlin.'

def blob(s):
    return re.sub(r'/_blob/([0-9a-f]{32})', lambda m: 'images/' + BLOBS[m.group(1)], s)

def links(s):
    for k, (f, _) in PAGES.items():
        s = s.replace(f'href="{k}.dc.html"', f'href="{f}"')
    return s

def helmet_css(s):
    return re.search(r'<style>(.*?)</style>', s, re.S).group(1)

def body(s):
    a = s.index('</helmet>') + len('</helmet>')
    b = s.index('</x-dc>')
    return s[a:b].strip()

# ---------- page-specific transforms ----------
def mark_photo_sections(s, about=False):
    def fix(m):
        sec = m.group(0)
        cls = 'ph about' if about else 'ph'
        sec = sec.replace('<section style="position:relative;min-height', f'<section class="{cls}" style="position:relative;min-height', 1)
        sec = re.sub(r'<img (src="[^"]*" alt="" style="position:absolute)', r'<img class="ph-img" \1', sec, count=1)
        sec = re.sub(r'<p (style="position:absolute;bottom:16px)', r'<p class="ph-cap" \1', sec, count=1)
        return sec
    return re.sub(r'<section style="position:relative;min-height:[^"]*">.*?</section>', fix, s, flags=re.S)

def header(s):
    s = s.replace('<header class="wrap" style="', '<header class="wrap site-header" style="position:relative;', 1)
    s = s.replace('<nav aria-label="Main" style="display:flex;flex-wrap:wrap;gap:8px 28px">',
                  '<button class="menu-btn" type="button" aria-label="Menu" aria-expanded="false" aria-controls="site-nav"><span></span><span></span><span></span></button>\n'
                  '<nav id="site-nav" class="site-nav" aria-label="Main" style="display:flex;flex-wrap:wrap;gap:8px 28px">', 1)
    # nav links get their look from style.css (.site-nav a), not inline styles
    def navlink(m):
        cur = 'color:#5F8E5C' in m.group(2)
        return f'<a href="{m.group(1)}"' + (' aria-current="page"' if cur else '') + '>'
    nav_a = s.index('<nav id="site-nav"'); nav_b = s.index('</nav>', nav_a)
    nav = re.sub(r'<a href="([A-Za-z]+\.dc\.html)" style="([^"]*)">', navlink, s[nav_a:nav_b])
    s = s[:nav_a] + nav + s[nav_b:]
    return s

def radio(s):
    def embed(src, h, label, extra=''):
        return (f'<iframe class="embed" title="{label}" src="{src}" width="100%" height="{h}" '
                f'style="border:0;display:block;width:100%" loading="lazy" {extra}></iframe>')
    mix = lambda feed: 'https://player-widget.mixcloud.com/widget/iframe/?hide_cover=1&light=0&feed=' + feed.replace('/', '%2F')
    reps = [
        ('Mixcloud player', 'kaleidophone', embed(mix('/AdhamZidan/playlists/kaleidophone/'), 120, 'Kaleidophone on Mixcloud', 'allow="autoplay"')),
        ('Mixcloud player', 'music-from-the-hive', embed(mix('/AdhamZidan/playlists/music-from-the-hive/'), 120, 'Music From The Hive on Mixcloud', 'allow="autoplay"')),
        ('SoundCloud', 'katalog-bltnm', embed('https://w.soundcloud.com/player/?url=https%3A//soundcloud.com/mada-masr/katalog-bltnm-shabjdeed-al-nather-shabmouri03&color=%235f8e5c&auto_play=false&hide_related=true&show_comments=false&show_user=true&show_reposts=false&show_teaser=false',
                                              166, 'Katalog episode 3 on SoundCloud', 'allow="autoplay"')),
        ('Apple Podcasts', 'podcasts.apple.com', embed('https://embed.podcasts.apple.com/tr/podcast/katalog-%D9%83%D8%AA%D8%A7%D9%84%D9%88%D8%AC/id1571743921?theme=dark',
                                                   175, 'Katalog on Apple Podcasts',
                                                   'allow="autoplay *; encrypted-media *; fullscreen *; clipboard-write" sandbox="allow-forms allow-popups allow-same-origin allow-scripts allow-storage-access-by-user-activation allow-top-navigation-by-user-activation"')),
    ]
    for aria, key, rep in reps:
        pat = re.compile(r'<div role="img" aria-label="' + re.escape(aria) + r'[^"]*"[^>]*>(?:(?!</div>).)*' + re.escape(key) + r'(?:(?!</div>).)*</div>', re.S)
        s, n = pat.subn(rep, s, count=1)
        assert n == 1, (aria, key)
    return s

def discography(full):
    data = json.loads(re.search(r'const all = (\[.*?\]);', full, re.S).group(1))
    cards = []
    for x in data:
        t = html.escape(x['title']); ar = html.escape(x['artist']); role = html.escape(x['role'])
        cover = (f'<img src="{blob(x["cover"])}" alt="{t} cover" loading="lazy" style="width:100%;aspect-ratio:1 / 1;object-fit:cover;display:block">'
                 if x.get('hasCover') else
                 f'<div style="width:100%;aspect-ratio:1 / 1;background:{x["tone"]};display:flex;align-items:flex-end;padding:16px;box-sizing:border-box"><span class="disp" style="font-size:22px;line-height:1.05">{t}</span></div>')
        inner = (f'<div class="cv">{cover}<div class="ov"><span>{role}</span></div></div>'
                 f'<span style="font-size:16px;line-height:1.35"><em>{t}</em></span>'
                 f'<span class="mut" style="font-size:15px;line-height:1.35">{ar} · {x["year"]}</span>')
        if x.get('hasLink'):
            cards.append(f'<a class="rec" data-cat="{x["cat"]}" href="{html.escape(x["url"])}" target="_blank" rel="noopener" style="display:flex;flex-direction:column;gap:10px">{inner}</a>')
        else:
            cards.append(f'<div class="rec" data-cat="{x["cat"]}" tabindex="0" style="display:flex;flex-direction:column;gap:10px">{inner}</div>')
    filters = ''.join(f'<button type="button" class="filter{" on" if k=="all" else ""}" data-f="{k}">{lab}</button>'
                      for k, lab in (('all', 'All'), ('music', 'Music'), ('sound', 'Sound')))
    b = body(full)
    b = re.sub(r'<sc-for list="\{\{filters\}\}".*?</sc-for>', filters, b, flags=re.S)
    b = b.replace('{{count}} releases', f'<span class="count">{len(data)}</span> releases')
    b = re.sub(r'<div style="display:grid;grid-template-columns:repeat\(auto-fill,minmax\(200px,1fr\)\);gap:36px 28px">\s*<sc-for list="\{\{items\}\}".*?</sc-for>\s*</div>',
               '<div class="disco-grid" style="display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:36px 28px">\n' + '\n'.join(cards) + '\n</div>',
               b, flags=re.S)
    hint = 'Hover over a cover to see the role, click to listen'
    assert hint in b
    b = b.replace(hint, '<span class="hint-hover">' + hint + '</span><span class="hint-touch">Tap a cover to see the role, tap again to listen</span>', 1)
    assert '{{' not in b, b[b.find('{{')-200:b.find('{{')+100]
    return b

FONTFACE = '''/* Use the Futura Condensed Medium already installed on Apple devices (no font files are shipped) */
@font-face{font-family:'AZ Cond';src:local('Futura Condensed Medium'),local('Futura-CondensedMedium'),local('FuturaPT-CondMedium'),local('Futura PT Cond Medium');font-weight:100 900;font-display:swap}
'''
# ---------- build ----------
css_rules = []
pages_html = {}
for name, (fname, title) in PAGES.items():
    full = open(f'{SRC}/{name}.dc.html').read()
    if name == 'Credits':  # Credits wording always follows the Discography wording
        from sync_credits import sync
        full, _ = sync(full, open(f'{SRC}/Discography.dc.html').read())
    for rule in re.findall(r'[^{}]+\{[^{}]*\}', helmet_css(full)):
        rule = rule.strip()
        if rule not in css_rules: css_rules.append(rule)
    b = discography(full) if name == 'Discography' else body(full)
    b = mark_photo_sections(b, about=(name == 'About'))
    n_ph = [0]
    def lazy(m):
        n_ph[0] += 1
        return m.group(0) if n_ph[0] == 1 else m.group(0).replace('<img class="ph-img" ', '<img class="ph-img" loading="lazy" decoding="async" ', 1)
    b = re.sub(r'<img class="ph-img" ', lazy, b)
    if name != 'Main': b = header(b)
    # language switch: a globe linking to the Arabic version of the same page
    if not name.endswith('-ar'):
        _g = ('<a href="ar/' + PAGES[name][0] + '" lang="ar" class="lang-switch" aria-label="العربية" title="العربية" '
              'style="display:inline-flex;align-items:center;color:#A7A49D;line-height:0"><svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/><path d="M2 12h20"/><path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/></svg></a>')
        if name in ('Main',):
            b = b.replace('<div style="position:relative;min-height:100vh;overflow:hidden">', '<div style="position:relative;min-height:100vh;overflow:hidden">\n<p style="position:absolute;top:20px;right:24px;margin:0;z-index:2">' + _g + '</p>', 1)
        else:
            _i = b.index('<nav id="site-nav"'); _j = b.index('</nav>', _i)
            b = b[:_j] + _g + b[_j:]
        assert 'lang-switch' in b, name
    if name == 'Main':
        b = b.replace('<nav aria-label="Main" style="margin-top:128px;', '<nav class="home-nav" aria-label="Main" style="margin-top:128px;', 1)
        # monogram above the name, phones only, placed so nothing else moves
        b = b.replace('<h1 style="margin:0">', '<img class="home-mono" src="images/monogram.png" alt="" aria-hidden="true"><h1 style="margin:0">', 1)
        assert 'home-mono' in b
        b = b.replace('>About</a>', '>About</a><span class="mbr"></span>', 1)
        b = b.replace('>Sound</a>', '>Sound</a><span class="mbr"></span>', 1)
        # cities line in normal case
        b = b.replace('<p class="disp" style="font-size:20px;letter-spacing:0.16em;color:#A7A49D">CAIRO | BERN | BERLIN</p>',
                      '<p class="disp" style="font-size:20px;letter-spacing:0.04em;color:#A7A49D;text-transform:none">Cairo | Bern | Berlin</p>', 1)
        # tagline in the same Futura Condensed, normal case, as the cities line
        b = b.replace('<p style="margin:0;font-size:20px;letter-spacing:0.02em;color:#D6D2CA">Composer', '<p class="disp" style="font-size:20px;letter-spacing:0.04em;color:#D6D2CA;text-transform:none;line-height:1.3">Composer', 1)
        # name artwork with the Arabic nudged up a hair
        b = b.replace('/_blob/2249bb2cf81330cc8390e9eafc14cc6e', 'images/name-home.png', 1)  # (canvas now uses it already)
        b = b.replace('<div style="flex:1.75 1 0;min-height:96px"></div>', '<div class="home-gap" style="flex:1.75 1 0;min-height:96px"></div>', 1)
        b = b.replace('<p style="margin:0;font-size:16px;display:flex;flex-wrap:wrap;gap:8px 24px;justify-content:center">', '<p class="home-contact" style="margin:0;font-size:16px;display:flex;flex-wrap:wrap;gap:8px 24px;justify-content:center">', 1)
        b = b.replace('☕</a></span>', '☕</a></span><span class="mbr"></span>', 1)
        assert b.count('class="mbr"') == 3 and 'home-gap' in b and 'home-contact' in b
        # use the visible screen height on phones (100vh on Android Chrome includes the hidden address bar)
        b = b.replace("min-height:100vh;", "min-height:100vh;min-height:100svh;")
        assert b.count("100svh") == 2
    if name == 'Radio': b = radio(b)
    b = b.replace('/_blob/fc80a8308ba82d0f6828487b2e8390c0', 'images/name-home.png')  # header uses the home page name artwork
    b = links(blob(b))
    # outbound links open in a new tab
    b = re.sub(r'<a href="(https?://[^"]+)"(?![^>]*target=)', r'<a href="\1" target="_blank" rel="noopener"', b)
    b = b.replace('<div style="background:#1A1D1E;color:#ECE8E1;', '<div class="site" style="background:#1A1D1E;color:#ECE8E1;', 1)
    b = b.replace("'Futura Condensed Medium','Futura','Barlow Condensed'", "'AZ Cond','Futura Condensed Medium','Futura','Barlow Condensed'")
    b = re.sub(r'>([^<]*)<', lambda m: '>' + m.group(1).replace(' · ', ' | ').replace('·', '|') + '<', b)
    b = re.sub(r'(alt|aria-label|title)="([^"]*)"', lambda m: m.group(1) + '="' + m.group(2).replace(' · ', ' | ') + '"', b)
    title = title.replace(' · ', ' | ')
    pages_html[fname] = (title, b)

head_tpl = '''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="https://adhamzidan.com/images/og.jpg">
<meta property="og:type" content="website">
<meta name="theme-color" content="#1A1D1E">
<link rel="icon" type="image/png" href="images/favicon.png">
<link rel="apple-touch-icon" href="images/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="preload" as="style" href="https://fonts.googleapis.com/css2?family=Jost:wght@400;500&family=Barlow+Condensed:wght@500&display=swap" onload="this.onload=null;this.rel='stylesheet'">
<noscript><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Jost:wght@400;500&family=Barlow+Condensed:wght@500&display=swap"></noscript>
<link rel="stylesheet" href="style.css">
</head>
<body>
'''
for fname, (title, b) in pages_html.items():
    with open(f'{OUT}/{fname}', 'w') as f:
        f.write(head_tpl.format(title=html.escape(title), desc=html.escape(DESC)) + b + '\n<script src="site.js"></script>\n</body>\n</html>\n')

base_css = FONTFACE + '\n'.join(css_rules).replace("'Futura Condensed Medium','Futura','Barlow Condensed'", "'AZ Cond','Futura Condensed Medium','Futura','Barlow Condensed'")
open(f'{OUT}/style.css', 'w').write(base_css + '\n' + open(os.path.join(ROOT, 'tools', 'extra.css')).read())
print('built', list(pages_html))

# Cache-busting: point every page at the current versions of style.css and site.js,
# so phones that cached an older copy pick up changes straight away.
import hashlib, glob as _glob
def _v(name):
    return hashlib.md5(open(f'{OUT}/{name}', 'rb').read()).hexdigest()[:8]
_css, _js = _v('style.css'), _v('site.js')
for _p in _glob.glob(f'{OUT}/*.html'):
    _s = open(_p).read()
    _s = re.sub(r'href="style\.css(\?v=\w+)?"', f'href="style.css?v={_css}"', _s)
    _s = re.sub(r'src="site\.js(\?v=\w+)?"', f'src="site.js?v={_js}"', _s)
    open(_p, 'w').write(_s)

# Search engines: a description per page, the page's real address, a sitemap and robots.txt,
# and a short machine-readable profile on the home page. None of this changes how the site looks.
import datetime as _dt
SITE_URL = 'https://adhamzidan.com/'
PAGE_DESC = {
    'index.html': 'Adham Zidan (أدهم زيدان): composer, performer and sound sculptor. Cairo | Bern | Berlin.',
    'about.html': 'About Adham Zidan (أدهم زيدان), composer, producer and sound engineer from Cairo, based in Berlin and working between Cairo, Bern and Berlin.',
    'discography.html': 'Records Adham Zidan has played on, produced, recorded, mixed or mastered, with Maurice Louca, The Invisible Hands, Alvarius B., Nadah El Shazly and others.',
    'music.html': 'Projects with Adham Zidan as composer or performer: How It Ends, Baskot Lel Baltageyya, Another Time Ensemble and The Invisible Hands.',
    'sound.html': 'Adham Zidan as sound engineer: live sound and touring, studio work, and sound for film and theatre.',
    'radio.html': 'Radio shows and podcasts by Adham Zidan: Kaleidophone on Ma3azef, Music From The Hive on stegi.radio, and the Katalog podcast for Mada Masr.',
    'more.html': 'Curation, teaching, acting and voice work by Adham Zidan.',
    'hire.html': 'Hire Adham Zidan for composition, arrangement, production, band work, music selection, curation, teaching, studio and live sound.',
    'credits.html': 'Full credits for Adham Zidan as musician and as engineer.',
}
PROFILE = {
    "@context": "https://schema.org", "@type": "Person",
    "name": "Adham Zidan", "alternateName": "أدهم زيدان", "url": SITE_URL,
    "image": SITE_URL + "images/og.jpg", "email": "mailto:eddie@adhamzidan.com",
    "jobTitle": ["Composer", "Performer", "Sound engineer"],
    "homeLocation": {"@type": "Place", "name": "Berlin"},
    "sameAs": ["https://instagram.com/onehalfgoat", "https://soundcloud.com/adhamzidan",
               "https://www.mixcloud.com/AdhamZidan/", "https://www.discogs.com/artist/4329090-Adham-Zidan"],
}
for _p in _glob.glob(f'{OUT}/*.html'):
    _name = os.path.basename(_p)
    _url = SITE_URL + ('' if _name == 'index.html' else _name)
    _s = open(_p).read()
    _d = html.escape(PAGE_DESC.get(_name, DESC))
    _s = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{_d}">', _s, count=1)
    _s = re.sub(r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{_d}">', _s, count=1)
    _extra = (f'<link rel="canonical" href="{_url}">\n<meta property="og:url" content="{_url}">\n'
              '<meta property="og:site_name" content="Adham Zidan">\n<meta name="twitter:card" content="summary_large_image">\n')
    _ar = SITE_URL + 'ar/' + ('' if _name == 'index.html' else _name)
    _extra += (f'<link rel="alternate" hreflang="en" href="{_url}">\n<link rel="alternate" hreflang="ar" href="{_ar}">\n'
               f'<link rel="alternate" hreflang="x-default" href="{_url}">\n')
    if _name == 'index.html':
        _extra += '<script type="application/ld+json">' + json.dumps(PROFILE, ensure_ascii=False) + '</script>\n'
    _s = _s.replace('<meta name="theme-color"', _extra + '<meta name="theme-color"', 1)
    open(_p, 'w').write(_s)
_today = _dt.date.today().isoformat()
with open(f'{OUT}/sitemap.xml', 'w') as _f:
    _f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n')
    for _name in ['index.html'] + sorted(n for n in PAGE_DESC if n != 'index.html'):
        _f.write(f'  <url><loc>{SITE_URL}{"" if _name == "index.html" else _name}</loc><lastmod>{_today}</lastmod></url>\n')
    for _name in ['index.html'] + sorted(n for n in PAGE_DESC if n != 'index.html'):
        _f.write(f'  <url><loc>{SITE_URL}ar/{"" if _name == "index.html" else _name}</loc><lastmod>{_today}</lastmod></url>\n')
    _f.write('</urlset>\n')
with open(f'{OUT}/robots.txt', 'w') as _f:
    _f.write(open(os.path.join(ROOT, 'tools', 'robots.txt')).read().rstrip() + f'\n\nSitemap: {SITE_URL}sitemap.xml\n')
