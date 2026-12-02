#!/usr/bin/env python3
"""Build marginmail.ai into the repo root (GitHub Pages serves it as-is).

    python3 _build/build.py

Python standard library only, plus macOS `sips` for image resizing. Sources:
  content/homepage.md v3 (copy, via _build/copy_home.py)   content/comparisons/*.md   content/seo/pages/*.md
  privacy/ and terms/ legal text (kept verbatim in _build/legal/)   brand/final/   assets/shots/   assets/motion/
Writes: index.html, tour/, compare/**, best/**, guides/**, privacy/, terms/, 404.html, img/, sitemap.xml, robots.txt,
llms.txt, llms-full.txt. css/, js/, fonts/ and motion/ are hand-written or copied, not generated.
"""
import html
import json
import os
import re
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import copy_home as C  # noqa: E402
import marks as M  # noqa: E402
import md  # noqa: E402
import abv  # noqa: E402

SITE = 'https://marginmail.ai'
ENDPOINT = 'https://join.marginmail.ai/join'
BUILT = '2026-12-02'
DEFINITION = 'MarginMail is an email and calendar app for Mac, iPhone and iPad, for Google and Microsoft accounts, with margins that keep track of what you owe, what you’re waiting on and what’s coming up.'
FOOT_LINE = C.FOOT_LINE
FOOT_SMALL = C.FOOT_SMALL
_HASH = {}


def v(url):
    """Content-hash cache busting: '/css/site.css' -> '/css/site.css?v=<first 10 hex of sha256>'."""
    path = url.split('?')[0]
    if path not in _HASH:
        import hashlib
        with open(os.path.join(ROOT, path.lstrip('/')), 'rb') as fh:
            _HASH[path] = hashlib.sha256(fh.read()).hexdigest()[:10]
    return f'{path}?v={_HASH[path]}'


def version_css_fonts():
    """Stamp the font URLs inside css/site.css with their content hash (idempotent), before the CSS itself is hashed."""
    p = os.path.join(ROOT, 'css/site.css')
    css = open(p, encoding='utf-8').read()
    new = re.sub(r'url\((/fonts/[^)?]+)(?:\?v=[0-9a-f]+)?\)', lambda m: f'url({v(m.group(1))})', css)
    if new != css:
        open(p, 'w', encoding='utf-8').write(new)

esc = lambda s: html.escape(s, quote=True)


def write(rel, text):
    path = os.path.join(ROOT, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as fh:
        fh.write(text)


# =============================================================== images (sips)
IMG = {}


def image(key, src, widths, crop=None, q=72):
    """Resize assets/shots/<src> (optionally cropped x,y,w,h) to img/<key>-<w>.jpg at each width."""
    srcp = os.path.join(ROOT, 'assets/shots', src)
    os.makedirs(os.path.join(ROOT, 'img'), exist_ok=True)
    out = []
    tmp = None
    if crop:
        x, y, w, h = crop
        tmp = os.path.join(ROOT, 'img', f'.crop-{key}.png')
        if not os.path.exists(tmp) or os.path.getmtime(tmp) < os.path.getmtime(srcp):
            # sips treats an offset of 0 as 'centre the crop', so 1 px is the closest it gets to the top-left corner.
            subprocess.run(['sips', '-s', 'format', 'png', '-c', str(h), str(w), '--cropOffset', str(max(1, y)), str(max(1, x)), srcp, '--out', tmp],
                           check=True, capture_output=True)
        base = tmp
    else:
        base = srcp
    bw, bh = [int(v) for v in re.findall(r'pixel(?:Width|Height): (\d+)', subprocess.run(
        ['sips', '-g', 'pixelWidth', '-g', 'pixelHeight', base], check=True, capture_output=True, text=True).stdout)]
    for w in widths:
        rel = f'img/{key}-{w}.jpg'
        dst = os.path.join(ROOT, rel)
        if not os.path.exists(dst) or os.path.getmtime(dst) < os.path.getmtime(base):
            subprocess.run(['sips', '-s', 'format', 'jpeg', '-s', 'formatOptions', str(q[w] if isinstance(q, dict) else q), '--resampleWidth', str(w), base, '--out', dst],
                           check=True, capture_output=True)
        out.append((w, None, '/' + rel))
    if tmp and os.path.exists(tmp):
        os.remove(tmp)
    IMG[key] = dict(srcs=out, w=bw, h=bh)
    return IMG[key]


def srcset(key):
    return ', '.join(f'{v(u)} {w}w' for w, _, u in IMG[key]['srcs'])


def pic(desk, mob, alt, sizes_d, sizes_m, cls='', eager=False, mob_media='(max-width: 767px)'):
    """<picture> with art direction: mob below 768 px, desk above. Width/height from the desktop image."""
    d, m = IMG[desk], IMG[mob] if mob else None
    load = 'fetchpriority="high" decoding="async"' if eager else 'loading="lazy" decoding="async"'
    dw = d['srcs'][0][0]
    dh = round(dw * d['h'] / d['w'])
    src = v(d['srcs'][0][2])
    s = '<picture>'
    if m:
        s += f'<source media="{mob_media}" srcset="{srcset(mob)}" sizes="{sizes_m}" width="{m["srcs"][0][0]}" height="{round(m["srcs"][0][0] * m["h"] / m["w"])}">'
    s += (f'<img{" class=" + chr(34) + cls + chr(34) if cls else ""} src="{src}" srcset="{srcset(desk)}" sizes="{sizes_d}" '
          f'width="{dw}" height="{dh}" alt="{esc(alt)}" {load}></picture>')
    return s


def build_images():
    # Dec 2026 redesign. Margins pictures are renders of the approved boards (#2158, #2159), labeled "in beta" on the page;
    # the Mac split and iPhone inbox are the app's fixture renders (invented names only).
    image('marginmail-margins-you-owe-waiting-on', 'margins-view-beta.png', [1140, 1710], q={1140: 72, 1710: 62})  # LCP: each <= 250 KB
    image('marginmail-margins-marks-reader', 'margins-reader-beta.png', [720, 1000, 1440], q=72)
    image('marginmail-margins-meeting-prep', 'margins-meeting-prep-beta.png', [720, 1140, 1710], q=70)
    image('marginmail-mac-email-calendar-split-view', 'mac-split-2026-12.png', [900, 1350, 1800], q={900: 70, 1350: 64, 1800: 56})
    image('marginmail-people-person-page', 'people-person-2026-12.png', [900, 1350, 1800], q={900: 72, 1350: 64, 1800: 56})
    image('marginmail-files-view', 'files-page-2026-12.png', [900, 1350, 1800], q={900: 72, 1350: 64, 1800: 56})
    image('marginmail-iphone-now', 'iphone-now-beta.png', [200, 400], q=76)
    image('marginmail-iphone-search', 'iphone-search-2026-12.png', [200, 400], q=76)
    image('marginmail-duo-open-now', 'duo-open-now-beta.png', [620, 1240], q=72)
    # The comparison and guide pages' side picture: the message and its reply-bar note, cropped from the current split render.
    image('margin-message-reply-bar-note', 'mac-split-2026-12.png', [420, 716, 1040], crop=(1190, 110, 1060, 1754), q={420: 72, 716: 72, 1040: 66})


# =============================================================== shared chrome
LOCK = ('<svg width="13" height="13" viewBox="0 0 13 13" aria-hidden="true"><rect x="2.5" y="5.6" width="8" height="6" rx="1.6" fill="none" stroke="#5C554B" stroke-width="1.3"/>'
        '<path d="M4.4 5.6V4.2a2.1 2.1 0 0 1 4.2 0v1.4" fill="none" stroke="#5C554B" stroke-width="1.3"/></svg>')

ORG = {"@type": "Organization", "@id": f"{SITE}/#org", "name": "MarginMail", "url": f"{SITE}/", "logo": f"{SITE}/logo.png",
       "email": "hello@marginmail.ai",
       "sameAs": ["https://www.youtube.com/@MarginMail", "https://www.linkedin.com/company/marginmail"],
       "description": "MarginMail makes an email and calendar app for Mac, iPhone and iPad, for Google and Microsoft accounts."}
WEBSITE = {"@type": "WebSite", "@id": f"{SITE}/#site", "url": f"{SITE}/", "name": "MarginMail", "publisher": {"@id": f"{SITE}/#org"}, "inLanguage": "en"}


# Without JavaScript the endpoint redirects back to /?joined=1…#joined (or #already, #join-error); :target shows these.
NOJS_STATES = ('<div class="nojs-state result" id="joined" tabindex="-1"><p class="rt">You’re on the list.</p>'
               '<p class="sub">We’ll email you when your invite is ready. Until then, that’s the only email you’ll get from us.</p></div>'
               '<div class="nojs-state result" id="already" tabindex="-1"><p class="rt">You’re already on the list.</p>'
               '<p class="sub">There’s nothing else to do. We’ll email you when your invite is ready.</p></div>'
               '<div class="nojs-state result" id="join-error" tabindex="-1"><p class="rt">That didn’t go through.</p>'
               '<p class="sub">Check your email address and try again. If it keeps happening, write to '
               '<a href="mailto:hello@marginmail.ai">hello@marginmail.ai</a>.</p></div>')


def joinform(fid, source='', center=False, facts=False, label='Join the beta'):
    """The signup form. Works with JS (inline states); without JS it posts to the endpoint."""
    msg = f'{fid}-msg'
    return (f'<div class="joinbox">'
            f'<form class="join" id="{fid}" action="{ENDPOINT}" method="post" novalidate data-source="{esc(source)}">'
            f'<div class="join-row"><label class="vh" for="{fid}-email">Email address</label>'
            f'<input class="field" id="{fid}-email" type="email" name="email" autocomplete="email" inputmode="email" '
            f'placeholder="you@example.com" required aria-describedby="{msg} {fid}-priv">'
            f'<button class="btn" type="submit" data-ab="cta">{label}</button></div>'
            f'<div class="hp" aria-hidden="true"><label for="{fid}-hp">Leave this empty</label><input id="{fid}-hp" name="hp" tabindex="-1" autocomplete="off"></div>'
            + (f'<input type="hidden" name="source" value="{esc(source)}">' if source else '')
            + '<input type="hidden" name="page" value="__PATH__"><input type="hidden" name="v" value="__PV__">'
            + '<input type="hidden" name="x" value="__AB_DEFAULT__">' +
            f'<p class="join-msg" id="{msg}" role="status" aria-live="polite"></p>'
            f'<p class="priv" id="{fid}-priv">{LOCK}{C.PRIV_LINE}</p>'
            + (f'<p class="facts">{C.SMALL_LINE}</p>' if facts else '') +
            '</form><div class="join-result" role="status" aria-live="polite"></div>'
            + (NOJS_STATES if fid == 'join' else '') + '</div>')


def header(home=False):
    pre = '' if home else '/'
    return (f'<a class="skip" href="#main">Skip to content</a>'
            f'<header class="nav"><a class="brand" href="/" aria-label="MarginMail, home">{nav_lockup()}</a>'
            f'<nav class="nav-links" aria-label="Main"><a class="tl" href="{pre}#how">How it works</a><a class="tl" href="{pre}#agents">Your AI</a>'
            f'<a class="tl" href="{pre}#privacy">Privacy</a><a class="tl" href="{pre}#faq">FAQ</a><a class="btn sm" href="{pre}#join">Join the beta</a>'
            f'<details class="nav-menu"><summary aria-label="Menu"><svg width="22" height="22" viewBox="0 0 22 22" aria-hidden="true"><path d="M3 7H19M3 15H19" stroke="#1D1B18" stroke-width="1.6" stroke-linecap="round"/></svg></summary>'
            f'<ul><li><a href="{pre}#how">How it works</a></li><li><a href="{pre}#agents">Your AI</a></li><li><a href="{pre}#privacy">Privacy</a></li>'
            f'<li><a href="{pre}#faq">FAQ</a></li></ul></details></nav></header>')


_NAV = []


def nav_lockup():
    """The nav lockup, inline so its star can twinkle (the second easter egg). The five Clay arms become <g class="navstar">."""
    if not _NAV:
        svg = open(os.path.join(ROOT, 'brand/final/lockup/lockup-horizontal-nav-28.svg'), encoding='utf-8').read()
        svg = re.sub(r'<\?xml[^>]*\?>', '', svg).strip()
        svg = re.sub(r'<title>.*?</title>', '', svg)
        arms = re.findall(r'<path d="M16\.6 9L[^"]*"[^>]*/>', svg)
        assert len(arms) == 5, 'nav lockup: expected five star arms'
        svg = svg.replace(arms[0], '<g class="navstar">' + arms[0], 1).replace(arms[-1], arms[-1] + '</g>', 1)
        svg = svg.replace('<svg ', '<svg aria-hidden="true" focusable="false" ', 1)
        _NAV.append(svg)
    return _NAV[0]


def moon():
    s = open(os.path.join(ROOT, 'brand/final/motifs/moon.svg')).read()
    d = re.search(r'<path d="([^"]+)"', s).group(1)
    return (f'<svg class="moon" viewBox="0 0 60 60" aria-hidden="true"><path d="{d}" fill="none" stroke="#1D1B18" stroke-opacity=".7" stroke-width="1.5" '
            f'stroke-linecap="round" stroke-linejoin="round" pathLength="1" class="dw" style="animation-duration:1600ms;animation-delay:300ms"/>'
            f'<circle cx="46" cy="16" r="1.4" fill="#C2531F" class="fade" style="animation-delay:1500ms"/></svg>')


def footer():
    links = [*([('Watch the tour', TOUR_PATH)] if C.VIDEO_TOUR and C.VIDEO_LINKED else []), ('Compare MarginMail', '/compare/'), ('Privacy', '/privacy/'), ('Terms', '/terms/'), ('Contact', 'mailto:hello@marginmail.ai'),
]
    return (f'<footer class="foot" data-seen>{moon()}<div class="in"><div><a class="brand" href="/" aria-label="MarginMail, home"><img src="{v("/img/brand/lockup-footer.svg")}" width="189" height="48" alt="MarginMail" loading="lazy"></a>'
            f'<p class="line">{FOOT_LINE}</p></div>'
            f'<div><nav aria-label="Footer"><ul>' + ''.join(f'<li><a href="{u}">{t}</a></li>' for t, u in links) + '</ul></nav>'
            f'<p class="fine">{FOOT_SMALL}</p>{social()}</div></div></footer>')


SOCIAL = [
    ('MarginMail on YouTube', 'https://www.youtube.com/@MarginMail',
     '<path d="M21.6 7.2a2.5 2.5 0 0 0-1.76-1.77C18.27 5 12 5 12 5s-6.27 0-7.84.43A2.5 2.5 0 0 0 2.4 7.2 26 26 0 0 0 2 12a26 26 0 0 0 .4 4.8 2.5 2.5 0 0 0 1.76 1.77C5.73 19 12 19 12 19s6.27 0 7.84-.43a2.5 2.5 0 0 0 1.76-1.77A26 26 0 0 0 22 12a26 26 0 0 0-.4-4.8ZM10 15V9l5.2 3Z"/>'),
    ('MarginMail on LinkedIn', 'https://www.linkedin.com/company/marginmail',
     '<path d="M19 3H5a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2V5a2 2 0 0 0-2-2ZM8.34 18H5.67V9.75h2.67ZM7 8.62a1.55 1.55 0 1 1 0-3.1 1.55 1.55 0 0 1 0 3.1ZM18.34 18h-2.67v-4.01c0-.96-.02-2.19-1.33-2.19-1.34 0-1.54 1.04-1.54 2.12V18h-2.67V9.75h2.56v1.13h.04a2.8 2.8 0 0 1 2.53-1.39c2.7 0 3.2 1.78 3.2 4.1Z"/>'),
]


def social():
    return ('<ul class="social" aria-label="MarginMail elsewhere">' + ''.join(
        f'<li><a href="{u}" rel="me noopener" aria-label="{label}" title="{label}">'
        f'<svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true" fill="currentColor">{d}</svg></a></li>'
        for label, u, d in SOCIAL) + '</ul>')


def sky():
    """Fixed background layer: pencil horizon + a hand-drawn sun that rises and sets with scroll (see css .sky)."""
    hz = []
    x = 0
    while x <= 1600:
        hz.append((x, 6 + M.wob(x) * .6))
        x += 10
    segs = []
    # a few pencil lifts so the line reads hand-drawn
    for a, b in ((20, 520), (536, 1110), (1126, 1580)):
        pts = [p for p in hz if a <= p[0] <= b]
        segs.append('M' + 'L'.join(f'{M.f(px)} {M.f(py)}' for px, py in pts))
    horizon = (f'<svg class="horizon" viewBox="0 0 1600 12" preserveAspectRatio="none" aria-hidden="true">'
               f'<path d="{" ".join(segs)}" fill="none" stroke="#1D1B18" stroke-opacity=".13" stroke-width="1.3" stroke-linecap="round" vector-effect="non-scaling-stroke"/></svg>')
    pts = []
    n = 72
    for i in range(n + 2):
        a = -1.9 + 2 * 3.14159265 * i / n
        rr = 58 * (1 + 0.014 * __import__('math').sin(5 * a))
        pts.append((100 + rr * __import__('math').cos(a), 100 + rr * __import__('math').sin(a)))
    ring = 'M' + 'L'.join(f'{M.f(a)} {M.f(b)}' for a, b in pts)
    sun = (f'<svg class="sun" viewBox="0 0 200 200" aria-hidden="true"><defs><radialGradient id="skyglow"><stop offset="0" stop-color="#F2BC5C" stop-opacity=".16"/>'
           f'<stop offset=".45" stop-color="#F2BC5C" stop-opacity=".07"/><stop offset="1" stop-color="#F2BC5C" stop-opacity="0"/></radialGradient></defs>'
           f'<circle cx="100" cy="100" r="100" fill="url(#skyglow)"/><path d="{ring}" fill="none" stroke="#6F371B" stroke-opacity=".2" stroke-width="1.4" stroke-linecap="round"/></svg>')
    return (f'<div class="sky" aria-hidden="true"><div class="tint am"></div><div class="tint pm"></div>{horizon}'
            f'<div class="air"><div class="sx"><div class="sy">{sun}</div></div></div></div>')


# One anonymous page-view count per load (see the privacy policy, "Site visit counts"). No cookies, no IDs, nothing stored
# in the browser. Skipped for automation, Do Not Track / GPC, ?ab= previews and localhost (unless ?debug). ?mmtest=1 marks
# the count as a test (t=1): the server files it under traffic_test, which no stats view reads (previews count there too).
HIT_URL = ENDPOINT.rsplit('/', 1)[0] + '/hit'  # https://join.marginmail.ai/hit (not str.replace: "//join" matches too)
BEACON = ('(function(){try{var n=navigator,l=location,q=new URLSearchParams(l.search),d=document,T=q.has("mmtest");'
          'if((window.__abPreview&&!T)||n.webdriver||n.doNotTrack=="1"||n.globalPrivacyControl||!n.sendBeacon||(/^(localhost|127\\.)/.test(l.hostname)&&!q.has("debug")))return;'
          'function M(k){var e=d.querySelector("meta[name="+k+"]");return e?e.content:""}'
          'addEventListener("load",function(){var r="";try{r=d.referrer?new URL(d.referrer).hostname:""}catch(e){}'
          'var w=innerWidth,b=JSON.stringify({p:M("page-path")||l.pathname,r:r,v:M("page-version"),x:window.__ab||"",'
          'us:q.get("utm_source")||q.get("s")||q.get("src")||"",um:q.get("utm_medium")||"",uc:q.get("utm_campaign")||"",'
          'rc:q.has("joined")?"":q.get("r")||q.get("ref")||"",d:w<768?"phone":w<1200?"tablet":"desktop",t:T?"1":""});'
          'n.sendBeacon("' + HIT_URL + '",new Blob([b],{type:"text/plain"}))})}catch(e){}})();')


def head(title, desc, path, og_title=None, og_desc=None, og_alt=None, ld=None, extra='', motion=(), og_image='/og/margin-og.png'):
    url = SITE + path
    og_alt = og_alt or "MarginMail: Your inbox, with room to think. Mail and calendar for Mac and iPhone, for Google and Microsoft accounts."
    ldj = ''
    if ld:
        ldj = '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/') + '</script>'
    mcss = ''.join(f'<link rel="stylesheet" href="{v(f"/motion/{m}.css")}">' for m in motion)
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="msvalidate.01" content="1951CD811CAF01F1D35718A61772027D">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{url}">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta name="page-version" content="__PV__">
<meta name="theme-color" content="#FAF7F2">
<meta name="color-scheme" content="light">
<meta name="application-name" content="MarginMail">
<meta name="apple-mobile-web-app-title" content="MarginMail">
<meta name="referrer" content="strict-origin-when-cross-origin">
<link rel="icon" href="{v('/favicon.svg')}" type="image/svg+xml">
<link rel="icon" href="{v('/favicon-32.png')}" sizes="32x32" type="image/png">
<link rel="icon" href="{v('/favicon-16.png')}" sizes="16x16" type="image/png">
<link rel="apple-touch-icon" href="{v('/apple-touch-icon.png')}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="MarginMail">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{esc(og_title or title)}">
<meta property="og:description" content="{esc(og_desc or desc)}">
<meta property="og:image" content="{SITE}{og_image}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{esc(og_alt)}">
<meta property="og:locale" content="en_US">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(og_title or title)}">
<meta name="twitter:description" content="{esc(og_desc or desc)}">
<meta name="twitter:image" content="{SITE}{og_image}">
<meta name="twitter:image:alt" content="{esc(og_alt)}">
<link rel="preload" href="{v('/fonts/newsreader-latin.woff2')}" as="font" type="font/woff2" crossorigin>
{extra}<link rel="stylesheet" href="{v('/css/site.css')}">{mcss}
<script>document.documentElement.className+=' js'</script>
<script>{BEACON}</script>
{ldj}
</head>'''


def page(headhtml, body, home=False, motion=(), stickybar=False):
    m = re.search(r'<link rel="canonical" href="https://marginmail\.ai([^"]*)"', headhtml)
    path = m.group(1) if m else '/404'
    pv = versions.record(path, body)
    ab_on = home and AB.active()
    headhtml = headhtml.replace('__PV__', pv).replace('<script>document.documentElement', (AB.head_script() if ab_on else '') + '<script>document.documentElement', 1)
    body = body.replace('__PV__', pv).replace('__PATH__', path).replace('__AB_DEFAULT__', 'A' if ab_on else '')
    if ab_on:
        body = body.replace('<!--ab-apply-->', AB.apply_script(), 1)
    mjs = ''.join(f'<script src="{v(f"/motion/{m}.js")}" defer></script>' for m in motion)
    sb = ('<div class="stickybar" aria-hidden="true"><a class="btn" href="#join" tabindex="-1">Join the beta</a>'
          f'<p>{C.PRIV_LINE}</p></div>') if stickybar else ''
    return (f'{headhtml}\n<body>{sky()}<div class="page"><div class="mrule" aria-hidden="true"></div><div class="mpencil" aria-hidden="true"><i class="mp-trail"></i>'
            f'<svg class="mp-tip" viewBox="0 0 14 40"><path d="M3 2H11V30L7 38L3 30Z" fill="#F2BC5C" stroke="#6F371B" stroke-width="1.2" stroke-linejoin="round"/>'
            f'<path d="M3 30L7 38L11 30Z" fill="#F4E6D3" stroke="#6F371B" stroke-width="1.2" stroke-linejoin="round"/><path d="M6 35.2L7 38L8 35.2Z" fill="#3A332C"/>'
            f'<path d="M3 7H11" stroke="#6F371B" stroke-width="1.2"/></svg></div>{header(home)}'
            f'<main id="main">{body}</main>{footer()}</div>{sb}'
            f'<script src="{v("/js/site.js")}" defer></script>{mjs}\n</body>\n</html>\n')


# =============================================================== homepage
def svg_box(w, h, inner, cls='ov', extra=''):
    return f'<svg class="{cls}" viewBox="0 0 {w} {h}" aria-hidden="true"{extra}>{inner}</svg>'


def pen(text, delay=0):
    """A margin note that writes itself: Caveat as SVG text, its outline drawn with stroke-dashoffset, then filled
    (css .pen). Sized in em so it takes the note's font size. Reduce Motion and no-JS show the filled text."""
    t = re.sub(r'<[^>]+>', '', text)
    w = round(len(t) * 47 + 24)
    return (f'<svg class="pen" viewBox="0 0 {w} 130" style="width:{w / 100:.2f}em;height:1.3em;--pd:{delay}ms" aria-hidden="true">'
            f'<text x="6" y="96">{esc(html.unescape(t))}</text></svg><span class="vh">{t}</span>')


def note(text, style, rot=-3, size=24, delay=1500, cls='note fade'):
    inner = pen(text, delay) if cls == 'note fade' else text
    cls = 'note pen-note' if cls == 'note fade' else cls
    return (f'<p class="{cls}" aria-hidden="true" style="{style};font-size:{size}px;transform:rotate({rot}deg);'
            f'{"" if "transform-origin" in style else "transform-origin:left top;"}animation-delay:{delay}ms">{inner}</p>')


def note_m(text, delay=1500):
    return f'<p class="note-m pen-note" data-seen aria-hidden="true">{pen(text, delay)}</p>'


def sec_head(d, width=600, hid=None):
    return (f'<div class="head" data-seen style="max-width:{width}px"><p class="lbl">{d["lbl"]}</p>'
            f'<h2 class="h2"{" id=" + chr(34) + hid + chr(34) if hid else ""}>{d["h"]}</h2>{note_m(d["note"])}'
            f'<p class="lead">{d["body"]}</p></div>')


def underline_svg(width, sw=2.6, delay=900):
    return (f'<svg viewBox="0 0 {width + 8} 24" preserveAspectRatio="none" aria-hidden="true">'
            f'{M.underline(4, width, 10, sw=sw, delay=delay)}</svg>')


def render_headline(text):
    """A variant headline in the hero's style: the last words carry the Clay underline."""
    words = text.split()
    k = min(3, max(1, len(words) // 2))
    return (f'{esc(" ".join(words[:-k]))} <span class="ul">{esc(" ".join(words[-k:]))}'
            f'{underline_svg(462, sw=3, delay=900)}</span>')


# The 2-minute video tour (copy_home.VIDEO_TOUR): content/video/out -> /video/ (public). Its watch page is /tour/ (tour() below),
# which holds the VideoObject; the homepage opens the same files in js/site.js's pop-up player.
VIDEO_FILES = {'marginmail-tour-mac-email-app-gmail.mp4': '/video/marginmail-tour-mac-email-app-gmail.mp4',
               'margin-mac-email-app-live-words.jpg': '/video/margin-mac-email-app-live-words.jpg',
               'marginmail-tour.en.vtt': '/video/marginmail-tour.en.vtt'}
VIDEO_DURATION = 'PT2M3S'
VIDEO_UPLOAD = '2026-10-17T09:00:00-07:00'  # ISO 8601 with a timezone: Google flags a bare date (Oct 29 Search Console)
TOUR_PATH = '/tour/'
TOUR_UPDATED = '2026-10-30'


def video_cfg():
    """What the pop-up needs: copy plus content-hashed file URLs. None when the video tour is off."""
    if not C.VIDEO_TOUR:
        return None
    mp4, jpg, vtt = VIDEO_FILES.values()
    return dict(C.VIDEO_TOUR, src=v(mp4), poster=v(jpg), vtt=v(vtt), w=1920, h=1080)


def video_captions():
    """The tour's captions from content/video/out/TOUR.srt: (caption number, start in whole seconds, text)."""
    srt = open(os.path.join(ROOT, 'content/video/out/TOUR.srt'), encoding='utf-8').read().replace('\r', '')
    caps = []
    for block in re.split(r'\n\s*\n', srt.strip()):
        rows = [r.strip() for r in block.split('\n') if r.strip()]
        when = next((re.match(r'(\d+):(\d+):(\d+),', r) for r in rows if '-->' in r), None)
        text = ' '.join(r for r in rows if not r.isdigit() and '-->' not in r)
        if when and text:
            h, m, sec = map(int, when.groups())
            caps.append((int(rows[0]), h * 3600 + m * 60 + sec, text))
    return caps


def video_transcript():
    """The tour's spoken words as one plain string."""
    return ' '.join(c[2] for c in video_captions())


def video_chapters():
    """copy_home.VIDEO_CHAPTERS with their times and words: (label, start in seconds, [caption text, ...])."""
    caps = video_captions()
    starts = [n for _, n in C.VIDEO_CHAPTERS]
    assert starts[0] == caps[0][0] and starts == sorted(starts) and set(starts) <= {c[0] for c in caps}, 'VIDEO_CHAPTERS: unknown caption'
    out = []
    for i, (label, n) in enumerate(C.VIDEO_CHAPTERS):
        end = starts[i + 1] if i + 1 < len(starts) else caps[-1][0] + 1
        part = [c for c in caps if n <= c[0] < end]
        out.append((label, 0 if i == 0 else part[0][1], [c[2] for c in part]))
    return out


def hero_config(name):
    """What a hero-swap variant's page script needs (abv.Variants.apply_script). 'tour': the product tour in the hero window."""
    if name == 'tour':
        wk = 'margin-calendar-week-unanswered-invites'
        if wk not in IMG:  # retired with the Dec 2026 redesign: the tour shows the October interface
            raise SystemExit("hero 'tour': re-record the product tour for today's app before testing it again")
        return {'css': v('/motion/tour.css'), 'js': v('/motion/tour.js'), 'label': C.TOUR['label'], 'replay': C.TOUR['replay'],
                'beats': [{'id': i, 'label': lbl, 'aria': aria} for i, lbl, aria in C.TOUR['beats']],
                'video': video_cfg(),  # None keeps the 'See MarginMail in action' button hidden (copy_home.VIDEO_TOUR)
                # The week render the Find time section already uses, same candidates and sizes, so the browser reuses it.
                'week': {'src': v(IMG[wk]['srcs'][0][2]), 'srcset': srcset(wk), 'sizes': '(min-width: 1200px) min(1140px, 100vw - 300px), calc(100vw - 112px)'}}
    raise SystemExit(f'unknown hero visual {name!r}')


versions = abv.Versions()
AB = abv.Variants(render_headline, hero_config)


def video_link():
    """Variant A's way into the video tour: a text link under the hero window (the TOUR variant hides it; its chapter row has
    the button). Without JavaScript, and for crawlers, it's a plain link to the watch page. The pop-up's settings ride along as JSON."""
    vc = video_cfg()
    if not vc:
        return ''
    play = ('<svg width="14" height="14" viewBox="0 0 14 14" aria-hidden="true"><circle cx="7" cy="7" r="6.2" fill="none" stroke="currentColor" stroke-width="1.3"/>'
            '<path d="M5.6 4.4L9.6 7L5.6 9.6Z" fill="currentColor"/></svg>')
    cfg = json.dumps(vc, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
    return (f'<p class="vt-link"><a href="{TOUR_PATH}" data-video-tour>{play}{esc(vc["link"])}</a></p>'
            f'<script type="application/json" id="video-tour-cfg">{cfg}</script>')


def responsive_svg(svg):
    """Make a fixed-size board SVG fluid: keep its viewBox, drop width/height."""
    return re.sub(r'(<svg[^>]*?) width="[\d.]+" height="[\d.]+"', r'\1', svg, count=1).replace('style="display:block;overflow:visible"', '')


def component(name):
    return open(os.path.join(ROOT, f'assets/motion/{name}.html'), encoding='utf-8').read().strip()


def beta_tag(text='In beta'):
    """A small label on pictures of features that are still being built (Margins, agents over MCP)."""
    return f'<span class="beta-tag">{esc(text)}</span>'


def bracket_mark():
    """The app's own mark: a pencil bracket on a line (ADR-033). Used as the bullet for details and list rows."""
    return ('<svg class="bmark" width="12" height="22" viewBox="0 0 12 22" aria-hidden="true"><path d="M9.5 2.5C6 2.2 4.6 3.4 4.6 6L4.4 11 4.6 16'
            'c0 2.6 1.4 3.8 4.9 3.5" fill="none" stroke="#C2531F" stroke-width="1.8" stroke-linecap="round"/></svg>')


CLIP_EXTS = ('webm', 'mp4', 'jpg')


def clip_video(clip, alt, cls, w=1280, h=800):
    """A feature tab's clip: muted, played once per turn (js/site.js replays it), no controls, nothing fetched until its tab opens (js/site.js moves each
    <source data-src> to src then), paused for Reduce Motion, the loop's first frame as the poster. WebM (VP9) first,
    MP4 (H.264) for Safari and older browsers."""
    base = '/motion/video/' + clip
    return (f'<video class="{cls}" muted playsinline preload="none" disablepictureinpicture width="{w}" height="{h}" '
            f'poster="{v(base + ".jpg")}" aria-label="{esc(alt)}">'
            f'<source data-src="{v(base + ".webm")}" type="video/webm"><source data-src="{v(base + ".mp4")}" type="video/mp4"></video>')


def duo_moment():
    """The iPhone Duo, opened: a CSS-drawn device whose left page unfolds on the hinge when ~20% of it is in view (js adds
    .open). The screen is one picture shown in two halves; Reduce Motion and no JS show it open."""
    d = C.DUO
    im = IMG['marginmail-duo-open-now']
    sizes = '(min-width: 1200px) 520px, (min-width: 768px) 50vw, 420px'
    half = lambda side, alt: (f'<div class="duo-half {side}">' + pic('marginmail-duo-open-now', None, alt, sizes, '', cls='duo-img') + '</div>')
    return (f'<figure class="dv duo" style="--r:{im["w"] / im["h"]:.4f}"><div class="duo-dev">'
            + half('l', d['alt']) + half('r', '') + '<i class="duo-hinge" aria-hidden="true"></i></div>'
            f'<figcaption><b>{esc(d["line"])}</b>{beta_tag("In beta")}</figcaption></figure>')


def feature_tabs():
    """The hero's feature tabs (Ben, Dec 2): real tab semantics, arrow keys, Home/End. Without JS every panel shows, stacked.
    js/site.js rotates the tabs every 7 s while the strip is in view, stops for good on any touch, and never rotates with
    Reduce Motion. Only the first picture loads eagerly; the rest are lazy (hidden panels don't load until opened). A tab with a
    clip gets a muted, looping <video preload="none"> (clip_video) whose poster is the loop's first frame; nothing is fetched
    until its tab opens, and with Reduce Motion it never plays. The first tab keeps its still and lays the clip over it.
    A tab with a clip plays it once and the strip moves on (data-dwell holds the clip's length). No phone in the player
    (Ben, Dec 2): the iPhone has its own section further down."""
    sizes = '(min-width: 1200px) min(1140px, 100vw - 300px), (min-width: 768px) calc(100vw - 112px), calc(100vw - 32px)'
    tabs, panels = '', ''
    for i, (tid, label, beta, line, key, alt, clip) in enumerate(C.TABS):
        on = i == 0
        tabs += (f'<button class="ftab{" on" if on else ""}" type="button" role="tab" id="ftab-{tid}" aria-controls="fpanel-{tid}" '
                 f'aria-selected="{"true" if on else "false"}" tabindex="{0 if on else -1}">{esc(label)}'
                 + ('<span class="ftab-beta">in beta</span>' if beta else '') + '<i aria-hidden="true"></i></button>')
        if i == 0:
            # The still stays the LCP; on tablets and up the clip fades in over it once it plays (css .hero-clip).
            over = clip_video(clip, C.CLIP_ALT.get(clip, alt), 'hero-clip') if clip else ''
            media = '<div class="hero-mac">' + pic(key, None, alt, sizes, '', cls='hero-img', eager=True) + over + '</div>'
        else:
            media = ('<div class="fp-pic">' + (clip_video(clip, C.CLIP_ALT.get(clip, alt), 'fp-img fp-clip') if clip
                                               else pic(key, None, alt, sizes, '', cls='fp-img')) + '</div>')
        dwell = f' data-dwell="{C.CLIP_MS[clip]}"' if clip else ''
        cls = ' has-clip' if clip else ''
        panels += (f'<div class="fpanel{" on" if on else ""}{cls}" role="tabpanel" id="fpanel-{tid}" aria-labelledby="ftab-{tid}" tabindex="0"{dwell}>'
                   f'<figure class="hero-shot">{media}</figure><p class="fp-line">'
                   + (beta_tag('In beta') if beta else '') + f'{esc(line)}</p></div>')
    return (f'<div class="ftabs" data-seen><div class="ftab-list" role="tablist" aria-label="{esc(C.TABS_LABEL)}">{tabs}</div>'
            f'<div class="fpanels">{panels}</div></div>')



def story(head=''):
    """1. The Margins scroll story (Ben, Dec 2): pinned on tablets and up while you scroll; on phones it plays once in view.
    js/site.js sets data-n (0-5) and the s1-s5 classes; without JS, or with Reduce Motion, it shows the end state."""
    d = C.STORY
    others = ''.join(f'<li><b>{esc(a)}</b><span>{esc(b)}</span><em>{esc(c)}</em></li>' for a, b, c in d['others'])
    a, b, c = d['item']
    bracket = ('<svg class="st-brk" viewBox="0 0 12 100" preserveAspectRatio="none"><path d="M3 2C7 1.5 9 3.5 9 7L8.6 50 9 93c0 3.5-2 5.5-6 5" '
               'pathLength="1" fill="none" stroke="#C2531F" stroke-width="2" stroke-linecap="round" vector-effect="non-scaling-stroke"/></svg>')
    check = ('<svg class="st-chk" viewBox="0 0 20 20"><path d="M4 10.5L8.2 14.5L16 5.5" pathLength="1" fill="none" stroke="#C2531F" '
             'stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg>')
    caps = ''.join(f'<span>{esc(x)}</span>' for x in d['caps'])
    # Ben, Dec 2: the pinned unit is the section's head (label, headline, lead, note) plus the two cards.
    return (f'<div class="story" data-n="5"><div class="st-pin">{head}<p class="vh">{esc(d["sr"])}</p><div class="st-stage" aria-hidden="true">'
            '<div class="st-mail"><div class="st-head">'
            f'<span class="st-av">KN</span><div><b>{esc(d["from_"])}</b><span>to you · {esc(d["time"])}</span></div></div>'
            f'<p class="st-subj">{esc(d["subject"])}</p><p>{esc(d["before"])}</p>'
            f'<p class="st-askp"><span class="st-ask">{esc(d["ask"])}</span>{bracket}<span class="st-mark">Mark</span></p>'
            f'<p>{esc(d["after"])}</p><p>{esc(d["sign"])}</p>'
            f'<div class="st-reply"><span class="st-you">You</span><p>{esc(d["reply"])}</p><span class="st-file">{esc(d["file"])}</span>'
            f'<span class="st-sent">{esc(d["sent"])}</span></div></div>'
            f'<div class="st-list"><p class="st-lh">Margins</p><p class="st-sec">{esc(d["list_h"])}</p><ul>{others}'
            f'<li class="st-new"><b>{esc(a)}</b><span>{esc(b)}</span><em>{esc(c)}</em>'
            f'<p class="st-done">{check}{esc(d["done"])}</p></li></ul></div>'
            f'<p class="st-cap">{caps}</p></div></div></div>')


def hold_widget():
    """5. A pencilled hold that turns solid once she picks the time (css .hold)."""
    d = C.HOLD
    hours = ''.join(f'<i style="top:{i * 25}%"><span>{h}</span></i>' for i, h in enumerate(['9', '10', '11', '12']))
    return (f'<div class="hold" data-seen><p class="vh">{esc(d["sr"])}</p><div aria-hidden="true">'
            f'<p class="hold-day">{esc(d["day"])} <b>{esc(d["date"])}</b></p><div class="hold-grid">{hours}'
            f'<div class="hold-ev other" style="top:2%;height:14%">{esc(d["other"])}</div>'
            f'<div class="hold-ev h" style="top:27%;height:27%"><b>{esc(d["who"])}</b>'
            f'<span class="hl-a">{esc(d["held"])}</span><span class="hl-b">{esc(d["done"])}</span></div></div></div></div>')


def agent_widget():
    """6. An agent's note typing itself into the margin, beside a Send that stays locked (css .agentnote, js typewriter)."""
    d = C.AGENT_NOTE
    lock = ('<svg viewBox="0 0 13 13" width="13" height="13" aria-hidden="true"><rect x="2.5" y="5.6" width="8" height="6" rx="1.6" fill="none" '
            'stroke="currentColor" stroke-width="1.3"/><path d="M4.4 5.6V4.2a2.1 2.1 0 0 1 4.2 0v1.4" fill="none" stroke="currentColor" stroke-width="1.3"/></svg>')
    return (f'<div class="agentnote" data-seen><div class="an-mail"><p class="an-t"><b>{esc(d["thread"])}</b> · {esc(d["when"])}</p>'
            f'<p class="an-l">{esc(d["line"])}</p><span class="an-send" tabindex="0" aria-describedby="an-tip">{lock}{esc(d["send"])}'
            f'<span class="an-tip" id="an-tip" role="tooltip">{esc(d["tip"])}</span></span></div>'
            f'<div class="an-margin"><p class="an-by">{esc(d["by"])}</p><p class="an-type" data-text="{esc(d["text"])}">{esc(d["text"])}</p></div></div>')


def home():
    P = []
    # ---- Hero: the new message, the Margins place on the Mac (in beta), Now on iPhone beside it
    hero_sun = ('<svg class="hero-sun d-only" data-seen viewBox="0 0 470 360" aria-hidden="true">'
                '<defs><clipPath id="hsky"><rect width="470" height="262"/></clipPath></defs>'
                + '<g class="rise">' + M.glow(250, 250, 210, op=.5, gid='hg', delay=500, clip='hsky') + '</g>'
                + f'<g clip-path="url(#hsky)"><g class="rise">{M.circle(250, 286, 74, delay=600, sw=1.5)}</g></g>'
                + M.hline(40, 440, 262, sw=1.6, delay=250, dur=1900)
                + M.hline(150, 330, 290, sw=1.2, delay=900, dur=900, opacity=.45)
                + M.hline(200, 290, 312, sw=1.1, delay=1300, dur=700, opacity=.3) + '</svg>')
    hero_sun_m = ('<svg class="hero-sun-m m-only" data-seen viewBox="0 0 220 80" aria-hidden="true"><defs><clipPath id="mh"><rect width="220" height="60"/></clipPath></defs>'
                  + '<g class="rise">' + M.glow(130, 56, 70, op=.45, gid='mhg', delay=400, clip='mh') + '</g>'
                  + f'<g clip-path="url(#mh)"><g class="rise">{M.circle(130, 66, 24, delay=500, sw=1.4)}</g></g>' + M.hline(40, 214, 60, sw=1.4, delay=200, dur=1600) + '</svg>')
    hero_arrow = svg_box(640, 200, M.arrow(668, 86, 478, 108, bend=-.3, color=M.MINK, delay=1500), cls='hero-arrow')
    hero_up = svg_box(60, 46, M.arrow(30, 40, 46, 10, bend=-.3, delay=1500), cls='hero-up')
    P.append('<section class="sec hero" id="top"><div class="in">' + hero_sun + hero_sun_m +
             f'<p class="lbl" style="margin-bottom:22px">{C.HERO_LBL}</p>'
             '<div class="h1wrap" data-seen><h1 class="h1" data-ab="headline">' + render_headline(C.HERO_H) + '</h1>'
             f'<p class="hero-note pen-note" data-ab="note">{pen(C.HERO_NOTE, 1300)}</p>{hero_arrow}{hero_up}</div>'
             f'<p class="lead" data-ab="subhead">{C.HERO_SUB}</p><p class="price" data-ab="price">{C.HERO_PRICE}</p>' + joinform('join', facts=True)
             + feature_tabs() + '</div></section><!--ab-apply-->')

    # ---- What is MarginMail?
    wi = C.WHAT_IS
    P.append(f'<section class="sec whatis" id="how"><div class="in"><h2 class="lbl">{wi["lbl"]}</h2>'
             f'<p class="lead"><b>{wi["lead"]}</b>{wi["rest"]}</p></div></section>')

    # ---- Pillar 1: Margins (in beta)
    d = C.S_MARGINS
    reader_alt = ('A message from Keith Norris in MarginMail, in beta: two asks are highlighted, each with a pencil bracket in the margin, '
                  'and the Margins drawer beside the text lists “You owe Keith: churn numbers, Fri Dec 4” and “You owe Keith: renewal count, '
                  'Mon Dec 7”, each with Done, Let go and Not this.')
    rows = ''.join(f'<li><p class="mr-k">{k}</p><p class="mr-w">{w}</p><p class="mr-s">{s}</p></li>' for k, w, s in d['rows'])
    lg = C.LETGO
    k, w, s_ = lg['row']
    rows += (f'<li class="quiet"><p class="mr-k">{k}</p><p class="mr-w">{w}</p><p class="mr-s">{s_}</p>'
             f'<button class="letgo" type="button">{lg["ask"]}</button>'
             f'<p class="letgo-toast" role="status"><span>{lg["gone"]}</span> · <button type="button" class="letgo-undo">{lg["undo"]}</button></p></li>')
    P.append('<section class="sec alt" id="margins"><div class="in">'
             + story(sec_head(d, 640)) +
             f'<ul class="mrows" data-seen>{rows}</ul><p class="body after">{d["below"]}</p></div></section>')

    # ---- Pillar 2: the visual layer for your own AI and tools (in beta)
    d = C.S_AGENTS
    prep_alt = ('Meeting prep in MarginMail’s Margins, in beta: Offsite planning in 25 minutes, with the invite, the agenda, who’s coming, '
                'and for each person what you owe them and what you’re waiting on; the calendar event with Join sits beside it.')
    can = ''.join(f'<div><dt>{k}</dt><dd>{v_}</dd></div>' for k, v_ in d['can'])
    tiers = ''.join(f'<li><p class="t-k">{bracket_mark()}{k}</p><p class="t-v">{v_}</p></li>' for k, v_ in d['tiers'])
    ahead = (f'<div class="head" data-seen style="max-width:440px"><p class="lbl">{d["lbl"]}</p><h2 class="h2">{d["h"]}</h2>'
             f'<p class="subline">{d["sub"]}</p>{note_m(d["note"])}<p class="lead">{d["body"]}</p></div>')
    P.append('<section class="sec" id="agents"><div class="in"><div class="row top">'
             f'<div class="col" style="flex:0 1 440px">{ahead}{agent_widget()}</div>'
             '<div class="col" style="flex:1 1 720px"><figure class="side-shot" data-seen>'
             + pic('marginmail-margins-meeting-prep', None, prep_alt, '(min-width: 1200px) 720px, calc(100vw - 32px)', '', cls='shot')
             + beta_tag() + note(d['note'], 'right:4px;top:-48px;text-align:right;transform-origin:right top', rot=-3, delay=1600) + '</figure>'
             f'<dl class="can" data-seen>{can}</dl></div></div>'
             f'<ul class="tiers" data-seen>{tiers}</ul></div></section>')

    # ---- Pillar 3: calm, familiar mail and calendar (shipped; real renders)
    d = C.S_MAIL
    split_alt = ('MarginMail on a Mac: Mail, People, Files and Calendar across the top; the sidebar with Inbox, Margins, Later, Done and the bundles; the inbox; Imogen Hale’s message from Kiln & Co. '
                 'with her ask, “Could we find 30 minutes next week to talk through scope?”, highlighted and a note in the reply bar, '
                 '“Wants 30 min next week on scope”, with Find a time; today’s calendar on the right.')
    details = ''.join(f'<div><h3>{bracket_mark()}{k}</h3><p>{v_}</p></div>' for k, v_ in d['details'])
    P.append('<section class="sec alt" id="mail"><div class="in"><div class="mail-top">' + sec_head(d, 640) + hold_widget() + '</div>' +
             '<figure class="duo-shot" data-seen><div class="win"><div class="bar" aria-hidden="true"><i></i><i></i><i></i></div><div class="pic">'
             + pic('marginmail-mac-email-calendar-split-view', None, split_alt,
                   '(min-width: 1200px) min(1140px, 100vw - 300px), calc(100vw - 32px)', '')
             + '</div></div>' + note(d['note'], 'right:8px;top:calc(100% + 14px);text-align:right;transform-origin:right top;white-space:nowrap', rot=-3, delay=1600)
             + '</figure>'
             f'<div class="dgrid">{details}</div></div></section>')

    # ---- The phone (Ben, Dec 2): one compact panel. Heading to the left, then Now, Search and the open Duo in one row at the
    # same height (each item's flex share is its picture's aspect ratio); one swipe row on phones.
    d = C.S_PHONE
    r_ph = IMG['marginmail-iphone-now']['w'] / IMG['marginmail-iphone-now']['h']
    phones = ''.join(f'<figure class="dv ph" style="--r:{r_ph:.4f}">' + pic(k, None, alt, '(min-width: 768px) 200px, 140px', '', cls='ph-img')
                     + f'<figcaption><b>{esc(cap)}</b>' + (beta_tag('In beta') if beta else '') + '</figcaption></figure>'
                     for k, cap, alt, beta in d['phones'])
    P.append('<section class="sec" id="phone"><div class="in"><div class="phone-panel">'
             f'<div class="head" data-seen><p class="lbl">{d["lbl"]}</p><h2 class="h2">{d["h"]}</h2>'
             f'<p class="lead">{d["body"]}</p></div><div class="devices" data-seen>{phones}{duo_moment()}</div></div></div></section>')

    # ---- Pillar 4a: privacy
    d = C.S_PRIV
    points = ''
    for i, (t, b) in enumerate(d['points']):
        extra = ''
        if t.startswith('Trackers'):
            t = (f'Trackers <span class="circ">kept out<svg viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true">'
                 + M.loop(50, 52, 64, 78, sw=2.4, delay=900).replace('<path ', '<path vector-effect="non-scaling-stroke" ') + '</svg></span>.')
            extra = note(d['note'], 'left:150px;top:-34px', rot=-4, delay=1700)
        points += f'<div>{M.priv_icon(i)}<div><h3>{t}</h3><p>{b}</p></div>{extra}</div>'
    P.append('<section class="sec alt" id="privacy"><div class="in">' + sec_head(d, 700) +
             f'<div class="pgrid" data-seen>{points}</div></div></section>')

    # ---- Price: no number shown until launch; an anonymous "what would you pay" survey (JS only, explicit Send)
    d = C.S_PRICE
    survey = (f'<form class="survey" id="price-survey" hidden data-endpoint="{HIT_URL.rsplit("/", 1)[0]}/price" novalidate>'
              f'<p class="ps-ask" id="ps-ask">{d["ask"]}</p>'
              f'<div class="ps-per" role="radiogroup" aria-label="Show the amount">'
              f'<button type="button" role="radio" aria-checked="true" data-per="year">{d["per_year"]}</button>'
              f'<button type="button" role="radio" aria-checked="false" data-per="month">{d["per_month"]}</button></div>'
              f'<p class="ps-out" aria-live="polite"><span class="ps-big"></span><span class="ps-small"></span><span class="ps-hint">{d["hint"]}</span></p>'
              f'<label class="vh" for="sv-amount">What you’d pay for a year, in US dollars</label>'
              f'<input class="ps-range unset" id="sv-amount" type="range" min="0" max="150" step="5" value="75" aria-valuetext="not set">'
              f'<div class="ps-scale" aria-hidden="true"><span>$0</span><span>$150 a year</span></div>'
              f'<div class="ps-row"><button class="btn" type="submit" disabled>{d["send"]}</button><p class="ps-fine">{LOCK}{d["fine"]}</p></div>'
              f'<p class="ps-done" hidden data-thanks="{esc(d["thanks"])}" data-dnt="{esc(d["dnt"])}" tabindex="-1"></p></form>')
    P.append('<section class="sec" id="price"><div class="in"><div class="pricebox" data-seen>'
             f'<p class="lbl">{d["lbl"]}</p><h2 class="h2">{d["h"]}</h2><p class="lead">{d["body"]}</p>{survey}'
             + note(d['note'], 'right:28px;top:30px;text-align:right;transform-origin:right top', rot=-4, delay=1600)
             + '</div></div></section>')

    # ---- Second CTA
    P.append('<section class="sec alt cta"><div class="in center">'
             f'<h2 class="h2" data-seen>{esc(C.CTA["h"].rsplit(" ", 1)[0])} <span class="ul">{esc(C.CTA["h"].rsplit(" ", 1)[1])}{underline_svg(70, sw=3, delay=700)}</span></h2>'
             f'<p class="lead">{C.CTA["body"]}</p>' + joinform('join-end') + '</div></section>')

    # ---- FAQ
    qa = ''.join(f'<div><h3>{q}</h3><p>{a}</p></div>' for q, a in C.FAQ)
    P.append(f'<section class="sec faq" id="faq"><div class="in"><p class="lbl">FAQ</p><h2 class="h2">Questions</h2><div class="qa">{qa}</div></div></section>')

    plain = lambda s: re.sub(r'<[^>]+>', '', s)
    shot = IMG['marginmail-margins-you-owe-waiting-on']
    ld = {"@context": "https://schema.org", "@graph": [
        ORG, WEBSITE,
        {"@type": "SoftwareApplication", "@id": f"{SITE}/#app", "name": "MarginMail", "alternateName": "Margin Mail",
         "applicationCategory": "BusinessApplication", "applicationSubCategory": "Email client", "operatingSystem": "macOS 26 or later, iOS 26 or later",
         "url": f"{SITE}/", "image": f"{SITE}/og/margin-og.png",
         "description": DEFINITION + ' It works fully with AI off; the assistant you already use can connect over MCP on your Mac to read and update '
                        'those margins. There’s no MarginMail server for your mail, no analytics, and AI never sends email.',
         "publisher": {"@id": f"{SITE}/#org"},
         "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD",
                    "description": "Free during the beta", "availability": "https://schema.org/PreOrder"},
         "featureList": ["Margins (in beta): asks, promises and dates marked in your mail, under You owe, Waiting on and Coming up, closed when the reply or file arrives",
                         "Meeting prep (in beta): the invite, everyone in it and what's owed either way",
                         "Your own AI over MCP on your Mac (in beta): reads marks, meetings and people, adds summaries, notes and marks; never sends",
                         "Split view: inbox, message and today's calendar in one window",
                         "Calendar built in: answer invites without leaving the thread; Find a time with holds",
                         "People and Companies: a page for everyone you write to, with local time and tasks that close themselves",
                         "Introductions: first-time senders wait for Welcome or Not for me",
                         "Gmail, Google Workspace, Microsoft 365 and Outlook.com accounts in one inbox",
                         "iPhone, iPhone Duo and iPad apps (in beta), with Now for the next meeting",
                         "No analytics, trackers kept out, no read receipts; data synced encrypted in your own account"]},
        {"@type": "WebPage", "@id": f"{SITE}/#webpage", "url": f"{SITE}/", "name": "MarginMail: Your inbox, with room to think · Mail and calendar for Mac and iPhone",
         "isPartOf": {"@id": f"{SITE}/#site"}, "about": {"@id": f"{SITE}/#app"}, "dateModified": BUILT, "inLanguage": "en",
         "primaryImageOfPage": {"@type": "ImageObject", "url": SITE + shot['srcs'][0][2]}},
        {"@type": "FAQPage", "@id": f"{SITE}/#faq", "mainEntity": [
            {"@type": "Question", "name": plain(q), "acceptedAnswer": {"@type": "Answer", "text": plain(a)}} for q, a in C.FAQ]}]}

    preload = (f'<link rel="preload" as="image" imagesrcset="{srcset("marginmail-margins-you-owe-waiting-on")}" '
               f'imagesizes="(min-width: 1200px) min(1140px, 100vw - 300px), (min-width: 768px) calc(100vw - 112px), calc(100vw - 32px)" fetchpriority="high">\n')
    hh = head('MarginMail: Your inbox, with room to think · Mac and iPhone',
              'Mail and calendar for Mac and iPhone, with margins for what you owe, what you’re waiting on and what’s coming up. Bring your own AI. It never sends.',
              '/', og_title='MarginMail: Your inbox, with room to think',
              og_desc='Mail and calendar for Mac and iPhone, with margins for the work in between. Your own AI and tools can write there too, and you stay in charge.',
              og_alt='MarginMail: Your inbox, with room to think. Mail and calendar for Mac and iPhone.',
              ld=ld, extra=preload)
    write('index.html', page(hh, ''.join(P), home=True, stickybar=True))


VIDEO_LD_ID = f'{SITE}{TOUR_PATH}#video'


def video_ld():
    vt = C.VIDEO_TOUR
    url = SITE + TOUR_PATH
    return {"@type": "VideoObject", "@id": VIDEO_LD_ID, "name": vt['title'], "description": vt['description'], "url": url,
            "thumbnailUrl": [SITE + VIDEO_FILES['margin-mac-email-app-live-words.jpg']], "uploadDate": VIDEO_UPLOAD,
            "duration": VIDEO_DURATION, "contentUrl": SITE + VIDEO_FILES['marginmail-tour-mac-email-app-gmail.mp4'],
            "width": 1920, "height": 1080, "inLanguage": "en", "isFamilyFriendly": True,
            "transcript": video_transcript(), "about": {"@id": f"{SITE}/#app"}, "publisher": {"@id": f"{SITE}/#org"},
            "isPartOf": {"@id": url}, "mainEntityOfPage": {"@id": url},
            "embedUrl": "https://www.youtube.com/embed/14iXHUgHpoU", "sameAs": ["https://www.youtube.com/watch?v=14iXHUgHpoU"]}


def clock(sec):
    return f'{sec // 60}:{sec % 60:02d}'


def tour():
    """/tour/, the watch page: the video is the main content here, so Google can index it (Search Console, Oct 29)."""
    vt, vc = C.VIDEO_TOUR, video_cfg()
    url = SITE + TOUR_PATH
    chapters = video_chapters()
    title, desc = f'{vt["title"]}: a tour of the Mac email app', ('Watch a two-minute tour of MarginMail, a Mac email app for Google and Microsoft accounts, '
                                                                 'with your calendar and people built in. Chapters and transcript.')
    player = (f'<div class="wt-frame"><video controls playsinline webkit-playsinline preload="metadata" poster="{vc["poster"]}" width="{vc["w"]}" height="{vc["h"]}" '
              f'aria-label="{esc(vt["title"])}"><source src="{vc["src"]}" type="video/mp4">'
              f'<track kind="captions" srclang="en" label="English" src="{vc["vtt"]}" default>'
              f'<a href="{vc["src"]}">Download the video (MP4)</a></video></div>')
    rows = ''.join(f'<li><a href="{vc["src"]}#t={t}" data-seek="{t}"><span class="wt-t">{clock(t)}</span><span>{esc(label)}</span></a></li>' for label, t, _ in chapters)
    spoken = ''.join(f'<h3>{esc(label)}</h3><p>{esc(" ".join(words).replace(chr(39), "’"))}</p>' for label, _, words in chapters)
    h, last = 'Join the MarginMail', 'beta.'
    body = (f'<div class="sec art watch"><div class="in"><div class="art-top"><nav class="crumbs" aria-label="Breadcrumb"><ol><li><a href="/">MarginMail</a></li>'
            f'<li aria-current="page">Tour</li></ol></nav><h1 class="h1 art">{esc(vt["title"])}</h1>{player}'
            f'<p class="lead wt-desc">{esc(vt["description"])} It runs {clock(123)} and has English captions.</p></div>'
            f'<section class="blk" aria-labelledby="chapters"><h2 id="chapters">Chapters</h2><ol class="wt-ch">{rows}</ol></section>'
            f'<section class="blk prose" aria-labelledby="transcript"><h2 id="transcript">Transcript</h2>{spoken}</section>'
            f'<section class="ctabox" aria-label="Join the beta"><div><h2 data-seen>{h} <span class="ul">{last}{underline_svg(70, sw=2.6, delay=700)}</span></h2>'
            f'<p class="body sub">Free during the beta. For Google and Microsoft accounts on your Mac.</p></div>{joinform("join", source="tour")}</section>'
            '</div></div>')
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "WebPage", "@id": url, "url": url, "name": title, "description": desc, "dateModified": TOUR_UPDATED, "inLanguage": "en",
         "isPartOf": {"@id": f"{SITE}/#site"}, "about": [{"@id": f"{SITE}/#app"}], "mainEntity": {"@id": VIDEO_LD_ID}, "video": {"@id": VIDEO_LD_ID},
         "breadcrumb": {"@id": url + "#breadcrumb"}},
        video_ld(),
        {"@type": "BreadcrumbList", "@id": url + "#breadcrumb", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "MarginMail", "item": f"{SITE}/"},
            {"@type": "ListItem", "position": 2, "name": "Tour", "item": url}]}]}
    write('tour/index.html', page(head(title, desc, TOUR_PATH, og_title=vt['title'], ld=ld), body))
    PAGES.append(dict(path=TOUR_PATH, title=vt['title'], lastmod=TOUR_UPDATED, meta={}, h1=vt['title'], intro=[], secs=[], faqs=[], src=None))


# =============================================================== article pages (compare, best, guides)
PAGES = []  # (path, title, lastmod, kind)


def load(path):
    meta, body = md.front_matter(open(path, encoding='utf-8').read())
    return meta, body


def cta_from(blocks_list):
    """Find and remove the CTA line; returns (headline, sub, link)."""
    for sec_blocks in blocks_list:
        for i, (kind, data) in enumerate(list(sec_blocks)):
            text = ' '.join(data) if kind == 'para' else (' '.join(data) if kind == 'ul' else '')
            if kind == 'ul':
                for j, item in enumerate(data):
                    m = re.match(r'CTA:\s*\*(.+?)\*\s*→\s*`([^`]+)`', item)
                    if m:
                        del data[j]
                        if not data:
                            del sec_blocks[i]
                        return split_cta(m.group(1)) + (m.group(2),)
            m = re.match(r'\*\*CTA(?: block)?:\*\*\s*\*(.+?)\*\s*→\s*`([^`]+)`', text)
            if m:
                del sec_blocks[i]
                return split_cta(m.group(1)) + (m.group(2),)
    return ('Join the MarginMail beta.', 'Free during the beta.', '/#join')


def split_cta(t):
    i = t.find('Join the MarginMail beta')
    if i <= 0:
        return (t, '')
    return (t[:i].strip(), t[i:].strip())


def faq_items(sec_blocks):
    items = []
    for kind, data in sec_blocks:
        if kind == 'para' and data and re.match(r'^\*\*.+\*\*$', data[0].strip()):
            q = data[0].strip()[2:-2]
            a = ' '.join(l.strip() for l in data[1:])
            items.append((q, a))
    return items


def article(src, path, section_name, section_path, img_side=True):
    meta, body = load(src)
    h1, intro, secs = md.sections(body)
    known = KNOWN
    inline = md.Inline(known, path)
    sources_html, related_html, faqs = '', '', []
    secs = [s for s in secs if s[0] != 'JSON-LD']
    ld_extra = []
    m = re.search(r'## JSON-LD\s*```json\s*(\{.*?\})\s*```', body, re.S)
    if m:
        try:
            g = json.loads(m.group(1))
            nodes = g.get('@graph', [g])
            for n in nodes:
                t = n.get('@type')
                if t == 'FAQPage' or (t == 'SoftwareApplication' and n.get('@id', '').endswith('/#app')) or t == 'BreadcrumbList':
                    continue
                n.pop('@context', None)
                ld_extra.append(n)
        except json.JSONDecodeError as e:
            md.WARNINGS.append(f'{path}: JSON-LD not parsed ({e})')
    cta = cta_from([s[1] for s in secs] + [intro])
    out = []
    pair = []
    for title, blks in secs:
        low = title.lower()
        if low == 'faq':
            faqs = faq_items(blks)
            out.append(f'<section class="blk prose" aria-labelledby="{md.slugify(title)}"><h2 id="{md.slugify(title)}">FAQ</h2>'
                       + ''.join(f'<div class="fq"><h3>{inline(q)}</h3><p>{inline(a)}</p></div>' for q, a in faqs) + '</section>')
            continue
        if low == 'sources':
            sources_html = md.render(blks, inline)
            continue
        if low in ('related comparisons', 'internal links'):
            items = []
            for kind, data in blks:
                if kind == 'ul':
                    for it in data:
                        for lab, url in re.findall(r'\[([^\]]+)\]\(([^)]+)\)', it):
                            if inline.link_ok(url) and url != path and (url, lab) not in items:
                                items.append((url, lab))
                            elif not inline.link_ok(url):
                                md.WARNINGS.append(f'{path}: related link to missing page {url} dropped')
            related_html = ''.join(f'<li><a href="{u}">{inline(l)}</a></li>' for u, l in items)
            continue
        has_table = any(k == 'table' for k, _ in blks)
        cls = 'blk' + ('' if has_table else ' prose')
        if (low.startswith('where ') and low.endswith('better choice')) or low.startswith('margin is the better choice') or low.startswith("margin isn't the right choice"):
            pair.append(f'<section class="blk"><div class="boxed"><h2 id="{md.slugify(title)}">{inline(title)}</h2>{md.render(blks, inline)}</div></section>')
            if len(pair) == 2:
                out.append(f'<div class="pair">{"".join(pair)}</div>')
                pair = []
            continue
        if pair:
            out.append(''.join(pair))
            pair = []
        out.append(f'<section class="{cls}"><h2 id="{md.slugify(title)}">{inline(title)}</h2>{md.render(blks, inline, h_offset=0)}</section>')
    if pair:
        out.append(''.join(pair))

    crumbs = [('MarginMail', '/')]
    if section_path and section_path in known:
        crumbs.append((section_name, section_path))
    crumbs.append((md.plain(meta.get('h1') or h1).split(':')[0] if False else short_name(meta, h1), path))
    crumb_html = ('<nav class="crumbs" aria-label="Breadcrumb"><ol>' + ''.join(
        (f'<li><a href="{u}">{esc(t)}</a></li>' if u != path else f'<li aria-current="page">{esc(t)}</li>') for t, u in crumbs) + '</ol></nav>')

    intro_html = md.render(intro, inline)
    side = ''
    if img_side:
        side = ('<figure class="side" style="margin:0">' + pic('margin-message-reply-bar-note', None,
                'MarginMail on the Mac: Imogen Hale’s message with the asked sentence highlighted, and a note in the reply bar that reads “Wants 30 min next week on scope.”',
                '(min-width: 1024px) 420px, calc(100vw - 32px)', '', cls='shot') + '<figcaption>MarginMail on the Mac. Names are fictional.</figcaption></figure>')
    answer_note = (svg_box(660, 160, M.arrow(-60, 150, -8, 156, bend=-.3, delay=1300), cls='ov d-only')
                   + note('checked, sources below', 'left:-214px;top:120px;width:170px;white-space:normal', rot=-4, size=23, delay=1600))
    slug = meta.get('slug', path.strip('/').split('/')[-1])
    source_tag = re.search(r'[?&]s=([a-z0-9._-]+)', cta[2])
    source_tag = source_tag.group(1) if source_tag else f'{section_path.strip("/") or "page"}-{slug}'
    cta_h = cta[0] or 'Join the MarginMail beta.'
    words = cta_h.rsplit(' ', 1)
    cta_title = (f'{esc(words[0])} <span class="ul">{esc(words[1])}{underline_svg(max(60, 14 * len(words[1])), sw=2.6, delay=700)}</span>'
                 if len(words) == 2 else esc(cta_h))
    body_html = (f'<div class="sec art"><div class="in"><div class="art-top">{crumb_html}<div class="art-hero"><div class="main">'
                 f'<h1 class="h1 art">{inline(meta.get("h1") or h1)}</h1><div class="answer" data-seen>{intro_html}{answer_note}</div></div>{side}</div></div>'
                 + ''.join(out)
                 + (f'<div class="srcs"><section class="s"><h2>Sources</h2>{sources_html}</section>' if sources_html else '<div class="srcs">')
                 + (f'<nav class="r" aria-label="Related pages"><h2>Related</h2><ul>{related_html}</ul></nav>' if related_html else '') + '</div>'
                 f'<section class="ctabox" aria-label="Join the beta"><div><h2 data-seen>{cta_title}</h2>'
                 f'<p class="body sub">{esc(cta[1] or "Free during the beta.")}</p></div>{joinform("join", source=source_tag, label="Join the beta")}</section>'
                 '</div></div>')

    url = SITE + path
    bc = {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": t, "item": SITE + u} for i, (t, u) in enumerate(crumbs)]}
    faq_ld = {"@type": "FAQPage", "@id": url + "#faq", "mainEntity": [
        {"@type": "Question", "name": md.plain(q), "acceptedAnswer": {"@type": "Answer", "text": md.plain(a)}} for q, a in faqs]} if faqs else None
    graph = ld_extra or [{"@type": "WebPage", "@id": url, "url": url, "name": md.plain(h1),
                          "description": meta.get('meta_description', ''), "dateModified": meta.get('last_checked', BUILT),
                          "isPartOf": {"@id": f"{SITE}/#site"}, "about": [{"@id": f"{SITE}/#app"}]}]
    for n in graph:
        if n.get('@type') in ('WebPage', 'Article', 'CollectionPage') and 'breadcrumb' not in n:
            n['breadcrumb'] = {"@id": url + "#breadcrumb"}
    bc['@id'] = url + '#breadcrumb'
    ld = {"@context": "https://schema.org", "@graph": graph + [bc] + ([faq_ld] if faq_ld else [])}
    og_key = f'compare-{slug}' if path.startswith('/compare/') else f'{meta.get("section", "page")}-{slug}'
    og_kw = {}
    if os.path.exists(os.path.join(ROOT, 'og', f'{og_key}.png')):
        name = short_name(meta, h1)
        og_kw = dict(og_image=f'/og/{og_key}.png',
                     og_alt=(f'MarginMail and {name} compared, for the Mac, with dated sources.' if path.startswith('/compare/')
                             else f'{md.plain(meta.get("og_image_text") or h1)}. MarginMail, a native Mac email app for Gmail.'))
    hh = head(meta['title'], meta['meta_description'], path, og_title=md.plain(meta.get('og_image_text') or h1), ld=ld, **og_kw)
    write(path.strip('/') + '/index.html', page(hh, body_html))
    PAGES.append(dict(path=path, title=md.plain(h1), lastmod=meta.get('last_checked', BUILT), meta=meta, h1=h1, intro=intro, secs=secs, faqs=faqs, src=src))


def short_name(meta, h1):
    if meta.get('slug') and '/compare/' in meta.get('url', ''):
        name = re.sub(r'^MarginMail vs (.+?)[:,].*$', r'\1', md.plain(h1))
        if name == md.plain(h1):
            name = re.sub(r'^(?:An? )?(.+?) alternative.*$', r'\1', md.plain(h1))
        return name
    return md.plain(meta.get('h1') or h1).split(':')[0]


def compare_hub():
    src = os.path.join(ROOT, 'content/comparisons/index.md')
    meta, body = load(src)
    h1, intro, secs = md.sections(body)
    inline = md.Inline(KNOWN, '/compare/')
    secs = [s for s in secs if s[0] != 'JSON-LD']
    cta = cta_from([s[1] for s in secs])
    out = []
    for title, blks in secs:
        has_table = any(k == 'table' for k, _ in blks)
        out.append(f'<section class="blk{"" if has_table else " prose"}{" hubtbl" if has_table else ""}"><h2 id="{md.slugify(title)}">{inline(title)}</h2>{md.render(blks, inline)}</section>')
    guides = [p for p in GUIDES]
    if guides:
        out.append('<section class="blk prose"><h2 id="guides">Guides and roundups</h2><ul>'
                   + ''.join(f'<li><a href="{g["path"]}">{esc(g["name"])}</a>: {esc(g["desc"])}</li>' for g in guides) + '</ul></section>')
    body_html = (f'<div class="sec art"><div class="in"><div class="art-top"><nav class="crumbs" aria-label="Breadcrumb"><ol><li><a href="/">MarginMail</a></li><li aria-current="page">Compare</li></ol></nav>'
                 f'<div class="art-hero"><div class="main"><h1 class="h1 art">{inline(h1)}</h1><div class="answer">{md.render(intro, inline)}</div></div></div></div>'
                 + ''.join(out) +
                 f'<section class="ctabox" aria-label="Join the beta"><div><h2 data-seen>Join the MarginMail <span class="ul">beta.{underline_svg(70, delay=700)}</span></h2><p class="body sub">Free during the beta.</p></div>'
                 f'{joinform("join", source="compare-hub")}</section></div></div>')
    m = re.search(r'## JSON-LD\s*```json\s*(\{.*?\})\s*```', body, re.S)
    node = json.loads(m.group(1))
    node.pop('@context', None)
    node['breadcrumb'] = {"@id": f"{SITE}/compare/#breadcrumb"}
    bc = {"@type": "BreadcrumbList", "@id": f"{SITE}/compare/#breadcrumb", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "MarginMail", "item": f"{SITE}/"},
        {"@type": "ListItem", "position": 2, "name": "Compare", "item": f"{SITE}/compare/"}]}
    hh = head(meta['title'], meta['meta_description'], '/compare/', og_title=md.plain(h1),
              ld={"@context": "https://schema.org", "@graph": [node, bc]})
    write('compare/index.html', page(hh, body_html))
    PAGES.append(dict(path='/compare/', title=md.plain(h1), lastmod=meta.get('last_checked', BUILT), meta=meta, h1=h1, intro=intro, secs=secs, faqs=[], src=src))


# =============================================================== legal, 404
def legal(slug, title, desc):
    raw = open(os.path.join(HERE, 'legal', f'{slug}.html'), encoding='utf-8').read()
    body = (f'<div class="sec legal"><div class="in"><nav class="crumbs" aria-label="Breadcrumb"><ol><li><a href="/">MarginMail</a></li>'
            f'<li aria-current="page">{esc(title)}</li></ol></nav><article class="doc" style="margin-top:22px">{raw}</article></div></div>')
    hh = head(f'{title} · MarginMail', desc, f'/{slug}/')
    write(f'{slug}/index.html', page(hh, body))
    m = re.search(r'Last updated ([A-Z][a-z]+ \d+, \d{4})', raw)
    PAGES.append(dict(path=f'/{slug}/', title=title, lastmod=LEGAL_DATES[slug], meta={}, h1=title, intro=[], secs=[], faqs=[], src=None))


LEGAL_DATES = {}


def extract_legal():
    """Pull the hand-written legal text out of the old pages once; keep it verbatim in _build/legal/."""
    os.makedirs(os.path.join(HERE, 'legal'), exist_ok=True)
    for slug in ('privacy', 'terms'):
        dst = os.path.join(HERE, 'legal', f'{slug}.html')
        if not os.path.exists(dst):
            s = open(os.path.join(ROOT, slug, 'index.html'), encoding='utf-8').read()
            m = re.search(r'<main class="doc">.*?</a>\s*(.*?)<footer>', s, re.S)
            if not m:
                raise SystemExit(f'{slug}: could not find the legal text; edit _build/legal/{slug}.html by hand')
            text = m.group(1).strip().replace('href="/terms"', 'href="/terms/"').replace('href="/privacy"', 'href="/privacy/"')
            open(dst, 'w', encoding='utf-8').write(text + '\n')
        raw = open(dst, encoding='utf-8').read()
        months = dict(January=1, February=2, March=3, April=4, May=5, June=6, July=7, August=8, September=9, October=10, November=11, December=12)
        m = re.search(r'Last updated ([A-Z][a-z]+) (\d+), (\d{4})', raw)
        LEGAL_DATES[slug] = f'{m.group(3)}-{months[m.group(1)]:02d}-{int(m.group(2)):02d}' if m else BUILT


def not_found():
    body = ('<div class="sec nf"><div class="in"><p class="lbl">404</p><h1 class="h1" style="margin-top:12px">We couldn’t find that page.</h1>'
            '<p class="lead" style="max-width:560px">It may have moved, or the link may have a typo.</p>'
            '<ul><li><a class="btn" href="/">Go to the homepage</a></li><li><a class="btn ghost" href="/compare/">Compare MarginMail</a></li>'
            '<li><a class="btn ghost" href="/#join">Join the beta</a></li></ul></div></div>')
    hh = head('Page not found · MarginMail', 'This page doesn’t exist. Go to the MarginMail homepage or compare MarginMail with other Mac mail apps.', '/404.html')
    hh = hh.replace('<meta name="robots" content="index,follow,max-image-preview:large">', '<meta name="robots" content="noindex">')
    hh = re.sub(r'<link rel="canonical"[^>]*>\n', '', hh)
    hh = hh.replace('<meta name="robots" content="noindex">', '<meta name="robots" content="noindex">\n<meta name="page-path" content="/404">')
    write('404.html', page(hh, body))


# =============================================================== robots, sitemap, llms
ROBOTS = """# marginmail.ai: everyone is welcome to read and quote these pages.

User-agent: *
Allow: /
Disallow: /api/

# Search engines
User-agent: Googlebot
Allow: /
User-agent: Bingbot
Allow: /
User-agent: Applebot
Allow: /
User-agent: DuckDuckBot
Allow: /

# AI search, answers and user-initiated fetches
User-agent: OAI-SearchBot
Allow: /
User-agent: ChatGPT-User
Allow: /
User-agent: Claude-SearchBot
Allow: /
User-agent: Claude-User
Allow: /
User-agent: PerplexityBot
Allow: /
User-agent: Perplexity-User
Allow: /

# AI training and model-improvement crawlers
User-agent: GPTBot
Allow: /
User-agent: ClaudeBot
Allow: /
User-agent: Google-Extended
Allow: /
User-agent: Applebot-Extended
Allow: /
User-agent: CCBot
Allow: /
User-agent: meta-externalagent
Allow: /
User-agent: Amazonbot
Allow: /

Sitemap: https://marginmail.ai/sitemap.xml
"""


def sitemap():
    urls = [('/', BUILT)] + [(p['path'], p['lastmod']) for p in PAGES]
    order = {'/': 0, TOUR_PATH: 0, '/compare/': 1}
    urls.sort(key=lambda u: (order.get(u[0], 2 if u[0].startswith('/compare/') else 3 if u[0].startswith(('/best/', '/guides/')) else 4), u[0]))
    vid = ''
    if C.VIDEO_TOUR:
        vt = C.VIDEO_TOUR
        vid = (f'<video:video><video:thumbnail_loc>{SITE}{VIDEO_FILES["margin-mac-email-app-live-words.jpg"]}</video:thumbnail_loc>'
               f'<video:title>{esc(vt["title"])}</video:title><video:description>{esc(vt["description"])}</video:description>'
               f'<video:content_loc>{SITE}{VIDEO_FILES["marginmail-tour-mac-email-app-gmail.mp4"]}</video:content_loc>'
               f'<video:duration>123</video:duration><video:publication_date>{VIDEO_UPLOAD}</video:publication_date>'
               f'<video:family_friendly>yes</video:family_friendly></video:video>')
    xml = ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"'
           + (' xmlns:video="http://www.google.com/schemas/sitemap-video/1.1"' if vid else '') + '>\n'
           + ''.join(f'  <url><loc>{SITE}{u}</loc><lastmod>{d}</lastmod>{vid if u == TOUR_PATH else ""}</url>\n' for u, d in urls) + '</urlset>\n')
    write('sitemap.xml', xml)
    write('robots.txt', ROBOTS)


LLMS_FACTS = """Key facts:
- Platforms: native Mac app (macOS 26 or later); iPhone, iPhone Duo and iPad apps (iOS 26 or later) in beta. One purchase covers Mac and iPhone.
- Accounts: Gmail, Google Workspace, Microsoft 365 (work or school) and personal Microsoft accounts (Outlook.com, Hotmail, Live), on their own or together in one inbox. iCloud and other providers later.
- Price: free during the beta. Pricing not yet announced.
- Margins (in beta): asks to you, promises by you, things you're waiting on, and dates are found by rules (AI off) with an on-device second look, underlined in the message, and marked with one click. Marks gather under You owe, Waiting on and Coming up, by person and day, and close themselves when the reply, file or acceptance arrives; quiet items ask "Let go?" once; every close has Undo. Nothing is marked without the user. Meeting prep shows the invite, everyone in it and what's owed either way. On iPhone, Now puts the next meeting first.
- Your own AI (in beta): MarginMail is not an AI assistant. A local MCP server on the Mac lets the user's own agent (for example Claude or ChatGPT) read marks, meetings and people and add summaries, notes and marks, each labeled with its source and undoable. It can't send, delete or create rules.
- Shipped: Split view (inbox, message and today's calendar); calendar with A/M/D invite answers and Find a time with holds; live words; People and Companies (a page per person with local time and tasks that close themselves); Introductions (Welcome / Not for me); Done instead of Archive; notifications per account; trackers kept out; no read receipts.
- Privacy: mail goes directly between the user's devices and Google or Microsoft. The one MarginMail server, an optional relay for instant iPhone alerts, only learns that something new arrived. No analytics in the app. MarginMail's own data (settings, notes, marks, People) syncs encrypted in the user's own Google or Microsoft account, readable only by the user's devices.
- AI never sends email. Exception: Siri on iPhone sends a message the user asked for only after reading it back and hearing an explicit yes.
- Not for: Windows, Android, iCloud, Yahoo or IMAP accounts (later), shared team inboxes, open tracking.
- Contact: hello@marginmail.ai
"""


def strip_html(s):
    return html.unescape(re.sub(r'<[^>]+>', '', s))


def llms():
    summary = (f'> {C.HERO_H} {DEFINITION} It keeps your calendar beside your inbox and gives everyone you write to a page. '
               'It is not an AI assistant: rules work with AI off, Apple Intelligence helps on the device, and the user\'s own AI can connect over MCP on the Mac. '
               'No MarginMail server holds mail, there are no analytics in the app, and AI never sends. It is in beta and free during the beta.')
    pages = ['- [Home](https://marginmail.ai/): what MarginMail is and how to join the beta']
    for p in sorted(PAGES, key=lambda p: (not p['path'].startswith('/compare/'), p['path'] != '/compare/', p['path'])):
        label = 'Compare' if p['path'] == '/compare/' else p['title']
        desc = p['meta'].get('meta_description', '')
        pages.append(f'- [{label}]({SITE}{p["path"]})' + (f': {desc}' if desc and p['path'] == '/compare/' else ''))
    video_txt = ''
    if C.VIDEO_TOUR:
        vt = C.VIDEO_TOUR
        video_txt = (f'## Video\n- [{vt["title"]}]({SITE}{TOUR_PATH}) (2 min 3 s, MP4 at {SITE}{VIDEO_FILES["marginmail-tour-mac-email-app-gmail.mp4"]}, English captions at '
                     f'{SITE}{VIDEO_FILES["marginmail-tour.en.vtt"]}): {vt["description"]}\n\nTranscript: {video_transcript()}\n\n')
    head_txt = f'# MarginMail\n\n{summary}\n\n{LLMS_FACTS}\n{video_txt}## Pages\n' + '\n'.join(pages) + '\n'
    write('llms.txt', head_txt)

    out = [f'# MarginMail\n\n{summary}\n\n{LLMS_FACTS}']
    out.append('## Home (https://marginmail.ai/)\n')
    out.append(f'### What is MarginMail?\n\n{strip_html(C.WHAT_IS["lead"] + C.WHAT_IS["rest"])}\n')
    for d in (C.S_MARGINS, C.S_AGENTS, C.S_MAIL, C.S_PRIV, C.S_PRICE):
        txt = f'### {strip_html(d["lbl"])}: {strip_html(d["h"])}\n\n'
        if 'amount' in d:
            txt += f'{d["amount"]} '
        txt += f'{strip_html(d["body"])}\n'
        for key in ('rows', 'can', 'tiers', 'details', 'points'):
            if key in d:
                txt += '\n' + '\n'.join(f'- {strip_html(" ".join(x) if key == "rows" else x[0] + ": " + x[1])}' for x in d[key]) + '\n'
        if 'items' in d:
            txt += '\n' + '\n'.join(f'- {x}' for x in d['items']) + '\n'
        for key in ('below', 'chat'):
            if key in d:
                txt += f'\n{strip_html(d[key])}\n'
        out.append(txt)
    if C.VIDEO_TOUR:
        vt = C.VIDEO_TOUR
        out.append(f'### Video: {vt["title"]} ({SITE}{TOUR_PATH})\n\n{vt["description"]} '
                   f'Length 2:03. Captions: {SITE}{VIDEO_FILES["marginmail-tour.en.vtt"]}\n\nTranscript:\n\n{video_transcript()}\n')
    out.append('### FAQ\n\n' + '\n\n'.join(f'**{strip_html(q)}**\n{strip_html(a)}' for q, a in C.FAQ) + '\n')
    for p in PAGES:
        if not p['src'] or p['path'] in ('/privacy/', '/terms/'):
            continue
        meta, body = load(p['src'])
        body = re.sub(r'\n## JSON-LD.*', '\n', body, flags=re.S)
        body = re.sub(r'\n## (Internal links|Related comparisons)\n.*?(?=\n## |\Z)', '\n', body, flags=re.S)
        body = re.sub(r'^\s*[-*]?\s*\**CTA[^\n]*\n', '', body, flags=re.M)
        body = re.sub(r'^# ', '## ', body, count=1, flags=re.M)
        body = re.sub(r'^(#{2,5}) ', lambda m: '#' + m.group(1) + ' ', body[body.index('## '):], flags=re.M) if '## ' in body else body
        out.append(f'## {md.plain(p["h1"])} ({SITE}{p["path"]})\n\n' + body.split('\n', 1)[1].strip() + '\n')
    out.append(f'---\nFacts checked {BUILT}. Source: https://marginmail.ai\n')
    write('llms-full.txt', '\n'.join(out))


# =============================================================== brand files, main
def brand_files():
    os.makedirs(os.path.join(ROOT, 'img/brand'), exist_ok=True)
    shutil.copyfile(os.path.join(ROOT, 'brand/final/lockup/lockup-horizontal-nav-28.svg'), os.path.join(ROOT, 'img/brand/lockup-nav.svg'))
    shutil.copyfile(os.path.join(ROOT, 'brand/final/lockup/lockup-horizontal-footer-40.svg'), os.path.join(ROOT, 'img/brand/lockup-footer.svg'))
    for n in ('stack', 'live-words', 'write-it', 'tour'):
        for ext in ('css', 'js'):
            shutil.copyfile(os.path.join(ROOT, f'assets/motion/{n}.{ext}'), os.path.join(ROOT, f'motion/{n}.{ext}'))
    # The feature tabs' clips (assets/motion/clips/export.sh): each tab's MP4, WebM and poster, copied only when changed.
    os.makedirs(os.path.join(ROOT, 'motion/video'), exist_ok=True)
    for clip in [t[6] for t in C.TABS if t[6]]:
        for ext in CLIP_EXTS:
            a, b = os.path.join(ROOT, f'assets/motion/video/{clip}.{ext}'), os.path.join(ROOT, f'motion/video/{clip}.{ext}')
            if not os.path.exists(a):
                raise SystemExit(f'feature tab clip: missing {a} (assets/motion/clips/export.sh)')
            if not os.path.exists(b) or open(a, 'rb').read() != open(b, 'rb').read():
                shutil.copyfile(a, b)
    if C.VIDEO_TOUR:
        os.makedirs(os.path.join(ROOT, 'video'), exist_ok=True)
        for src, dst in VIDEO_FILES.items():
            a, b = os.path.join(ROOT, 'content/video/out', src), os.path.join(ROOT, dst.lstrip('/'))
            if not os.path.exists(a):
                raise SystemExit(f'video tour: missing {a}')
            if not os.path.exists(b) or open(a, 'rb').read() != open(b, 'rb').read():
                shutil.copyfile(a, b)


KNOWN = set()
GUIDES = []


def main():
    md.WARNINGS.clear()
    brand_files()
    version_css_fonts()
    build_images()
    extract_legal()
    comps = sorted(f for f in os.listdir(os.path.join(ROOT, 'content/comparisons')) if f.endswith('.md') and f != 'index.md')
    seo = sorted(f for f in os.listdir(os.path.join(ROOT, 'content/seo/pages')) if f.endswith('.md'))
    KNOWN.update(['/', '/compare/', '/privacy/', '/terms/'])
    for f in comps:
        KNOWN.add(f'/compare/{f[:-3]}/')
    for f in seo:
        meta, _ = load(os.path.join(ROOT, 'content/seo/pages', f))
        p = meta['url'].replace(SITE, '')
        KNOWN.add(p)
        GUIDES.append(dict(path=p, name=meta.get('h1', ''), desc=meta.get('meta_description', '').split('. ')[0].rstrip('.') + '.'))
    if C.VIDEO_TOUR:
        KNOWN.add(TOUR_PATH)
    home()
    if C.VIDEO_TOUR:
        tour()
    compare_hub()
    for f in comps:
        article(os.path.join(ROOT, 'content/comparisons', f), f'/compare/{f[:-3]}/', 'Compare', '/compare/')
    for f in seo:
        meta, _ = load(os.path.join(ROOT, 'content/seo/pages', f))
        p = meta['url'].replace(SITE, '')
        sec = meta.get('section', '')
        article(os.path.join(ROOT, 'content/seo/pages', f), p, {'best': 'Best of', 'guides': 'Guides'}.get(sec, sec), f'/{sec}/')
    legal('privacy', 'Privacy Policy', 'How MarginMail handles your data: no MarginMail server for your mail, no tracking, anonymous site visit counts, optional AI on your terms, and the waitlist.')
    legal('terms', 'Terms of Service', 'The terms for using MarginMail, the native Mac mail and calendar app, during its beta.')
    not_found()
    sitemap()
    llms()
    versions.save()
    if AB.active():
        print('A/B test running on /: ' + ', '.join(f"{r['id']} (weight {r['weight']:g})" for r in AB.rows))
    for w in md.WARNINGS:
        print('warning:', w)
    print(f'built {len(PAGES) + 1} pages')


if __name__ == '__main__':
    main()
