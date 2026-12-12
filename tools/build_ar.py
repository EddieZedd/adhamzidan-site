#!/usr/bin/env python3
"""Build the Arabic site (canvas/ar/*-ar.dc.html) into site/ar/, adhamzidan.com/ar/.

Each Arabic page links to its English version with the globe, and both are marked as
translations of each other for search engines. Run after tools/build.py:  python3 tools/build_ar.py
"""
import os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FOLDER = 'ar'   # adhamzidan.com/ar/

src = open(os.path.join(ROOT, 'tools', 'build.py')).read()
src = src[:src.index('# Cache-busting')]          # the page building part only

def rep(a, b, n=1):
    global src
    assert src.count(a) == n, (a, src.count(a))
    src = src.replace(a, b)

rep("SRC = os.path.join(ROOT, 'canvas')", "SRC = os.path.join(ROOT, 'canvas', 'ar')")
rep("OUT = os.path.join(ROOT, 'site')", f"OUT = os.path.join(ROOT, 'site', '{FOLDER}')\nos.makedirs(OUT, exist_ok=True)")
rep(src[src.index('PAGES = {'):src.index('DESC =')], '''PAGES = {
    'Main-ar': ('index.html', 'أدهم زيدان | Adham Zidan'),
    'About-ar': ('about.html', 'نبذة | أدهم زيدان'),
    'Discography-ar': ('discography.html', 'ألبومات | أدهم زيدان'),
    'Music-ar': ('music.html', 'موسيقى | أدهم زيدان'),
    'Sound-ar': ('sound.html', 'صوت | أدهم زيدان'),
    'Radio-ar': ('radio.html', 'راديو | أدهم زيدان'),
    'More-ar': ('more.html', 'المزيد | أدهم زيدان'),
    'Hire-ar': ('hire.html', 'تعاون | أدهم زيدان'),
    'Credits-ar': ('credits.html', 'قائمة الأعمال | أدهم زيدان'),
}
EN = {'Main': 'index.html', 'About': 'about.html', 'Discography': 'discography.html', 'Music': 'music.html', 'Sound': 'sound.html',
      'Radio': 'radio.html', 'More': 'more.html', 'Hire': 'hire.html', 'Credits': 'credits.html'}
''')
rep("    if name == 'Credits':", "    if False:")
rep("if name == 'Discography' else body(full)", "if name == 'Discography-ar' else body(full)")
rep("    if name != 'Main': b = header(b)", "    b = re.sub(r'href=\"([A-Za-z]+)\\.dc\\.html\" lang=\"en\"', lambda m: f'href=\"../{EN[m.group(1)]}\" lang=\"en\"', b)\n    if name != 'Main-ar': b = header(b)")
rep("    if name == 'Main':", "    if False:")
rep("    if name == 'Radio': b = radio(b)", "    if name == 'Radio-ar': b = radio(b)")
rep("""re.sub(r'<a href="([A-Za-z]+\\.dc\\.html)" style="([^"]*)">', navlink""", """re.sub(r'<a href="([A-Za-z]+-ar\\.dc\\.html)" style="([^"]*)">', navlink""")
# Discography in Arabic
rep("for k, lab in (('all', 'All'), ('music', 'Music'), ('sound', 'Sound')))", "for k, lab in (('all', 'الكل'), ('music', 'موسيقى'), ('sound', 'صوت')))")
rep("    b = b.replace('{{count}} releases', f'<span class=\"count\">{len(data)}</span> releases')",
    "    b = b.replace('الإصدارات: {{count}}', 'الإصدارات: <span class=\"count\">' + str(len(data)).translate(str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩')) + '</span>')")
rep("    hint = 'Hover over a cover to see the role, click to listen'", "    hint = 'مرّر المؤشر على الغلاف لترى الدور، واضغط للاستماع'")
rep("<span class=\"hint-touch\">Tap a cover to see the role, tap again to listen</span>", "<span class=\"hint-touch\">اضغط على الغلاف لترى الدور، ومرة أخرى للاستماع</span>")
# page head: Arabic, right to left, not for search engines, files one folder up
rep('<html lang="en">', '<html lang="ar" dir="rtl">')
rep('family=Jost:wght@400;500&family=Barlow+Condensed:wght@500&display=swap', 'family=Jost:wght@400;500&family=Barlow+Condensed:wght@500&family=Aref+Ruqaa:wght@400;700&family=Noto+Sans+Arabic:wght@400;500&display=swap', 2)
rep('href="images/favicon.png"', 'href="../images/favicon.png"')
rep('href="images/apple-touch-icon.png"', 'href="../images/apple-touch-icon.png"')
rep("'\\n<script src=\"site.js\"></script>\\n", "'\\n<script src=\"../site.js\"></script>\\n")

exec(compile(src, 'build.py (Arabic)', 'exec'))

# pictures live one folder up
for fname in PAGES.values():
    p = os.path.join(OUT, fname[0])
    s = open(p).read()
    import hashlib
    _js = hashlib.md5(open(os.path.join(ROOT, 'site', 'site.js'), 'rb').read()).hexdigest()[:8]
    _css = hashlib.md5(open(os.path.join(OUT, 'style.css'), 'rb').read()).hexdigest()[:8]
    s = s.replace('src="../site.js"', f'src="../site.js?v={_js}"').replace('href="style.css"', f'href="style.css?v={_css}"')
    s = s.replace('src="images/', 'src="../images/').replace("url('images/", "url('../images/").replace('url(images/', 'url(../images/')
    open(p, 'w').write(s)
s = open(os.path.join(OUT, 'style.css')).read() + '''
/* Arabic preview: menu and filter buttons in Waseem at the sizes used on the canvas */
[dir=rtl] .home-nav a{font-size:30px!important}
[dir=rtl] .filter{font-family:'AZ Cond','Futura Condensed Medium','Futura','Barlow Condensed','Waseem','Aref Ruqaa',sans-serif!important;font-size:22px!important}
/* the random player sits bottom left in Arabic */
html[dir=rtl] #az-player:not(.azp-phone){right:auto;left:16px}
html[dir=rtl] .home-bot,html[dir=rtl] .home-mid{display:none}
/* phones: photo caption bottom left, footer icons centred on the email line, smaller page subtitles */
@media (max-width:760px){
  html[dir=rtl] .ph-cap{right:auto!important;left:16px!important;text-align:left!important;max-width:calc(100% - 32px)!important;white-space:nowrap}
  html[dir=rtl] footer .wrap > div, html[dir=rtl] footer .wrap > div > span, html[dir=rtl] footer .wrap > div > div{align-items:center!important}
  html[dir=rtl] p.page-sub{font-size:15px!important}
  html[dir=rtl] .btn.mut[style*="dashed"]{font-size:14px!important;padding:10px 16px!important}
  html[dir=rtl] .btn.mut[style*="dashed"] a{white-space:nowrap}
  html[dir=rtl] .home-tag{font-size:19px!important}
  html[dir=rtl] nav.home-nav[aria-label=Main] > a.disp{font-size:24px!important;line-height:20px!important}
  html[dir=rtl] .home-nav{margin-top:62px!important}
  html[dir=rtl] .home-contact{margin-bottom:2px!important}
  html[dir=rtl] .home-nav a:first-child + .mbr{height:3.5px!important}
  html.no-waseem[dir=rtl] .home-nav a:first-child + .mbr{height:9.5px!important}
  html[dir=rtl] .lang-switch{left:0}
  html[dir=rtl] footer .wrap > div{flex-direction:row!important}
  html[dir=rtl] .site-nav{align-items:stretch!important}
  html[dir=rtl] .row:has(> .main ul), html[dir=rtl] .row:has(.proj3){row-gap:30px!important}
  html[dir=rtl] .site-nav a{text-align:left!important;justify-content:flex-end!important;top:0!important}
}
/* phones and narrow windows: fixed text widths from the canvas give way, long lines wrap */
@media (max-width:1024px){
  html[dir=rtl] .proj3 .pbody > p{min-height:0!important}
  [dir=rtl] [style*="width: "]{width:auto!important;max-width:100%!important}
  [dir=rtl] p{white-space:normal!important}
}
'''
s = s.replace("url('images/", "url('../images/").replace('url(images/', 'url(../images/')
open(os.path.join(OUT, 'style.css'), 'w').write(s)
print('Arabic preview in site/' + FOLDER)
# the page links must carry the hash of the final style sheet, extra rules included
_final = hashlib.md5(open(os.path.join(OUT, 'style.css'), 'rb').read()).hexdigest()[:8]
for _f in os.listdir(OUT):
    if _f.endswith('.html'):
        _p = os.path.join(OUT, _f); _s = open(_p).read()
        _s = re.sub(r'style\.css\?v=[0-9a-f]+', 'style.css?v=' + _final, _s)
        _h = _s.find('</h1>')
        if _h > 0:
            _m = re.compile(r'<p class="mut"(?= style="[^"]*21px)').search(_s, _h)
            if _m and _m.start() - _h < 600:
                _s = _s[:_m.start()] + '<p class="mut page-sub"' + _s[_m.end():]
        _s = _s.replace('Adham Zidan (أدهم زيدان): composer, performer and sound sculptor. Cairo | Bern | Berlin.', 'أدهم زيدان (Adham Zidan): مؤلف وموسيقي ومهندس صوت. القاهرة | برن | برلين.')
        _u = 'https://adhamzidan.com/' + ('' if _f == 'index.html' else _f)
        _a = 'https://adhamzidan.com/ar/' + ('' if _f == 'index.html' else _f)
        if 'rel="canonical"' not in _s:
            _s = _s.replace('</head>', f'<link rel="canonical" href="{_a}">\n<meta property="og:url" content="{_a}">\n<meta property="og:locale" content="ar_AR">\n'
                            f'<link rel="alternate" hreflang="ar" href="{_a}">\n<link rel="alternate" hreflang="en" href="{_u}">\n'
                            f'<link rel="alternate" hreflang="x-default" href="{_u}">\n</head>', 1)
        if _f == 'index.html':
            _s = _s.replace('<nav aria-label="Main" style="margin-top:128px;', '<nav class="home-nav" aria-label="Main" style="margin-top:128px;', 1)
            _s = _s.replace('</head>', '<script>(function(){try{var c=document.createElement("canvas").getContext("2d"),t="نبذة ألبومات";c.font="24px monospace";var a=c.measureText(t).width;c.font="24px Waseem, monospace";if(Math.abs(c.measureText(t).width-a)<0.5)document.documentElement.classList.add("no-waseem")}catch(e){}})();</script>\n</head>', 1)
            _s = _s.replace('<h1 style="margin:0">', '<img class="home-mono" src="../images/monogram.png" alt="" aria-hidden="true"><h1 style="margin:0">', 1)
            _s = _s.replace('>نبذة</a>', '>نبذة</a><span class="mbr"></span>', 1).replace('>صوت</a>', '>صوت</a><span class="mbr"></span>', 1)
            _s = _s.replace('<span style="display:inline-flex;gap:inherit;align-items:baseline"><a href="mailto:eddie@adhamzidan.com">eddie@adhamzidan.com</a></span>', '<a href="mailto:eddie@adhamzidan.com">eddie@adhamzidan.com</a><span class="mbr"></span>', 1)
            _s = _s.replace('aria-label="Buy Me a Coffee">☕</a></span>', 'aria-label="Buy Me a Coffee" class="coffee">☕</a>', 1)
            _s = _s.replace('<p style="margin:0;font-size:16px;display:flex;flex-wrap:wrap;gap:8px 24px;justify-content:center;', '<p class="home-contact" style="margin:0;font-size:16px;display:flex;flex-wrap:wrap;gap:8px 24px;justify-content:center;', 1)
            _s = _s.replace('<div style="flex:1.75 1 0;min-height:96px"></div>', '<div class="home-gap" style="flex:1.75 1 0;min-height:96px"></div>', 1)
            _s = _s.replace('<p style="margin:0;font-size:24px;', '<p class="home-tag" style="margin:0;font-size:24px;')
            _s = _s.replace('<div style="flex:1 1 0;min-height:96px"></div>', '<div class="home-top" style="flex:1 1 0;min-height:96px"></div>', 1)
            _s = _s.replace('</p>\n</div>\n<p style="position:absolute;top:20px;left:24px', '</p>\n<div class="home-bot"></div>\n</div>\n<p style="position:absolute;top:20px;left:24px', 1)
            assert 'home-bot' in _s and 'home-top' in _s, 'home spacers'
            _s = _s.replace('<nav class="home-nav"', '<div class="home-mid"></div>\n<nav class="home-nav"', 1)
            _s = _s.replace('min-height:100vh;', 'min-height:100vh;min-height:100svh;')
            assert _s.count('100svh') == 2, 'svh'
            assert 'home-contact' in _s and _s.count('class="mbr"') == 3 and _s.count('home-tag') == 2 and 'class="coffee"' in _s, 'home page markup changed'
        open(_p, 'w').write(_s)
