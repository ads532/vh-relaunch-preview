#!/usr/bin/env python3
"""Virtuelle Helden – Relaunch-Entwurf, Runde 1.
Erzeugt statische HTML-Seiten aus wiederverwendbaren Abschnitten.
Aufruf:  python3 build.py   ->  Seiten liegen danach im Projektordner (/, /leistungen/, …)
"""
import json, os, html, re
from PIL import Image

ROOT = os.path.dirname(os.path.abspath(__file__))
IMG = '/assets/img/web/'
DOMAIN = 'https://virtuellehelden.de'
TIDYCAL = 'https://tidycal.com/heldenhafte/beratung'  # bestehender Buchungslink (nur Hinweis, im Entwurf nicht eingebunden)
CLUB = 'https://adshelden.de/'
# Pfad-Präfix, falls die Vorschau in einem Unterordner läuft (GitHub Pages ohne eigene Domain).
# Leer lassen für eigene Domain (preview.virtuellehelden.de) bzw. Live-Betrieb.
BASE = os.environ.get('VH_BASE', '/vh-relaunch-preview')
OLLA = 'https://ugcbyolla.de/'

_SIZES_FILE = os.path.join(ROOT, 'assets/img/web/_sizes.json')
try: _SIZES = json.load(open(_SIZES_FILE))
except Exception: _SIZES = {}
def size(name):
    """Bildmaße (gecacht in _sizes.json, weil Bildzugriffe im Desktop-Ordner langsam sind)."""
    if name not in _SIZES:
        try:
            with Image.open(os.path.join(ROOT, 'assets/img/web', name)) as im: _SIZES[name] = list(im.size)
        except Exception: _SIZES[name] = [0, 0]
        json.dump(_SIZES, open(_SIZES_FILE, 'w'))
    return tuple(_SIZES[name])

def img(name, alt='', cls='', lazy=True, prio=False, extra=''):
    w, h = size(name)
    a = f' class="{cls}"' if cls else ''
    load = ' fetchpriority="high"' if prio else (' loading="lazy" decoding="async"' if lazy else '')
    v = '?v=2' if name.startswith('logo-') else ''  # Cache-Buster: Logos wurden neu zugeschnitten
    return f'<img src="{IMG}{name}{v}" alt="{html.escape(alt)}" width="{w}" height="{h}"{a}{load}{extra}>'

E = html.escape
CHECK = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12l5 5L20 7"/></svg>'
CHEV = '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" aria-hidden="true"><path d="M6 9l6 6 6-6"/></svg>'
ARR = '<span class="arr" aria-hidden="true">→</span>'
LARR = '<span aria-hidden="true">→</span>'

# ------------------------------------------------------------------ Leistungen (eine Quelle für Navigation, Übersicht, Formular)
SERVICES = [
    dict(key='google-ads-betreuung', url='/setup-management/', name='Google Ads', short='Setup oder laufende Betreuung deiner Kampagnen. Unsere Kernleistung seit über sieben Jahren.', icon='illu-google-ads-management.webp', tag='Kernleistung'),
    dict(key='openai-ads', url='/openai-ads/', name='OpenAI Ads', short='Werbung in ChatGPT: Konto, Tracking und einen ersten Kampagnentest sauber vorbereiten.', icon='illu-openai-ads.webp', tag='Neu in Deutschland'),
    dict(key='microsoft-ads', url='/microsoft-ads/', name='Microsoft Ads', short='Der zweite Suchkanal: Anzeigen in Bing, Edge und MSN einrichten und betreuen.', icon='illu-microsoft-ads.webp', tag='Suchanzeigen'),
    dict(key='coaching', url='/google-ads-coaching/', name='Google Ads Coaching', short='Einzel- und Gruppencoaching mit Christoph und der Adshelden Club für alle, die selbst ran wollen.', icon='illu-coaching.webp', tag='Selbst lernen'),
    dict(key='ki-ads', url='/ki-ads/', name='KI-Ads', short='Werbung dort, wo heute gefragt statt gesucht wird: ChatGPT und Googles KI-Übersichten.', icon='illu-ki-sichtbarkeit.webp', tag='Überblick'),
    dict(key='ugc', url='/ugc-videos/', name='UGC mit Olla', short='Creator-Videos für Meta Ads, YouTube Ads und TikTok, gedreht mit Performance-Blick.', icon='illu-sprechblase.webp', tag='Creator-Videos'),
]
SVC = {s['key']: s for s in SERVICES}
SEA_MENU = ['google-ads-betreuung', 'openai-ads', 'microsoft-ads', 'coaching']
FORM_OPTIONS = [('', 'Bitte wählen (optional)'), ('google-ads-setup', 'Google Ads Setup (einmalig)'), ('google-ads-betreuung', 'Google Ads Betreuung (laufend)'),
                ('openai-ads', 'OpenAI Ads / Werbung in ChatGPT'), ('microsoft-ads', 'Microsoft Ads'), ('ki-ads', 'KI-Ads (Werbung in KI-Antworten)'),
                ('coaching', 'Google Ads Coaching'), ('ugc', 'UGC-Videos mit Olla'), ('unsicher', 'Weiß ich noch nicht')]
GP_URL = 'https://www.google.com/partners/agency?id=4369023044'
def gp_badge(cls=''):
    return f'<a class="gp-badge {cls}" href="{GP_URL}" target="_blank" rel="noopener" data-outbound="google_partner"><img src="{IMG}google-partner-badge.svg" alt="Google Partner" width="152" height="146" loading="lazy"><span class="sr-only"> (Profil bei Google öffnen)</span></a>'

# ------------------------------------------------------------------ Kundenstimmen (Quelle: virtuellehelden.de / adshelden.de)
QUOTES = {
    'sascha': ('Wir konnten die Performance unserer Paid-Search-Kampagnen durch die Zusammenarbeit mit Virtuelle Helden signifikant verbessern. Die mittlerweile mehrjährige Zusammenarbeit ist geprägt durch ein hohes Maß an gegenseitigem Vertrauen. Wir fühlen uns mit unserem Google-Ads-Account hier 100 % gut aufgehoben.', 'Sascha', 'Comcave College · Weiterbildung', 'kunde-sascha-comcave.webp'),
    'stefan': ('Wir arbeiten mittlerweile über zwei Jahre erfolgreich mit Christoph und den Virtuellen Helden zusammen. Die Aufbereitung der Google-Kampagnen, das Consulting, die Keyword-Optimierung und das Reporting sind immer auf einem top professionellen Niveau. Wir haben auch gute Erfolge erzielt – was in der Reisebranche nicht immer ganz einfach ist.', 'Stefan', 'Novareisen · Reisebranche', 'kunde-stefan-novareisen.webp'),
    'sue': ('Sehr angenehme und persönliche Zusammenarbeit. Das Team von Virtuelle Helden begleitet uns schon seit der Gründung. Das Coaching war extrem wertvoll, somit konnten wir intern unsere Expertise erweitern und ausbauen.', 'Sue', '60 Seconds to Napoli · Gastronomie', 'kunde-sue-60-seconds.webp'),
    'robin': ('Mit dem Coaching von Virtuelle Helden gelingt der Einstieg in Google Ads um ein Vielfaches schneller und qualitativer. Das Coaching wird flexibel an individuelle Ziele, Bedürfnisse und Fortschritte angepasst. Die jahrelange Erfahrung ist Gold wert.', 'Robin', 'Olai Interactive · Webdesign-Agentur', 'kunde-robin-olai.webp'),
    'gilian': ('Die Zusammenarbeit mit Christoph war nicht nur fachlich eine große Bereicherung, sondern auch menschlich. Er war jederzeit ansprechbar, hat uns mit viel Geduld begleitet und war mehr als „nur“ ein externer Experte. Dank ihm konnten wir unsere Ergebnisse verbessern und selbst viel dazulernen.', 'Gilian Helstone Endriss', 'Bildungsdienstleister', 'kunde-gilian-endriss.webp'),
}
def quote(k, feature=False):
    t, n, c, p = QUOTES[k]
    return f'''<figure class="card quote{' quote--feature' if feature else ''}"><blockquote>{E(t)}</blockquote>
<figcaption>{img(p, '')}<span><b>{E(n)}</b><small>{E(c)}</small></span></figcaption></figure>'''

# Logo-Links: nur Domains, die per Abruf geprüft wurden (Seitentitel passt). Ohne URL = Link vor Launch ergänzen.
LOGOS = [('comcave-college', 'Comcave College', 'https://www.comcave.de/'), ('novareisen', 'Novareisen', 'https://novareisen.de/'),
         ('60-seconds', '60 Seconds to Napoli', 'https://60secondstonapoli.de/'), ('ommax', 'OMMAX', 'https://www.ommax-digital.com/'),
         ('gfn', 'GFN', 'https://www.gfn.de/'), ('babybay', 'babybay', 'https://www.babybay.de/'),
         ('seocomplete', 'SEO Complete', 'https://seocomplete.de/'), ('flatvisit', 'Flatvisit', 'https://flatvisit.com/')]
LOGOS_MORE = [('nullachtdrei', 'nullacht3', 'https://nullachtdrei.de/'), ('reisenaktuell', 'Reisen Aktuell', 'https://www.reisenaktuell.com/'),
              ('olai', 'Olai Interactive', 'https://olai.de/'), ('racespirit', 'Race Spirit', 'https://racespirit.de/'),
              ('what-digital', 'what.digital', 'https://what.digital/'), ('factory', 'The Factory', ''), ('cn', 'CN', ''),
              ('dudosa', 'dudosa', '')]
try: _LOGO_H = json.load(open(os.path.join(ROOT, 'assets/img/web/_logo_heights.json')))
except Exception: _LOGO_H = {}
def logos(items=LOGOS + LOGOS_MORE, title='Unternehmen, die mit uns arbeiten oder gearbeitet haben'):
    """Laufband von rechts nach links. Jedes Logo bekommt eine optisch ausgeglichene Höhe (_logo_heights.json):
    breite Wortmarken werden flacher, kompakte und feine Logos höher, massive Blöcke etwas kleiner."""
    def one(k, n, u, hidden=False):
        f = "logo-" + k + ".webp"
        h = round(_LOGO_H.get(f, 28) * 1.4, 1)
        im = img(f, '' if hidden else n, extra=f' style="height:{h}px"')
        if hidden:
            return f'<li aria-hidden="true">{im.replace("<img ", "<img aria-hidden=\"true\" ")}</li>' if not u else f'<li aria-hidden="true"><a href="{u}" target="_blank" rel="noopener" tabindex="-1" data-outbound="client_logo">{im}</a></li>'
        return f'<li><a href="{u}" target="_blank" rel="noopener" data-outbound="client_logo">{im}<span class="sr-only"> (Website öffnen)</span></a></li>' if u else f'<li>{im}</li>'
    first = ''.join(one(*x) for x in items)
    clone = ''.join(one(*x, hidden=True) for x in items)
    return f'''<section class="logos" aria-label="Kunden"><div class="wrap"><p class="logos__title">{title}</p></div>
 <div class="marquee"><ul class="marquee__track">{first}{clone}</ul></div></section>'''


COOKIE_BANNER = '''<div class="cc" id="cc" role="dialog" aria-labelledby="cc-title" aria-describedby="cc-text" hidden>
 <h2 class="cc__title" id="cc-title">Cookies &amp; Datenschutz</h2>
 <p class="cc__text" id="cc-text">Notwendige Cookies brauchen wir, damit die Seite funktioniert. Mit deiner Zustimmung nutzen wir außerdem Statistik (Google Analytics) und Marketing (Google Ads, Microsoft Ads), um zu messen, welche Werbung ankommt. Ändern kannst du das jederzeit unter „Cookie-Einstellungen“ im Footer. Mehr dazu in der <a href="https://virtuellehelden.de/datenschutz/">Datenschutzerklärung</a>.</p>
 <div class="cc__prefs" id="cc-prefs" hidden>
  <label class="cc__opt"><input type="checkbox" checked disabled><span><b>Notwendig</b><small>Grundfunktionen wie Navigation und deine Cookie-Auswahl. Immer aktiv.</small></span></label>
  <label class="cc__opt"><input type="checkbox" name="statistics"><span><b>Statistik</b><small>Anonyme Auswertung, wie die Seite genutzt wird (Google Analytics).</small></span></label>
  <label class="cc__opt"><input type="checkbox" name="marketing"><span><b>Marketing</b><small>Messung von Anzeigen und Anfragen aus Google Ads und Microsoft Ads.</small></span></label>
 </div>
 <div class="cc__btns">
  <button type="button" class="btn btn--sm btn--navy" data-cc="necessary">Nur notwendige</button>
  <button type="button" class="btn btn--sm" data-cc="all">Alle akzeptieren</button>
  <button type="button" class="btn btn--sm btn--ghost" data-cc="save" hidden>Auswahl speichern</button>
  <button type="button" class="linklike cc__more" data-cc="settings" aria-expanded="false" aria-controls="cc-prefs">Einstellungen anpassen</button>
 </div>
</div>'''

# ------------------------------------------------------------------ Grundgerüst
def head(m, path):
    title, desc = m['title'], m['desc']
    og = m.get('og', 'og-virtuelle-helden.jpg')
    ld = m.get('ld', [])
    crumbs = m.get('crumbs')
    if crumbs:
        ld = ld + [{"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": n, "item": DOMAIN + u} for i, (n, u) in enumerate([('Startseite', '/')] + crumbs)]}]
    ldh = ''.join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in ld)
    return f'''<!doctype html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<!-- VORSCHAU: noindex/nofollow. Beim Launch entfernen, Canonical bleibt. -->
<meta name="robots" content="{m.get('robots', 'noindex, nofollow')}">
<link rel="canonical" href="{DOMAIN}{path}">
<link rel="alternate" hreflang="de" href="{DOMAIN}{path}">
<link rel="alternate" hreflang="en" href="{DOMAIN}/en{path}">
<link rel="alternate" hreflang="x-default" href="{DOMAIN}{path}">
<script>/* Consent Mode v2: standardmäßig alles abgelehnt, bis eine Auswahl gespeichert ist */
window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}
gtag('consent','default',{{ad_storage:'denied',ad_user_data:'denied',ad_personalization:'denied',analytics_storage:'denied',functionality_storage:'granted',security_storage:'granted',wait_for_update:500}});
window.uetq=window.uetq||[];window.uetq.push('consent','default',{{ad_storage:'denied'}});
try{{var c=JSON.parse(localStorage.getItem('vh_consent'));if(c){{gtag('consent','update',{{analytics_storage:c.statistics?'granted':'denied',ad_storage:c.marketing?'granted':'denied',ad_user_data:c.marketing?'granted':'denied',ad_personalization:c.marketing?'granted':'denied'}});window.uetq.push('consent','update',{{ad_storage:c.marketing?'granted':'denied'}});}}}}catch(e){{}}
</script>
<meta property="og:type" content="{m.get('ogtype', 'website')}">
<meta property="og:locale" content="de_DE">
<meta property="og:site_name" content="Virtuelle Helden">
<meta property="og:title" content="{E(m.get('ogtitle', title))}">
<meta property="og:description" content="{E(desc)}">
<meta property="og:url" content="{DOMAIN}{path}">
<meta property="og:image" content="{DOMAIN}{IMG}{og}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" type="image/png" href="{IMG}favicon.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<!-- Launch: Schriften lokal hosten (DSGVO), statt Google Fonts zu laden -->
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Plus+Jakarta+Sans:wght@600;700;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/css/site.css">
{ldh}
</head>'''

def header(active):
    sea = [SVC[k] for k in SEA_MENU]
    drop = ''.join(f'<a href="{s["url"]}"><strong>{s["name"]}</strong><small>{s["short"]}</small></a>' for s in sea)
    msub = ''.join(f'<li class="sub"><a href="{s["url"]}">{s["name"]}</a></li>' for s in sea)
    def cur(k): return ' aria-current="page"' if active == k else ''
    return f'''<div class="preview-bar"><strong>Entwurf Runde 2</strong> · Vorschau, nicht im Suchindex · Formulare, Buchung &amp; Tracking sind Demos</div>
<header class="site-header">
 <div class="wrap nav">
  <a class="nav__logo" href="/" aria-label="Virtuelle Helden, zur Startseite">{img('virtuelle-helden-logo.png', 'Virtuelle Helden', lazy=False)}</a>
  <nav class="nav__menu" aria-label="Hauptnavigation">
   <ul class="nav__list">
    <li class="has-drop"><button class="nav__link" type="button" aria-expanded="false" aria-controls="drop-sea"{' aria-current="page"' if active == 'sea' else ''}>SEA {CHEV}</button>
     <div class="drop" id="drop-sea">{drop}<a class="drop__all" href="/sea/"><strong>Was ist SEA? Alle Kanäle im Überblick →</strong></a></div></li>
    <li><a class="nav__link" href="/ki-ads/"{cur('ki-ads')}>KI-Ads</a></li>
    <li><a class="nav__link" href="/ugc-videos/"{cur('ugc')}>UGC</a></li>
    <li><a class="nav__link" href="/ueber-uns/"{cur('ueber-uns')}>Über uns</a></li>
    <li><a class="nav__link" href="/referenzen/"{cur('referenzen')}>Referenzen</a></li>
    <li><a class="nav__link" href="/news/"{cur('news')}>News</a></li>
   </ul>
  </nav>
  <div class="lang" translate="no" role="group" aria-label="Sprache / Language"><a class="lang__opt is-active" href="__PATH__" lang="de" hreflang="de" aria-current="true">DE</a><a class="lang__opt" href="/en__PATH__" lang="en" hreflang="en">EN</a></div>
  <a class="btn btn--sm nav__cta" href="/kontakt/" data-cta="header">Erstgespräch vereinbaren</a>
  <button class="nav__toggle" type="button" aria-expanded="false" aria-controls="mnav" aria-label="Menü öffnen"><svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h10"/></svg></button>
 </div>
 <nav class="mnav" id="mnav" aria-label="Mobile Navigation"><div class="wrap"><ul>
  <li><a href="/sea/">SEA</a></li>{msub}
  <li><a href="/ki-ads/">KI-Ads</a></li><li><a href="/ugc-videos/">UGC</a></li>
  <li><a href="/ueber-uns/">Über uns</a></li><li><a href="/referenzen/">Referenzen</a></li><li><a href="/news/">News</a></li></ul>
  <a class="btn" href="/kontakt/" data-cta="mobile_menu">Erstgespräch vereinbaren {ARR}</a></div></nav>
</header>'''

def footer():
    svc = ''.join(f'<li><a href="{SVC[k]["url"]}">{SVC[k]["name"]}</a></li>' for k in SEA_MENU)
    return f'''<footer class="site-footer">
 <div class="wrap">
  <div class="foot">
   <div>{img('virtuelle-helden-logo-negativ-navy.png', 'Virtuelle Helden', cls='foot__logo')}
    <p>Performance Marketing für Suche und KI. Persönlich betreut von unserem erfahrenen Expertenteam.</p>
    {gp_badge('gp-badge--foot')}
   </div>
   <div><h3>SEA</h3><ul>{svc}<li><a href="/sea/">Was ist SEA?</a></li></ul><h3 style="margin-top:24px">Mehr</h3><ul><li><a href="/ki-ads/">KI-Ads</a></li><li><a href="/ugc-videos/">UGC-Videos</a></li></ul></div>
   <div><h3>Agentur</h3><ul><li><a href="/ueber-uns/">Über uns</a></li><li><a href="/referenzen/">Referenzen</a></li><li><a href="/news/">News</a></li><li><a href="/kontakt/">Kontakt</a></li>
    <li><a href="{CLUB}" target="_blank" rel="noopener" data-outbound="adshelden_club">Adshelden Club ↗</a></li><li><a href="{OLLA}" target="_blank" rel="noopener" data-outbound="ugc_portfolio">UGC by Olla ↗</a></li></ul></div>
   <div><h3>Kontakt</h3><ul>
    <li><a href="tel:+491794239133" data-cta="footer_phone">+49 179 423 91 33</a></li>
    <li><a href="mailto:info@virtuellehelden.de" data-cta="footer_mail">info@virtuellehelden.de</a></li>
    <li>Virtuelle Helden Ltd<br>Apostolou Pavlou 16, Floor 2<br>8046 Paphos, Zypern</li></ul></div>
  </div>
  <div class="foot__bottom"><span>© 2026 Virtuelle Helden Ltd</span>
   <span><a href="/impressum/">Impressum</a> · <a href="https://virtuellehelden.de/datenschutz/">Datenschutz</a> · <button type="button" class="linklike" data-cc-open>Cookie-Einstellungen</button></span></div>
 </div>
</footer>'''

def sticky(label='Erstgespräch vereinbaren', href='/kontakt/'):
    return f'<div class="sticky-cta" aria-hidden="false"><a class="btn" href="{href}" data-cta="sticky_mobile">{label} {ARR}</a></div>'

def page(path, m, body, page_type, active='', sticky_cta=True, sticky_label='Erstgespräch vereinbaren', sticky_href='/kontakt/'):
    out = head(m, path) + f'\n<body data-page="{page_type}"{" class=\"has-sticky\"" if sticky_cta else ""}>\n<a class="sr-only" href="#main">Zum Inhalt springen</a>\n' + header(active) + f'\n<main id="main">{body}</main>\n' + footer()
    if sticky_cta: out += sticky(sticky_label, sticky_href)
    out += COOKIE_BANNER
    out = out.replace('__PATH__', path)
    out += '\n<script src="/assets/js/site.js" defer></script>\n</body>\n</html>\n'
    if BASE:
        out = re.sub(r'((?:href|src|action)=")/(?!/)', r'\1' + BASE + '/', out)
        out = out.replace('<html lang="de">', f'<html lang="de" data-base="{BASE}">', 1)
    fp = os.path.join(ROOT, path.strip('/'), 'index.html') if path != '/' else os.path.join(ROOT, 'index.html')
    os.makedirs(os.path.dirname(fp), exist_ok=True)
    open(fp, 'w', encoding='utf-8').write(out)
    print('✓', path)

# ------------------------------------------------------------------ Wiederverwendbare Abschnitte
def hero(h1, lead, eyebrow, visual, crumbs=None, primary=('Erstgespräch vereinbaren', '/kontakt/'), secondary=None, trust=None, note='30 Minuten per Video · kostenlos und unverbindlich', variants=None, cls='', loc='hero', badge=False):
    bc = ''
    if crumbs:
        bc = '<nav class="breadcrumb" aria-label="Brotkrumen"><a href="/">Startseite</a>' + ''.join(f' / <a href="{u}">{n}</a>' if u else f' / <span aria-current="page">{n}</span>' for n, u in crumbs) + '</nav>'
    sec = f'<a class="btn btn--ghost" href="{secondary[1]}" data-cta="{loc}_secondary">{secondary[0]}</a>' if secondary else ''
    tr = ''.join(f'<li>{CHECK}{t}</li>' for t in (trust or []))
    var = f'<script type="application/json" id="hero-variants">{json.dumps(variants, ensure_ascii=False)}</script>' if variants else ''
    if crumbs: cls += ' hero--sub'
    return f'''<section class="hero grain {cls}"><div class="wrap hero__grid">
 <div>{bc}<span class="eyebrow">{eyebrow}</span>
  <h1 data-hero-h1>{h1}</h1>
  <p class="lead" data-hero-lead>{lead}</p>
  <div class="btn-row"><a class="btn" href="{primary[1]}" data-cta="{loc}_primary">{primary[0]} {ARR}</a>{sec}</div>
  {f'<p class="cta-note">{note}</p>' if note else ''}
  <div class="trust-row">{f'<ul class="trust">{tr}</ul>' if tr else ''}{gp_badge('gp-badge--hero') if badge else ''}</div>{var}
 </div>
 <div>{visual}</div>
</div></section>'''

def sec_head(eyebrow, h2, lead='', center=False, hid=''):
    return f'<div class="sec-head{" sec-head--center" if center else ""}"><span class="eyebrow">{eyebrow}</span><h2{f" id=\"{hid}\"" if hid else ""}>{h2}</h2>{f"<p class=\"lead\">{lead}</p>" if lead else ""}</div>'

def cta_band(h2, text, leistung='', loc='cta_band', quotes=('sascha', 'stefan', 'sue'), primary='Erstgespräch vereinbaren', secondary=('Anfrage senden', None)):
    href = '/kontakt/' + (f'?leistung={leistung}' if leistung else '')
    sec_href = '/kontakt/' + (f'?leistung={leistung}' if leistung else '') + '#anfrage'
    faces = ''.join(img(QUOTES[q][3], '') for q in quotes)
    return f'''<div class="cta-band grain"><div><h2>{h2}</h2><p>{text}</p>
 <div class="cta-band__proof">{faces}<span>Persönlich, unkompliziert, zielorientiert – sagen unsere Kunden.</span></div></div>
 <div class="btn-row"><a class="btn btn--navy" href="{href}" data-cta="{loc}">{primary} {ARR}</a><a class="btn btn--ghost" href="{sec_href}" data-cta="{loc}_anfrage">{secondary[0]}</a></div></div>'''

def faq(items, title='Oft gestellte Fragen', eyebrow='FAQ', lead=''):
    det = ''.join(f'<details><summary>{q}</summary><div class="faq__a">{a}</div></details>' for q, a in items)
    return f'<section class="section" id="faq"><div class="wrap">{sec_head(eyebrow, title, lead, center=True)}<div class="faq">{det}</div></div></section>'

def steps(items, cls='steps--4'):
    return f'<ol class="steps {cls}">' + ''.join(f'<li><h3>{t}</h3><p>{d}</p></li>' for t, d in items) + '</ol>'

def checks(items, two=False):
    return f'<ul class="checks{" checks--2" if two else ""}">' + ''.join(f'<li>{i}</li>' for i in items) + '</ul>'

def lead_form(preselect='', fid='anfrage-form'):
    opts = ''.join(f'<option value="{v}">{t}</option>' for v, t in FORM_OPTIONS)
    return f'''<form class="form" id="{fid}" data-lead-form data-preselect="{preselect}" novalidate>
 <div class="form__summary" role="alert" aria-live="assertive"></div>
 <div class="form__row">
  <div class="field"><label for="{fid}-name">Dein Name</label><input id="{fid}-name" name="name" autocomplete="name" required aria-describedby="{fid}-name-err"><span class="field__err" id="{fid}-name-err"></span></div>
  <div class="field"><label for="{fid}-email">E-Mail</label><input id="{fid}-email" name="email" type="email" inputmode="email" autocomplete="email" required aria-describedby="{fid}-email-err"><span class="field__err" id="{fid}-email-err"></span></div>
 </div>
 <div class="field"><label for="{fid}-nachricht">Worum geht’s?</label><textarea id="{fid}-nachricht" name="nachricht" required aria-describedby="{fid}-nachricht-hint {fid}-nachricht-err" placeholder="z. B. Wir sind ein Weiterbildungsträger und möchten über Google Ads mehr Anmeldungen bekommen. Ein Konto gibt es schon."></textarea>
  <span class="field__hint" id="{fid}-nachricht-hint">Ein paar Sätze reichen: Was bietest du an, was ist dein Ziel, gibt es schon Kampagnen?</span><span class="field__err" id="{fid}-nachricht-err"></span></div>
 <div class="form__row">
  <div class="field"><label for="{fid}-website">Website <span class="opt">(optional)</span></label><input id="{fid}-website" name="website" inputmode="url" autocomplete="url" placeholder="www.deine-firma.de" aria-describedby="{fid}-website-err"><span class="field__err" id="{fid}-website-err"></span></div>
  <div class="field"><label for="{fid}-leistung">Gewünschte Leistung <span class="opt">(optional)</span></label><select id="{fid}-leistung" name="leistung">{opts}</select></div>
 </div>
 <button class="btn btn--navy" type="submit">Anfrage senden {ARR}</button>
 <p class="privacy">Wir nutzen deine Angaben nur, um deine Anfrage zu beantworten. Mehr dazu in der <a href="https://virtuellehelden.de/datenschutz/">Datenschutzerklärung</a>.</p>
</form>'''

def booking_widget():
    return '''<div class="booking" data-booking>
 <span class="demo-flag">Demo · später TidyCal</span>
 <div><p class="small muted" style="margin:0 0 8px">1. Tag wählen</p><div class="days" role="group" aria-label="Tag wählen"></div></div>
 <div><p class="small muted" style="margin:0 0 8px">2. Uhrzeit wählen</p><div class="slots" role="group" aria-label="Uhrzeit wählen"><p class="small muted" style="grid-column:1/-1;margin:0">Bitte zuerst einen Tag auswählen.</p></div></div>
 <button class="btn" type="button" data-confirm disabled>Erstgespräch verbindlich buchen <span class="arr" aria-hidden="true">→</span></button>
 <p class="privacy">Im Live-Betrieb öffnet sich hier der Kalender. Als Lead zählt erst die abgeschlossene Buchung, nicht der Klick.</p>
</div>'''

def contact_section(preselect='', title='Lass uns über dein Vorhaben sprechen', lead='Such dir aus, was dir lieber ist: ein kurzes Videogespräch oder eine schriftliche Anfrage. Wir melden uns persönlich – kein Callcenter, kein Vertriebsteam.', sid='kontakt'):
    return f'''<section class="section section--white" id="{sid}"><div class="wrap">
 {sec_head('Kontakt', title, lead)}
 <div class="contact">
  <div class="card card--elev"><h3>Erstgespräch vereinbaren</h3>
   <p>30 Minuten per Video mit jemandem aus unserem Team. Wir schauen uns deine Situation an und sagen dir ehrlich, ob und wie wir helfen können.</p>
   {booking_widget()}
   <div class="or">oder direkt</div>
   <div class="contact-direct"><a href="tel:+491794239133" data-cta="contact_phone">+49 179 423 91 33</a><a href="mailto:info@virtuellehelden.de" data-cta="contact_mail">info@virtuellehelden.de</a></div>
  </div>
  <div class="card card--elev" id="anfrage"><span class="demo-flag">Demo · keine echte Übermittlung</span><h3>Anfrage senden</h3>
   <p>Drei Pflichtfelder, mehr brauchen wir nicht. Du bekommst eine Antwort von uns persönlich.</p>
   {lead_form(preselect)}
  </div>
 </div></div></section>'''

# Stand der Werbemöglichkeiten in KI-Umgebungen (Deutschland). Vor Launch erneut prüfen.
KI_CHANNELS = [
    ('live', 'Live in Deutschland', 'ChatGPT', 'OpenAI Ads', 'Seit dem 24. August 2026 zeigt ChatGPT auch in Deutschland Anzeigen, gekennzeichnet unter der Antwort. Buchbar über den Ads Manager von OpenAI, auch ohne Agentur.', '/openai-ads/', 'Zu OpenAI Ads'),
    ('live', 'Live in Deutschland', 'Google: KI-Übersichten', 'Google Ads', 'Deine Such-, Shopping- und Performance-Max-Anzeigen können über und unter den KI-Übersichten erscheinen. Anzeigen direkt in der Übersicht gibt es bisher nur auf Englisch in ausgewählten Ländern.', '/setup-management/', 'Zu Google Ads'),
    ('soon', 'Noch nicht in DE', 'Google AI Mode', 'Google Ads', 'Im KI-Modus der Google-Suche testet Google Anzeigen, zuerst in den USA. Für Deutschland gibt es noch keinen Termin. Gebucht wird später voraussichtlich über Google Ads.', '', ''),
    ('soon', 'Offen', 'Gemini-App', 'noch kein Angebot', 'In der Gemini-App gibt es bisher keine Werbung. Google hat Anzeigen dort aber ausdrücklich nicht ausgeschlossen. Wir beobachten das und melden uns, sobald es konkret wird.', '', ''),
]
def ki_channels():
    out = ''
    for st, label, name, via, text, url, cta in KI_CHANNELS:
        link = f'<a class="link-arrow" href="{url}">{cta} {LARR}</a>' if url else ''
        out += f'<div class="card kch kch--{st}"><span class="kch__st">{label}</span><h3>{name}</h3><p class="kch__via">Gebucht über: <b>{via}</b></p><p>{text}</p>{link}</div>'
    return f'<div class="kch-grid">{out}</div><p class="small muted" style="margin-top:16px">Stand: November 2026. Der Markt bewegt sich schnell, deshalb prüfen wir diese Übersicht regelmäßig.</p>'

def chat_visual():
    return '''<div class="chat" role="img" aria-label="Illustration: Unter einer KI-Antwort in einem Chat erscheint eine gekennzeichnete Anzeige.">
 <p class="chat__q">Welche Weiterbildung zum Online-Marketing passt für Berufseinsteiger?</p>
 <div class="chat__a"><span class="chat__label chat__label--org">Antwort der KI</span>
  <p style="margin:0 0 4px">Für den Einstieg eignen sich berufsbegleitende Kurse mit Praxisprojekten. Achte auf Förderfähigkeit, feste Ansprechpartner und echte Kampagnen statt reiner Theorie …</p>
  <span class="chat__label chat__label--paid">● Anzeige unter der Antwort</span>
  <div class="chat__ad"><i>DA</i><span><b>Deine Akademie</b><small>Online-Marketing-Kurs, Start jeden Monat · Gesponsert</small></span></div></div>
</div>'''

def duo():
    return f'''<div class="duo">
 <div class="duo__badge">{img('favicon.png', '', lazy=False)}Olla &amp; Christoph · Gründer</div>
 <figure>{img('olla-gerber-ugc-creator.webp', 'Olla Gerber, Gründerin von Virtuelle Helden', prio=True, lazy=False)}<figcaption>Olla<span>Performance Marketing &amp; UGC</span></figcaption></figure>
 <figure>{img('christoph-poessnicker-google-ads.webp', 'Christoph Pössnicker, Gründer von Virtuelle Helden, mit Basketball in Google-Farben', prio=True, lazy=False)}<figcaption>Christoph<span>Performance Marketing &amp; AI</span></figcaption></figure>
</div>'''

def svc_card(s, extra=''):
    return f'''<a class="card card--link" href="{s['url']}" data-cta="service_card_{s['key']}">{img(s['icon'], '', cls='card__icon')}<span class="tag">{s['tag']}</span>
<h3>{s['name']}</h3><p>{s['short']}</p>{extra}<span class="link-arrow">Mehr erfahren<span class="sr-only"> zu {s['name']}</span> {LARR}</span></a>'''

def services_block(h_tag='h2'):
    ga, ki = SVC['google-ads-betreuung'], SVC['ki-ads']
    rest = ''.join(svc_card(SVC[k]) for k in ['openai-ads', 'microsoft-ads', 'coaching', 'ugc'])
    return f'''<div class="svc-feature">
 <a class="card card--link card--ads" href="{ga['url']}" data-cta="service_feature_google">{img(ga['icon'], '', cls='card__icon')}<span class="tag">Kernleistung</span>
  <h3>Google Ads</h3><p>Wir bauen dein Konto sauber auf oder übernehmen die laufende Betreuung. Mit Tracking, das zeigt, welche Klicks Anfragen bringen, und Ansprechpartnern, die selbst in deinem Konto arbeiten.</p>
  <ul><li>Einmaliges Setup oder laufende Betreuung</li><li>Suche, Shopping, Performance Max, YouTube</li><li>Kostenloser Account-Check vorab</li></ul>
  <span class="link-arrow">Mehr zu Google Ads {LARR}</span></a>
 <a class="card card--link card--ki" href="{ki['url']}" data-cta="service_feature_ki_ads">{img(ki['icon'], '', cls='card__icon')}<span class="tag tag--gold">Neu · Werbung in KI-Antworten</span>
  <h3>KI-Ads</h3><p>Viele fragen inzwischen ChatGPT, bevor sie googeln. Wo du dort heute schon werben kannst, was in Deutschland geht und was noch kommt: Wir sortieren das für dich und starten den ersten Test.</p>
  <ul><li>ChatGPT-Werbung über OpenAI Ads</li><li>Anzeigen rund um Googles KI-Übersichten</li><li>Gemini und neue Formate im Blick</li></ul>
  <span class="link-arrow">Mehr zu KI-Ads {LARR}</span></a>
</div>
<div class="grid grid--4" style="margin-top:var(--s5)">{rest}</div>
<div class="quickfind"><span>Direkt zu:</span>
 <a class="chip" href="/setup-management/#setup">Google Ads Setup</a><a class="chip" href="/setup-management/#betreuung">Google Ads Betreuung</a>
 <a class="chip" href="/sea/">Was ist SEA?</a><a class="chip" href="/google-ads-coaching/#adshelden-club">Adshelden Club</a></div>'''

NEWS = [
    dict(slug='werbung-in-ki-antworten', cat='KI-Ads', color='teal', icon='illu-ki-sichtbarkeit.webp', read='7 Min.',
         title='Werbung in KI-Antworten: Wo du in Deutschland heute schon werben kannst',
         teaser='ChatGPT, Googles KI-Übersichten, Gemini und Microsoft: ein nüchterner Überblick, was buchbar ist, was getestet wird und was bisher nur Gerücht ist.',
         svc='ki-ads', author='christoph'),
    dict(slug='werbung-in-chatgpt', cat='OpenAI Ads', color='gold', icon='illu-openai-ads.webp', read='8 Min.',
         title='Werbung in ChatGPT: Was OpenAI Ads sind und für wen sich ein Test lohnt',
         teaser='Wo die Anzeigen erscheinen, wer sie sieht, was ein Test kostet und welche fünf Fragen du vor dem ersten Euro klären solltest.',
         svc='openai-ads', author='christoph'),
    dict(slug='performance-marketing-und-ki', cat='Google Ads', color='navy', icon='illu-google-ads-management.webp', read='6 Min.',
         title='Performance Marketing und KI: Was sich ändert und was gleich bleibt',
         teaser='Automatische Gebote, KI-Übersichten, Werbung im Chat. Warum die Grundregeln trotzdem dieselben sind und wo du jetzt genauer hinschauen solltest.',
         svc='google-ads-betreuung', author='christoph'),
    dict(slug='ugc-fuer-meta-ads', cat='UGC', color='teal', icon='illu-sprechblase.webp', read='6 Min.',
         title='UGC für Meta Ads und YouTube: So testest du Creator-Videos richtig',
         teaser='Warum ein gutes UGC-Video selten reicht, wie viele Hooks du brauchst und woran du nach zwei Wochen erkennst, was funktioniert.',
         svc='ugc', author='olla'),
    dict(slug='microsoft-ads-als-ergaenzung', cat='Microsoft Ads', color='navy', icon='illu-microsoft-ads.webp', read='5 Min.',
         title='Microsoft Ads als Ergänzung zu Google Ads: Wann sich der zweite Suchkanal lohnt',
         teaser='Warum der Import aus Google Ads ein guter Start ist, aber nicht das Ende. Und woran du erkennst, ob Microsoft Ads für dich passt.',
         svc='microsoft-ads', author='christoph'),
]
def post_card(n, feature=False):
    return f'''<a class="post{' post--feature' if feature else ''}" href="/news/{n['slug']}/" data-cta="news_card" data-cat="{n['cat']}">
 <div class="post__img post__img--{n['color']}">{img(n['icon'], '')}</div>
 <div class="post__body"><div class="post__meta"><span class="tag">{n['cat']}</span><span class="tag tag--draft">Entwurf</span></div>
 <h3>{n['title']}</h3><p>{n['teaser']}</p><span class="link-arrow">Beitrag lesen {LARR}</span></div></a>'''

ORG_LD = {"@context": "https://schema.org", "@type": "ProfessionalService", "name": "Virtuelle Helden", "legalName": "Virtuelle Helden Ltd", "url": DOMAIN + "/",
          "address": {"@type": "PostalAddress", "streetAddress": "Apostolou Pavlou 16, Floor 2", "postalCode": "8046", "addressLocality": "Paphos", "addressCountry": "CY"},
          "logo": DOMAIN + IMG + "virtuelle-helden-logo.png", "email": "info@virtuellehelden.de", "telephone": "+491794239133",
          "description": "Performance-Marketing-Agentur für Google Ads, OpenAI Ads, Microsoft Ads und Werbung in KI-Antworten.",
          "founder": [{"@type": "Person", "name": "Olla Gerber"}, {"@type": "Person", "name": "Christoph Pössnicker"}],
          "areaServed": ["DE", "AT", "CH"], "sameAs": ["https://www.instagram.com/virtuellehelden/"]}
def svc_ld(name, path, desc):
    return [{"@context": "https://schema.org", "@type": "Service", "name": name, "serviceType": name, "description": desc,
             "provider": {"@type": "Organization", "name": "Virtuelle Helden", "url": DOMAIN + "/"}, "areaServed": ["DE", "AT", "CH"], "url": DOMAIN + path}]

# Abgrenzung "kein SEO / kein GEO": gemeinsame Antworten, auf Startseite, SEA- und KI-Ads-Seite genutzt
FAQ_NO_SEO = ('Macht ihr auch SEO oder KI-Sichtbarkeit im organischen Sinne (GEO)?', '<p>Nein. Wir machen ausschließlich <strong>bezahlte Werbung</strong>: Google Ads, OpenAI Ads, Microsoft Ads und weitere Werbeformen in KI-Umgebungen. Suchmaschinenoptimierung (SEO) und die Optimierung dafür, in KI-Antworten organisch genannt zu werden (oft GEO genannt), bieten wir nicht an.</p>')
FAQ_KI_VS_GEO = ('Was ist der Unterschied zwischen KI-Ads und GEO?', '<p>Bei <strong>KI-Ads</strong> bezahlst du dafür, dass deine Anzeige gekennzeichnet neben oder unter einer KI-Antwort erscheint, etwa in ChatGPT oder bei Googles KI-Übersichten. Du steuerst Budget, Zielgruppe und Anzeigentext selbst und siehst genau, was es bringt.</p><p>Bei <strong>GEO</strong> (Generative Engine Optimization) geht es darum, dass die KI dich in ihrer Antwort von sich aus erwähnt. Das läuft über Inhalte, Website und Erwähnungen im Netz und lässt sich nicht kaufen. Das ist nicht unser Bereich, wir konzentrieren uns auf die bezahlte Seite.</p>')
FAQ_HOME = [
    FAQ_NO_SEO,
    FAQ_KI_VS_GEO,
    ('Was heißt eigentlich SEA?', '<p>SEA steht für Search Engine Advertising, also bezahlte Anzeigen in Suchmaschinen. Du kennst sie als die Einträge mit dem Hinweis „Gesponsert“ über und unter den Suchergebnissen. Inzwischen gehören für uns auch Anzeigen in KI-Assistenten wie ChatGPT dazu, weil sie nach demselben Prinzip funktionieren: Jemand hat eine Frage, und du bist mit der passenden Antwort da. <a href="/sea/">Mehr zu SEA</a></p>'),
    ('Gibt es schon Werbung in Gemini?', '<p>In der Gemini-App bisher nicht (Stand November 2026). Google hat Anzeigen dort aber nicht ausgeschlossen. Schon heute erscheinen Google-Ads-Anzeigen über und unter den KI-Übersichten in der Google-Suche. Den aktuellen Stand fassen wir auf der Seite <a href="/ki-ads/">KI-Ads</a> zusammen.</p>'),
    ('Wie startet eine Zusammenarbeit?', '<p>Mit einem kostenlosen Erstgespräch. Hast du schon ein Google-Ads-Konto, schauen wir es uns vorab an und besprechen, wo wir Potenzial sehen. Danach bekommst du ein individuelles Angebot.</p>'),
    ('Macht ihr auch Meta Ads?', '<p>Die Kampagnen bei Meta oder TikTok betreuen wir nicht. Olla dreht aber <a href="/ugc-videos/">UGC-Videos</a>, die genau für diese Anzeigen gemacht sind, und liefert sie so, dass du oder deine Agentur sie direkt testen können.</p>'),
    ('Ist Google Ads nicht Geldverschwendung?', '<p>Nicht, wenn Struktur, Keywords und Tracking stimmen. Geld geht meistens dort verloren, wo Anzeigen auf zu breite Suchbegriffe laufen oder niemand misst, welche Klicks zu Anfragen führen. Genau das schauen wir uns im Erstgespräch mit dir an.</p>'),
]

# =================================================================== SEITEN
def build_home():
    body = hero(
        'Performance Marketing für <span class="hl">Suche und KI</span>',
        'Wir bringen deine Anzeigen dorthin, wo deine Kunden fragen: in die Google-Suche, zu Microsoft und neuerdings auch in ChatGPT. Persönlich betreut von einem erfahrenen Expertenteam.',
        'Performance-Marketing-Agentur', duo(), secondary=('SEA-Leistungen ansehen', '/sea/'),
        trust=['Gegründet von Ex-Googlern', 'Über 7 Jahre Erfahrung als Agentur'], badge=True)
    body += logos()
    body += f'''<section class="section" id="leistungen"><div class="wrap">
 {sec_head('Leistungen', 'Unsere Superkräfte', 'Die Basis ist das, was wir seit Jahren jeden Tag machen: Suchanzeigen, die sich rechnen. Neu dazugekommen ist Werbung dort, wo Menschen heute eine KI fragen.')}
 {services_block()}
</div></section>'''
    body += f'''<section class="section section--white" id="ueber-uns"><div class="wrap team">
 <div class="team__photo">{img('olla-christoph-virtuelle-helden.webp', 'Olla und Christoph, die Gründer von Virtuelle Helden')}
  <div class="team__sticker">Persönlich, unkompliziert, zielorientiert.<span>Unser Motto seit Tag eins</span></div></div>
 <div><span class="eyebrow">Über uns</span><h2>Hi, wir sind Virtuelle Helden</h2>
  <p class="lead">Gegründet haben uns Olla und Christoph, die beide bei Google Unternehmen und Agenturen bei ihren Kampagnen betreut haben. Seit über sieben Jahren machen wir das unter eigenem Namen, heute als Team aus vier Leuten.</p>
  <p>Bei uns sprichst du mit den Menschen, die auch in deinem Konto arbeiten. Keine Weitergabe an wechselnde Ansprechpartner, keine Präsentationen voller Fachbegriffe. Wir sagen dir offen, was funktioniert, was nicht – und was wir selbst noch testen.</p>
  <div class="stats"><div class="stat"><b>Ex-Googler</b><span>Beide waren bei Google Ansprechpartner für Unternehmen und Agenturen</span></div>
   <div class="stat"><b>5 Mio. €</b><span>Werbebudget, das wir pro Jahr für Kunden steuern</span></div>
   <div class="stat"><b>100 % remote</b><span>Mit Sitz auf Zypern, für Kunden im DACH-Raum</span></div></div>
  <div class="people">
   <a class="person" href="/ugc-videos/" data-cta="team_olla">{img('olla-gerber-ugc-creator.webp', '')}<span><b>Olla</b><small>Performance Marketing seit 2018, produziert UGC-Videos für Marken →</small></span></a>
   <a class="person" href="/google-ads-coaching/" data-cta="team_christoph">{img('christoph-poessnicker-google-ads.webp', '')}<span><b>Christoph</b><small>Google Ads &amp; Microsoft Ads, Coach im Adshelden Club →</small></span></a>
  </div>
  <p style="margin-top:24px"><a class="link-arrow" href="/ueber-uns/">Mehr über uns {LARR}</a></p>
 </div></div></section>'''
    body += f'''<section class="section section--tint" id="referenzen"><div class="wrap">
 {sec_head('Referenzen', 'Das sagen unsere Lieblingskunden', 'Viele unserer Kunden sind seit Jahren dabei. Hier erzählen drei von ihnen, wie die Zusammenarbeit läuft.')}
 <div class="grid grid--3">{quote('sascha', True)}{quote('stefan')}{quote('sue')}</div>
 <p style="margin-top:32px;display:flex;flex-wrap:wrap;gap:16px;align-items:center"><a class="btn" href="/kontakt/" data-cta="after_testimonials">Erstgespräch vereinbaren {ARR}</a><a class="link-arrow" href="/referenzen/">Alle Referenzen {LARR}</a></p>
</div></section>'''
    posts = ''.join(post_card(n) for n in NEWS[:3])
    body += f'''<section class="section section--white"><div class="wrap">
 <div style="display:flex;flex-wrap:wrap;justify-content:space-between;align-items:flex-end;column-gap:16px">{sec_head('News', 'Aktuelles aus Suche und KI').replace('class="sec-head"','class="sec-head" style="margin-bottom:16px"')}<a class="link-arrow sec-link" href="/news/">Alle Beiträge {LARR}</a></div>
 <div class="grid grid--3">{posts}</div></div></section>'''
    body += faq(FAQ_HOME)
    body += contact_section()
    page('/', dict(title='Performance Marketing Agentur für Suche & KI | Virtuelle Helden',
                   desc='Google Ads, OpenAI Ads und Microsoft Ads: Unser Expertenteam, gegründet von zwei Ex-Googlern, betreut deine Kampagnen persönlich, auch für Werbung in KI-Antworten. Jetzt Erstgespräch vereinbaren.',
                   ld=[ORG_LD]), body, 'home')

def build_sea():
    cards = ''.join(svc_card(SVC[k]) for k in SEA_MENU)
    body = f'''<section class="hero grain page-hero"><div class="wrap" style="position:relative;z-index:1">
 <nav class="breadcrumb" aria-label="Brotkrumen"><a href="/">Startseite</a> / <span aria-current="page">SEA</span></nav>
 <span class="eyebrow">SEA · Suchmaschinenwerbung</span><h1>SEA: Anzeigen für Menschen, die gerade nach dir suchen</h1>
 <p class="lead">SEA steht für Search Engine Advertising. Gemeint sind bezahlte Anzeigen, die erscheinen, wenn jemand bei Google, Bing oder inzwischen auch in ChatGPT nach etwas fragt, das du anbietest. Du zahlst für Aufmerksamkeit in genau dem Moment, in dem Bedarf da ist.</p>
 <div class="btn-row"><a class="btn" href="/kontakt/" data-cta="hero_primary">Erstgespräch vereinbaren {ARR}</a><a class="btn btn--ghost" href="#kanaele" data-cta="hero_secondary">Zu den Kanälen</a></div></div></section>
<section class="section" id="kanaele" style="padding-top:48px"><div class="wrap">
 {sec_head('Unsere SEA-Kanäle', 'Wo wir deine Anzeigen schalten', 'Google Ads ist unser Schwerpunkt. OpenAI Ads und Microsoft Ads ergänzen ihn. Und wer lieber selbst lernt, bekommt bei Christoph ein Coaching.')}
 <div class="grid grid--4">{cards}</div>
 <a class="card card--link card--ki" style="margin-top:var(--s4);display:grid;gap:8px" href="/ki-ads/" data-cta="sea_ki_ads"><span class="tag tag--gold">Überblick</span><h3 style="margin:0">KI-Ads: Was geht in ChatGPT, Googles KI-Übersichten und Gemini?</h3><p style="margin:0">Der aktuelle Stand für Deutschland, Kanal für Kanal. Mit ehrlicher Einordnung, was davon schon buchbar ist.</p><span class="link-arrow">Zur Übersicht {LARR}</span></a>
</div></section>
<section class="section section--white"><div class="wrap split">
 <div>{sec_head('Kurz erklärt', 'So funktioniert SEA')}
  <p>Du legst fest, bei welchen Suchanfragen deine Anzeige erscheinen soll, wie viel dir ein Klick wert ist und wohin er führt. Jedes Mal, wenn jemand sucht, entscheidet eine Auktion, welche Anzeigen in welcher Reihenfolge gezeigt werden. Dabei zählt nicht nur das Gebot, sondern auch, wie gut Anzeige und Zielseite zur Suche passen.</p>
  <p>Bezahlt wird meistens pro Klick. Der große Vorteil: Du siehst schwarz auf weiß, welche Suchbegriffe Anfragen oder Verkäufe bringen, und kannst dein Budget dorthin lenken.</p></div>
 <div class="card card--elev"><h3>SEA oder SEO?</h3><p><strong>SEA</strong> sind die bezahlten, als „Gesponsert“ gekennzeichneten Anzeigen. Sie sind sofort sichtbar und laufen so lange, wie du Budget einsetzt.</p><p><strong>SEO</strong> ist die Arbeit an den unbezahlten Suchergebnissen. Das dauert länger und läuft über Inhalte, Technik und Verlinkungen.</p>
  <p style="margin:0"><strong>Wir machen ausschließlich SEA</strong>, also bezahlte Werbung. SEO und organische Optimierung für KI-Antworten (GEO) bieten wir nicht an.</p></div>
</div></section>
<section class="section"><div class="wrap">
 {sec_head('Für wen', 'Wann SEA besonders gut passt')}
 <div class="grid grid--3">
  <div class="card"><h3>Es wird nach deinem Angebot gesucht</h3><p>Weiterbildung, Reisen, Handwerk, Software, Onlineshop: Wenn Menschen aktiv nach Lösungen suchen, kannst du genau dort auftauchen.</p></div>
  <div class="card"><h3>Du willst schnell Ergebnisse sehen</h3><p>Anzeigen laufen ab dem ersten Tag. Nach wenigen Wochen weißt du, welche Suchbegriffe sich lohnen und welche nicht.</p></div>
  <div class="card"><h3>Du willst wissen, was dein Geld bringt</h3><p>Mit sauberem Tracking siehst du pro Kampagne, was eine Anfrage oder ein Verkauf kostet. Das macht Entscheidungen einfacher.</p></div>
 </div></div></section>
<section class="section section--white"><div class="wrap">{cta_band('Welcher Kanal passt zu dir?', 'Erzähl uns im Erstgespräch kurz, wo du stehst. Wir sagen dir, womit wir anfangen würden, auch wenn das heißt, erst einmal nichts zu buchen.')}</div></section>'''
    body += faq([FAQ_NO_SEO, ('Welcher SEA-Kanal ist der wichtigste?', '<p>Für fast alle Unternehmen in Deutschland ist es Google Ads, weil dort mit Abstand am meisten gesucht wird. Microsoft Ads und OpenAI Ads sind gute Ergänzungen, wenn Google stabil läuft.</p>'),
                 ('Wie viel Budget brauche ich?', '<p>Das hängt von deiner Branche und den Klickpreisen ab. Im Erstgespräch schätzen wir mit dir ab, welches Budget nötig ist, damit nach einigen Wochen belastbare Zahlen vorliegen.</p>')], 'Fragen zu SEA')
    page('/sea/', dict(title='SEA Agentur: Google Ads, OpenAI Ads & Microsoft Ads | Virtuelle Helden',
                       desc='Was ist SEA und welcher Kanal passt zu dir? Wir betreuen Google Ads, OpenAI Ads und Microsoft Ads und bieten Google Ads Coaching. Ausschließlich bezahlte Werbung, kein SEO.',
                       crumbs=[('SEA', '/sea/')]), body, 'service_overview', 'sea')

def build_ki():
    body = hero('KI-Ads: Werbung in ChatGPT &amp; Co.',
                'Immer mehr Menschen fragen eine KI, bevor sie suchen. Seit 2026 kannst du dort gezielt werben: in ChatGPT und rund um Googles KI-Übersichten. Wir zeigen dir, welche Möglichkeiten es in Deutschland schon gibt, welche gerade kommen, und starten mit dir den ersten Test.',
                'KI-Ads · Werbung in KI-Antworten', chat_visual(), crumbs=[('KI-Ads', None)],
                primary=('Erstgespräch vereinbaren', '/kontakt/?leistung=ki-ads'), secondary=('Was geht schon?', '#kanaele'),
                trust=['Nur bezahlte Werbung, kein SEO', 'Stand November 2026', 'Erfahrung aus Google &amp; Microsoft Ads'])
    body += f'''<section class="section section--white" id="kanaele"><div class="wrap">
 {sec_head('Kanal für Kanal', 'Wo du in KI-Umgebungen werben kannst', 'Kurz und ohne Hype: was in Deutschland buchbar ist, was getestet wird und was bisher nur angekündigt ist.')}
 {ki_channels()}
</div></section>
<section class="section"><div class="wrap split">
 <div>{sec_head('Warum jetzt', 'Neue Kanäle sind am Anfang oft günstiger')}
  <p>Wenn ein Werbekanal neu ist, sind meist wenige Mitbewerber dort. Das kann zu niedrigeren Preisen führen, muss es aber nicht. Wer früh testet, lernt, wie Nutzer im Chat auf Anzeigen reagieren, bevor alle anderen auch da sind.</p>
  <p>Gleichzeitig gilt: Ein neuer Kanal ersetzt keine funktionierende Google-Ads-Kampagne. Wir empfehlen KI-Ads als Test neben dem, was schon läuft, mit festem Budget und klaren Kriterien.</p></div>
 <div class="card card--elev"><h3>Was wir für dich übernehmen</h3>
  {checks(['Einschätzung, ob und wo deine Kunden in KI-Assistenten fragen', 'Einrichtung von OpenAI Ads inklusive Conversion-Messung', 'Prüfung deiner Google-Kampagnen für die Plätze rund um die KI-Übersichten', 'Anzeigentexte und Landingpages, die zu einem Chat-Gespräch passen', 'Auswertung nach dem Test und eine klare Empfehlung'])}</div>
</div></section>
<section class="section section--white"><div class="wrap">
 <div class="callout" style="margin-top:0"><p><strong>Wichtig zur Abgrenzung:</strong> Wir machen bezahlte Werbung in KI-Umgebungen. Wir optimieren nicht dafür, dass eine KI dich in ihrer Antwort von sich aus nennt (das wird oft GEO oder KI-SEO genannt). Das ist ein eigenes Fachgebiet, das wir bewusst nicht anbieten.</p></div>
 <div style="margin-top:48px">{cta_band('Lohnt sich Werbung in KI-Antworten für dich?', 'In 30 Minuten schätzen wir gemeinsam ein, ob ein Test sinnvoll ist, in welchem Kanal und mit welchem Budget.', 'ki-ads', 'ki_cta_band')}</div>
</div></section>'''
    body += faq([
        FAQ_KI_VS_GEO,
        FAQ_NO_SEO,
        ('Kommen Anzeigen in Gemini?', '<p>Stand November 2026 gibt es in der Gemini-App keine Werbung. Google hatte Pläne dafür zunächst dementiert, später aber erklärt, Anzeigen in Gemini seien nicht ausgeschlossen. Ein Starttermin, Formate oder Preise sind nicht bekannt. Sobald sich das ändert, aktualisieren wir diese Seite.</p>'),
        ('Gibt es Anzeigen in Googles KI-Übersichten?', '<p>In Deutschland erscheinen Anzeigen über und unter den KI-Übersichten. Dafür brauchst du keine eigene Kampagne, es reichen gut aufgestellte Such-, Shopping- oder Performance-Max-Kampagnen. Anzeigen direkt in der Übersicht und im KI-Modus testet Google bisher in anderen Ländern.</p>'),
        ('Was kostet ein Test?', '<p>In ChatGPT startest du ab einem kleinen Tagesbudget. Sinnvoll ist ein Budget, mit dem nach einigen Wochen genug Daten für eine Entscheidung vorliegen. Die Größenordnung besprechen wir im Erstgespräch.</p>'),
    ], 'Fragen zu KI-Ads')
    body += '<section class="section section--white" style="padding-top:0"><div class="wrap"><p class="muted">Weiterlesen: <a href="/news/werbung-in-ki-antworten/">Werbung in KI-Antworten: Wo du in Deutschland heute schon werben kannst</a></p></div></section>'
    page('/ki-ads/', dict(title='KI-Ads: Werbung in ChatGPT & Googles KI-Übersichten | Virtuelle Helden',
                          desc='Wo kannst du in KI-Antworten werben? ChatGPT, Googles KI-Übersichten und Gemini: der aktuelle Stand für Deutschland und wie wir deinen ersten Test aufsetzen.',
                          crumbs=[('KI-Ads', '/ki-ads/')],
                          ld=svc_ld('Werbung in KI-Antworten (KI-Ads)', '/ki-ads/', 'Beratung und Umsetzung bezahlter Werbung in KI-Umgebungen wie ChatGPT und Google KI-Übersichten.')), body, 'service_ki_ads', 'ki-ads', sticky_href='/kontakt/?leistung=ki-ads')

def build_openai():
    facts = '''<div class="facts"><h3>Stand November 2026: Das ist bestätigt</h3><ul>
 <li>ChatGPT zeigt seit dem 24. August 2026 auch in Deutschland, Österreich und der Schweiz Anzeigen – als Teil des Starts in 31 europäischen Märkten.</li>
 <li>Anzeigen sehen erwachsene Nutzer der Tarife Free und Go. Plus, Pro, Business, Enterprise und Edu bleiben werbefrei.</li>
 <li>Die Anzeigen erscheinen klar gekennzeichnet unter der Antwort. Die Antwort selbst wird davon laut OpenAI nicht beeinflusst.</li>
 <li>In EWR und Schweiz ist personalisierte Werbung zunächst aus. Ausgespielt wird nach Gesprächskontext, Standort und Sprache – nicht nach Chatverlauf oder Erinnerungen.</li>
 <li>Formate: Anzeigen mit Titel, Text und Bild, eine Variante mit mehreren Bildern (Beta) sowie Produktanzeigen aus einem Produktfeed.</li>
 <li>Gebucht wird über den Ads Manager von OpenAI, auch als Selbstbuchung für Unternehmen in Europa.</li></ul>
 <p class="src">Quellen: OpenAI-Ankündigungen und Hilfe-Center (openai.com, help.openai.com). Vor Launch der Seite erneut prüfen – der Kanal entwickelt sich schnell.</p></div>'''
    body = hero('OpenAI Ads: Werbung in ChatGPT vorbereiten und testen',
                'ChatGPT zeigt jetzt auch in Deutschland Anzeigen. Ob das für dich ein sinnvoller Kanal ist, hängt von deinem Angebot ab. Wir helfen dir, das herauszufinden – und bereiten den Einstieg und einen ersten, klar abgegrenzten Test mit dir vor.',
                'OpenAI Ads · ChatGPT-Werbung', chat_visual(), crumbs=[('SEA', '/sea/'), ('OpenAI Ads', None)],
                primary=('Erstgespräch vereinbaren', '/kontakt/?leistung=openai-ads'), secondary=('Was ist bestätigt?', '#fakten'),
                trust=['Beratung & Vorbereitung', 'Test mit klaren Kriterien', 'Erfahrung aus Google & Microsoft Ads'])
    body += f'''<section class="section section--white" id="fakten"><div class="wrap split">
 <div>{sec_head('Der Kanal', 'Was OpenAI Ads sind – und was nicht')}
  <p>OpenAI Ads sind bezahlte Anzeigen in ChatGPT. Sie erscheinen, wenn eine Unterhaltung zu deinem Angebot passt, und stehen getrennt unter der Antwort. Du kaufst damit also <strong>keinen Platz in der Antwort</strong>, sondern eine klar gekennzeichnete Anzeige daneben. Welche anderen KI-Kanäle es gibt, zeigt unsere Übersicht zu <a href="/ki-ads/">KI-Ads</a>.</p>
  <p>Für dich heißt das: Die Anzeige muss in einer Situation überzeugen, in der jemand gerade eine ausführliche Antwort gelesen hat. Das ist ein anderer Moment als in der Google-Suche – und braucht eigene Anzeigen und Landingpages.</p></div>
 {facts}
</div></section>
<section class="section"><div class="wrap">
 {sec_head('Für wen', 'Für wen ein Test interessant sein kann', 'Nicht jedes Angebot passt in ein Chatfenster. Am ehesten lohnt sich ein Blick, wenn eines davon auf dich zutrifft:')}
 <div class="grid grid--3">
  <div class="card"><h3>Erklärungsbedürftige Angebote</h3><p>Weiterbildung, Software, Beratung, Reisen: Themen, bei denen Menschen ausführlich fragen, bevor sie sich entscheiden.</p></div>
  <div class="card"><h3>Onlineshops mit Produktfeed</h3><p>Wer seinen Feed schon für Google Shopping pflegt, hat eine gute Grundlage für Produktanzeigen in ChatGPT.</p></div>
  <div class="card"><h3>Funktionierende Suchkampagnen</h3><p>Du weißt aus Google oder Microsoft Ads, was ein Lead wert ist? Dann lässt sich ein Test in ChatGPT sauber bewerten.</p></div>
 </div>
 <div class="callout"><p><strong>Gut zu wissen:</strong> Für einige Branchen, etwa Gesundheit, Finanzen oder Recht, gelten bei OpenAI besondere Einschränkungen. Das prüfen wir vorab, bevor du Zeit investierst.</p></div>
</div></section>
<section class="section section--white"><div class="wrap">
 {sec_head('Was wir übernehmen', 'Beratung und Vorbereitung für deinen Einstieg', 'Wie weit wir die laufende Betreuung übernehmen, legen wir gemeinsam fest. Der Start sieht in der Regel so aus:')}
 {steps([('Eignung prüfen', 'Passt dein Angebot zum Kanal und zu den Richtlinien? Welche Fragen stellen deine Kunden in ChatGPT überhaupt?'), ('Grundlagen schaffen', 'Ads-Manager-Konto, Conversion-Messung, passende Landingpages und – für Shops – den Produktfeed.'), ('Test planen', 'Ziel, Budget, Laufzeit und die Kriterien, an denen wir Erfolg messen. Plus Anzeigentexte und Bildmaterial.'), ('Auswerten', 'Nach der Testphase schauen wir gemeinsam auf die Zahlen und entscheiden: ausbauen, anpassen oder lassen.')])}
 <p style="margin-top:24px" class="muted">Bildmaterial für die Anzeigen fehlt? Olla produziert <a href="/ugc-videos/">Creator-Content</a> mit Performance-Blick.</p>
</div></section>
<section class="section"><div class="wrap split">
 <div class="card card--elev"><h3>Im Erstgespräch klären wir</h3>{checks(['Was du anbietest und wer deine Kunden sind', 'Welche Kanäle heute schon laufen und wie du Erfolg misst', 'Ob ein Test in ChatGPT für dich jetzt sinnvoll ist – oder später', 'Was ein erster Test ungefähr kosten würde, inklusive Werbebudget'])}</div>
 <div>{quote('stefan', True)}</div>
</div></section>
<section class="section section--white"><div class="wrap">{cta_band('Lohnt sich Werbung in ChatGPT für dich?', 'Lass es uns in 30 Minuten gemeinsam einschätzen. Ohne Verkaufsdruck, mit einer ehrlichen Empfehlung.', 'openai-ads', 'openai_cta_band')}</div></section>'''
    body += faq([
        ('Kann ich OpenAI Ads selbst buchen?', '<p>Ja, über den Ads Manager von OpenAI. Wir unterstützen dich bei Einrichtung, Tracking und Testplanung, damit der erste Test aussagekräftige Ergebnisse liefert.</p>'),
        ('Werden meine Anzeigen in der Antwort angezeigt?', '<p>Nein. Anzeigen erscheinen getrennt und gekennzeichnet unter der Antwort. Auf die Antwort selbst haben Anzeigen laut OpenAI keinen Einfluss.</p>'),
        ('Wie viel Budget brauche ich für einen Test?', '<p>Das hängt von deinem Angebot und deinen Zielen ab. Wir planen das Budget so, dass am Ende genug Daten für eine Entscheidung da sind – und besprechen die Größenordnung im Erstgespräch.</p>'),
        ('Übernehmt ihr auch die laufende Betreuung?', '<p>Das klären wir individuell. Der Kanal ist neu, deshalb starten wir mit Beratung und Vorbereitung und legen den weiteren Umfang nach dem ersten Test gemeinsam fest.</p>'),
    ], 'Fragen zu OpenAI Ads')
    body += '<section class="section section--white" style="padding-top:0"><div class="wrap"><p class="muted">Weiterlesen: <a href="/news/werbung-in-chatgpt/">Werbung in ChatGPT – was OpenAI Ads sind und für wen sich ein Test lohnt</a></p></div></section>'
    page('/openai-ads/', dict(title='ChatGPT Werbung mit OpenAI Ads: Einstieg & Test | Virtuelle Helden',
                              desc='OpenAI Ads sind in Deutschland gestartet. Wir prüfen, ob Werbung in ChatGPT zu deinem Angebot passt, und bereiten Konto, Tracking und einen ersten Kampagnentest vor.',
                              crumbs=[('SEA', '/sea/'), ('OpenAI Ads', '/openai-ads/')],
                              ld=svc_ld('OpenAI Ads Beratung', '/openai-ads/', 'Beratung und Vorbereitung für Werbung in ChatGPT über OpenAI Ads.')), body, 'service_openai', 'sea', sticky_href='/kontakt/?leistung=openai-ads')

def build_setup():
    variants = {
        'betreuung': {'h1': 'Google Ads Betreuung: Wir kümmern uns laufend um deine Kampagnen', 'lead': 'Budget, Gebote, Keywords, Anzeigen und Reporting – wir übernehmen die laufende Optimierung deines Google-Ads-Kontos. Du bekommst feste Ansprechpartner und weißt jederzeit, was passiert.'},
        'setup': {'h1': 'Google Ads Setup: Dein Konto sauber aufgesetzt', 'lead': 'Kontoanalyse, Kampagnenstruktur, Keywords, Anzeigen und Tracking – wir bauen dein Google-Ads-Konto so auf, dass du ab dem ersten Tag weißt, welche Klicks Anfragen bringen.'},
        'agentur': {'h1': 'Deine Google Ads Agentur: persönlich, von Ex-Googlern', 'lead': 'Wir übernehmen Setup und laufende Betreuung deiner Google-Ads-Kampagnen. Mit einem erfahrenen Team, gegründet von zwei Ex-Googlern, das auch wirklich selbst in deinem Konto arbeitet.'}}
    vis = f'<figure class="media media--fade" style="max-width:460px;margin:0 auto">{img("christoph-google-ads-laptop.webp", "Christoph Pössnicker mit Laptop und Basketball in Google-Farben", prio=True, lazy=False)}<figcaption class="media__cap">Christoph<span>Google Ads seit über 7 Jahren</span></figcaption></figure>'
    body = hero('Google Ads Agentur für Setup und Betreuung',
                'Wir bauen dein Google-Ads-Konto sauber auf oder übernehmen die laufende Betreuung – mit klarem Tracking, nachvollziehbaren Entscheidungen und Ansprechpartnern, die auch wirklich in deinem Konto arbeiten.',
                'Google Ads', vis, crumbs=[('SEA', '/sea/'), ('Google Ads', None)],
                primary=('Erstgespräch vereinbaren', '/kontakt/?leistung=google-ads-betreuung'), secondary=None,
                trust=['Kostenloser Account-Check', 'Gegründet von Ex-Googlern'], variants=variants, badge=True)
    body = body.replace('<div class="btn-row">', '<div class="btn-row">', 1)
    body += f'''<section class="section section--tight section--white"><div class="wrap"><div class="anchor-tabs" style="margin:0;justify-content:center">
 <a class="chip" href="#setup">Einmaliges Setup</a><a class="chip" href="#betreuung">Laufende Betreuung</a><a class="chip" href="#ablauf">So starten wir</a><a class="chip" href="#faq">FAQ</a></div></div></section>
<section class="section" style="padding-top:48px"><div class="wrap">
 <div class="block" id="setup"><div class="block__head"><div><span class="tag">Einmalig</span><h2>Google Ads Setup</h2></div><a class="btn btn--sm btn--ghost" href="/kontakt/?leistung=google-ads-setup" data-cta="setup_block">Setup anfragen</a></div>
  <p class="lead" style="margin-bottom:32px">Du startest neu oder dein bestehendes Konto ist über die Jahre gewachsen und unübersichtlich geworden? Dann bauen wir es mit dir einmal richtig auf. Danach kannst du selbst weitermachen – oder wir übernehmen die Betreuung.</p>
  <div class="kv">
   <div><h3>Kontoanalyse</h3><p>Bei bestehenden Konten schauen wir uns Struktur, Suchbegriffe, Budgetverteilung und Messung an und zeigen dir, wo Geld verloren geht.</p></div>
   <div><h3>Kampagnenstrategie</h3><p>Ziele, Zielgruppen und Budget – daraus leiten wir ab, welche Kampagnentypen du brauchst: Suche, Shopping, Performance Max, YouTube oder Display.</p></div>
   <div><h3>Tracking</h3><p>Wir richten die Conversion-Messung mit dir ein: Formularanfragen, Anrufe, Käufe. Damit du ab Tag eins weißt, welche Klicks Kunden bringen.</p></div>
   <div><h3>Aufbau</h3><p>Kampagnenstruktur, Keywords, auszuschließende Keywords, Anzeigen und Assets. Du gibst alles frei, bevor es live geht.</p></div>
   <div><h3>Landingpage-Tipps</h3><p>Wir schauen auch links und rechts: Passt die Seite zur Anzeige? Wo springen Besucher ab? Du bekommst konkrete Empfehlungen.</p></div>
   <div><h3>Übergabe</h3><p>Zum Abschluss gehen wir alles gemeinsam durch. Du weißt, was wo läuft und worauf du in den ersten Wochen achten solltest.</p></div>
  </div></div>
 <div class="block" id="betreuung"><div class="block__head"><div><span class="tag tag--gold">Laufend</span><h2>Google Ads Betreuung</h2></div><a class="btn btn--sm" href="/kontakt/?leistung=google-ads-betreuung" data-cta="betreuung_block">Betreuung anfragen {ARR}</a></div>
  <p class="lead" style="margin-bottom:32px">Du willst dich nicht selbst um Budget, Gebote und Optimierung kümmern? Dann übernehmen wir das – regelmäßig, nachvollziehbar und mit festen Ansprechpartnern.</p>
  <div class="split" style="align-items:start">
   {checks(['<strong>Budget überwachen und steuern</strong> – damit nichts aus dem Ruder läuft und das Geld dorthin geht, wo es wirkt.', '<strong>Laufend optimieren</strong> – Suchbegriffe, Gebote, Anzeigen und Zielgruppen, auf Basis echter Daten.', '<strong>Neues testen</strong> – Google ändert ständig etwas. Wir prüfen, was davon für dich relevant ist.', '<strong>Verständlich berichten</strong> – regelmäßige Reportings und Gespräche, in denen wir dir sagen, was passiert ist und was als Nächstes kommt.', '<strong>Skalieren, wenn es passt</strong> – mehr Budget nur dort, wo die Zahlen es rechtfertigen.'])}
   <div class="card" style="background:var(--base)"><h3>Warum mindestens drei Monate?</h3><p>Nach einem Setup oder größeren Änderungen braucht ein Konto Zeit, bis die Zahlen belastbar sind. Realistisch sieht das so aus:</p>
    <ol style="margin:0;padding-left:1.2em"><li><strong>Monat 1:</strong> Konzept, Struktur, Recherche</li><li><strong>Monat 2:</strong> Setup und Launch</li><li><strong>Monat 3:</strong> Auswertung, Review, Reporting</li></ol></div>
  </div></div>
</div></section>
<section class="section section--white" id="ablauf"><div class="wrap">
 {sec_head('Zusammenarbeit', 'So starten wir zusammen', 'Bevor du dich festlegst, schauen wir uns gemeinsam an, ob eine Zusammenarbeit für beide Seiten Sinn ergibt.')}
 {steps([('Kennenlernen', '30 Minuten per Video: Was bietest du an, was ist dein Ziel, was läuft heute schon?'), ('Account-Check', 'Hast du schon ein Konto, analysieren wir es kostenlos und zeigen dir, wo Potenzial liegt.'), ('Angebot', 'Wir besprechen die Ergebnisse und schicken dir ein individuelles Angebot für Setup, Betreuung oder beides.'), ('Superkräfte aktivieren', 'Nach deinem Okay legen wir los: Zugang, Tracking, Struktur – und du hast feste Ansprechpartner.')])}
</div></section>
<section class="section"><div class="wrap">
 {sec_head('Referenzen', 'Was Kunden über die Betreuung sagen')}
 <div class="grid grid--2">{quote('sascha', True)}{quote('stefan')}</div>
 <div style="margin-top:48px">{cta_band('Lass uns dein Konto anschauen', 'Im Erstgespräch klären wir, wo du stehst. Bei einem bestehenden Konto bekommst du danach einen kostenlosen Account-Check mit konkreten Empfehlungen.', 'google-ads-betreuung', 'setup_cta_band')}</div>
</div></section>'''
    body += faq([
        ('Gibt es eine vertragliche Bindung?', '<p>Ein einmaliges Setup oder eine Umstrukturierung kannst du ohne weitere Bindung buchen. Für die laufende Betreuung gilt eine Mindestlaufzeit von drei Monaten – warum, steht <a href="#betreuung">oben bei der Betreuung</a>.</p>'),
        ('Was ist beim Setup alles drin?', '<p>Alles, was wir in der Analyse und im Gesamtkonzept erarbeiten. Wir gestalten das für jeden Kunden individuell. Dazu gehören immer die Einrichtung des Trackings und Tipps für deine Website.</p>'),
        ('Ist Google Ads nur Suchanzeigen?', '<p>Nein. Neben der Suche gibt es Shopping, Performance Max, YouTube, Display, Demand Gen und App-Kampagnen. Welche davon für dich passen, klären wir in der Strategie.</p>'),
        ('Warum muss eine Kampagne laufend betreut werden?', '<p>Weil sich Suchverhalten, Wettbewerb und die Plattform ständig ändern. Ziel der Betreuung ist, die Qualität der Besucher zu verbessern, unnötige Klicks zu vermeiden und dein Budget dorthin zu lenken, wo es Anfragen bringt.</p>'),
        ('Betreut ihr auch Microsoft Ads?', '<p>Ja. Viele Kunden nutzen <a href="/microsoft-ads/">Microsoft Ads</a> als zweiten Suchkanal. Das lässt sich gut mit der Google-Ads-Betreuung verbinden.</p>'),
        ('Ich möchte Google Ads lieber selbst lernen.', '<p>Dann schau dir unser <a href="/google-ads-coaching/">Google Ads Coaching</a> an – oder den Adshelden Club, Christophs 12-Wochen-Programm.</p>'),
    ], 'Fragen zu Setup und Betreuung')
    page('/setup-management/', dict(title='Google Ads Agentur: Setup & Betreuung von Ex-Googlern | Virtuelle Helden',
                                    desc='Google Ads Setup oder laufende Betreuung: Kontoanalyse, Strategie, Tracking, Optimierung und Reporting. Mit kostenlosem Account-Check und festen Ansprechpartnern.',
                                    crumbs=[('SEA', '/sea/'), ('Google Ads', '/setup-management/')],
                                    ld=svc_ld('Google Ads Betreuung', '/setup-management/', 'Einrichtung und laufende Betreuung von Google-Ads-Kampagnen.')), body, 'service_google_ads', 'sea', sticky_href='/kontakt/?leistung=google-ads-betreuung')

def build_microsoft():
    vis = f'<div class="card card--elev" style="max-width:440px;margin:0 auto;text-align:center">{img("illu-microsoft-ads.webp", "", lazy=False)}<p class="small muted" style="margin:8px 0 0">Bildidee für Runde 2: Christoph oder Olla am Laptop mit Bing-Ansicht</p></div>'
    body = hero('Microsoft Ads Agentur: Setup und Betreuung für Bing &amp; Co.',
                'Microsoft Ads ist der zweite große Suchkanal neben Google. Wir richten deine Kampagnen ein und betreuen sie laufend – meist als Ergänzung zu Google Ads, mit eigenem Blick auf das, was dort anders funktioniert.',
                'Microsoft Ads · ehemals Bing Ads', vis, crumbs=[('SEA', '/sea/'), ('Microsoft Ads', None)],
                primary=('Erstgespräch vereinbaren', '/kontakt/?leistung=microsoft-ads'), secondary=None,
                trust=['Setup & Betreuung', 'Gut kombinierbar mit Google Ads', 'Klare Erfolgsmessung'])
    body += f'''<section class="section section--white"><div class="wrap split">
 <div>{sec_head('Für wen', 'Wann Microsoft Ads sinnvoll sein kann')}
  {checks(['Deine Google-Ads-Kampagnen laufen gut und du suchst zusätzliche Anfragen zu vergleichbaren Kosten.', 'Deine Kunden suchen oft am Arbeitsplatz – viele Firmenrechner nutzen Edge und Bing als Standard.', 'Du sprichst Geschäftskunden an und willst nach Branche, Unternehmen oder Position ausrichten.'])}</div>
 <div class="card card--elev"><h3>Wo deine Anzeigen erscheinen</h3><p>In der Bing-Suche, in Microsoft Edge, auf MSN und bei Partnern im Microsoft-Netzwerk. Welche Platzierungen genau verfügbar sind, hängt von Kampagnentyp und Markt ab.</p>
  <p class="small muted" style="margin:0">Angaben vor Launch mit Microsoft Advertising abgleichen.</p></div>
</div></section>
<section class="section"><div class="wrap">
 {sec_head('Was wir übernehmen', 'Setup und laufende Optimierung')}
 <div class="grid grid--2">
  <div class="card"><span class="tag">Setup</span><h3>Einrichtung</h3>{checks(['Konto anlegen oder bestehendes Konto prüfen', 'Import aus Google Ads – und danach gezielt anpassen', 'Conversion-Messung mit UET-Tag und Consent', 'Gebote und Budgets passend zum kleineren Volumen'])}</div>
  <div class="card"><span class="tag tag--gold">Betreuung</span><h3>Laufende Optimierung</h3>{checks(['Suchbegriffe, Keywords und Ausschlüsse pflegen', 'Anzeigen und Assets testen', 'Zielgruppen, z. B. nach Branche oder Unternehmen', 'Gemeinsames Reporting mit Google Ads'])}</div>
 </div>
 <div class="callout"><p><strong>Warum nicht einfach importieren?</strong> Der Import aus Google Ads ist ein guter Start. Aber Volumen, Wettbewerb und Zielgruppe unterscheiden sich. Wer die importierten Kampagnen nicht nachschärft, verschenkt das Potenzial des Kanals.</p></div>
</div></section>
<section class="section section--white"><div class="wrap">{sec_head('So starten wir', 'Der Weg zu deinen ersten Microsoft-Ads-Kampagnen')}
 {steps([('Erstgespräch', 'Wir schauen, ob Microsoft Ads zu deinem Angebot und deinen Zielen passt.'), ('Setup', 'Import oder Neuaufbau, Tracking und Freigabe durch dich.'), ('Optimierung', 'Wir betreuen die Kampagnen laufend und berichten gemeinsam mit Google Ads.')], 'steps--3')}</div></section>
<section class="section"><div class="wrap">{cta_band('Zweiter Suchkanal gefällig?', 'Im Erstgespräch schätzen wir ein, wie viel zusätzliches Potenzial Microsoft Ads für dich hat.', 'microsoft-ads', 'microsoft_cta_band')}</div></section>'''
    body += faq([
        ('Ist Microsoft Ads dasselbe wie Bing Ads?', '<p>Ja. Bing Ads heißt seit 2019 Microsoft Advertising, im Alltag sagen die meisten Microsoft Ads.</p>'),
        ('Lohnt sich Microsoft Ads bei kleinem Budget?', '<p>Das Suchvolumen ist kleiner als bei Google. Deshalb raten wir meist dazu, zuerst Google Ads stabil aufzustellen und Microsoft Ads dann als Ergänzung zu starten.</p>'),
        ('Kann ich Microsoft Ads ohne Google Ads nutzen?', '<p>Ja, das geht. Für die meisten Unternehmen ist die Kombination aber sinnvoller, weil sich Erkenntnisse aus beiden Konten gegenseitig ergänzen.</p>'),
    ], 'Fragen zu Microsoft Ads')
    body += '<section class="section section--white" style="padding-top:0"><div class="wrap"><p class="muted">Weiterlesen: <a href="/news/microsoft-ads-als-ergaenzung/">Microsoft Ads als Ergänzung zu Google Ads</a></p></div></section>'
    page('/microsoft-ads/', dict(title='Microsoft Ads Agentur: Setup & Betreuung für Bing Ads | Virtuelle Helden',
                                 desc='Microsoft Ads als zweiter Suchkanal: Wir richten deine Kampagnen in Bing, Edge und MSN ein und betreuen sie laufend – ideal als Ergänzung zu Google Ads.',
                                 crumbs=[('SEA', '/sea/'), ('Microsoft Ads', '/microsoft-ads/')],
                                 ld=svc_ld('Microsoft Ads Betreuung', '/microsoft-ads/', 'Einrichtung und Betreuung von Microsoft-Advertising-Kampagnen.')), body, 'service_microsoft', 'sea', sticky_href='/kontakt/?leistung=microsoft-ads')

def build_coaching():
    vis = f'<figure class="media media--fade" style="max-width:460px;margin:0 auto">{img("christoph-basketball-google-farben.webp", "Christoph Pössnicker dreht einen Basketball in Google-Farben auf dem Finger", prio=True, lazy=False)}<figcaption class="media__cap">Christoph Pössnicker<span>Ex-Googler, Google-Ads-Coach</span></figcaption></figure>'
    body = hero('Google Ads Coaching mit Christoph',
                'Du willst Google Ads selbst verstehen und umsetzen? Im Coaching lernst du, deine Kampagnen eigenständig aufzubauen und zu optimieren – einzeln, in der Gruppe oder im 12-wöchigen Adshelden Club.',
                'Google Ads Coaching &amp; Schulung', vis, crumbs=[('SEA', '/sea/'), ('Google Ads Coaching', None)],
                primary=('Coaching anfragen', '/kontakt/?leistung=coaching'), secondary=('Zum Adshelden Club', '#adshelden-club'),
                trust=['Ex-Googler', 'Live statt Videokurs', 'Im eigenen Konto'], note='Kostenloses Erstgespräch · 30 Minuten per Video', loc='coaching_hero')
    body += f'''<section class="section section--white"><div class="wrap">
 {sec_head('Formate', 'Drei Wege, Google Ads zu lernen', 'Welches Format passt, hängt davon ab, wo du stehst und wie viel Begleitung du dir wünschst.')}
 <div class="grid grid--3">
  <div class="card"><span class="tag">1:1</span><h3>Einzelcoaching</h3><p>Du hast konkrete Fragen oder willst dich gezielt weiterentwickeln? Im 1:1-Mentoring gehen wir zu 100 % auf dich ein – egal ob Unternehmen, Agentur oder Privatperson, egal welcher Wissensstand.</p><p class="small muted">Einheiten von 60 bis 120 Minuten, remote.</p></div>
  <div class="card"><span class="tag">Gruppe</span><h3>Gruppencoaching &amp; Workshop</h3><p>Für Einsteiger, damit alle auf dem gleichen Stand starten. Digital oder nach Absprache als Workshop vor Ort – auch für Teams in Unternehmen und Agenturen.</p><p class="small muted">Inklusive Roadmap, Tools und Vorlagen.</p></div>
  <div class="card card--elev" style="border-top:4px solid var(--teal)"><span class="tag tag--gold">12 Wochen</span><h3>Adshelden Club</h3><p>Christophs Programm für Selbstständige und kleine Unternehmen: ein individueller Fahrplan, Umsetzung im eigenen Konto und persönliche Begleitung.</p><a class="link-arrow" href="#adshelden-club">Mehr zum Club {LARR}</a></div>
 </div></div></section>
<section class="section"><div class="wrap split">
 <div><span class="eyebrow">Ziele des Coachings</span><h2>Was du danach kannst</h2>
  {checks(['Eine eigene Google-Ads-Strategie für dein Unternehmen entwickeln', 'Dich in der Google-Ads-Oberfläche so sicher bewegen wie im eigenen Wohnzimmer', 'Kampagnen selbst aufbauen – aktuell und ohne unnötiges Kostenrisiko', 'Kampagnen analysieren und gezielt optimieren', 'Die wichtigsten Kennzahlen verstehen und richtig einordnen', 'Erkennen, ob eine Kampagne gut läuft – und an welchen Stellschrauben du drehen musst'])}</div>
 <div>{quote('robin', True)}</div>
</div></section>
<section class="club section" id="adshelden-club"><div class="wrap" style="position:relative">
 <div class="split">
  <div><span class="eyebrow">Adshelden Club</span><h2>Du möchtest Google Ads selbst in die Hand nehmen?</h2>
   <p class="lead" style="color:#C9D2E6">Im Adshelden Club entwickelst du mit Christoph in 12 Wochen einen Fahrplan für dein Unternehmen. Du setzt deine Kampagnen Schritt für Schritt im eigenen Konto um und bekommst dabei persönliche Begleitung, praktische Vorlagen und Austausch im Club.</p>
   <div class="btn-row on-dark" style="margin-top:32px"><a class="btn" href="{CLUB}" target="_blank" rel="noopener" data-outbound="adshelden_club">Adshelden Club kennenlernen {ARR}</a></div>
   <p class="cta-note" style="color:#9FB0D0">Öffnet adshelden.de – dort findest du alle Details zum Programm.</p></div>
  <figure class="media media--zoom" style="margin:0">{img('christoph-spielplan-basketball.webp', 'Christoph Pössnicker hält einen Basketball in Google-Farben vor dunklem Hintergrund')}</figure>
 </div>
 <div class="grid grid--4" style="margin-top:64px">
  <div class="card"><h3>Individueller Fahrplan</h3><p>Abgestimmt auf dein Angebot, deine Zielgruppe und dein Budget – kein Schema F.</p></div>
  <div class="card"><h3>Umsetzung im eigenen Konto</h3><p>Du baust deine Kampagnen selbst, Schritt für Schritt. Das Wissen bleibt bei dir.</p></div>
  <div class="card"><h3>Persönliche Begleitung</h3><p>Wöchentliche Strategietalks mit Christoph und direkter Support, wenn du festhängst.</p></div>
  <div class="card"><h3>Vorlagen &amp; Austausch</h3><p>Kampagnenstrukturen, Checklisten und Sheets – plus Austausch mit anderen im Club.</p></div>
 </div>
 <div class="split" style="margin-top:64px">
  <figure class="media" style="margin:0;max-width:520px">{img('der-spielplan-google-ads-magazin.webp', 'Das kostenlose Google-Ads-Magazin „Der Spielplan“, aufgeschlagen')}</figure>
  <div><span class="eyebrow">Kostenlos</span><h3 style="font-size:1.6rem">Lieber erst reinschnuppern? <span class="gdots" aria-hidden="true"><i></i><i></i><i></i><i></i></span></h3>
   <p>„Der Spielplan“ ist Christophs kostenloses Google-Ads-Magazin für Selbstständige und kleine Unternehmen. Die Anmeldung findest du auf der Website des Adshelden Clubs.</p>
   <a class="link-arrow" style="color:var(--teal)" href="{CLUB}" target="_blank" rel="noopener" data-outbound="adshelden_club_magazin">Zum Magazin auf adshelden.de {LARR}</a></div>
 </div>
</div></section>
<section class="section section--white"><div class="wrap">{sec_head('Coaching-Kunden', 'Das sagen Teilnehmer')}<div class="grid grid--2">{quote('gilian')}{quote('sue')}</div></div></section>
<section class="section"><div class="wrap">{cta_band('Welches Coaching passt zu dir?', 'Erzähl uns, wo du stehst. Wir empfehlen dir das passende Format – Einzelcoaching, Gruppe oder Club.', 'coaching', 'coaching_cta_band', quotes=('robin', 'gilian', 'sue'), primary='Coaching anfragen')}</div></section>'''
    body += faq([
        ('Wie lange dauert eine Coaching-Einheit?', '<p>Eine Einheit dauert 60 bis maximal 120 Minuten. Länger nicht, damit es kein Overload wird.</p>'),
        ('Wie lange dauert es, bis ich selbst eine Kampagne erstellen kann?', '<p>Je nach Wissensstand und Fortschritt nach unserer Erfahrung etwa fünf bis sieben Stunden Einzelcoaching.</p>'),
        ('Bist du auch zwischen den Sessions erreichbar?', '<p>Klar. Per E-Mail jederzeit, im Adshelden Club zusätzlich über den direkten Support.</p>'),
        ('Welche Kampagnentypen behandeln wir?', '<p>Wir empfehlen, mit der Suche zu starten. Je nach Interesse und Bedarf bauen wir darauf auf: Shopping, Performance Max, YouTube, Display und Demand Gen.</p>'),
        ('Geht es im Coaching auch um OpenAI Ads oder Microsoft Ads?', '<p>Der Schwerpunkt liegt auf Google Ads, weil dort für die meisten Unternehmen das größte Potenzial steckt. Microsoft Ads und Werbung in ChatGPT nehmen wir nach und nach mit ins Coaching und in den Adshelden Club auf. Wenn dich ein Kanal schon jetzt besonders interessiert, sag es uns im Erstgespräch.</p>'),
        ('Was ist der Unterschied zwischen Coaching und Adshelden Club?', '<p>Das Coaching buchst du flexibel nach Bedarf. Der Adshelden Club ist ein festes 12-Wochen-Programm mit Fahrplan, wöchentlichen Terminen, Vorlagen und Community. Details findest du auf <a href="https://adshelden.de/" target="_blank" rel="noopener" data-outbound="adshelden_club_faq">adshelden.de</a>.</p>'),
    ], 'Fragen zum Coaching')
    page('/google-ads-coaching/', dict(title='Google Ads Coaching & Schulung mit Ex-Googler Christoph | Virtuelle Helden',
                                       desc='Google Ads selbst lernen: Einzelcoaching, Gruppen-Workshop oder der 12-wöchige Adshelden Club mit Christoph Pössnicker. Praxisnah im eigenen Konto.',
                                       og='christoph-spielplan-basketball.webp',
                                       crumbs=[('SEA', '/sea/'), ('Google Ads Coaching', '/google-ads-coaching/')],
                                       ld=svc_ld('Google Ads Coaching', '/google-ads-coaching/', 'Einzel- und Gruppencoaching zu Google Ads sowie das 12-Wochen-Programm Adshelden Club.')),
         body, 'service_coaching', 'sea', sticky_label='Coaching anfragen', sticky_href='/kontakt/?leistung=coaching')

def build_ugc():
    vis = f'<div class="duo" style="max-width:480px"><figure>{img("olla-ugc-produkttest.webp", "Olla Gerber hält Produkte für ein UGC-Video in die Kamera", prio=True, lazy=False)}<figcaption>Produkttest<span>Selfie-Format, 9:16</span></figcaption></figure><figure>{img("olla-gerber-ugc-creator.webp", "Olla Gerber, UGC Creator und Gründerin von Virtuelle Helden", prio=True, lazy=False)}<figcaption>Olla Gerber<span>UGC Creator · seit 2018 im Marketing</span></figcaption></figure></div>'
    reels = [('ugc-video-beispiel-1.webp', 'Storytelling', 'Reise & Familie'), ('ugc-video-beispiel-2.webp', 'How-to', 'Tipps & Anleitung'), ('ugc-video-beispiel-3.webp', 'Review', 'Ausflugsziel'),
             ('ugc-video-beispiel-4.webp', 'Produktdemo', 'Marken-Kooperation'), ('ugc-video-beispiel-5.webp', 'Food', 'Rezept-Video'), ('ugc-video-beispiel-6.webp', 'Trend', 'Familie unterwegs')]
    rh = ''.join(f'<figure class="reel">{img(f, "Standbild aus einem UGC-Video von Olla: " + t)}<figcaption>{t}<span>{s}</span></figcaption></figure>' for f, t, s in reels)
    body = hero('UGC-Videos für Meta Ads, YouTube und TikTok',
                'Creator-Videos, die als Anzeige funktionieren: Ein echter Mensch zeigt, erklärt und probiert dein Produkt aus. Gedreht von Olla, die seit 2018 Kampagnen plant und weiß, was in den ersten drei Sekunden passieren muss.',
                'UGC im Performance Marketing', vis, crumbs=[('UGC', None)],
                primary=('UGC-Videos anfragen', '/kontakt/?leistung=ugc'), secondary=('Ollas Portfolio ansehen ↗', OLLA),
                trust=['Gemacht für Anzeigen', 'Mehrere Hooks pro Video', 'Rohmaterial inklusive'], note='Preise individuell nach Umfang und Nutzungsrechten', loc='ugc_hero')
    body = body.replace(f'href="{OLLA}" data-cta="ugc_hero_secondary"', f'href="{OLLA}" target="_blank" rel="noopener" data-outbound="ugc_portfolio"')
    body += f'''<section class="section section--white"><div class="wrap split">
 <div>{sec_head('Was ist UGC?', 'Videos, die wie Empfehlungen wirken – nicht wie Werbung')}
  <p>UGC steht für User Generated Content: Inhalte, die aussehen, als hätte sie ein echter Kunde gedreht. Marken beauftragen dafür Creator, die das Produkt ehrlich zeigen – im Alltag, im Hochformat, in der Sprache der Zielgruppe.</p>
  <p>Bei uns steht der Einsatz <strong>als Anzeige</strong> im Mittelpunkt: in Meta Ads auf Instagram und Facebook, in YouTube Ads und Shorts, auf TikTok und als Video-Asset in Google-Kampagnen wie Performance Max oder Demand Gen. Organisch auf Social Media oder auf Produktseiten funktionieren die Videos natürlich auch.</p></div>
 <div class="card card--elev"><h3>Warum Olla?</h3><p>Olla war bei Google und plant seit 2018 Kampagnen für Unternehmen. Sie weiß, wie Anzeigen gemessen werden und was in den ersten Sekunden passieren muss, damit jemand nicht weiterscrollt.</p>
  <p>Ihre eigenen Reels haben ohne große Followerzahl über vier Millionen Aufrufe erreicht – mit Storytelling, Alltagsnähe und klaren Hooks.</p>
  <a class="link-arrow" href="{OLLA}" target="_blank" rel="noopener" data-outbound="ugc_portfolio">Ollas Portfolio ansehen ↗</a></div>
</div></section>
<section class="section"><div class="wrap">
 {sec_head('Wo UGC wirkt', 'UGC im Performance Marketing', 'Ein Video, mehrere Kanäle. Olla liefert die Schnitte so, dass sie zu den Platzierungen passen, in denen du werben willst.')}
 <div class="grid grid--4">
  <div class="card"><span class="tag">Meta Ads</span><h3>Instagram &amp; Facebook</h3><p>Reels, Stories und Feed. Hier zählt der Hook in den ersten Sekunden, und Creator-Videos wirken oft weniger wie Werbung als klassische Spots.</p></div>
  <div class="card"><span class="tag">YouTube Ads</span><h3>Shorts &amp; In-Stream</h3><p>Hochformat für Shorts, Querformat für In-Stream. Über Demand Gen und Performance Max laufen die Videos direkt in deinen Google-Ads-Kampagnen.</p></div>
  <div class="card"><span class="tag">TikTok Ads</span><h3>Native im Feed</h3><p>Auf TikTok funktioniert, was sich wie ein normaler Beitrag anfühlt. Genau dafür ist UGC gemacht.</p></div>
  <div class="card"><span class="tag tag--gold">Google Ads</span><h3>Video-Assets</h3><p>Performance Max und Demand Gen brauchen Videos, sonst baut Google selbst welche. Mit echten Creator-Videos behältst du die Kontrolle.</p></div>
 </div>
 <div class="callout"><p><strong>Gemacht zum Testen:</strong> Ein einzelnes Video sagt wenig. Olla dreht deshalb mehrere Einstiege (Hooks) pro Video und liefert Hoch- und Querformat, damit du in deinen Kampagnen vergleichen kannst, was am besten läuft.</p></div>
</div></section>
<section class="section section--white"><div class="wrap">
 {sec_head('Formate', 'Was Olla für dich dreht', 'Jedes Video wird auf dein Produkt und dein Kampagnenziel abgestimmt. Typische Formate:')}
 <div class="formats">
  <div class="card"><h3>Produktdemo</h3><p>Auspacken, ausprobieren, zeigen, was das Produkt kann – nah dran und ohne Hochglanz.</p></div>
  <div class="card"><h3>How-to</h3><p>Schritt für Schritt erklärt: Anwendung, Tipps und Anleitungen, die Fragen vor dem Kauf beantworten.</p></div>
  <div class="card"><h3>Storytelling</h3><p>Ein Problem aus dem Alltag, eine Lösung, ein Ergebnis. Geschichten, die hängen bleiben.</p></div>
  <div class="card"><h3>Testbericht</h3><p>Ehrlicher Eindruck nach dem Ausprobieren – das Format, das Vertrauen aufbaut.</p></div>
  <div class="card"><h3>Vorher-Nachher</h3><p>Zeigt den Unterschied, den dein Produkt macht, in wenigen Sekunden.</p></div>
  <div class="card"><h3>Trend-Videos</h3><p>Aktuelle Formate und Sounds, angepasst an deine Marke.</p></div>
 </div>
 <p style="margin-top:24px" class="muted">Längen: 15, 30 oder 60 Sekunden · Rohmaterial inklusive · einzelnes Testvideo oder Abo, z. B. vier Videos pro Monat.</p>
</div></section>
<section class="section"><div class="wrap">
 {sec_head('Einblick', 'Aus Ollas Videos', 'Eine Auswahl aus Reels, Produktvorstellungen und Storytelling-Videos. Alle Projekte und Videos findest du im Portfolio.')}
 <div class="reels">{rh}</div>
 <div class="btn-row" style="margin-top:32px"><a class="btn btn--navy" href="{OLLA}" target="_blank" rel="noopener" data-outbound="ugc_portfolio">Ollas Portfolio ansehen ↗</a><a class="btn btn--ghost" href="/kontakt/?leistung=ugc" data-cta="ugc_after_reels">UGC-Videos anfragen</a></div>
</div></section>
<section class="section section--white"><div class="wrap">
 {sec_head('Ablauf', 'Vom Briefing zum fertigen Video')}
 {steps([('Briefing', 'Produkt, Zielgruppe, Kampagnenziel und Plattform. Was soll das Video erreichen?'), ('Idee & Hook', 'Olla schlägt Formate und Einstiege vor – abgestimmt auf deine Anzeigen.'), ('Dreh & Schnitt', 'Gedreht im Alltag, geschnitten im Hochformat, mit Untertiteln, wenn gewünscht.'), ('Lieferung', 'Fertige Videos plus Rohmaterial, damit du Varianten testen kannst.')])}
 <div style="margin-top:48px">{cta_band('Lust auf Videos, die nicht nach Werbung aussehen?', 'Erzähl uns von deinem Produkt. Olla meldet sich persönlich mit Ideen und einem passenden Angebot.', 'ugc', 'ugc_cta_band', quotes=('sue', 'robin', 'gilian'), primary='UGC-Videos anfragen')}</div>
</div></section>'''
    body += faq([
        ('Was kosten UGC-Videos?', '<p>Das hängt von Anzahl, Länge und Nutzungsrechten ab. Du bekommst ein individuelles Angebot – vom einzelnen Testvideo bis zum Abo.</p>'),
        ('Darf ich die Videos als Anzeigen nutzen?', '<p>Ja, dafür sind sie gemacht. Die Nutzungsrechte für Anzeigen legen wir im Angebot fest.</p>'),
        ('Schaltet ihr die Anzeigen auch?', '<p>Für YouTube und Google Ads können wir die Videos direkt in deine Kampagnen einbauen. Meta- und TikTok-Kampagnen betreuen wir nicht selbst. Olla liefert die Videos dafür aber so, dass du oder deine Agentur sie sofort testen könnt: in den passenden Formaten, mit mehreren Hooks und Untertiteln.</p>'),
        ('Wie viele Videos brauche ich für einen Test?', '<p>Für einen ersten aussagekräftigen Test empfehlen wir mehrere Varianten statt eines einzelnen Videos, zum Beispiel ein Video mit drei unterschiedlichen Hooks. So siehst du schnell, welcher Einstieg funktioniert.</p>'),
    ], 'Fragen zu UGC')
    page('/ugc-videos/', dict(title='UGC Videos für Meta Ads, YouTube & TikTok | Virtuelle Helden',
                              desc='UGC für Werbeanzeigen: Olla dreht Creator-Videos für Meta Ads, YouTube Ads, TikTok und Google-Kampagnen. Mit mehreren Hooks zum Testen und Erfahrung aus dem Performance Marketing.',
                              og='olla-ugc-produkttest.webp', crumbs=[('UGC', '/ugc-videos/')],
                              ld=svc_ld('UGC-Videos für Werbeanzeigen', '/ugc-videos/', 'Produktion von User-Generated-Content-Videos für Anzeigen und Social Media.')),
         body, 'service_ugc', 'ugc', sticky_label='UGC-Videos anfragen', sticky_href='/kontakt/?leistung=ugc')

def build_about():
    body = f'''<section class="hero grain page-hero"><div class="wrap team" style="position:relative;z-index:1">
 <div><nav class="breadcrumb" aria-label="Brotkrumen"><a href="/">Startseite</a> / <span aria-current="page">Über uns</span></nav>
  <span class="eyebrow">Über uns</span><h1>Wir sind Virtuelle Helden</h1>
  <p class="lead">Ein Team aus vier Leuten, gegründet von Olla und Christoph. Beide haben bei Google Unternehmen und Agenturen bei ihren Kampagnen betreut. Seit über sieben Jahren machen wir das als Virtuelle Helden, heute nicht mehr nur in der Google-Suche, sondern überall dort, wo deine Kunden nach Antworten suchen.</p>
  <div class="btn-row"><a class="btn" href="/kontakt/" data-cta="hero_primary">Erstgespräch vereinbaren {ARR}</a></div></div>
 <div class="team__photo">{img('olla-christoph-virtuelle-helden.webp', 'Olla und Christoph, die Gründer von Virtuelle Helden', prio=True, lazy=False)}</div>
</div></section>
<section class="section section--white"><div class="wrap">
 {sec_head('Unsere Geschichte', 'Vom Google-Büro zur eigenen Agentur')}
 <div class="grid grid--2">
  <div><p>Bei Google waren wir Ansprechpartner für Unternehmen und Agenturen. Dort haben wir gelernt, wie die Plattform von innen funktioniert – und gesehen, wie viel Budget verloren geht, wenn Kampagnen ohne System laufen.</p>
   <p>Mit Virtuelle Helden haben wir uns selbstständig gemacht. Unser Fokus lag immer darauf, Google Ads verständlich zu machen: in der Betreuung genauso wie im Coaching.</p></div>
  <div><p>Heute sind wir zu viert und arbeiten komplett remote. Zu Google Ads sind Microsoft Ads und Werbung in ChatGPT dazugekommen. Und mit Olla als UGC Creator auch Videos für deine Anzeigen.</p>
   <p>Was gleich geblieben ist: Du arbeitest direkt mit uns. Persönlich, unkompliziert und zielorientiert.</p></div>
 </div></div></section>
<section class="section"><div class="wrap grid grid--2">
 <div class="card card--elev"><div style="display:flex;gap:16px;align-items:center;margin-bottom:16px">{img('olla-gerber-ugc-creator.webp', 'Olla Gerber', extra=' style="width:80px;height:80px;border-radius:50%;object-fit:cover"')}<div><h2 style="font-size:1.6rem;margin:0">Olla</h2><span class="muted">Mitgründerin</span></div></div>
  <p>Plant seit 2018 Google-Ads-Kampagnen und entwickelt datenbasierte Strategien. Verbindet heute Performance Marketing mit Videoproduktion und dreht als UGC Creator Videos für Marken.</p>
  <a class="link-arrow" href="/ugc-videos/">UGC mit Olla {LARR}</a></div>
 <div class="card card--elev"><div style="display:flex;gap:16px;align-items:center;margin-bottom:16px">{img('christoph-poessnicker-google-ads.webp', 'Christoph Pössnicker', extra=' style="width:80px;height:80px;border-radius:50%;object-fit:cover"')}<div><h2 style="font-size:1.6rem;margin:0">Christoph</h2><span class="muted">Mitgründer</span></div></div>
  <p>Verantwortet die Kampagnen in Google Ads und Microsoft Ads und coacht Unternehmen, die Google Ads selbst lernen wollen – unter anderem im Adshelden Club.</p>
  <a class="link-arrow" href="/google-ads-coaching/">Coaching mit Christoph {LARR}</a></div>
</div></section>
<section class="section section--white"><div class="wrap">
 {sec_head('Werte', 'Wie wir arbeiten')}
 <div class="grid grid--3">
  <div class="card"><h3>Klarheit statt Fachchinesisch</h3><p>Wir erklären, was wir tun und warum – so, dass du es nachvollziehen kannst.</p></div>
  <div class="card"><h3>Ehrlichkeit statt Wunderversprechen</h3><p>Keine Garantien, die niemand halten kann. Wir sagen dir, was realistisch ist.</p></div>
  <div class="card"><h3>Ergebnisse statt Aktionismus</h3><p>Es geht nicht um viele Klicks, sondern um Anfragen, die dein Geschäft voranbringen.</p></div>
 </div></div></section>
<section class="section"><div class="wrap">{cta_band('Lern uns kennen', '30 Minuten per Video, ganz unverbindlich. Wir freuen uns auf dich.')}</div></section>'''
    page('/ueber-uns/', dict(title='Über uns: das Team von Virtuelle Helden | Virtuelle Helden',
                             desc='Virtuelle Helden ist ein Team aus vier Performance-Marketing-Profis, gegründet von den Ex-Googlern Olla und Christoph. Persönlich, unkompliziert und zielorientiert.',
                             crumbs=[('Über uns', '/ueber-uns/')]), body, 'about', 'ueber-uns')

def build_refs():
    body = f'''<section class="hero grain page-hero"><div class="wrap" style="position:relative;z-index:1">
 <nav class="breadcrumb" aria-label="Brotkrumen"><a href="/">Startseite</a> / <span aria-current="page">Referenzen</span></nav>
 <span class="eyebrow">Referenzen</span><h1>Referenzen und Kundenstimmen</h1>
 <p class="lead">Von Weiterbildungsträgern über Reiseveranstalter bis zu Onlineshops: Mit vielen Kunden arbeiten wir seit Jahren zusammen. Hier erzählen einige davon.</p></div></section>
{logos(title='Eine Auswahl unserer Kunden')}
<section class="section"><div class="wrap">
 {sec_head('Agentur', 'Google Ads Betreuung')}
 <div class="grid grid--2">{quote('sascha', True)}{quote('stefan')}</div>
 <div style="margin-top:48px">{sec_head('Coaching', 'Google Ads Coaching &amp; Adshelden Club')}</div>
 <div class="grid grid--3">{quote('robin')}{quote('gilian')}{quote('sue')}</div>
 <div class="callout"><p><strong>Platz für Fallstudien:</strong> In Runde 2 können hier zwei bis drei kurze Projektbeispiele stehen – Ausgangslage, was wir gemacht haben, Ergebnis. Kennzahlen nur mit Freigabe der Kunden.</p></div>
 <div style="margin-top:48px">{cta_band('Willst du die nächste Erfolgsgeschichte sein?', 'Im Erstgespräch schauen wir, wo du stehst und was realistisch möglich ist.')}</div>
</div></section>'''
    page('/referenzen/', dict(title='Referenzen & Kundenstimmen | Virtuelle Helden',
                              desc='Was Kunden über die Zusammenarbeit mit Virtuelle Helden sagen: Google-Ads-Betreuung, Coaching und Adshelden Club.',
                              crumbs=[('Referenzen', '/referenzen/')]), body, 'references', 'referenzen')

def build_news():
    first, rest = NEWS[0], NEWS[1:]
    chips = ''.join(f'<button class="chip" type="button" aria-pressed="{"true" if c == "Alle" else "false"}">{c}</button>' for c in ['Alle', 'KI-Ads', 'OpenAI Ads', 'Google Ads', 'Microsoft Ads', 'UGC'])
    body = f'''<section class="hero grain page-hero"><div class="wrap" style="position:relative;z-index:1">
 <nav class="breadcrumb" aria-label="Brotkrumen"><a href="/">Startseite</a> / <span aria-current="page">News</span></nav>
 <span class="eyebrow">News</span><h1>News zu Google Ads, Microsoft Ads und KI</h1>
 <p class="lead">Was sich bei Google Ads, OpenAI Ads, Microsoft Ads und Werbung in KI-Antworten tut, und was das für deine Kampagnen bedeutet. Dazu Praxiswissen von Olla rund um UGC.</p>
 <div class="quickfind" role="group" aria-label="Nach Thema filtern" data-filter>{chips}</div></div></section>
<section class="section" style="padding-top:48px"><div class="wrap">
 {post_card(first, True)}
 <div class="grid grid--2" style="margin-top:24px">{''.join(post_card(n) for n in rest)}</div>
 <p class="muted small" style="margin-top:24px">Alle Beiträge sind Entwürfe für die Vorschau und werden vor Veröffentlichung fachlich geprüft und datiert.</p>
</div></section>
<section class="section section--white" style="padding-top:0"><div class="wrap">
 <div class="newsletter grain" id="newsletter"><div><span class="eyebrow">Newsletter · bald</span><h2>Neues aus Suche und KI, einmal im Monat</h2>
  <p>Wir planen einen kurzen Agentur-Newsletter: was sich geändert hat, was wir testen und was du daraus mitnehmen kannst. Die Anmeldung öffnet bald.</p>
  <p class="small" style="color:#9FB0D0">Du suchst Christophs Google-Ads-Magazin „Der Spielplan“? Das gibt es im <a style="color:var(--teal)" href="{CLUB}" target="_blank" rel="noopener" data-outbound="adshelden_club_magazin">Adshelden Club</a>.</p></div>
  <form onsubmit="return false" aria-describedby="nl-note"><div class="field"><label for="nl-email" style="color:#fff">E-Mail</label><input id="nl-email" type="email" disabled placeholder="name@firma.de"></div>
   <button class="btn" type="button" aria-disabled="true" disabled>Anmeldung öffnet bald</button>
   <p class="small" id="nl-note" style="margin:0;color:#9FB0D0">Inaktiv im Entwurf. Später: Double-Opt-in, eigenes Conversion-Ziel „newsletter_signup“.</p></form></div>
</div></section>'''
    page('/news/', dict(title='News zu Google Ads, OpenAI Ads & KI-Werbung | Virtuelle Helden',
                        desc='Neuigkeiten und Praxiswissen zu Google Ads, OpenAI Ads, Microsoft Ads, Werbung in KI-Antworten und UGC, erklärt von unserem Team.',
                        crumbs=[('News', '/news/')]), body, 'news_overview', 'news', sticky_cta=False)

ARTICLES = {
 'werbung-in-ki-antworten': ('''<p class="lead">Fast jede Woche lese ich eine neue Schlagzeile zu Werbung in KI-Assistenten. Manche stimmen, manche sind schon wieder überholt, und einige beziehen sich nur auf die USA. Hier ist der Stand für Deutschland, so wie wir ihn Ende November 2026 sehen.</p>
<nav class="toc" aria-label="Inhalt"><strong>Inhalt</strong><ol><li><a href="#s1">ChatGPT: buchbar</a></li><li><a href="#s2">Google: KI-Übersichten und AI Mode</a></li><li><a href="#s3">Gemini: noch keine Werbung</a></li><li><a href="#s4">Microsoft: Copilot</a></li><li><a href="#s5">Was wir dir raten</a></li></ol></nav>
<h2 id="s1">ChatGPT: in Deutschland buchbar</h2>
<p>Seit dem 24. August 2026 zeigt ChatGPT auch hierzulande Anzeigen. Sie stehen gekennzeichnet unter der Antwort und erscheinen nur bei Nutzern der kostenlosen Version und des Go-Tarifs. Wer Plus oder einen Business-Tarif nutzt, sieht keine Werbung.</p>
<p>Gebucht wird über den Ads Manager von OpenAI. Inzwischen können auch Unternehmen mit Sitz in Deutschland dort selbst ein Konto eröffnen, ohne Umweg über eine Agentur oder einen Vertriebskontakt. Abgerechnet wird je nach Ziel nach Impressionen oder Klicks.</p>
<p>Wichtig für Europa: Personalisierte Werbung ist hier zunächst ausgeschaltet. Ausgespielt wird nach dem Thema des Gesprächs, nach Standort und Sprache. Für dich heißt das, dass die Auswahl der Themen ähnlich wichtig ist wie die Auswahl von Keywords in der Google-Suche.</p>
<h2 id="s2">Google: Anzeigen rund um die KI-Übersichten</h2>
<p>Die KI-Übersichten (AI Overviews) erscheinen in Deutschland inzwischen bei sehr vielen Suchanfragen. Deine normalen Such-, Shopping- und Performance-Max-Anzeigen können darüber und darunter erscheinen. Eine eigene Kampagne brauchst du dafür nicht.</p>
<p>Anzeigen direkt <em>in</em> der Übersicht gibt es bisher nur auf Englisch in einer Handvoll Länder. Im AI Mode, dem Chat-Modus der Google-Suche, testet Google neue Anzeigenformate, zuerst in den USA. Einen Termin für Deutschland hat Google bisher nicht genannt. Manche Berichte sprechen von einem baldigen Start, eine offizielle Ankündigung habe ich aber nicht gefunden.</p>
<div class="callout"><p><strong>Was du jetzt schon tun kannst:</strong> Prüf, ob deine Kampagnen auch längere, als Frage formulierte Suchanfragen abdecken. Genau die lösen häufig eine KI-Übersicht aus. Broad Match mit sauberen Ausschlüssen und guten Assets ist hier meist besser aufgestellt als eine enge Keyword-Liste.</p></div>
<h2 id="s3">Gemini: noch keine Werbung</h2>
<p>In der Gemini-App gibt es derzeit keine Anzeigen. Ende 2025 berichtete Adweek, Google habe Werbekunden Anzeigen in Gemini für 2026 in Aussicht gestellt. Google hat das damals dementiert. Später hieß es von Google, Werbung in Gemini sei nicht ausgeschlossen.</p>
<p>Ehrlich gesagt: Niemand außerhalb von Google weiß, wann und wie das kommt. Falls es kommt, ist es sehr wahrscheinlich, dass du es über Google Ads buchst. Ein gut geführtes Google-Ads-Konto ist also auch hier die beste Vorbereitung.</p>
<h2 id="s4">Microsoft Copilot</h2>
<p>Hier ist die Lage weniger klar, als viele Artikel vermuten lassen. Microsoft hat 2025 angekündigt, Anzeigen in Copilot auszuspielen, laut Fachpresse auch im deutschen Markt. Neue Formate wie die sogenannten Showroom Ads laufen aber nur als Pilot mit ausgewählten Werbekunden. Eine offizielle Microsoft-Übersicht, welche Anzeigen in Deutschland tatsächlich in Copilot erscheinen, habe ich nicht gefunden.</p><p>Für die Praxis heißt das: Eine eigene Copilot-Kampagne gibt es nicht. Wer Microsoft Ads nutzt, ist automatisch für alle Platzierungen vorgesehen, die Microsoft freigibt. Wie viel davon wirklich in Copilot landet, ist offen. Wir würden das heute nicht als Argument für Microsoft Ads anführen.</p>
<h2 id="s5">Was wir dir raten</h2>
<ol><li><strong>Google Ads zuerst in Ordnung bringen.</strong> Das ist der Kanal mit dem meisten Volumen, und er wird auch bei den KI-Übersichten und vermutlich bei Gemini die Grundlage sein.</li>
<li><strong>ChatGPT gezielt testen.</strong> Mit festem Budget, festem Zeitraum und vorher festgelegtem Ziel. Nicht, weil es neu ist, sondern wenn deine Kunden dort tatsächlich Fragen zu deinem Thema stellen.</li>
<li><strong>Tracking prüfen.</strong> Neue Kanäle lassen sich nur bewerten, wenn du weißt, was eine Anfrage wert ist. Ohne saubere Messung bleibt jeder Test ein Bauchgefühl.</li></ol>
<p>Ich aktualisiere diesen Beitrag, sobald sich bei einem der Kanäle etwas ändert.</p>''', 'christoph'),

 'werbung-in-chatgpt': ('''<p class="lead">Seit Ende August 2026 laufen in ChatGPT auch in Deutschland Anzeigen. Die Frage, die ich seitdem am häufigsten höre: „Sollten wir da jetzt rein?“ Meine Antwort ist meistens: Vielleicht. Aber erst, wenn ein paar Dinge geklärt sind.</p>
<nav class="toc" aria-label="Inhalt"><strong>Inhalt</strong><ol><li><a href="#s1">Wo die Anzeigen erscheinen</a></li><li><a href="#s2">Wer sie sieht</a></li><li><a href="#s3">Formate und Kosten</a></li><li><a href="#s4">Für wen sich ein Test lohnt</a></li><li><a href="#s5">Fünf Fragen vor dem Start</a></li></ol></nav>
<h2 id="s1">Wo die Anzeigen erscheinen</h2>
<p>Die Anzeigen stehen unter der Antwort, klar als Werbung gekennzeichnet. Sie erscheinen, wenn das Gespräch zu deinem Angebot passt. Laut OpenAI hat die Werbung keinen Einfluss darauf, was ChatGPT antwortet. Du kaufst also keinen Platz in der Antwort, sondern eine Anzeige neben einem Gespräch, in dem es gerade um dein Thema geht.</p>
<p>Das ist ein anderer Moment als in der Google-Suche. Wer bei Google sucht, will oft sofort klicken. Wer in ChatGPT fragt, hat meistens gerade eine ausführliche Antwort gelesen und ist schon einen Schritt weiter. Deine Anzeige muss genau dort ansetzen.</p>
<h2 id="s2">Wer sie sieht</h2>
<p>Erwachsene Nutzer der kostenlosen Version und des Go-Tarifs. Plus, Pro und die Business-Tarife bleiben werbefrei. In der EU und der Schweiz wird zunächst nicht personalisiert. Ausgespielt wird nach Gesprächsthema, Standort und Sprache, nicht nach Chatverlauf oder gespeicherten Erinnerungen.</p>
<h2 id="s3">Formate und Kosten</h2>
<p>Es gibt Anzeigen mit Titel, Text und Bild, eine Variante mit mehreren Bildern und Produktanzeigen, die aus einem Produktfeed gespeist werden. Wer seinen Feed schon für Google Shopping pflegt, hat hier einen Vorsprung.</p>
<p>Gebucht wird im Ads Manager von OpenAI, auch als Selbstbuchung. Das Mindestbudget ist niedrig, ein Test scheitert also nicht am Einstiegspreis. Er scheitert eher daran, dass nach drei Wochen zu wenige Daten da sind, um etwas zu entscheiden. Plane das Budget deshalb vom Ziel her: Wie viele Klicks oder Anfragen brauchst du, um eine Aussage treffen zu können?</p>
<h2 id="s4">Für wen sich ein Test lohnt</h2>
<ul><li><strong>Erklärungsbedürftige Angebote:</strong> Weiterbildung, Software, Beratung, Reisen. Themen, zu denen Menschen ausführlich nachfragen, bevor sie sich entscheiden.</li>
<li><strong>Onlineshops mit gepflegtem Produktfeed:</strong> Produktanzeigen passen gut zu Kaufberatungs-Fragen.</li>
<li><strong>Unternehmen mit funktionierenden Suchkampagnen:</strong> Wer aus Google Ads weiß, was eine Anfrage wert sein darf, kann einen ChatGPT-Test sauber bewerten.</li></ul>
<p>Weniger geeignet ist der Kanal, wenn du ein sehr lokales Angebot hast, das kaum jemand im Chat recherchiert, oder in Branchen mit besonderen Einschränkungen wie Gesundheit, Finanzen oder Recht. Das sollte man vorher prüfen.</p>
<h2 id="s5">Fünf Fragen vor dem Start</h2>
<ol><li>Stellen meine Kunden überhaupt Fragen zu meinem Thema in ChatGPT?</li><li>Ist meine Branche von Einschränkungen betroffen?</li><li>Messe ich Conversions sauber, auch mit Cookie-Einwilligung?</li><li>Passt meine Landingpage zu jemandem, der gerade eine ausführliche Antwort gelesen hat?</li><li>Welches Ergebnis muss der Test bringen, damit ich weitermache?</li></ol>
<p>Wenn du die fünf Fragen beantworten kannst, ist ein Test eine gute Idee. Wenn nicht, fang bei der Frage an, bei der du hängst.</p>
<div class="callout"><p><strong>Stand November 2026.</strong> Der Kanal ändert sich gerade schnell. Ich passe den Beitrag an, sobald es Neuigkeiten gibt.</p></div>''', 'christoph'),

 'performance-marketing-und-ki': ('''<p class="lead">In Gesprächen mit Kunden fällt gerade oft der Satz „Mit KI ist ja jetzt alles anders.“ Manches stimmt. Aber vieles, worauf es bei bezahlter Werbung ankommt, ist genau so geblieben, wie es vor zehn Jahren war.</p>
<h2>Was sich wirklich geändert hat</h2>
<p><strong>Die Plattformen entscheiden mehr selbst.</strong> Gebote, Zielgruppen und sogar Anzeigentexte werden in Google Ads und Microsoft Ads zunehmend automatisch gesteuert. Performance Max ist das deutlichste Beispiel: Du gibst Ziele, Budget und Material vor, Google verteilt den Rest.</p>
<p><strong>Die Suchergebnisseite sieht anders aus.</strong> Über vielen Ergebnissen steht heute eine KI-Übersicht. Anzeigen erscheinen darüber und darunter. Das verändert, wie viel Aufmerksamkeit eine Anzeige bekommt und welche Suchanfragen überhaupt noch zum Klick führen.</p>
<p><strong>Es gibt neue Orte für Werbung.</strong> ChatGPT zeigt Anzeigen, und Google testet Anzeigen im AI Mode. Die Frage ist nicht mehr nur „Wo wird gesucht?“, sondern auch „Wo wird gefragt?“.</p>
<h2>Was gleich geblieben ist</h2>
<p><strong>Tracking entscheidet.</strong> Automatische Gebote sind nur so gut wie die Signale, die sie bekommen. Wenn deine Conversion-Messung unvollständig ist oder Newsletter-Anmeldungen genauso zählen wie echte Anfragen, optimiert die KI zielsicher auf das Falsche.</p>
<p><strong>Das Angebot muss passen.</strong> Keine Automatisierung rettet eine Landingpage, die nicht sagt, was du anbietest und warum man dir vertrauen sollte.</p>
<p><strong>Jemand muss Entscheidungen treffen.</strong> Welches Budget ist sinnvoll? Welche Kampagne lohnt sich nicht mehr? Ist ein neuer Kanal einen Test wert? Das nimmt dir keine Plattform ab, auch wenn sie es gerne so darstellt.</p>
<h2>Wo du jetzt genauer hinschauen solltest</h2>
<ol><li><strong>Deine Conversions:</strong> Zählen nur die Aktionen, die wirklich Geschäft bringen? Werden doppelte Anfragen herausgefiltert?</li>
<li><strong>Dein Material:</strong> Automatisierte Kampagnen brauchen gute Texte, Bilder und Videos. Wer nichts liefert, bekommt von Google generierte Anzeigen, die nicht immer zur Marke passen.</li>
<li><strong>Deine Suchbegriffe:</strong> Auch bei automatischen Kampagnen lohnt der Blick in die Suchbegriffe. Dort siehst du am schnellsten, ob dein Budget an der richtigen Stelle landet.</li></ol>
<p>Kurz gesagt: KI macht gutes Performance Marketing schneller und schlechtes teurer. Die Grundlagen waren nie wichtiger.</p>''', 'christoph'),

 'ugc-fuer-meta-ads': ('''<p class="lead">Eine Frage bekomme ich ständig: „Wir haben ein UGC-Video machen lassen, es lief aber nicht. Funktioniert UGC bei uns einfach nicht?“ Meistens liegt es nicht am Format. Sondern daran, dass ein einzelnes Video getestet wurde.</p>
<h2>Warum ein Video selten reicht</h2>
<p>Ob eine Anzeige auf Instagram, Facebook oder YouTube funktioniert, entscheidet sich in den ersten zwei, drei Sekunden. Wenn der Einstieg nicht greift, sieht niemand den Rest, egal wie gut er ist. Und welcher Einstieg greift, weiß vorher keiner genau. Auch ich nicht.</p>
<p>Deshalb drehe ich pro Video mehrere Hooks. Der Hauptteil bleibt gleich, nur der Anfang ändert sich. So testest du mit überschaubarem Aufwand drei, vier Varianten statt einer.</p>
<h2>Drei Hook-Typen, die ich fast immer teste</h2>
<ul><li><strong>Das Problem:</strong> Ein Satz, in dem sich die Zielgruppe wiedererkennt. „Du stehst auch jeden Morgen vor dem Kühlschrank und hast keine Idee?“</li>
<li><strong>Das Ergebnis zuerst:</strong> Das Video beginnt mit dem Vorher-Nachher oder dem fertigen Ergebnis und erklärt dann, wie es dazu kam.</li>
<li><strong>Die ehrliche Meinung:</strong> „Ich war skeptisch, aber …“. Funktioniert besonders gut bei Produkten, bei denen viele Vorbehalte haben.</li></ul>
<h2>So baust du den Test auf</h2>
<ol><li><strong>Ein Ziel festlegen.</strong> Klicks, Käufe oder Anfragen. Nicht alles gleichzeitig.</li>
<li><strong>Varianten gleich behandeln.</strong> Gleiche Zielgruppe, gleiches Budget, gleicher Zeitraum. Sonst vergleichst du am Ende Äpfel mit Birnen.</li>
<li><strong>Genug laufen lassen.</strong> Nach zwei Tagen sieht man selten etwas Belastbares. Plane mindestens eine bis zwei Wochen ein, je nach Budget.</li>
<li><strong>Auf die richtigen Zahlen schauen.</strong> Wie viele Menschen schauen über die ersten Sekunden hinaus? Wie viele klicken? Und am Ende: Was kostet ein Kauf oder eine Anfrage?</li></ol>
<h2>Nicht nur für Meta</h2>
<p>Dieselben Videos funktionieren auch auf YouTube, als Shorts im Hochformat oder als In-Stream-Anzeige im Querformat. In Google Ads laufen sie über Demand Gen oder Performance Max. Gerade bei Performance Max lohnt sich eigenes Videomaterial, weil Google sonst selbst Videos aus deinen Bildern baut.</p>
<div class="callout"><p><strong>Mein Tipp:</strong> Lass dir neben dem fertigen Schnitt immer das Rohmaterial geben. Daraus lassen sich später neue Varianten schneiden, ohne neu zu drehen.</p></div>''', 'olla'),

 'microsoft-ads-als-ergaenzung': ('''<p class="lead">Microsoft Ads wird oft unterschätzt. Dabei kann der zweite Suchkanal zusätzliche Anfragen bringen, wenn man ihn nicht nur als Kopie von Google Ads behandelt.</p>
<h2>Der Import ist ein Anfang</h2>
<p>Microsoft Ads erlaubt den Import deiner Google-Ads-Kampagnen mit wenigen Klicks. Das spart Zeit und ist ein guter Start. Aber das Suchvolumen ist kleiner, der Wettbewerb ein anderer und die Zielgruppe oft etwas älter und stärker am Arbeitsplatz unterwegs. Gebote, Budgets und Ausschlüsse solltest du nach dem Import deshalb gezielt anpassen.</p>
<p>Ein häufiger Fehler: Der Import läuft automatisch weiter und überschreibt Änderungen, die man in Microsoft Ads gemacht hat. Prüf, ob der automatische Import wirklich so eingestellt ist, wie du es willst.</p>
<h2>Woran du erkennst, ob es passt</h2>
<ul><li>Deine Google-Ads-Kampagnen laufen stabil und du suchst zusätzliche Anfragen.</li><li>Deine Kunden suchen oft am Arbeitsplatz, wo Edge und Bing auf vielen Rechnern voreingestellt sind.</li><li>Du sprichst Geschäftskunden an. Microsoft Ads erlaubt die Ausrichtung nach Branche, Unternehmen und Position, weil die Daten aus LinkedIn kommen.</li></ul>
<h2>Und Copilot?</h2>
<p>Microsoft hat Anzeigen in Copilot angekündigt, neue Formate laufen bisher aber nur als Pilot. Ob und wie oft deine Anzeigen in Deutschland dort erscheinen, lässt sich derzeit nicht verlässlich sagen. Den aktuellen Stand fassen wir im Beitrag <a href="/news/werbung-in-ki-antworten/">Werbung in KI-Antworten</a> zusammen. Der Grund für Microsoft Ads bleibt die Bing-Suche.</p>
<h2>Klein anfangen, sauber messen</h2>
<p>Wir starten Microsoft Ads meistens mit den Kampagnen, die in Google Ads am besten laufen. Nach vier bis sechs Wochen sieht man, ob die Kosten pro Anfrage in einem ähnlichen Bereich liegen. Wenn ja, lohnt es sich, den Kanal auszubauen.</p>''', 'christoph'),
}
def build_articles():
    authors = {'olla': ('Olla Gerber', 'Mitgründerin, Performance Marketing & UGC', 'olla-gerber-ugc-creator.webp'),
               'christoph': ('Christoph Pössnicker', 'Mitgründer, Google Ads & Microsoft Ads', 'christoph-poessnicker-google-ads.webp')}
    for n in NEWS:
        content, au = ARTICLES[n['slug']]
        an, ar, ap = authors[au]
        s = SVC[n['svc']]
        others = ''.join(post_card(x) for x in [x for x in NEWS if x is not n][:2])
        body = f'''<article><section class="hero grain page-hero"><div class="wrap" style="position:relative;z-index:1"><div class="article">
 <nav class="breadcrumb" aria-label="Brotkrumen"><a href="/">Startseite</a> / <a href="/news/">News</a> / <span aria-current="page">{n['cat']}</span></nav>
 <div class="post__meta"><span class="tag">{n['cat']}</span><span class="tag tag--draft">Entwurf · nicht veröffentlicht</span></div>
 <h1 style="font-size:clamp(2rem,1.4rem + 2.6vw,3.2rem)">{n['title']}</h1>
 <div class="article-meta">{img(ap, '', extra=' style="width:36px;height:36px;border-radius:50%;object-fit:cover"')}<span>{an}</span><span>·</span><span>Lesezeit {n['read']}</span><span>·</span><span>Datum folgt</span></div></div></div></section>
<section class="section section--white" style="padding-top:48px"><div class="wrap"><div class="article">
 {content}
 <aside class="card card--elev" style="margin-top:48px;border-top:4px solid var(--teal)"><span class="tag">Passende Leistung</span><h3>{s['name']}</h3><p>{s['short']}</p>
  <div class="btn-row"><a class="btn" href="/kontakt/?leistung={s['key'] if s['key'] != 'google-ads-betreuung' else 'google-ads-betreuung'}" data-cta="article_service_cta">Erstgespräch vereinbaren {ARR}</a><a class="link-arrow" href="{s['url']}">Mehr zu {s['name']} {LARR}</a></div></aside>
 <div class="author">{img(ap, an)}<div><b style="font-family:var(--f-display);color:var(--navy)">{an}</b><br><span class="muted">{ar}</span></div></div>
</div></div></section>
<section class="section"><div class="wrap">{sec_head('Weiterlesen', 'Weitere Beiträge')}<div class="grid grid--2">{others}</div></div></section></article>'''
        ld = [{"@context": "https://schema.org", "@type": "Article", "headline": n['title'], "author": {"@type": "Person", "name": an},
               "publisher": {"@type": "Organization", "name": "Virtuelle Helden"}, "image": DOMAIN + IMG + 'og-virtuelle-helden.jpg'}]
        page(f"/news/{n['slug']}/", dict(title=f"{n['title'].split(':')[0]} | Virtuelle Helden", desc=n['teaser'], ogtype='article', ld=ld,
                                         crumbs=[('News', '/news/'), (n['cat'], f"/news/{n['slug']}/")]), body, 'article', 'news', sticky_cta=False)

def build_contact():
    body = f'''<section class="hero grain page-hero" style="padding-bottom:0"><div class="wrap" style="position:relative;z-index:1">
 <nav class="breadcrumb" aria-label="Brotkrumen"><a href="/">Startseite</a> / <span aria-current="page">Kontakt</span></nav>
 <span class="eyebrow">Kontakt</span><h1>Erstgespräch vereinbaren</h1>
 <p class="lead">30 Minuten per Video mit jemandem aus unserem Team, kostenlos und unverbindlich. Lieber schreiben? Dann schick uns eine kurze Anfrage.</p>
 <ul class="trust"><li>{CHECK}Persönliche Antwort, kein Vertriebsteam</li><li>{CHECK}Ehrliche Einschätzung, auch wenn wir nicht passen</li><li>{CHECK}Bei bestehendem Konto: kostenloser Account-Check</li></ul></div></section>'''
    body += contact_section(title='Was passt dir besser?', lead='Im Erstgespräch klären wir, wo du stehst, was dein Ziel ist und ob wir dir helfen können. Danach bekommst du eine klare Empfehlung für den nächsten Schritt.', sid='kontakt-optionen')
    body += f'''<section class="section"><div class="wrap grid grid--3">{quote('sascha')}{quote('stefan')}{quote('robin')}</div></section>'''
    page('/kontakt/', dict(title='Erstgespräch vereinbaren & Kontakt | Virtuelle Helden',
                           desc='Buch dein kostenloses Erstgespräch mit unserem Team oder schick uns eine kurze Anfrage zu Google Ads, OpenAI Ads, Microsoft Ads, KI-Ads oder UGC.',
                           crumbs=[('Kontakt', '/kontakt/')]), body, 'contact', '', sticky_cta=False)

def build_thanks():
    body = f'''<section class="hero grain page-hero"><div class="wrap thanks" style="position:relative;z-index:1">
 <div class="thanks__icon"><svg width="40" height="40" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12l5 5L20 7"/></svg></div>
 <div data-typ="anfrage"><h1>Danke<span data-lead-name></span>! Deine Anfrage ist bei uns.</h1>
  <p class="lead" style="margin-inline:auto">Wir lesen jede Anfrage selbst und melden uns innerhalb von zwei Werktagen per E-Mail bei dir. Wenn es schneller gehen soll, buch dir direkt einen Termin.</p>
  <div class="btn-row" style="justify-content:center"><a class="btn" href="/kontakt/#kontakt-optionen" data-cta="thanks_book">Termin direkt buchen {ARR}</a><a class="btn btn--ghost" href="/news/">Zu den News</a></div></div>
 <div data-typ="termin" hidden><h1>Dein Erstgespräch ist gebucht.</h1>
  <p class="lead" style="margin-inline:auto">Wir sehen uns am <strong data-lead-when></strong>. Die Bestätigung mit dem Video-Link kommt per E-Mail. Falls etwas dazwischenkommt, kannst du den Termin dort verschieben.</p>
  <div class="btn-row" style="justify-content:center"><a class="btn btn--ghost" href="/ueber-uns/">Wer dich erwartet</a></div></div>
 <div data-thanks class="demo-data"><span class="demo-flag">Demo · Daten, die später ans CRM gehen</span>
  <table><tbody id="demo-lead-table"><tr><td colspan="2" class="muted">Keine Demo-Anfrage in dieser Sitzung. Schick zuerst das Formular ab oder buch einen Demo-Termin.</td></tr></tbody></table>
  <p class="small muted" style="margin:12px 0 0">Die Lead-Conversion (<code>generate_lead</code>) feuert nur einmal pro Lead-ID – ein Neuladen dieser Seite zählt nicht doppelt.</p>
  <div class="pipeline" aria-label="CRM-Stufen"><span class="on">Anfrage eingegangen</span><span>qualifiziert</span><span>Kunde gewonnen</span></div></div>
</div></section>'''
    page('/danke/', dict(title='Danke für deine Anfrage | Virtuelle Helden', desc='Bestätigung deiner Anfrage bei Virtuelle Helden.', robots='noindex, nofollow'),
         body, 'thank_you', '', sticky_cta=False)


def build_impressum():
    body = f'''<section class="hero grain page-hero"><div class="wrap" style="position:relative;z-index:1">
 <nav class="breadcrumb" aria-label="Brotkrumen"><a href="/">Startseite</a> / <span aria-current="page">Impressum</span></nav>
 <h1>Impressum</h1></div></section>
<section class="section section--white" style="padding-top:48px"><div class="wrap"><div class="article">
 <h2>Anbieter</h2>
 <p>Virtuelle Helden Ltd<br>Apostolou Pavlou 16, Floor 2<br>8046 Paphos<br>Zypern</p>
 <h2>Vertreten durch die Directors</h2>
 <p>Christoph Poessnicker, Olga Gerber</p>
 <h2>Registereintrag</h2>
 <p>Registrierung: Registrar of Companies, Republik Zypern<br>Registernummer: HE 500157</p>
 <h2>Umsatzsteuer-Identifikationsnummer</h2>
 <p><span class="tag tag--draft">Platzhalter</span> USt-IdNr.: CY… (wird ergänzt, sobald vorhanden)</p>
 <h2>Kontakt</h2>
 <p>E-Mail: <a href="mailto:info@virtuellehelden.de">info@virtuellehelden.de</a><br>Telefon: <a href="tel:+491794239133">+49 179 423 91 33</a> <span class="tag tag--draft">Nummer prüfen</span></p>
 <h2>Verantwortlich für den Inhalt</h2>
 <p>Christoph Poessnicker, Anschrift wie oben</p>
 <div class="callout"><p><strong>Hinweis für die Vorschau:</strong> Diese Angaben gelten ab dem 1. Januar 2027. Vor dem Launch bitte rechtlich prüfen lassen, auch die Datenschutzerklärung muss auf die neue Gesellschaft umgestellt werden.</p></div>
</div></div></section>'''
    page('/impressum/', dict(title='Impressum | Virtuelle Helden', desc='Impressum der Virtuelle Helden Ltd, Paphos, Zypern.', crumbs=[('Impressum', '/impressum/')]),
         body, 'legal', '', sticky_cta=False)

def build_meta_files():
    urls = ['/', '/sea/', '/ki-ads/', '/openai-ads/', '/setup-management/', '/microsoft-ads/', '/google-ads-coaching/', '/ugc-videos/',
            '/ueber-uns/', '/referenzen/', '/news/', '/kontakt/', '/impressum/'] + [f"/news/{n['slug']}/" for n in NEWS]
    urls = urls + ['/en' + u for u in urls]
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<!-- Für den Launch: nur endgültige, indexierbare Seiten. /danke/ bleibt draußen. Beitrags-URLs erst nach Veröffentlichung aufnehmen. -->\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'  <url><loc>{DOMAIN}{u}</loc></url>\n' for u in urls) + '</urlset>\n'
    open(os.path.join(ROOT, 'sitemap.xml'), 'w').write(sm)
    open(os.path.join(ROOT, 'robots.txt'), 'w').write('# VORSCHAU – komplett gesperrt. Beim Launch ersetzen durch:\n# User-agent: *\n# Disallow: /danke/\n# Sitemap: https://virtuellehelden.de/sitemap.xml\nUser-agent: *\nDisallow: /\n')
    open(os.path.join(ROOT, 'redirects.txt'), 'w').write('# 301-Weiterleitungen für den Launch (alt -> neu)\n/kostenlose-beratung/   /kontakt/          301\n/leistungen/           /sea/              301  (nur falls die URL live existiert)\n/ki-sichtbarkeit/      /ki-ads/           301  (nur falls die URL live existiert)\n# Beibehalten: /setup-management/, /google-ads-coaching/, /danke/, /impressum/ (Inhalt ab 1.1.2027 neu: Virtuelle Helden Ltd, Zypern), /datenschutz/\n')

if __name__ == '__main__':
    for f in [build_home, build_sea, build_ki, build_openai, build_setup, build_microsoft, build_coaching, build_ugc, build_about, build_refs, build_news, build_articles, build_contact, build_thanks, build_impressum, build_meta_files]:
        f()
    # Englische Version (/en/) aus den deutschen Seiten + i18n/en.json
    if os.path.exists(os.path.join(ROOT, 'i18n', 'en.json')):
        import i18n; i18n.build()
