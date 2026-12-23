#!/usr/bin/env python3
"""Virtuelle Helden: Relaunch.
Erzeugt statische HTML-Seiten aus wiederverwendbaren Abschnitten.
Aufruf:  python3 build.py   ->  Seiten liegen danach im Projektordner (/, /leistungen/, …)
"""
import datetime, json, os, html, re
from PIL import Image
from i18n import faq_ld

ROOT = os.path.dirname(os.path.abspath(__file__))
IMG = '/assets/img/web/'
DOMAIN = 'https://virtuellehelden.de'
TIDYCAL_PATH = 'heldenhafte/beratung'   # TidyCal-Buchungsseite (wie auf der bisherigen Website)
TIDYCAL = 'https://tidycal.com/' + TIDYCAL_PATH
GTM_ID = 'GTM-TG554BS'      # aktiver Container der bisherigen Website (enthält GA4 G-LJTFRCE618 und Google-Ads-Conversions)
GSC_TOKEN = 'HToq4M0EACgLB_tZSRgkCjxCgvup64X4Q3nJ9wf_85g'  # Search-Console-Verifizierung (bestehende Property)
# Kontaktformular: Web3Forms-Access-Key (kostenlos, web3forms.com, mit der Empfänger-Adresse für Anfragen anlegen).
# Leer = Formular öffnet als Rückfall das E-Mail-Programm.
FORM_KEY = os.environ.get('VH_FORM_KEY', '')
# Newsletter „Bleib am Ball“: ID des Kit-Formulars (kit.com, gleiches Konto wie „Der Spielplan“).
KIT_FORM = os.environ.get('VH_KIT_FORM', '')
PHONE, PHONE_TXT, MAIL = '+491794239133', '+49 179 423 91 33', 'info@virtuellehelden.de'
CLUB = 'https://adshelden.de/'
# Pfad-Präfix, falls die Vorschau in einem Unterordner läuft (GitHub Pages ohne eigene Domain).
# Leer lassen für eigene Domain (preview.virtuellehelden.de) bzw. Live-Betrieb.
BASE = os.environ.get('VH_BASE', '/vh-relaunch-preview')
# Launch-Schalter: VH_LAUNCH=1 VH_BASE= python3 build.py
# -> indexierbar (robots index,follow), ohne Vorschau-Leiste, robots.txt für Suchmaschinen und KI-Crawler offen.
LAUNCH = os.environ.get('VH_LAUNCH') == '1'
OLLA = 'https://ugcbyolla.de/'
VAT_ID = ''                  # USt-IdNr. der Ltd (CY…). Leer = Platzhalter in der Vorschau, im Live-Build entfällt der Abschnitt
HOSTER = 'GitHub Pages (GitHub, Inc., 88 Colin P. Kelly Jr. Street, San Francisco, CA 94107, USA)'   # Hoster für die Datenschutzerklärung
PRICE_SETUP, PRICE_CARE, MIN_BUDGET = '299', '655', '5.000'   # Google Ads: ab-Preise in € (Setup einmalig, Betreuung pro Monat), Mindest-Werbebudget pro Monat. Preise netto
STAND = 'Dezember 2026'      # Stand der Angaben zu KI-Werbekanälen
UPDATED = '2026-12-23'       # dateModified für Seiten und Sitemap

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
def draft(h):
    """Interne Hinweise und Platzhalter: nur in der Vorschau, nie im Live-Build."""
    return '' if LAUNCH else h
CHECK = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12l5 5L20 7"/></svg>'
CHEV = '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" aria-hidden="true"><path d="M6 9l6 6 6-6"/></svg>'
ARR = '<span class="arr" aria-hidden="true">→</span>'
LARR = '<span aria-hidden="true">→</span>'

# ------------------------------------------------------------------ Leistungen (eine Quelle für Navigation, Übersicht, Formular)
SERVICES = [
    dict(key='google-ads-betreuung', url='/google-ads-agentur/', name='Google Ads', short='Setup oder laufende Betreuung deiner Kampagnen. Unsere Kernleistung seit über sieben Jahren.', icon='illu-google-ads-management.webp', tag='Kernleistung'),
    dict(key='openai-ads', url='/openai-ads/', name='OpenAI Ads', short='Werbung in ChatGPT: Konto, Tracking und einen ersten Kampagnentest sauber vorbereiten.', icon='illu-openai-ads.webp', tag='Neu in Deutschland', points=['Eignung für dein Angebot prüfen', 'Conversion-Messung einrichten', 'Testplan mit klaren Kriterien']),
    dict(key='microsoft-ads', url='/microsoft-ads/', name='Microsoft Ads', short='Der zweite Suchkanal: Anzeigen in Bing, Edge und MSN einrichten und betreuen.', icon='illu-microsoft-ads.webp', tag='Suchanzeigen', points=['Import aus Google Ads, dann nachschärfen', 'Ausrichtung nach Branche und Unternehmen', 'Gemeinsames Reporting mit Google Ads']),
    dict(key='coaching', url='/google-ads-coaching/', name='Google Ads Coaching', short='Einzel- und Gruppencoaching mit Christoph und der Adshelden Club für alle, die selbst ran wollen.', icon='illu-coaching.webp', tag='Selbst lernen', points=['1:1, Gruppe oder 12-Wochen-Programm', 'Live per Video im eigenen Konto', 'Vorlagen und Hilfe zwischen den Terminen']),
    dict(key='ki-ads', url='/ki-ads/', name='KI-Ads', short='Werbung dort, wo heute gefragt statt gesucht wird: ChatGPT und Googles KI-Übersichten.', icon='illu-ki-sichtbarkeit.webp', tag='Überblick'),
    dict(key='ugc', url='/ugc-videos/', name='UGC by Olla', short='Creator-Videos für Meta Ads, YouTube Ads und TikTok, gedreht mit Performance-Blick.', icon='illu-sprechblase.webp', tag='Creator-Videos', points=['Mehrere Hooks pro Video', 'Hoch- und Querformat', 'Rohmaterial inklusive']),
]
SVC = {s['key']: s for s in SERVICES}
SEA_MENU = ['google-ads-betreuung', 'openai-ads', 'microsoft-ads', 'coaching']
FORM_OPTIONS = [('', 'Bitte wählen (optional)'), ('google-ads-setup', 'Google Ads Setup (einmalig)'), ('google-ads-betreuung', 'Google Ads Betreuung (laufend)'),
                ('openai-ads', 'OpenAI Ads / Werbung in ChatGPT'), ('microsoft-ads', 'Microsoft Ads'), ('ki-ads', 'KI-Ads (Werbung in KI-Antworten)'),
                ('coaching', 'Google Ads Coaching'), ('ugc', 'UGC-Videos (UGC by Olla)'), ('unsicher', 'Weiß ich noch nicht')]
GP_URL = 'https://www.google.com/partners/agency?id=4369023044'
def gp_badge(cls=''):
    return f'<a class="gp-badge {cls}" href="{GP_URL}" target="_blank" rel="noopener" data-outbound="google_partner"><img src="{IMG}google-partner-badge.svg" alt="Google Partner" width="152" height="146" loading="lazy"><span class="sr-only"> (Profil bei Google öffnen)</span></a>'

# ------------------------------------------------------------------ Kundenstimmen (Quelle: virtuellehelden.de / adshelden.de)
QUOTES = {
    'sascha': ('Wir konnten die Performance unserer Paid-Search-Kampagnen durch die Zusammenarbeit mit Virtuelle Helden signifikant verbessern. Die mittlerweile mehrjährige Zusammenarbeit ist geprägt durch ein hohes Maß an gegenseitigem Vertrauen. Wir fühlen uns mit unserem Google-Ads-Account hier 100 % gut aufgehoben.', 'Sascha', 'Comcave College · Weiterbildung', 'kunde-sascha-comcave.webp'),
    'stefan': ('Wir arbeiten mittlerweile über zwei Jahre erfolgreich mit Christoph und Virtuelle Helden zusammen. Die Aufbereitung der Google-Kampagnen, das Consulting, die Keyword-Optimierung und das Reporting sind immer auf einem top professionellen Niveau. Wir haben auch gute Erfolge erzielt, was in der Reisebranche nicht immer ganz einfach ist.', 'Stefan', 'Novareisen · Reisebranche', 'kunde-stefan-novareisen.webp'),
    'sue': ('Sehr angenehme und persönliche Zusammenarbeit. Das Team von Virtuelle Helden begleitet uns schon seit der Gründung. Das Coaching war extrem wertvoll, somit konnten wir intern unsere Expertise erweitern und ausbauen.', 'Sue', '60 Seconds to Napoli · Gastronomie', 'kunde-sue-60-seconds.webp'),
    'robin': ('Mit dem Coaching von Virtuelle Helden gelingt der Einstieg in Google Ads um ein Vielfaches schneller und qualitativer. Das Coaching wird flexibel an individuelle Ziele, Bedürfnisse und Fortschritte angepasst. Die jahrelange Erfahrung ist Gold wert.', 'Robin', 'Olai Interactive · Webdesign-Agentur', 'kunde-robin-olai.webp'),
    'gilian': ('Die Zusammenarbeit mit Christoph war nicht nur fachlich eine große Bereicherung, sondern auch menschlich. Er war jederzeit ansprechbar, hat uns mit viel Geduld begleitet und war mehr als „nur“ ein externer Experte. Dank ihm konnten wir unsere Ergebnisse verbessern und selbst viel dazulernen.', 'Gillian', 'Endriss · Steuer-Fachschule', 'kunde-gilian-endriss.webp'),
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
 <p class="cc__text" id="cc-text">Notwendige Cookies brauchen wir, damit die Seite funktioniert. Mit deiner Zustimmung nutzen wir außerdem Statistik (Google Analytics) und Marketing (Google Ads, Microsoft Ads), um zu messen, welche Werbung ankommt. Ändern kannst du das jederzeit unter „Cookie-Einstellungen“ im Footer. Mehr dazu in der <a href="/datenschutz/">Datenschutzerklärung</a>.</p>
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

# Google Tag Manager (nur im Live-Build): wird erst geladen, wenn Statistik oder Marketing erlaubt ist
# (site.js ruft vhLoadGTM() nach der Auswahl im Banner auf). Consent Mode v2 steuert die einzelnen Tags.
GTM_HEAD = f"""
<script>window.vhLoadGTM=function(){{if(window.vhGTM)return;window.vhGTM=1;(function(w,d,s,l,i){{w[l]=w[l]||[];w[l].push({{'gtm.start':new Date().getTime(),event:'gtm.js'}});var f=d.getElementsByTagName(s)[0],j=d.createElement(s);j.async=true;j.src='https://www.googletagmanager.com/gtm.js?id='+i;f.parentNode.insertBefore(j,f);}})(window,document,'script','dataLayer','{GTM_ID}');}};
try{{var c=JSON.parse(localStorage.getItem('vh_consent'));if(c&&(c.statistics||c.marketing))vhLoadGTM();}}catch(e){{}}</script>"""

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
    robots = m.get('robots') or ('index, follow, max-image-preview:large, max-snippet:-1' if LAUNCH else 'noindex, nofollow')
    extra = ''
    if m.get('published'):
        extra += f'<meta property="article:published_time" content="{m["published"]}">\n<meta property="article:modified_time" content="{m.get("modified", m["published"])}">\n'
    if m.get('author'):
        extra += f'<meta name="author" content="{E(m["author"])}">\n'
    return f'''<!doctype html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<meta name="robots" content="{robots}">
<link rel="canonical" href="{DOMAIN}{path}">
<link rel="alternate" hreflang="de" href="{DOMAIN}{path}">
<link rel="alternate" hreflang="en" href="{DOMAIN}/en{path}">
<link rel="alternate" hreflang="x-default" href="{DOMAIN}{path}">
<script>/* Consent Mode v2: standardmäßig alles abgelehnt, bis eine Auswahl gespeichert ist */
window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}
gtag('consent','default',{{ad_storage:'denied',ad_user_data:'denied',ad_personalization:'denied',analytics_storage:'denied',functionality_storage:'granted',security_storage:'granted',wait_for_update:500}});
window.uetq=window.uetq||[];window.uetq.push('consent','default',{{ad_storage:'denied'}});
try{{var c=JSON.parse(localStorage.getItem('vh_consent'));if(c){{gtag('consent','update',{{analytics_storage:c.statistics?'granted':'denied',ad_storage:c.marketing?'granted':'denied',ad_user_data:c.marketing?'granted':'denied',ad_personalization:c.marketing?'granted':'denied'}});window.uetq.push('consent','update',{{ad_storage:c.marketing?'granted':'denied'}});}}}}catch(e){{}}
</script>{GTM_HEAD if LAUNCH else ''}
<meta name="google-site-verification" content="{GSC_TOKEN}">
<meta property="og:type" content="{m.get('ogtype', 'website')}">
<meta property="og:locale" content="de_DE">
<meta property="og:site_name" content="Virtuelle Helden">
<meta property="og:title" content="{E(m.get('ogtitle', title))}">
<meta property="og:description" content="{E(desc)}">
<meta property="og:url" content="{DOMAIN}{path}">
<meta property="og:image" content="{DOMAIN}{IMG}{og}">
{extra}<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{E(m.get('ogtitle', title))}">
<meta name="twitter:description" content="{E(desc)}">
<link rel="icon" type="image/png" href="{IMG}favicon.png">
<link rel="preload" href="/assets/fonts/inter-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/assets/fonts/plus-jakarta-sans-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/css/site.css">
{ldh}
</head>'''

def header(active, contact='/kontakt/'):
    sea = [SVC[k] for k in SEA_MENU if k != 'coaching']  # Coaching steht als eigener Punkt in der Hauptnavigation
    drop = ''.join(f'<a href="{s["url"]}"><strong>{s["name"]}</strong><small>{s["short"]}</small></a>' for s in sea)
    msub = ''.join(f'<li class="sub"><a href="{s["url"]}">{s["name"]}</a></li>' for s in sea)
    def cur(k): return ' aria-current="page"' if active == k else ''
    PHONE_ICO = '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1.9.4 1.8.7 2.7a2 2 0 0 1-.5 2.1L8 9.8a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.7.7a2 2 0 0 1 1.7 2z"/></svg>'
    MAIL_ICO = '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="2" y="4" width="20" height="16" rx="2"/><path d="m22 7-10 6L2 7"/></svg>'
    prev = '' if LAUNCH else '<span class="topbar__preview" title="Vorschau, nicht im Suchindex">Vorschau</span>'
    return f'''<div class="topbar"><div class="wrap topbar__in">
 <p class="topbar__news">{prev}<a href="/newsletter/" data-cta="topbar_newsletter"><span class="topbar__ball" aria-hidden="true"></span><strong>Bleib am Ball:</strong> <span class="topbar__long">zweimal im Monat die wichtigsten SEA-News per E-Mail</span><span class="topbar__short">SEA-News, 2x im Monat</span> <span aria-hidden="true">→</span></a></p>
 <div class="topbar__meta">
  <a class="topbar__link" href="tel:{PHONE}" data-cta="topbar_phone">{PHONE_ICO}<span>{PHONE_TXT}</span></a>
  <a class="topbar__link" href="mailto:{MAIL}" data-cta="topbar_mail">{MAIL_ICO}<span>{MAIL}</span></a>
  <div class="lang" translate="no" role="group" aria-label="Sprache / Language"><a class="lang__opt is-active" href="__PATH__" lang="de" hreflang="de" aria-current="true">DE</a><a class="lang__opt" href="/en__PATH__" lang="en" hreflang="en">EN</a></div>
 </div>
</div></div>
<header class="site-header">
 <div class="wrap nav">
  <a class="nav__logo" href="/" aria-label="Virtuelle Helden, zur Startseite">{img('virtuelle-helden-logo.png', 'Virtuelle Helden', lazy=False)}</a>
  <nav class="nav__menu" aria-label="Hauptnavigation">
   <ul class="nav__list">
    <li class="has-drop"><button class="nav__link" type="button" aria-expanded="false" aria-controls="drop-sea"{' aria-current="page"' if active == 'sea' else ''}>SEA {CHEV}</button>
     <div class="drop" id="drop-sea">{drop}<a class="drop__all" href="/sea/"><strong>Was ist SEA? Alle Kanäle im Überblick →</strong></a></div></li>
    <li><a class="nav__link" href="/google-ads-coaching/"{cur('coaching')}>Coaching</a></li>
    <li><a class="nav__link" href="/ki-ads/"{cur('ki-ads')}>KI-Ads</a></li>
    <li><a class="nav__link" href="/ugc-videos/"{cur('ugc')}>UGC</a></li>
    <li><a class="nav__link" href="/ueber-uns/"{cur('ueber-uns')}>Über uns</a></li>
    <li><a class="nav__link" href="/referenzen/"{cur('referenzen')}>Referenzen</a></li>
    <li><a class="nav__link" href="/news/"{cur('news')}>News</a></li>
   </ul>
  </nav>
  <a class="btn btn--sm nav__cta" href="{contact}" data-cta="header">Kontakt</a>
  <button class="nav__toggle" type="button" aria-expanded="false" aria-controls="mnav" aria-label="Menü öffnen"><svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h10"/></svg></button>
 </div>
 <nav class="mnav" id="mnav" aria-label="Mobile Navigation"><div class="wrap"><ul>
  <li><a href="/sea/">SEA</a></li>{msub}
  <li><a href="/google-ads-coaching/">Coaching</a></li><li><a href="/ki-ads/">KI-Ads</a></li><li><a href="/ugc-videos/">UGC</a></li>
  <li><a href="/ueber-uns/">Über uns</a></li><li><a href="/referenzen/">Referenzen</a></li><li><a href="/news/">News</a></li></ul>
  <a class="btn" href="{contact}" data-cta="mobile_menu">Kontakt {ARR}</a></div></nav>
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
   <div><h3>Agentur</h3><ul><li><a href="/ueber-uns/">Über uns</a></li><li><a href="/referenzen/">Referenzen</a></li><li><a href="/news/">News</a></li><li><a href="/newsletter/">Newsletter</a></li><li><a href="/kontakt/">Kontakt</a></li>
    <li><a href="{CLUB}" target="_blank" rel="noopener" data-outbound="adshelden_club">Adshelden Club ↗</a></li><li><a href="{OLLA}" target="_blank" rel="noopener" data-outbound="ugc_portfolio">UGC by Olla ↗</a></li></ul></div>
   <div><h3>Kontakt</h3><ul>
    <li><a href="tel:{PHONE}" data-cta="footer_phone">{PHONE_TXT}</a></li>
    <li><a href="mailto:info@virtuellehelden.de" data-cta="footer_mail">info@virtuellehelden.de</a></li>
    <li>Virtuelle Helden Ltd<br>Apostolou Pavlou 16, Floor 2<br>8046 Paphos, Zypern</li></ul></div>
  </div>
  <div class="foot__bottom"><span>© 2026 Virtuelle Helden Ltd</span>
   <span><a href="/impressum/">Impressum</a> · <a href="/datenschutz/">Datenschutz</a> · <button type="button" class="linklike" data-cc-open>Cookie-Einstellungen</button></span></div>
 </div>
</footer>'''

def sticky(label='Kontakt', href='/kontakt/'):
    return f'<div class="sticky-cta" aria-hidden="false"><a class="btn" href="{href}" data-cta="sticky_mobile">{label} {ARR}</a></div>'

def page(path, m, body, page_type, active='', sticky_cta=True, sticky_label='Kontakt', sticky_href='/kontakt/'):
    fl = faq_ld(body)  # FAQPage-Daten aus den sichtbaren Fragen (gleiche Funktion baut die englische Fassung)
    if fl: m = dict(m, ld=m.get('ld', []) + [fl])
    out = head(m, path) + f'\n<body data-page="{page_type}"{" class=\"has-sticky\"" if sticky_cta else ""}>\n' + '<a class="sr-only" href="#main">Zum Inhalt springen</a>\n' + header(active, sticky_href) + f'\n<main id="main">{body}</main>\n' + footer()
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
 <div class="cta-band__proof">{faces}<span>„Persönlich, unkompliziert, zielorientiert“, sagen unsere Kunden.</span></div></div>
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
    return f'''<form class="form" id="{fid}" data-lead-form data-preselect="{preselect}"{f' data-key="{FORM_KEY}"' if FORM_KEY else ''} novalidate>
 <div class="form__summary" role="alert" aria-live="assertive"></div>
 <input type="checkbox" name="botcheck" class="hp" tabindex="-1" autocomplete="off" aria-hidden="true">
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
 <p class="privacy">Wir nutzen deine Angaben nur, um deine Anfrage zu beantworten. Mehr dazu in der <a href="/datenschutz/">Datenschutzerklärung</a>.</p>
</form>'''

def booking_widget():
    # TidyCal wird erst nach Klick geladen (kein Drittanbieter-Aufruf ohne Zutun der Besucher).
    # In TidyCal einstellen: Weiterleitung nach der Buchung auf https://virtuellehelden.de/danke/?typ=termin
    return f'''<div class="booking" data-booking data-tidycal="{TIDYCAL_PATH}">
 <div class="booking__intro"><ul class="booking__facts"><li>{CHECK}30 Minuten per Video</li><li>{CHECK}kostenlos und unverbindlich</li><li>{CHECK}Termin direkt im Kalender wählen</li></ul>
 <button class="btn" type="button" data-booking-open>Freie Termine anzeigen {ARR}</button>
 <p class="privacy">Der Kalender wird von unserem Buchungsdienst TidyCal geladen, sobald du auf den Button klickst. <a href="{TIDYCAL}" target="_blank" rel="noopener" data-booking-ext>Kalender in neuem Tab öffnen ↗</a></p></div>
 <div class="booking__cal" data-booking-cal hidden></div>
</div>'''

def contact_section(preselect='', title='Lass uns über dein Vorhaben sprechen', lead='Such dir aus, was dir lieber ist: ein kurzes Videogespräch oder eine schriftliche Anfrage. Wir melden uns persönlich. Kein Callcenter, kein Vertriebsteam.', sid='kontakt'):
    return f'''<section class="section section--white" id="{sid}"><div class="wrap">
 {sec_head('Kontakt', title, lead)}
 <div class="contact">
  <div class="card card--elev"><h3>Erstgespräch vereinbaren</h3>
   <p>30 Minuten per Video mit jemandem aus unserem Team. Wir schauen uns deine Situation an und sagen dir ehrlich, ob und wie wir helfen können. Du buchst direkt in Christophs Kalender, die Zeiten siehst du in deiner Zeitzone.</p>
   {booking_widget()}
   <div class="or">oder direkt</div>
   <div class="contact-direct"><a href="tel:{PHONE}" data-cta="contact_phone">{PHONE_TXT}</a><a href="mailto:{MAIL}" data-cta="contact_mail">{MAIL}</a></div>
  </div>
  <div class="card card--elev" id="anfrage"><h3>Anfrage senden</h3>
   <p>Drei Pflichtfelder, mehr brauchen wir nicht. Wir antworten dir persönlich, innerhalb von zwei Werktagen per E-Mail.</p>
   {lead_form(preselect)}
  </div>
 </div>
 <h3 style="margin:var(--s7) 0 var(--s4)">Wie es danach weitergeht</h3>
 {steps([('Rückmeldung', 'Beim Termin kommt die Bestätigung mit dem Video-Link gleich per E-Mail. Auf eine Anfrage antworten wir innerhalb von zwei Werktagen.'), ('Gespräch', 'Wo stehst du, was ist dein Ziel, was läuft schon? Ein bestehendes Google-Ads-Konto schauen wir uns kostenlos an.'), ('Empfehlung', 'Du bekommst eine ehrliche Einschätzung und, wenn es für beide passt, ein individuelles Angebot.')], 'steps--3')}
</div></section>'''

# Stand der Werbemöglichkeiten in KI-Umgebungen (Deutschland). Vor Launch erneut prüfen.
KI_CHANNELS = [
    ('live', 'Live in Deutschland', 'ChatGPT', 'OpenAI Ads', 'Seit dem 24. August 2026 zeigt ChatGPT auch in Deutschland Anzeigen, gekennzeichnet unter der Antwort. Buchbar über den Ads Manager von OpenAI, auch ohne Agentur.', '/openai-ads/', 'Zu OpenAI Ads'),
    ('live', 'Live in Deutschland', 'Google: KI-Übersichten', 'Google Ads', 'Deine Such-, Shopping- und Performance-Max-Anzeigen können über und unter den KI-Übersichten erscheinen. Anzeigen direkt in der Übersicht gibt es bisher nur auf Englisch in ausgewählten Ländern.', '/google-ads-agentur/', 'Zu Google Ads'),
    ('soon', 'Noch nicht in DE', 'Google AI Mode', 'Google Ads', 'Im KI-Modus der Google-Suche zeigt Google Anzeigen bisher in den USA und einigen weiteren Ländern, jeweils auf Englisch. Für Deutschland gibt es noch keinen Termin. Gebucht wird später voraussichtlich über Google Ads.', '', ''),
    ('soon', 'Offen', 'Gemini-App', 'noch kein Angebot', 'In der Gemini-App gibt es bisher keine Werbung. Google baut dafür aber ein eigenes Werbeteam auf. Wir beobachten das und melden uns, sobald es konkret wird.', '', ''),
]
def ki_channels():
    out = ''
    for st, label, name, via, text, url, cta in KI_CHANNELS:
        link = f'<a class="link-arrow" href="{url}">{cta} {LARR}</a>' if url else ''
        out += f'<div class="card kch kch--{st}"><span class="kch__st">{label}</span><h3>{name}</h3><p class="kch__via">Gebucht über: <b>{via}</b></p><p>{text}</p>{link}</div>'
    return f'<div class="kch-grid">{out}</div><p class="small muted" style="margin-top:16px">Stand: {STAND}. Der Markt bewegt sich schnell, deshalb prüfen wir diese Übersicht regelmäßig.</p>'

def chat_visual():
    return '''<div class="chat" role="img" aria-label="Illustration: Unter einer KI-Antwort in einem Chat erscheint eine gekennzeichnete Anzeige.">
 <p class="chat__q">Welche Weiterbildung zum Online-Marketing passt für Berufseinsteiger?</p>
 <div class="chat__a"><span class="chat__label chat__label--org">Antwort der KI</span>
  <p style="margin:0 0 4px">Für den Einstieg eignen sich berufsbegleitende Kurse mit Praxisprojekten. Achte auf Förderfähigkeit, feste Ansprechpartner und echte Kampagnen statt reiner Theorie …</p>
  <span class="chat__label chat__label--paid">● Anzeige unter der Antwort</span>
  <div class="chat__ad"><i>DA</i><span><b>Deine Akademie</b><small>Online-Marketing-Kurs, Start jeden Monat · Gesponsert</small></span></div></div>
</div>'''

def duo(gp=False):
    return f'''<div class="duo">{f'<div class="duo__gp">{gp_badge("gp-badge--label")}</div>' if gp else ''}
 <div class="duo__badge">{img('favicon.png', '', lazy=False)}Olla &amp; Christoph · Gründer</div>
 <figure>{img('olla-gerber-ugc-creator.webp', 'Olla Gerber, Gründerin von Virtuelle Helden', prio=True, lazy=False)}<figcaption>Olla<span>Performance Marketing &amp; UGC</span></figcaption></figure>
 <figure>{img('christoph-poessnicker-google-ads.webp', 'Christoph Pössnicker, Gründer von Virtuelle Helden, mit Basketball in Google-Farben', prio=True, lazy=False)}<figcaption>Christoph<span>Performance Marketing &amp; AI</span></figcaption></figure>
</div>'''

def svc_card(s, extra=''):
    return f'''<a class="card card--link" href="{s['url']}" data-cta="service_card_{s['key']}">{img(s['icon'], '', cls='card__icon')}<span class="tag">{s['tag']}</span>
<h3>{s['name']}</h3><p>{s['short']}</p>{extra}<span class="link-arrow">Mehr erfahren<span class="sr-only"> zu {s['name']}</span> {LARR}</span></a>'''

def services_block(h_tag='h2'):
    ga, ki = SVC['google-ads-betreuung'], SVC['ki-ads']
    rest = ''.join(svc_card(SVC[k], '<ul class="card__list">' + ''.join(f'<li>{p}</li>' for p in SVC[k]['points']) + '</ul>') for k in ['openai-ads', 'microsoft-ads', 'coaching', 'ugc'])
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
 <a class="chip" href="/google-ads-agentur/#setup">Google Ads Setup</a><a class="chip" href="/google-ads-agentur/#betreuung">Google Ads Betreuung</a>
 <a class="chip" href="/sea/">Was ist SEA?</a><a class="chip" href="/google-ads-coaching/#adshelden-club">Adshelden Club</a></div>'''

# Beiträge: neueste zuerst. 'date' = Veröffentlichung, 'mod' = letzte inhaltliche Prüfung.
# Vor dem Launch: Datum auf den tatsächlichen Veröffentlichungstag setzen.
NEWS = [
    dict(slug='sea-jahresrueckblick-2026', cat='SEA-News', color='teal', icon='illu-google-ads-management.webp', read='7 Min.', date='2026-12-23',
         title='SEA-Jahresrückblick 2026: Neun Änderungen, die 2027 zählen',
         seo='SEA-Jahresrückblick 2026: Google Ads, ChatGPT, Microsoft',
         teaser='Neue Gebotslogik, das Ende von DSA und Display-Kampagnen, Werbung in ChatGPT: Das war 2026 im SEA wichtig. Mit unserer Einschätzung und einer Checkliste für Januar.',
         svc='google-ads-betreuung', author='christoph'),
    dict(slug='sea-news-kw-51-2026', cat='SEA-News', color='teal', icon='illu-google-ads-management.webp', read='6 Min.', date='2026-12-21',
         title='SEA-News KW 51/2026: Callouts als Headline, AI-Max-Updates und Shopping-Gebote ab Januar',
         seo='SEA-News KW 51/2026: Google Ads, AI Max, ChatGPT Ads',
         teaser='Callouts können jetzt als RSA-Headline erscheinen, Smart Bidding Exploration kommt im Januar zu Shopping, AI Max wird übersichtlicher. Dazu: Neues bei ChatGPT Ads und AI-Mode-Anzeigen.',
         svc='google-ads-betreuung', author='christoph'),
    dict(slug='google-ads-coaching-finden', cat='Coaching', color='navy', icon='illu-coaching.webp', read='8 Min.', date='2026-12-18',
         title='Google Ads Coaching: So findest du den passenden Coach',
         seo='Google Ads Coaching: Woran du einen guten Coach erkennst',
         teaser='Einzelstunden, Gruppe oder Programm? Woran du ein gutes Google Ads Coaching erkennst, welche Warnsignale es gibt und welche Fragen du vorher stellen solltest.',
         svc='coaching', author='christoph'),
    dict(slug='in-chatgpt-sichtbar-werden', cat='KI-Ads', color='teal', icon='illu-ki-sichtbarkeit.webp', read='7 Min.', date='2026-12-11',
         title='In ChatGPT sichtbar werden: Welche Wege es gibt und was davon bezahlt ist',
         seo='KI-Sichtbarkeit: So wirst du in ChatGPT sichtbar',
         teaser='KI-Sichtbarkeit, GEO, KI-Ads: was hinter den Begriffen steckt, was du selbst beeinflussen kannst und wo Werbung ins Spiel kommt.',
         svc='ki-ads', author='christoph'),
    dict(slug='google-ads-agentur-oder-selbst-machen', cat='Google Ads', color='gold', icon='illu-google-ads-management.webp', read='8 Min.', date='2026-12-04',
         title='Google Ads selbst machen, Coaching oder Agentur? Eine ehrliche Entscheidungshilfe',
         seo='Google Ads Agentur, Coaching oder selbst machen?',
         teaser='Drei Wege zu Kampagnen, die sich rechnen. Wann sich welcher lohnt, was jeder an Zeit und Geld kostet und woran du eine gute Google Ads Agentur erkennst.',
         svc='google-ads-betreuung', author='christoph'),
    dict(slug='sea-news-kw-48-2026', cat='SEA-News', color='teal', icon='illu-google-ads-management.webp', read='4 Min.', date='2026-12-23',
         week='23. bis 29. November 2026',   # nachträglich fürs Archiv zusammengestellt
         title='SEA-News KW 48/2026: Microsoft-Gebote, Kostenziele in ChatGPT und neue Länderzuschläge',
         seo='SEA-News KW 48/2026: Microsoft Ads, ChatGPT, Google',
         teaser='Microsoft erneuert seine Gebote, ChatGPT Ads stellt auf Kostenziele um, Google ändert Länderzuschläge ab Januar. Dazu: AI Max als Voreinstellung im Editor.',
         svc='google-ads-betreuung', author='christoph'),
    dict(slug='werbung-in-ki-antworten', cat='KI-Ads', color='teal', icon='illu-ki-sichtbarkeit.webp', read='8 Min.', date='2026-11-27', mod=UPDATED,
         title='Werbung in KI-Antworten: Wo du in Deutschland heute schon werben kannst',
         seo='Werbung in KI-Antworten: Was in Deutschland buchbar ist',
         teaser='ChatGPT, Googles KI-Übersichten, AI Mode, Gemini und Microsoft: ein nüchterner Überblick, was buchbar ist, was getestet wird und was bisher nur Gerücht ist.',
         svc='ki-ads', author='christoph'),
    dict(slug='werbung-in-chatgpt', cat='OpenAI Ads', color='gold', icon='illu-openai-ads.webp', read='9 Min.', date='2026-11-20', mod=UPDATED,
         title='Werbung in ChatGPT: Was OpenAI Ads sind und für wen sich ein Test lohnt',
         seo='Werbung in ChatGPT: OpenAI Ads in Deutschland erklärt',
         teaser='Wo die Anzeigen erscheinen, wer sie sieht, wie du sie buchst und welche fünf Fragen du vor dem ersten Euro klären solltest.',
         svc='openai-ads', author='christoph'),
    dict(slug='sea-news-kw-46-2026', cat='SEA-News', color='teal', icon='illu-google-ads-management.webp', read='5 Min.', date='2026-12-23',
         week='9. bis 15. November 2026',   # nachträglich fürs Archiv zusammengestellt
         title='SEA-News KW 46/2026: Automatische Videos in Performance Max und KI-Anpassungen in ChatGPT Ads',
         seo='SEA-News KW 46/2026: PMax, ChatGPT Ads, Shopping',
         teaser='Performance Max sucht sich Videos selbst, ChatGPT Ads ändert Anzeigen automatisch. Dazu: Kundendaten ohne Hashing und Passkey-Pflicht im Merchant Center.',
         svc='google-ads-betreuung', author='christoph'),
    dict(slug='performance-marketing-und-ki', cat='Google Ads', color='navy', icon='illu-google-ads-management.webp', read='7 Min.', date='2026-11-13',
         title='Performance Marketing und KI: Was sich ändert und was gleich bleibt',
         seo='Performance Marketing und KI: Was sich wirklich ändert',
         teaser='Automatische Gebote, KI-Übersichten, Werbung im Chat. Warum die Grundregeln trotzdem dieselben sind und wo du jetzt genauer hinschauen solltest.',
         svc='google-ads-betreuung', author='christoph'),
    dict(slug='ugc-fuer-meta-ads', cat='UGC', color='teal', icon='illu-sprechblase.webp', read='7 Min.', date='2026-11-06',
         title='UGC für Meta Ads und YouTube: So testest du Creator-Videos richtig',
         seo='UGC für Meta Ads und YouTube richtig testen',
         teaser='Warum ein gutes UGC-Video selten reicht, wie viele Hooks du brauchst und woran du nach zwei Wochen erkennst, was funktioniert.',
         svc='ugc', author='olla'),
    dict(slug='microsoft-ads-als-ergaenzung', cat='Microsoft Ads', color='navy', icon='illu-microsoft-ads.webp', read='6 Min.', date='2026-10-30',
         title='Microsoft Ads als Ergänzung zu Google Ads: Wann sich der zweite Suchkanal lohnt',
         seo='Microsoft Ads als Ergänzung zu Google Ads: lohnt sich das?',
         teaser='Warum der Import aus Google Ads ein guter Start ist, aber nicht das Ende. Und woran du erkennst, ob Microsoft Ads für dich passt.',
         svc='microsoft-ads', author='christoph'),
]
MONATE = ['Januar', 'Februar', 'März', 'April', 'Mai', 'Juni', 'Juli', 'August', 'September', 'Oktober', 'November', 'Dezember']
def de_date(iso):
    y, mo, d = iso.split('-'); return f'{int(d)}. {MONATE[int(mo) - 1]} {y}'
def shown_date(n):
    """Sichtbares Datum in Karten und Archiv. Nachgetragene Ausgaben zeigen ihre Woche statt des Veröffentlichungstags."""
    return f'Woche vom {n["week"]}' if n.get('week') else f'<time datetime="{n["date"]}">{de_date(n["date"])}</time>'
# Titelbilder: assets/img/web/cover-<slug>.webp + .jpg, jedes mit eigenem Motiv und eigener Grundfarbe.
# Alle sind mit KI erstellt (Canva) und werden sichtbar gekennzeichnet. Bei einem echten Foto im Eintrag cover_ai=False setzen.
AI_NOTE = 'Titelbild mit KI erstellt'
def cover(n):
    c = n.get('cover') or f"cover-{n['slug']}.webp"
    return c if os.path.exists(os.path.join(ROOT, 'assets/img/web', c)) else ''
def post_card(n, feature=False):
    cv = cover(n)
    media = f'<div class="post__img post__img--cover">{img(cv, "")}{'<span class="ai-badge">KI-Bild</span>' if n.get("cover_ai", True) else ""}</div>' if cv else f'<div class="post__img post__img--{n["color"]}">{img(n["icon"], "")}</div>'
    return f'''<a class="post{' post--feature' if feature else ''}" href="/news/{n['slug']}/" data-cta="news_card" data-cat="{n['cat']}">
 {media}
 <div class="post__body"><div class="post__meta"><span class="tag">{n['cat']}</span>{shown_date(n).replace('<time', '<time class="post__date"') if not n.get('week') else f'<span class="post__date">{shown_date(n)}</span>'}</div>
 <h3>{n['title']}</h3><p>{n['teaser']}</p><span class="link-arrow">Beitrag lesen {LARR}</span></div></a>'''

# Strukturierte Daten: eine Organisation, zwei Personen, feste @ids, damit Suchmaschinen und KI-Systeme
# Agentur, Gründer und Leistungen eindeutig miteinander verknüpfen. Vor Launch: LinkedIn-Profile in sameAs ergänzen.
ORG_ID, CHR_ID, OLLA_ID = DOMAIN + '/#organization', DOMAIN + '/#christoph', DOMAIN + '/#olla'
PERSON_CHR = {"@type": "Person", "@id": CHR_ID, "name": "Christoph Pössnicker", "alternateName": "Christoph Poessnicker",
              "jobTitle": "Gründer, Google-Ads-Experte und Google-Ads-Coach", "worksFor": {"@id": ORG_ID},
              "description": "Ehemaliger Google-Mitarbeiter, Mitgründer von Virtuelle Helden und Coach im Adshelden Club. Betreut Google Ads, Microsoft Ads und OpenAI Ads.",
              "url": DOMAIN + "/ueber-uns/", "image": DOMAIN + IMG + "christoph-poessnicker-google-ads.webp",
              "knowsAbout": ["Google Ads", "Google Ads Coaching", "Microsoft Advertising", "OpenAI Ads", "Werbung in ChatGPT", "Performance Max", "Conversion-Tracking"],
              "sameAs": ["https://www.linkedin.com/in/cpoessnicker/", CLUB]}
PERSON_OLLA = {"@type": "Person", "@id": OLLA_ID, "name": "Olla Gerber", "alternateName": "Olga Gerber",
               "jobTitle": "Gründerin, Performance Marketing und UGC Creator", "worksFor": {"@id": ORG_ID},
               "description": "Ehemalige Google-Mitarbeiterin, Mitgründerin von Virtuelle Helden. Plant seit 2018 Kampagnen und produziert UGC-Videos für Anzeigen.",
               "url": DOMAIN + "/ueber-uns/", "image": DOMAIN + IMG + "olla-gerber-ugc-creator.webp",
               "knowsAbout": ["Performance Marketing", "Google Ads", "UGC", "Meta Ads", "YouTube Ads", "TikTok Ads"],
               "sameAs": [OLLA]}
ORG_LD = {"@context": "https://schema.org", "@type": ["ProfessionalService", "Organization"], "@id": ORG_ID,
          "name": "Virtuelle Helden", "legalName": "Virtuelle Helden Ltd", "url": DOMAIN + "/",
          "address": {"@type": "PostalAddress", "streetAddress": "Apostolou Pavlou 16, Floor 2", "postalCode": "8046", "addressLocality": "Paphos", "addressCountry": "CY"},
          "logo": DOMAIN + IMG + "virtuelle-helden-logo.png", "image": DOMAIN + IMG + "og-virtuelle-helden.jpg",
          "email": "info@virtuellehelden.de", "telephone": "+491794239133",
          "description": "Google-Ads-Agentur und Google Partner, gegründet von den Ex-Googlern Olla Gerber und Christoph Pössnicker. Betreut Google Ads, OpenAI Ads (Werbung in ChatGPT) und Microsoft Ads, bietet Google Ads Coaching und produziert UGC-Videos für Anzeigen. Gegründet 2019, Kunden im DACH-Raum.",
          "slogan": "Persönlich, unkompliziert, zielorientiert.",
          "founder": [{"@id": OLLA_ID}, {"@id": CHR_ID}], "foundingDate": "2019",
          "areaServed": [{"@type": "Country", "name": "Deutschland"}, {"@type": "Country", "name": "Österreich"}, {"@type": "Country", "name": "Schweiz"}],
          "availableLanguage": ["de", "en"],
          "knowsAbout": ["Google Ads", "Google Ads Coaching", "OpenAI Ads", "Werbung in ChatGPT", "KI-Ads", "Microsoft Advertising", "SEA", "Performance Max", "Conversion-Tracking", "UGC-Videos"],
          "award": "Google Partner",
          "hasOfferCatalog": {"@type": "OfferCatalog", "name": "Leistungen", "itemListElement": [
              {"@type": "Offer", "itemOffered": {"@type": "Service", "name": n, "url": DOMAIN + u}} for n, u in [
                  ("Google Ads Setup und Betreuung", "/google-ads-agentur/"), ("OpenAI Ads (Werbung in ChatGPT)", "/openai-ads/"),
                  ("Microsoft Ads", "/microsoft-ads/"), ("Google Ads Coaching", "/google-ads-coaching/"),
                  ("KI-Ads (Werbung in KI-Antworten)", "/ki-ads/"), ("UGC-Videos für Anzeigen", "/ugc-videos/")]]},
          "sameAs": [GP_URL, "https://www.instagram.com/virtuellehelden/"]}
SITE_LD = {"@context": "https://schema.org", "@type": "WebSite", "@id": DOMAIN + "/#website", "url": DOMAIN + "/", "name": "Virtuelle Helden",
           "inLanguage": "de", "publisher": {"@id": ORG_ID}}
PEOPLE_LD = {"@context": "https://schema.org", "@graph": [PERSON_CHR, PERSON_OLLA]}
def svc_ld(name, path, desc, extra=None):
    d = {"@context": "https://schema.org", "@type": "Service", "name": name, "serviceType": name, "description": desc,
         "provider": {"@id": ORG_ID, "@type": "Organization", "name": "Virtuelle Helden", "url": DOMAIN + "/"},
         "areaServed": ["DE", "AT", "CH"], "url": DOMAIN + path, "inLanguage": "de"}
    if extra: d.update(extra)
    return [d]

def nl_box(loc, sid='', compact=False):
    """Newsletter „Bleib am Ball“: Anmeldung direkt an Kit (Double-Opt-in)."""
    pts = ['Die wichtigsten Neuerungen aus Google Ads, Microsoft Ads und ChatGPT-Werbung', 'Kurz eingeordnet: Was heißt das für deine Kampagnen?', 'Zweimal im Monat, kostenlos, jederzeit abbestellbar']
    li = ''.join(f'<li>{CHECK}{t}</li>' for t in pts)
    return f'''<div class="nl grain{' nl--compact' if compact else ''}"{f' id="{sid}"' if sid else ''}><div><span class="eyebrow">Newsletter · Bleib am Ball</span>
 <h2>Die wichtigsten SEA-News, direkt in dein Postfach</h2>
 <p>Was sich bei Google Ads und Co. geändert hat und was du jetzt tun solltest. Geschrieben von unserem Team, nicht von einem Newsbot.</p>
 <ul class="nl__list">{li}</ul></div>
 <form data-nl="{KIT_FORM}" data-loc="{loc}" novalidate>
  <label for="nl-{loc}-name">Vorname <span class="opt">(optional)</span></label><input type="text" id="nl-{loc}-name" name="fields[first_name]" autocomplete="given-name" placeholder="Dein Vorname">
  <label for="nl-{loc}-mail">E-Mail-Adresse</label><input type="email" id="nl-{loc}-mail" name="email_address" autocomplete="email" inputmode="email" required placeholder="name@firma.de">
  <button class="btn" type="submit">Kostenlos anmelden {ARR}</button>
  <p class="nl__msg" role="status" aria-live="polite" hidden></p>
  <p class="privacy">Du bekommst zuerst eine E-Mail zur Bestätigung. Versand über Kit, Abmeldung jederzeit mit einem Klick. Mehr in der <a href="/datenschutz/">Datenschutzerklärung</a>.</p>
 </form></div>'''

def glance(title, rows):
    """'Auf einen Blick': kurze, eindeutige Fakten. Leicht zitierbar für Suchmaschinen und KI-Assistenten."""
    dl = ''.join(f'<div><dt>{k}</dt><dd>{v}</dd></div>' for k, v in rows)
    return f'<div class="glance"><h2 class="glance__title">{title}</h2><dl>{dl}</dl></div>'

# Abgrenzung "kein SEO / kein GEO": FAQ_NO_SEO nur auf der Startseite, FAQ_KI_VS_GEO nur auf der KI-Ads-Seite (nicht wiederholen)
FAQ_NO_SEO = ('Macht ihr auch SEO oder KI-Sichtbarkeit im organischen Sinne (GEO)?', '<p>Nein. Wir machen ausschließlich <strong>bezahlte Werbung</strong>: Google Ads, OpenAI Ads, Microsoft Ads und weitere Werbeformen in KI-Umgebungen. Suchmaschinenoptimierung (SEO) und die Optimierung dafür, in KI-Antworten organisch genannt zu werden (oft GEO genannt), bieten wir nicht an.</p>')
FAQ_KI_VS_GEO = ('Was ist der Unterschied zwischen KI-Ads und GEO?', '<p>Bei <strong>KI-Ads</strong> bezahlst du dafür, dass deine Anzeige gekennzeichnet neben oder unter einer KI-Antwort erscheint, etwa in ChatGPT oder bei Googles KI-Übersichten. Du steuerst Budget, Zielgruppe und Anzeigentext selbst und siehst genau, was es bringt.</p><p>Bei <strong>GEO</strong> (Generative Engine Optimization) geht es darum, dass die KI dich in ihrer Antwort von sich aus erwähnt. Das läuft über Inhalte, Website und Erwähnungen im Netz und lässt sich nicht kaufen. Das ist nicht unser Bereich, wir konzentrieren uns auf die bezahlte Seite.</p>')
FAQ_HOME = [
    FAQ_NO_SEO,
    ('Was heißt eigentlich SEA?', '<p>SEA steht für Search Engine Advertising, also bezahlte Anzeigen in Suchmaschinen. Du kennst sie als die Einträge mit dem Hinweis „Gesponsert“ über und unter den Suchergebnissen. Inzwischen gehören für uns auch Anzeigen in KI-Assistenten wie ChatGPT dazu, weil sie nach demselben Prinzip funktionieren: Jemand hat eine Frage, und du bist mit der passenden Antwort da. <a href="/sea/">Mehr zu SEA</a></p>'),
    ('Gibt es schon Werbung in Gemini?', '<p>In der Gemini-App bisher nicht (Stand Dezember 2026). Google bereitet Anzeigen dort vor, einen Termin gibt es aber noch nicht. Schon heute erscheinen Google-Ads-Anzeigen über und unter den KI-Übersichten in der Google-Suche. Den aktuellen Stand fassen wir auf der Seite <a href="/ki-ads/">KI-Ads</a> zusammen.</p>'),
    ('Bietet ihr Google Ads Coaching an?', '<p>Ja. Christoph Pössnicker, ehemals bei Google, gibt <a href="/google-ads-coaching/">Google Ads Coaching</a> als Einzelcoaching, als Gruppen-Workshop und im 12-wöchigen Adshelden Club. Gearbeitet wird immer im eigenen Konto, remote per Video.</p>'),
    ('Kann ich mit euch Werbung in ChatGPT schalten?', '<p>Ja. Seit dem 24. August 2026 gibt es Anzeigen in ChatGPT auch in Deutschland. Wir prüfen, ob der Kanal zu deinem Angebot passt, richten <a href="/openai-ads/">OpenAI Ads</a> mit Conversion-Messung ein und setzen einen ersten Test mit klaren Kriterien auf.</p>'),
    ('Wie startet eine Zusammenarbeit?', '<p>Mit einem kostenlosen Erstgespräch. Hast du schon ein Google-Ads-Konto, schauen wir es uns vorab an und besprechen, wo wir Potenzial sehen. Danach bekommst du ein individuelles Angebot.</p>'),
    ('Macht ihr auch Meta Ads?', '<p>Die Kampagnen bei Meta oder TikTok betreuen wir nicht. Olla dreht aber <a href="/ugc-videos/">UGC-Videos</a>, die genau für diese Anzeigen gemacht sind, und liefert sie so, dass du oder deine Agentur sie direkt testen können.</p>'),
    ('Ist Google Ads nicht Geldverschwendung?', '<p>Nicht, wenn Struktur, Keywords und Tracking stimmen. Geld geht meistens dort verloren, wo Anzeigen auf zu breite Suchbegriffe laufen oder niemand misst, welche Klicks zu Anfragen führen. Genau das schauen wir uns im Erstgespräch mit dir an.</p>'),
]

# =================================================================== SEITEN
def build_home():
    body = hero(
        'Deine Anzeigen in Google, Microsoft und <span class="hl">ChatGPT</span>',
        'Für Unternehmen, Selbstständige und Agenturen in Deutschland, Österreich und der Schweiz: Wir bringen deine Anzeigen dorthin, wo deine Kunden fragen. Persönlich betreut von einem erfahrenen Expertenteam.',
        'Google Ads Agentur · Performance Marketing', duo(gp=True), secondary=('Leistungen ansehen', '#leistungen'),
        trust=['Gegründet von Ex-Googlern', 'Über 7 Jahre Erfahrung als Agentur'])
    body += logos()
    paths = [('Für dich gemacht', 'Wir übernehmen deine Kampagnen', 'Setup oder laufende Betreuung in Google Ads, Microsoft Ads und ChatGPT. Du kümmerst dich um dein Geschäft.', '/google-ads-agentur/', 'So betreuen wir dich', 'google-ads-betreuung', 'Betreuung anfragen'),
             ('Selbst lernen', 'Du lernst es selbst', 'Coaching mit Christoph im eigenen Konto: einzeln, in der Gruppe oder zwölf Wochen im Adshelden Club.', '/google-ads-coaching/', 'Zum Coaching', 'coaching', 'Coaching anfragen'),
             ('Creator-Videos', 'Du brauchst Videos', 'Olla dreht UGC-Videos für deine Anzeigen auf Meta, YouTube und TikTok, mit mehreren Einstiegen zum Testen.', '/ugc-videos/', 'Zu den UGC-Videos', 'ugc', 'Videos anfragen')]
    pc = ''.join(f'<div class="card card--elev path"><span class="tag">{t}</span><h3>{h}</h3><p>{p}</p><div class="path__links"><a class="btn btn--sm" href="{u}" data-cta="path_{k}">{l} {ARR}</a><a class="link-arrow" href="/kontakt/?leistung={k}" data-cta="path_{k}_anfrage">{c}</a></div></div>' for t, h, p, u, l, k, c in paths)
    body += f'<section class="section section--tight" id="wege"><div class="wrap">{sec_head("Dein Weg", "Wobei können wir dir helfen?")}<div class="grid grid--3">{pc}</div></div></section>'
    body += f'''<section class="section" id="leistungen"><div class="wrap">
 {sec_head('Leistungen', 'Unsere Superkräfte', 'Die Basis ist das, was wir seit Jahren jeden Tag machen: Suchanzeigen, die sich rechnen. Neu dazugekommen ist Werbung dort, wo Menschen heute eine KI fragen.')}
 {services_block()}
</div></section>'''
    body += f'''<section class="section section--white" id="ueber-uns"><div class="wrap team">
 <div class="team__photo">{img('olla-christoph-virtuelle-helden.webp', 'Olla und Christoph, die Gründer von Virtuelle Helden')}
  <div class="team__sticker">Persönlich, unkompliziert, zielorientiert.<span>Unser Motto seit Tag eins</span></div></div>
 <div><span class="eyebrow">Über uns</span><h2>Hi, wir sind Virtuelle Helden</h2>
  <p class="lead">Gegründet haben uns Olla und Christoph, die beide bei Google Unternehmen und Agenturen bei ihren Kampagnen betreut haben. Seit über sieben Jahren machen wir das unter eigenem Namen.</p>
  <p>Bei uns sprichst du mit den Menschen, die auch in deinem Konto arbeiten. Keine Weitergabe an wechselnde Ansprechpartner, keine Präsentationen voller Fachbegriffe. Wir sagen dir offen, was funktioniert, was nicht und was wir selbst noch testen.</p>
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
    body += f'''<section class="section section--white" style="padding-top:0"><div class="wrap">{glance('Virtuelle Helden auf einen Blick', [
        ('Wer wir sind', 'Google-Ads-Agentur und Google Partner, gegründet von den Ex-Googlern Olla Gerber und Christoph Pössnicker im Jahr 2019.'),
        ('Was wir machen', '<a href="/google-ads-agentur/">Google Ads</a> (Setup und Betreuung), <a href="/openai-ads/">OpenAI Ads</a> (Werbung in ChatGPT), <a href="/microsoft-ads/">Microsoft Ads</a>, <a href="/google-ads-coaching/">Google Ads Coaching</a> und <a href="/ugc-videos/">UGC-Videos</a> für Anzeigen.'),
        ('Was wir nicht machen', 'SEO und organische Optimierung für KI-Antworten (GEO). Wir machen ausschließlich bezahlte Werbung.'),
        ('Erfahrung', 'Über sieben Jahre als Agentur, rund 5 Mio. € Werbebudget pro Jahr für Kunden aus Weiterbildung, Reisen, E-Commerce, Gastronomie und von Agenturen.'),
        ('Für wen', 'Unternehmen, Selbstständige und Agenturen in Deutschland, Österreich und der Schweiz.'),
        ('Wie', 'Komplett remote, mit Sitz auf Zypern. Start immer mit einem kostenlosen Erstgespräch, bei bestehendem Konto mit Account-Check.')])}</div></section>'''
    body += faq(FAQ_HOME)
    body += contact_section()
    page('/', dict(title='Google Ads Agentur & Werbung in ChatGPT | Virtuelle Helden',
                   ogtitle='Virtuelle Helden: Performance Marketing für Suche und KI',
                   desc='Google-Ads-Agentur und Google Partner, gegründet von zwei Ex-Googlern: Google Ads, OpenAI Ads (ChatGPT-Werbung), Microsoft Ads und Google Ads Coaching. Persönlich betreut von unserem Expertenteam.',
                   ld=[ORG_LD, SITE_LD, PEOPLE_LD]), body, 'home')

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
    body += faq([('Welcher SEA-Kanal ist der wichtigste?', '<p>Für fast alle Unternehmen in Deutschland ist es Google Ads, weil dort mit Abstand am meisten gesucht wird. Microsoft Ads und OpenAI Ads sind gute Ergänzungen, wenn Google stabil läuft.</p>'),
                 ('Wie viel Budget brauche ich?', f'<p>Das hängt von deiner Branche und den Klickpreisen ab. Für Google Ads mit uns solltest du mindestens {MIN_BUDGET} € Werbebudget pro Monat einplanen, die Preise findest du <a href="/google-ads-agentur/#preise">bei Google Ads</a>. Im Erstgespräch schätzen wir mit dir ab, welches Budget nötig ist, damit nach einigen Wochen belastbare Zahlen vorliegen.</p>')], 'Fragen zu SEA')
    page('/sea/', dict(title='Was ist SEA? Suchmaschinenwerbung einfach erklärt | Virtuelle Helden',
                       desc='SEA einfach erklärt: Wie Anzeigen bei Google, Bing und in ChatGPT funktionieren, was der Unterschied zu SEO ist und welcher Kanal zu dir passt.',
                       crumbs=[('SEA', '/sea/')]), body, 'service_overview', 'sea')

def build_ki():
    body = hero('KI-Ads: Mit Werbung sichtbar in ChatGPT &amp; Co.',
                'Immer mehr Menschen fragen eine KI, bevor sie suchen. Seit 2026 kannst du dort gezielt werben: in ChatGPT und rund um Googles KI-Übersichten. Wir zeigen dir, welche Möglichkeiten es in Deutschland schon gibt, welche gerade kommen, und starten mit dir den ersten Test.',
                'KI-Ads · Werbung in KI-Antworten', chat_visual(), crumbs=[('KI-Ads', None)],
                primary=('Erstgespräch vereinbaren', '/kontakt/?leistung=ki-ads'), secondary=('Was geht schon?', '#kanaele'),
                trust=['Nur bezahlte Werbung, kein SEO', f'Stand {STAND}', 'Erfahrung aus Google &amp; Microsoft Ads'])
    body += f'''<section class="section section--tight section--white"><div class="wrap">{glance('KI-Ads auf einen Blick', [
        ('Was sind KI-Ads?', 'Bezahlte, gekennzeichnete Anzeigen in oder neben den Antworten von KI-Assistenten und KI-Suchfunktionen.'),
        ('Wo geht das in Deutschland?', f'In ChatGPT (über OpenAI Ads, seit 24. August 2026) und rund um Googles KI-Übersichten (über Google Ads). AI Mode und Gemini: noch nicht. Stand {STAND}.'),
        ('Was wir übernehmen', 'Eignung prüfen, Konto und Conversion-Messung einrichten, Anzeigen und Landingpages erstellen, Test auswerten.'),
        ('Was wir nicht machen', 'Organische KI-Sichtbarkeit (GEO) und SEO. Für die Nennung in der Antwort selbst kann man nicht bezahlen.'),
        ('Wer dahintersteht', 'Virtuelle Helden, Google Partner, gegründet von den Ex-Googlern Olla Gerber und Christoph Pössnicker.')])}</div></section>'''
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
        ('Wie werde ich in ChatGPT sichtbar?', '<p>Es gibt zwei Wege. <strong>Bezahlt:</strong> Mit OpenAI Ads erscheint deine Anzeige gekennzeichnet unter passenden Antworten. Das ist planbar und messbar, und dabei unterstützen wir dich. <strong>Organisch:</strong> Damit ChatGPT dich in der Antwort von sich aus nennt, helfen klare Inhalte auf deiner Website und Erwähnungen in unabhängigen Quellen. Das bieten wir nicht an. Mehr dazu im Beitrag <a href="/news/in-chatgpt-sichtbar-werden/">In ChatGPT sichtbar werden</a>.</p>'),
        ('Kommen Anzeigen in Gemini?', f'<p>Stand {STAND} gibt es in der Gemini-App keine Werbung. Google hatte Pläne dafür zunächst dementiert, baut inzwischen aber ein eigenes Werbeteam für die Gemini-App auf. Ein Starttermin, Formate oder Preise sind nicht bekannt. Sobald sich das ändert, aktualisieren wir diese Seite.</p>'),
        ('Gibt es Anzeigen in Googles KI-Übersichten?', '<p>In Deutschland erscheinen Anzeigen über und unter den KI-Übersichten. Dafür brauchst du keine eigene Kampagne, es reichen gut aufgestellte Such-, Shopping- oder Performance-Max-Kampagnen. Anzeigen direkt in der Übersicht und im KI-Modus testet Google bisher in anderen Ländern.</p>'),
        ('Was kostet ein Test?', '<p>In ChatGPT startest du ab einem kleinen Tagesbudget. Sinnvoll ist ein Budget, mit dem nach einigen Wochen genug Daten für eine Entscheidung vorliegen. Die Größenordnung besprechen wir im Erstgespräch.</p>'),
    ], 'Fragen zu KI-Ads')
    body += '<section class="section section--white" style="padding-top:0"><div class="wrap"><p class="muted">Weiterlesen: <a href="/news/werbung-in-ki-antworten/">Werbung in KI-Antworten: Wo du in Deutschland heute schon werben kannst</a> · <a href="/news/in-chatgpt-sichtbar-werden/">In ChatGPT sichtbar werden: bezahlt und organisch</a></p></div></section>'
    page('/ki-ads/', dict(title='KI-Ads im Überblick: Wo Werbung in KI-Antworten geht | Virtuelle Helden',
                          desc='Was sind KI-Ads und wo kannst du in Deutschland schon werben? ChatGPT, Googles KI-Übersichten, AI Mode und Gemini im Vergleich, mit aktuellem Stand.',
                          crumbs=[('KI-Ads', '/ki-ads/')],
                          ld=svc_ld('KI-Ads: Werbung in KI-Antworten', '/ki-ads/', 'Beratung und Umsetzung bezahlter Werbung in KI-Umgebungen wie ChatGPT und rund um Googles KI-Übersichten. Keine organische Optimierung (GEO).')), body, 'service_ki_ads', 'ki-ads', sticky_href='/kontakt/?leistung=ki-ads')

def build_openai():
    facts = f'''<div class="facts"><h3>Stand {STAND}: Das ist bestätigt</h3><ul>
 <li>ChatGPT zeigt seit dem 24. August 2026 auch in Deutschland, Österreich und der Schweiz Anzeigen, als Teil des Starts in 31 europäischen Märkten.</li>
 <li>Anzeigen sehen erwachsene Nutzer der Tarife Free und Go. Plus, Pro, Business, Enterprise und Edu bleiben werbefrei.</li>
 <li>Die Anzeigen erscheinen klar gekennzeichnet unter der Antwort. Die Antwort selbst wird davon laut OpenAI nicht beeinflusst.</li>
 <li>In EWR und Schweiz ist personalisierte Werbung zunächst aus. Ausgespielt wird nach Gesprächskontext, Standort und Sprache, nicht nach Chatverlauf oder Erinnerungen.</li>
 <li>Formate: Anzeigen mit Titel, Text und Bild, eine Variante mit mehreren Bildern (Beta) sowie Produktanzeigen aus einem Produktfeed.</li>
 <li>Gebucht wird über den Ads Manager von OpenAI, auch als Selbstbuchung für Unternehmen in Europa.</li></ul>
 <p class="src">Quellen: <a href="https://openai.com/index/chatgpt-ads-expands-across-europe/" target="_blank" rel="noopener">OpenAI zum Start in Europa</a>, <a href="https://help.openai.com/en/articles/20001047-ads-in-chatgpt" target="_blank" rel="noopener">OpenAI-Hilfe zu Anzeigen in ChatGPT</a>, <a href="https://help.openai.com/en/articles/20001210-creating-campaigns-for-chatgpt-ads" target="_blank" rel="noopener">OpenAI-Hilfe zu Kampagnen</a>. Wir prüfen die Angaben regelmäßig, weil sich der Kanal schnell entwickelt.</p></div>'''
    body = hero('OpenAI Ads Agentur: Werbung in ChatGPT vorbereiten und testen',
                'ChatGPT zeigt jetzt auch in Deutschland Anzeigen. Ob das für dich ein sinnvoller Kanal ist, hängt von deinem Angebot ab. Wir helfen dir, das herauszufinden, und bereiten den Einstieg und einen ersten, klar abgegrenzten Test mit dir vor.',
                'OpenAI Ads · ChatGPT-Werbung', chat_visual(), crumbs=[('SEA', '/sea/'), ('OpenAI Ads', None)],
                primary=('Erstgespräch vereinbaren', '/kontakt/?leistung=openai-ads'), secondary=('Was ist bestätigt?', '#fakten'),
                trust=['Beratung & Vorbereitung', 'Test mit klaren Kriterien', 'Erfahrung aus Google & Microsoft Ads'])
    body += f'''<section class="section section--white" id="fakten"><div class="wrap split">
 <div>{sec_head('Der Kanal', 'Was OpenAI Ads sind und was nicht')}
  <p>OpenAI Ads sind bezahlte Anzeigen in ChatGPT. Sie erscheinen, wenn eine Unterhaltung zu deinem Angebot passt, und stehen getrennt unter der Antwort. Du kaufst damit also <strong>keinen Platz in der Antwort</strong>, sondern eine klar gekennzeichnete Anzeige daneben. Welche anderen KI-Kanäle es gibt, zeigt unsere Übersicht zu <a href="/ki-ads/">KI-Ads</a>.</p>
  <p>Für dich heißt das: Die Anzeige muss in einer Situation überzeugen, in der jemand gerade eine ausführliche Antwort gelesen hat. Das ist ein anderer Moment als in der Google-Suche und braucht eigene Anzeigen und Landingpages.</p></div>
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
 {steps([('Eignung prüfen', 'Passt dein Angebot zum Kanal und zu den Richtlinien? Welche Fragen stellen deine Kunden in ChatGPT überhaupt?'), ('Grundlagen schaffen', 'Ads-Manager-Konto, Conversion-Messung, passende Landingpages und bei Shops den Produktfeed.'), ('Test planen', 'Ziel, Budget, Laufzeit und die Kriterien, an denen wir Erfolg messen. Plus Anzeigentexte und Bildmaterial.'), ('Auswerten', 'Nach der Testphase schauen wir gemeinsam auf die Zahlen und entscheiden: ausbauen, anpassen oder lassen.')])}
 <p style="margin-top:24px" class="muted">Bildmaterial für die Anzeigen fehlt? Olla produziert <a href="/ugc-videos/">Creator-Content</a> mit Performance-Blick.</p>
</div></section>
<section class="section"><div class="wrap split">
 <div class="card card--elev"><h3>Im Erstgespräch klären wir</h3>{checks(['Was du anbietest und wer deine Kunden sind', 'Welche Kanäle heute schon laufen und wie du Erfolg misst', 'Ob ein Test in ChatGPT für dich jetzt sinnvoll ist oder erst später', 'Was ein erster Test ungefähr kosten würde, inklusive Werbebudget'])}</div>
 <div>{quote('gilian', True)}</div>
</div></section>
<section class="section section--white"><div class="wrap">{cta_band('Lohnt sich Werbung in ChatGPT für dich?', 'Lass es uns in 30 Minuten gemeinsam einschätzen. Ohne Verkaufsdruck, mit einer ehrlichen Empfehlung.', 'openai-ads', 'openai_cta_band')}</div></section>'''
    body += faq([
        ('Seit wann gibt es Werbung in ChatGPT in Deutschland?', '<p>Seit dem 24. August 2026. Deutschland, Österreich und die Schweiz gehörten zum Start in 31 europäischen Märkten.</p>'),
        ('Wer sieht Anzeigen in ChatGPT?', '<p>Erwachsene Nutzer der kostenlosen Version und des Go-Tarifs. Wer Plus, Pro oder einen Business-, Enterprise- oder Edu-Tarif nutzt, sieht keine Werbung.</p>'),
        ('Warum mit einer Agentur statt allein starten?', '<p>Buchen kannst du OpenAI Ads auch selbst. Wir bringen die Erfahrung aus Google Ads und Microsoft Ads mit: saubere Conversion-Messung, Testplanung mit klaren Kriterien und Anzeigen, die zum Moment im Chat passen. So weißt du nach dem Test, ob sich der Kanal für dich lohnt.</p>'),
        ('Kann ich OpenAI Ads selbst buchen?', '<p>Ja, über den Ads Manager von OpenAI. Wir unterstützen dich bei Einrichtung, Tracking und Testplanung, damit der erste Test aussagekräftige Ergebnisse liefert.</p>'),
        ('Werden meine Anzeigen in der Antwort angezeigt?', '<p>Nein. Anzeigen erscheinen getrennt und gekennzeichnet unter der Antwort. Auf die Antwort selbst haben Anzeigen laut OpenAI keinen Einfluss.</p>'),
        ('Wie viel Budget brauche ich für einen Test?', '<p>Das hängt von deinem Angebot und deinen Zielen ab. Wir planen das Budget so, dass am Ende genug Daten für eine Entscheidung da sind, und besprechen die Größenordnung im Erstgespräch.</p>'),
        ('Übernehmt ihr auch die laufende Betreuung?', '<p>Ja, nach dem ersten Test. Den Umfang legen wir dann gemeinsam fest. Für die laufende Betreuung gilt eine Mindestlaufzeit von drei Monaten.</p>'),
    ], 'Fragen zu OpenAI Ads')
    body += '<section class="section section--white" style="padding-top:0"><div class="wrap"><p class="muted">Weiterlesen: <a href="/news/werbung-in-chatgpt/">Werbung in ChatGPT: Was OpenAI Ads sind und für wen sich ein Test lohnt</a> · <a href="/news/in-chatgpt-sichtbar-werden/">In ChatGPT sichtbar werden</a></p></div></section>'
    page('/openai-ads/', dict(title='OpenAI Ads Agentur: Werbung in ChatGPT schalten | Virtuelle Helden',
                              desc='Werbung in ChatGPT ist seit August 2026 in Deutschland möglich. Als Google Partner prüfen wir, ob OpenAI Ads zu deinem Angebot passen, und bereiten Konto, Tracking und einen ersten Test vor.',
                              crumbs=[('SEA', '/sea/'), ('OpenAI Ads', '/openai-ads/')],
                              ld=svc_ld('OpenAI Ads Agentur: Werbung in ChatGPT', '/openai-ads/', 'Beratung, Einrichtung und Testplanung für Werbung in ChatGPT über OpenAI Ads, inklusive Conversion-Messung und Auswertung.')), body, 'service_openai', 'sea', sticky_href='/kontakt/?leistung=openai-ads')

def build_setup():
    variants = {
        'betreuung': {'h1': 'Google Ads Betreuung: Wir kümmern uns laufend um deine Kampagnen', 'lead': 'Budget, Gebote, Keywords, Anzeigen und Reporting: Wir übernehmen die laufende Optimierung deines Google-Ads-Kontos. Du bekommst feste Ansprechpartner und weißt jederzeit, was passiert.'},
        'setup': {'h1': 'Google Ads Setup: Dein Konto sauber aufgesetzt', 'lead': 'Kontoanalyse, Kampagnenstruktur, Keywords, Anzeigen und Tracking: Wir bauen dein Google-Ads-Konto so auf, dass du ab dem ersten Tag weißt, welche Klicks Anfragen bringen.'},
        'agentur': {'h1': 'Deine Google Ads Agentur: persönlich, von Ex-Googlern', 'lead': 'Wir übernehmen Setup und laufende Betreuung deiner Google-Ads-Kampagnen. Mit einem erfahrenen Team, gegründet von zwei Ex-Googlern, das auch wirklich selbst in deinem Konto arbeitet.'}}
    vis = f'<figure class="media media--fade" style="max-width:460px;margin:0 auto">{img("christoph-google-ads-laptop.webp", "Christoph Pössnicker mit Laptop und Basketball in Google-Farben", prio=True, lazy=False)}<figcaption class="media__cap">Christoph<span>Google Ads seit über 7 Jahren</span></figcaption></figure>'
    body = hero('Google Ads Agentur für Setup und Betreuung',
                'Wir bauen dein Google-Ads-Konto sauber auf oder übernehmen die laufende Betreuung, mit klarem Tracking, nachvollziehbaren Entscheidungen und Ansprechpartnern, die auch wirklich in deinem Konto arbeiten.',
                'Google Ads', vis, crumbs=[('SEA', '/sea/'), ('Google Ads', None)],
                primary=('Erstgespräch vereinbaren', '/kontakt/?leistung=google-ads-betreuung'), secondary=None,
                trust=['Kostenloser Account-Check', 'Gegründet von Ex-Googlern'], variants=variants, badge=True)
    body += f'''<section class="section section--tight section--white"><div class="wrap">{glance('Google Ads bei Virtuelle Helden auf einen Blick', [
        ('Leistung', 'Einmaliges Google Ads Setup oder laufende Betreuung: Kontoanalyse, Strategie, Conversion-Tracking, Kampagnenaufbau, Optimierung und Reporting.'),
        ('Kampagnentypen', 'Suche, Shopping, Performance Max, YouTube, Demand Gen und Display.'),
        ('Wer betreut dich', 'Unser Team, gegründet von den Ex-Googlern Olla Gerber und Christoph Pössnicker. Wir sind Google Partner.'),
        ('Erfahrung', 'Über sieben Jahre als Agentur, rund 5 Mio. € Werbebudget pro Jahr für Kunden.'),
        ('Kosten', f'Setup ab {PRICE_SETUP} € einmalig, laufende Betreuung ab {PRICE_CARE} € pro Monat, jeweils zzgl. MwSt. Das Werbebudget zahlst du direkt an Google.'),
        ('Mindestbudget', f'{MIN_BUDGET} € Werbebudget pro Monat.'),
        ('Laufzeit', 'Setup ohne weitere Bindung. Laufende Betreuung mit drei Monaten Mindestlaufzeit.'),
        ('Start', 'Kostenloses Erstgespräch, bei bestehendem Konto mit kostenlosem Account-Check.')])}</div></section>'''
    body += f'''<section class="section section--tight section--white"><div class="wrap"><div class="anchor-tabs" style="margin:0;justify-content:center">
 <a class="chip" href="#setup">Einmaliges Setup</a><a class="chip" href="#betreuung">Laufende Betreuung</a><a class="chip" href="#preise">Preise</a><a class="chip" href="#ablauf">So starten wir</a><a class="chip" href="#faq">FAQ</a></div></div></section>
<section class="section" style="padding-top:48px"><div class="wrap">
 <div class="block" id="setup"><div class="block__head"><div><span class="tag">Einmalig</span><h2>Google Ads Setup</h2></div><a class="btn btn--sm btn--ghost" href="/kontakt/?leistung=google-ads-setup" data-cta="setup_block">Setup anfragen</a></div>
  <p class="lead" style="margin-bottom:32px">Du startest neu oder dein bestehendes Konto ist über die Jahre gewachsen und unübersichtlich geworden? Dann bauen wir es mit dir einmal richtig auf. Danach kannst du selbst weitermachen, oder wir übernehmen die Betreuung.</p>
  <div class="kv">
   <div><h3>Kontoanalyse</h3><p>Bei bestehenden Konten schauen wir uns Struktur, Suchbegriffe, Budgetverteilung und Messung an und zeigen dir, wo Geld verloren geht.</p></div>
   <div><h3>Kampagnenstrategie</h3><p>Ziele, Zielgruppen und Budget: Daraus leiten wir ab, welche Kampagnentypen du brauchst: Suche, Shopping, Performance Max, YouTube oder Display.</p></div>
   <div><h3>Tracking</h3><p>Wir richten die Conversion-Messung mit dir ein: Formularanfragen, Anrufe, Käufe. Damit du ab Tag eins weißt, welche Klicks Kunden bringen.</p></div>
   <div><h3>Aufbau</h3><p>Kampagnenstruktur, Keywords, auszuschließende Keywords, Anzeigen und Assets. Du gibst alles frei, bevor es live geht.</p></div>
   <div><h3>Landingpage-Tipps</h3><p>Wir schauen auch links und rechts: Passt die Seite zur Anzeige? Wo springen Besucher ab? Du bekommst konkrete Empfehlungen.</p></div>
   <div><h3>Übergabe</h3><p>Zum Abschluss gehen wir alles gemeinsam durch. Du weißt, was wo läuft und worauf du in den ersten Wochen achten solltest.</p></div>
  </div></div>
 <div class="block" id="betreuung"><div class="block__head"><div><span class="tag tag--gold">Laufend</span><h2>Google Ads Betreuung</h2></div><a class="btn btn--sm" href="/kontakt/?leistung=google-ads-betreuung" data-cta="betreuung_block">Betreuung anfragen {ARR}</a></div>
  <p class="lead" style="margin-bottom:32px">Du willst dich nicht selbst um Budget, Gebote und Optimierung kümmern? Dann übernehmen wir das: regelmäßig, nachvollziehbar und mit festen Ansprechpartnern.</p>
  <div class="split" style="align-items:start">
   {checks(['<strong>Budget überwachen und steuern</strong>: damit nichts aus dem Ruder läuft und das Geld dorthin geht, wo es wirkt.', '<strong>Laufend optimieren</strong>: Suchbegriffe, Gebote, Anzeigen und Zielgruppen, auf Basis echter Daten.', '<strong>Neues testen</strong>: Google ändert ständig etwas. Wir prüfen, was davon für dich relevant ist.', '<strong>Verständlich berichten</strong>: regelmäßige Reportings und Gespräche, in denen wir dir sagen, was passiert ist und was als Nächstes kommt.', '<strong>Skalieren, wenn es passt</strong>: mehr Budget nur dort, wo die Zahlen es rechtfertigen.'])}
   <div class="card" style="background:var(--base)"><h3>Warum mindestens drei Monate?</h3><p>Nach einem Setup oder größeren Änderungen braucht ein Konto Zeit, bis die Zahlen belastbar sind. Realistisch sieht das so aus:</p>
    <ol style="margin:0;padding-left:1.2em"><li><strong>Monat 1:</strong> Konzept, Struktur, Recherche</li><li><strong>Monat 2:</strong> Setup und Launch</li><li><strong>Monat 3:</strong> Auswertung, Review, Reporting</li></ol></div>
  </div></div>
</div></section>
<section class="section section--white" id="preise"><div class="wrap">
 {sec_head('Preise', 'Was unsere Arbeit kostet', 'Der genaue Preis hängt vom Werbebudget und vom Umfang deines Kontos ab. Hier siehst du, wo es losgeht.')}
 <div class="grid grid--2">
  <div class="card card--elev"><span class="tag">Einmalig</span><h3>Google Ads Setup</h3><p class="price">ab {PRICE_SETUP} €<span>einmalig, zzgl. MwSt.</span></p><p>Individuelle Kampagnen-Pauschale für Suche, Shopping, YouTube und weitere Kampagnentypen.</p><a class="link-arrow" href="/kontakt/?leistung=google-ads-setup" data-cta="price_setup">Setup anfragen {LARR}</a></div>
  <div class="card card--elev"><span class="tag tag--gold">Laufend</span><h3>Google Ads Betreuung</h3><p class="price">ab {PRICE_CARE} €<span>pro Monat, zzgl. MwSt.</span></p><p>Budget überwachen und steuern, optimieren und berichten. Mindestlaufzeit drei Monate.</p><a class="link-arrow" href="/kontakt/?leistung=google-ads-betreuung" data-cta="price_betreuung">Betreuung anfragen {LARR}</a></div>
 </div>
 <div class="callout"><p><strong>Für wen es sich nicht lohnt:</strong> Wir arbeiten ab einem Werbebudget von {MIN_BUDGET} € pro Monat, das du direkt an Google zahlst. Liegt dein Budget darunter, bist du mit einem <a href="/google-ads-coaching/">Google Ads Coaching</a> besser beraten: Dann lernst du, deine Kampagnen selbst zu steuern.</p></div>
</div></section>
<section class="section" id="ablauf"><div class="wrap">
 {sec_head('Zusammenarbeit', 'So starten wir zusammen', 'Bevor du dich festlegst, schauen wir uns gemeinsam an, ob eine Zusammenarbeit für beide Seiten Sinn ergibt.')}
 {steps([('Kennenlernen', '30 Minuten per Video: Was bietest du an, was ist dein Ziel, was läuft heute schon?'), ('Account-Check', 'Hast du schon ein Konto, analysieren wir es kostenlos und zeigen dir, wo Potenzial liegt.'), ('Angebot', 'Wir besprechen die Ergebnisse und schicken dir ein individuelles Angebot für Setup, Betreuung oder beides.'), ('Superkräfte aktivieren', 'Nach deinem Okay legen wir los: Zugang, Tracking, Struktur. Und du hast feste Ansprechpartner.')])}
</div></section>
<section class="section section--white"><div class="wrap">
 {sec_head('Referenzen', 'Was Kunden über die Betreuung sagen')}
 <div class="grid grid--2">{quote('sascha', True)}{quote('stefan')}</div>
 <div style="margin-top:48px">{cta_band('Lass uns dein Konto anschauen', 'Im Erstgespräch klären wir, wo du stehst. Bei einem bestehenden Konto bekommst du danach einen kostenlosen Account-Check mit konkreten Empfehlungen.', 'google-ads-betreuung', 'setup_cta_band')}</div>
</div></section>'''
    body += faq([
        ('Was kostet eine Google Ads Agentur?', f'<p>Bei uns beginnt ein einmaliges Setup bei {PRICE_SETUP} €, die laufende Betreuung bei {PRICE_CARE} € pro Monat, jeweils zzgl. MwSt. Der genaue Preis hängt vom Umfang ab: wie viele Kampagnen und Kanäle und wie viel Werbebudget. Nach dem Erstgespräch und dem Account-Check bekommst du ein individuelles Angebot. Das Werbebudget zahlst du direkt an Google.</p>'),
        ('Wie viel Werbebudget brauche ich mindestens?', f'<p>Für Setup und Betreuung durch uns mindestens {MIN_BUDGET} € pro Monat. Mit weniger Budget empfehlen wir dir unser <a href="/google-ads-coaching/">Google Ads Coaching</a>.</p>'),
        ('Seid ihr Google Partner?', f'<p>Ja. Virtuelle Helden ist Google Partner. Unser <a href="{GP_URL}" target="_blank" rel="noopener">Profil bei Google</a> kannst du direkt einsehen. Gegründet wurde die Agentur von Olla und Christoph, die beide vorher bei Google gearbeitet haben.</p>'),
        ('Gibt es eine vertragliche Bindung?', '<p>Ein einmaliges Setup oder eine Umstrukturierung kannst du ohne weitere Bindung buchen. Für die laufende Betreuung gilt eine Mindestlaufzeit von drei Monaten. Warum, steht <a href="#betreuung">oben bei der Betreuung</a>.</p>'),
        ('Was ist beim Setup alles drin?', '<p>Alles, was wir in der Analyse und im Gesamtkonzept erarbeiten. Wir gestalten das für jeden Kunden individuell. Dazu gehören immer die Einrichtung des Trackings und Tipps für deine Website.</p>'),
        ('Ist Google Ads nur Suchanzeigen?', '<p>Nein. Neben der Suche gibt es Shopping, Performance Max, YouTube, Display, Demand Gen und App-Kampagnen. Welche davon für dich passen, klären wir in der Strategie.</p>'),
        ('Warum muss eine Kampagne laufend betreut werden?', '<p>Weil sich Suchverhalten, Wettbewerb und die Plattform ständig ändern. Ziel der Betreuung ist, die Qualität der Besucher zu verbessern, unnötige Klicks zu vermeiden und dein Budget dorthin zu lenken, wo es Anfragen bringt.</p>'),
        ('Betreut ihr auch Microsoft Ads?', '<p>Ja. Viele Kunden nutzen <a href="/microsoft-ads/">Microsoft Ads</a> als zweiten Suchkanal. Das lässt sich gut mit der Google-Ads-Betreuung verbinden.</p>'),
        ('Ich möchte Google Ads lieber selbst lernen.', '<p>Dann schau dir unser <a href="/google-ads-coaching/">Google Ads Coaching</a> an, oder den Adshelden Club, Christophs 12-Wochen-Programm. Bei der Entscheidung hilft unser Beitrag <a href="/news/google-ads-agentur-oder-selbst-machen/">Google Ads selbst machen, Coaching oder Agentur?</a></p>'),
    ], 'Fragen zu Setup und Betreuung')
    page('/google-ads-agentur/', dict(title='Google Ads Agentur: Setup & Betreuung von Ex-Googlern | Virtuelle Helden',
                                    desc='Google Ads Agentur und Google Partner, gegründet von Ex-Googlern: Setup oder laufende Betreuung mit Kontoanalyse, Tracking, Optimierung und Reporting. Mit kostenlosem Account-Check.',
                                    crumbs=[('SEA', '/sea/'), ('Google Ads', '/google-ads-agentur/')],
                                    ld=svc_ld('Google Ads Agentur: Setup und Betreuung', '/google-ads-agentur/', 'Einrichtung und laufende Betreuung von Google-Ads-Kampagnen (Suche, Shopping, Performance Max, YouTube, Demand Gen) inklusive Conversion-Tracking und Reporting, durch eine Google-Partner-Agentur.',
                                               {"offers": [{"@type": "Offer", "name": n, "url": DOMAIN + "/google-ads-agentur/#preise", "priceSpecification": dict({"@type": "UnitPriceSpecification", "priceCurrency": "EUR", "minPrice": pr, "valueAddedTaxIncluded": False}, **u)}
                                                           for n, pr, u in [("Google Ads Setup", PRICE_SETUP, {}), ("Google Ads Betreuung", PRICE_CARE, {"unitCode": "MON"})]]})), body, 'service_google_ads', 'sea', sticky_href='/kontakt/?leistung=google-ads-betreuung')

def build_microsoft():
    vis = f'<div class="card card--elev" style="max-width:440px;margin:0 auto;text-align:center">{img("illu-microsoft-ads.webp", "Illustration: Suchanzeigen in Microsoft Bing", lazy=False)}</div>'
    body = hero('Microsoft Ads Agentur: Setup und Betreuung für Bing &amp; Co.',
                'Microsoft Ads ist der zweite große Suchkanal neben Google. Wir richten deine Kampagnen ein und betreuen sie laufend, meist als Ergänzung zu Google Ads, mit eigenem Blick auf das, was dort anders funktioniert.',
                'Microsoft Ads · ehemals Bing Ads', vis, crumbs=[('SEA', '/sea/'), ('Microsoft Ads', None)],
                primary=('Erstgespräch vereinbaren', '/kontakt/?leistung=microsoft-ads'), secondary=None,
                trust=['Setup & Betreuung', 'Gut kombinierbar mit Google Ads', 'Klare Erfolgsmessung'])
    body += f'''<section class="section section--white"><div class="wrap split">
 <div>{sec_head('Für wen', 'Wann Microsoft Ads sinnvoll sein kann')}
  {checks(['Deine Google-Ads-Kampagnen laufen gut und du suchst zusätzliche Anfragen zu vergleichbaren Kosten.', 'Deine Kunden suchen oft am Arbeitsplatz: Viele Firmenrechner nutzen Edge und Bing als Standard.', 'Du sprichst Geschäftskunden an und willst nach Branche, Unternehmen oder Position ausrichten.'])}</div>
 <div class="card card--elev"><h3>Wo deine Anzeigen erscheinen</h3><p>In der Bing-Suche, in Microsoft Edge, auf MSN und bei Partnern im Microsoft-Netzwerk. Welche Platzierungen genau verfügbar sind, hängt von Kampagnentyp und Markt ab.</p>
  </div>
</div></section>
<section class="section"><div class="wrap">
 {sec_head('Was wir übernehmen', 'Setup und laufende Optimierung')}
 <div class="grid grid--2">
  <div class="card"><span class="tag">Setup</span><h3>Einrichtung</h3>{checks(['Konto anlegen oder bestehendes Konto prüfen', 'Import aus Google Ads, danach gezielt anpassen', 'Conversion-Messung mit UET-Tag und Consent', 'Gebote und Budgets passend zum kleineren Volumen'])}</div>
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
        ('Gibt es eine Mindestlaufzeit?', '<p>Für die laufende Betreuung gilt wie bei Google Ads eine Mindestlaufzeit von drei Monaten.</p>'),
        ('Erscheinen Microsoft-Ads-Anzeigen auch in Copilot?', '<p>Microsoft hat Anzeigen in Copilot angekündigt, neue Formate laufen bisher aber nur als Pilot mit ausgewählten Werbekunden. Wie oft Anzeigen in Deutschland dort erscheinen, lässt sich derzeit nicht verlässlich sagen. Der Hauptgrund für Microsoft Ads bleibt die Bing-Suche.</p>'),
        ('Kann ich Microsoft Ads ohne Google Ads nutzen?', '<p>Ja, das geht. Für die meisten Unternehmen ist die Kombination aber sinnvoller, weil sich Erkenntnisse aus beiden Konten gegenseitig ergänzen.</p>'),
    ], 'Fragen zu Microsoft Ads')
    body += '<section class="section section--white" style="padding-top:0"><div class="wrap"><p class="muted">Weiterlesen: <a href="/news/microsoft-ads-als-ergaenzung/">Microsoft Ads als Ergänzung zu Google Ads</a></p></div></section>'
    page('/microsoft-ads/', dict(title='Microsoft Ads Agentur: Setup & Betreuung für Bing Ads | Virtuelle Helden',
                                 desc='Microsoft Ads als zweiter Suchkanal: Wir richten deine Kampagnen in Bing, Edge und MSN ein und betreuen sie laufend, ideal als Ergänzung zu Google Ads.',
                                 crumbs=[('SEA', '/sea/'), ('Microsoft Ads', '/microsoft-ads/')],
                                 ld=svc_ld('Microsoft Ads Betreuung', '/microsoft-ads/', 'Einrichtung und Betreuung von Microsoft-Advertising-Kampagnen.')), body, 'service_microsoft', 'sea', sticky_href='/kontakt/?leistung=microsoft-ads')

def build_coaching():
    vis = f'<figure class="media media--fade" style="max-width:460px;margin:0 auto">{img("christoph-basketball-google-farben.webp", "Christoph Pössnicker dreht einen Basketball in Google-Farben auf dem Finger", prio=True, lazy=False)}<figcaption class="media__cap">Christoph Pössnicker<span>Ex-Googler, Google-Ads-Coach</span></figcaption></figure>'
    body = hero('Google Ads Coaching mit Ex-Googler Christoph Pössnicker',
                'Du willst Google Ads selbst verstehen und umsetzen? Im Coaching lernst du, deine Kampagnen eigenständig aufzubauen und zu optimieren: einzeln, in der Gruppe oder im 12-wöchigen Adshelden Club.',
                'Google Ads Coaching &amp; Schulung', vis, crumbs=[('Google Ads Coaching', None)],
                primary=('Coaching anfragen', '/kontakt/?leistung=coaching'), secondary=('Zum Adshelden Club', '#adshelden-club'),
                trust=['Ex-Googler', 'Live statt Videokurs', 'Im eigenen Konto'], note='Kostenloses Erstgespräch · 30 Minuten per Video', loc='coaching_hero')
    body += f'''<section class="section section--tight section--white"><div class="wrap">{glance('Google Ads Coaching auf einen Blick', [
        ('Dein Coach', 'Christoph Pössnicker, ehemals bei Google Ansprechpartner für Unternehmen und Agenturen, Mitgründer von Virtuelle Helden (Google Partner).'),
        ('Formate', 'Einzelcoaching (60 bis 120 Minuten pro Einheit), Gruppencoaching und Workshops für Teams, der 12-wöchige Adshelden Club.'),
        ('So läuft es', 'Live per Video, im eigenen Google-Ads-Konto. Workshops nach Absprache auch vor Ort. Zwischen den Terminen per E-Mail erreichbar.'),
        ('Für wen', 'Selbstständige, kleine und mittlere Unternehmen, Marketing-Teams und Agenturen. Vom Einstieg bis zu Fragen für Fortgeschrittene.'),
        ('Inhalte', 'Strategie, Kontostruktur, Keywords, Anzeigen, Conversion-Tracking, Analyse und Optimierung. Suche, Shopping, Performance Max, YouTube und Demand Gen.'),
        ('Kosten', 'Nach Format und Umfang. Du bekommst nach dem kostenlosen Erstgespräch ein Angebot.')])}</div></section>'''
    body += f'''<section class="section section--white"><div class="wrap">
 {sec_head('Formate', 'Drei Wege, Google Ads zu lernen', 'Welches Format passt, hängt davon ab, wo du stehst und wie viel Begleitung du dir wünschst.')}
 <div class="grid grid--3">
  <div class="card"><span class="tag">1:1</span><h3>Einzelcoaching</h3><p>Du hast konkrete Fragen oder willst dich gezielt weiterentwickeln? Im 1:1-Mentoring gehen wir zu 100 % auf dich ein, egal ob Unternehmen, Agentur oder Privatperson, egal welcher Wissensstand.</p><p class="small muted">Einheiten von 60 bis 120 Minuten, remote.</p></div>
  <div class="card"><span class="tag">Gruppe</span><h3>Gruppencoaching &amp; Workshop</h3><p>Für Einsteiger, damit alle auf dem gleichen Stand starten. Digital oder nach Absprache als Workshop vor Ort, auch für Teams in Unternehmen und Agenturen.</p><p class="small muted">Inklusive Roadmap, Tools und Vorlagen.</p></div>
  <div class="card card--elev" style="border-top:4px solid var(--teal)"><span class="tag tag--gold">12 Wochen</span><h3>Adshelden Club</h3><p>Christophs Programm für Selbstständige und kleine Unternehmen: ein individueller Fahrplan, Umsetzung im eigenen Konto und persönliche Begleitung.</p><a class="link-arrow" href="#adshelden-club">Mehr zum Club {LARR}</a></div>
 </div></div></section>
<section class="section"><div class="wrap split">
 <div><span class="eyebrow">Ziele des Coachings</span><h2>Was du danach kannst</h2>
  {checks(['Eine eigene Google-Ads-Strategie für dein Unternehmen entwickeln', 'Dich in der Google-Ads-Oberfläche so sicher bewegen wie im eigenen Wohnzimmer', 'Kampagnen selbst aufbauen, aktuell und ohne unnötiges Kostenrisiko', 'Kampagnen analysieren und gezielt optimieren', 'Die wichtigsten Kennzahlen verstehen und richtig einordnen', 'Erkennen, ob eine Kampagne gut läuft und an welchen Stellschrauben du drehen musst'])}</div>
 <div>{quote('robin', True)}</div>
</div></section>
<section class="section section--white"><div class="wrap split">
 <div>{sec_head('Woran du gutes Coaching erkennst', 'Was ein Google Ads Coaching leisten sollte')}
  <p>Ein Onlinekurs erklärt dir die Grundlagen. Ein Coaching sollte mehr können: in dein Konto schauen, deine Fragen beantworten und dir zeigen, warum gerade deine Kampagnen so laufen, wie sie laufen.</p>
  <p class="small muted">Ausführlich: <a href="/news/google-ads-coaching-finden/">Google Ads Coaching: So findest du den passenden Coach</a></p></div>
 <div class="card card--elev"><h3>Darauf legen wir Wert</h3>{checks(['Wir arbeiten in deinem eigenen Konto, nicht in einem Beispielkonto.', 'Christoph betreut selbst laufend Google-Ads-Konten. Die Inhalte sind deshalb aktuell, inklusive Performance Max und KI-Übersichten.', 'Tracking kommt früh dran, weil sich ohne saubere Messung nichts bewerten lässt.', 'Ehrliche Einschätzung zu Budget und Zeitrahmen, ohne Garantien.', 'Notizen, Vorlagen und Erreichbarkeit zwischen den Terminen.'])}</div>
</div></section>
<section class="club section" id="adshelden-club"><div class="wrap" style="position:relative">
 <div class="split">
  <div><span class="eyebrow">Adshelden Club</span><h2>Du möchtest Google Ads selbst in die Hand nehmen?</h2>
   <p class="lead" style="color:#C9D2E6">Im Adshelden Club entwickelst du mit Christoph in 12 Wochen einen Fahrplan für dein Unternehmen. Du setzt deine Kampagnen Schritt für Schritt im eigenen Konto um und bekommst dabei persönliche Begleitung, praktische Vorlagen und Austausch im Club.</p>
   <div class="btn-row on-dark" style="margin-top:32px"><a class="btn" href="{CLUB}" target="_blank" rel="noopener" data-outbound="adshelden_club">Adshelden Club kennenlernen {ARR}</a></div>
   <p class="cta-note" style="color:#9FB0D0">Öffnet adshelden.de. Dort findest du alle Details zum Programm.</p></div>
  <figure class="media media--zoom" style="margin:0">{img('christoph-spielplan-basketball.webp', 'Christoph Pössnicker hält einen Basketball in Google-Farben vor dunklem Hintergrund')}</figure>
 </div>
 <div class="grid grid--4" style="margin-top:64px">
  <div class="card"><h3>Individueller Fahrplan</h3><p>Abgestimmt auf dein Angebot, deine Zielgruppe und dein Budget. Kein Schema F.</p></div>
  <div class="card"><h3>Umsetzung im eigenen Konto</h3><p>Du baust deine Kampagnen selbst, Schritt für Schritt. Das Wissen bleibt bei dir.</p></div>
  <div class="card"><h3>Persönliche Begleitung</h3><p>Wöchentliche Strategietalks mit Christoph und direkter Support, wenn du festhängst.</p></div>
  <div class="card"><h3>Vorlagen &amp; Austausch</h3><p>Kampagnenstrukturen, Checklisten und Sheets, dazu Austausch mit anderen im Club.</p></div>
 </div>
 <div class="split" style="margin-top:64px">
  <figure class="media" style="margin:0;max-width:520px">{img('der-spielplan-google-ads-magazin.webp', 'Das kostenlose Google-Ads-Magazin „Der Spielplan“, aufgeschlagen')}</figure>
  <div><span class="eyebrow">Kostenlos</span><h3 style="font-size:1.6rem">Lieber erst reinschnuppern? <span class="gdots" aria-hidden="true"><i></i><i></i><i></i><i></i></span></h3>
   <p>„Der Spielplan“ ist Christophs kostenloses Google-Ads-Magazin für Selbstständige und kleine Unternehmen. Die Anmeldung findest du auf der Website des Adshelden Clubs.</p>
   <a class="link-arrow" style="color:var(--teal)" href="{CLUB}" target="_blank" rel="noopener" data-outbound="adshelden_club_magazin">Zum Magazin auf adshelden.de {LARR}</a></div>
 </div>
</div></section>
<section class="section section--white"><div class="wrap">{sec_head('Coaching-Kunden', 'Das sagen Teilnehmer')}<div class="grid grid--2">{quote('gilian')}{quote('sue')}</div></div></section>
<section class="section"><div class="wrap">{cta_band('Welches Coaching passt zu dir?', 'Erzähl uns, wo du stehst. Wir empfehlen dir das passende Format: Einzelcoaching, Gruppe oder Club.', 'coaching', 'coaching_cta_band', quotes=('robin', 'gilian', 'sue'), primary='Coaching anfragen')}</div></section>'''
    body += faq([
        ('Was kostet ein Google Ads Coaching?', '<p>Das hängt vom Format ab. Einzelcoaching buchst du nach Bedarf, der Adshelden Club ist ein festes Programm über zwölf Wochen. Im kostenlosen Erstgespräch klären wir, was du brauchst, und du bekommst ein passendes Angebot.</p>'),
        ('Für wen ist das Google Ads Coaching geeignet?', '<p>Für Selbstständige, kleine und mittlere Unternehmen, Marketing-Teams und Agenturen, die Google Ads selbst verstehen und umsetzen wollen. Vorwissen brauchst du nicht.</p>'),
        ('Findet das Coaching online statt?', '<p>Ja, live per Video und in deinem eigenen Google-Ads-Konto. Workshops für Teams sind nach Absprache auch vor Ort möglich.</p>'),
        ('Wie lange dauert eine Coaching-Einheit?', '<p>Eine Einheit dauert 60 bis maximal 120 Minuten. Länger nicht, damit es kein Overload wird.</p>'),
        ('Wie lange dauert es, bis ich selbst eine Kampagne erstellen kann?', '<p>Je nach Wissensstand und Fortschritt nach unserer Erfahrung etwa fünf bis sieben Stunden Einzelcoaching.</p>'),
        ('Bist du auch zwischen den Sessions erreichbar?', '<p>Klar. Per E-Mail jederzeit, im Adshelden Club zusätzlich über den direkten Support.</p>'),
        ('Welche Kampagnentypen behandeln wir?', '<p>Wir empfehlen, mit der Suche zu starten. Je nach Interesse und Bedarf bauen wir darauf auf: Shopping, Performance Max, YouTube, Display und Demand Gen.</p>'),
        ('Geht es im Coaching auch um OpenAI Ads oder Microsoft Ads?', '<p>Der Schwerpunkt liegt auf Google Ads, weil dort für die meisten Unternehmen das größte Potenzial steckt. Microsoft Ads und Werbung in ChatGPT nehmen wir nach und nach mit ins Coaching und in den Adshelden Club auf. Wenn dich ein Kanal schon jetzt besonders interessiert, sag es uns im Erstgespräch.</p>'),
        ('Was ist der Unterschied zwischen Coaching und Adshelden Club?', '<p>Das Coaching buchst du flexibel nach Bedarf. Der Adshelden Club ist ein festes 12-Wochen-Programm mit Fahrplan, wöchentlichen Terminen, Vorlagen und Community. Details findest du auf <a href="https://adshelden.de/" target="_blank" rel="noopener" data-outbound="adshelden_club_faq">adshelden.de</a>.</p>'),
    ], 'Fragen zum Coaching')
    page('/google-ads-coaching/', dict(title='Google Ads Coaching & Schulung vom Ex-Googler | Virtuelle Helden',
                                       desc='Google Ads Coaching mit Christoph Pössnicker, ehemals bei Google: Einzelcoaching, Workshop für Teams oder der 12-wöchige Adshelden Club. Live, remote und im eigenen Konto.',
                                       og='christoph-spielplan-basketball.webp',
                                       crumbs=[('Google Ads Coaching', '/google-ads-coaching/')],
                                       ld=svc_ld('Google Ads Coaching', '/google-ads-coaching/', 'Google Ads Coaching und Schulung mit Christoph Pössnicker (ehemals Google): Einzelcoaching, Gruppencoaching, Workshops für Teams und das 12-Wochen-Programm Adshelden Club. Live per Video im eigenen Konto.',
                                                  {"serviceType": "Google Ads Coaching", "alternateName": "Google Ads Schulung", "audience": {"@type": "BusinessAudience", "name": "Selbstständige, Unternehmen, Marketing-Teams und Agenturen"},
                                                   "brand": {"@type": "Brand", "name": "Adshelden Club", "url": CLUB}, "provider": {"@type": "Person", "@id": CHR_ID, "name": "Christoph Pössnicker", "worksFor": {"@id": ORG_ID}}}) + [PEOPLE_LD]),
         body, 'service_coaching', 'coaching', sticky_label='Coaching anfragen', sticky_href='/kontakt/?leistung=coaching')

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
 <div>{sec_head('Was ist UGC?', 'Videos, die wie Empfehlungen wirken, nicht wie Werbung')}
  <p>UGC steht für User Generated Content: Inhalte, die aussehen, als hätte sie ein echter Kunde gedreht. Marken beauftragen dafür Creator, die das Produkt ehrlich zeigen: im Alltag, im Hochformat, in der Sprache der Zielgruppe.</p>
  <p>Bei uns steht der Einsatz <strong>als Anzeige</strong> im Mittelpunkt: in Meta Ads auf Instagram und Facebook, in YouTube Ads und Shorts, auf TikTok und als Video-Asset in Google-Kampagnen wie Performance Max oder Demand Gen. Organisch auf Social Media oder auf Produktseiten funktionieren die Videos natürlich auch.</p></div>
 <div class="card card--elev"><h3>Warum Olla?</h3><p>Olla war bei Google und plant seit 2018 Kampagnen für Unternehmen. Sie weiß, wie Anzeigen gemessen werden und was in den ersten Sekunden passieren muss, damit jemand nicht weiterscrollt.</p>
  <p>Ihre eigenen Reels haben ohne große Followerzahl über vier Millionen Aufrufe erreicht, mit Storytelling, Alltagsnähe und klaren Hooks.</p>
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
  <div class="card"><h3>Produktdemo</h3><p>Auspacken, ausprobieren, zeigen, was das Produkt kann. Nah dran und ohne Hochglanz.</p></div>
  <div class="card"><h3>How-to</h3><p>Schritt für Schritt erklärt: Anwendung, Tipps und Anleitungen, die Fragen vor dem Kauf beantworten.</p></div>
  <div class="card"><h3>Storytelling</h3><p>Ein Problem aus dem Alltag, eine Lösung, ein Ergebnis. Geschichten, die hängen bleiben.</p></div>
  <div class="card"><h3>Testbericht</h3><p>Ehrlicher Eindruck nach dem Ausprobieren: das Format, das Vertrauen aufbaut.</p></div>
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
 {steps([('Briefing', 'Produkt, Zielgruppe, Kampagnenziel und Plattform. Was soll das Video erreichen?'), ('Idee & Hook', 'Olla schlägt Formate und Einstiege vor, abgestimmt auf deine Anzeigen.'), ('Dreh & Schnitt', 'Gedreht im Alltag, geschnitten im Hochformat, mit Untertiteln, wenn gewünscht.'), ('Lieferung', 'Fertige Videos plus Rohmaterial, damit du Varianten testen kannst.')])}
 <div style="margin-top:48px">{cta_band('Lust auf Videos, die nicht nach Werbung aussehen?', 'Erzähl uns von deinem Produkt. Olla meldet sich persönlich mit Ideen und einem passenden Angebot.', 'ugc', 'ugc_cta_band', quotes=('sue', 'robin', 'gilian'), primary='UGC-Videos anfragen')}</div>
</div></section>'''
    body += faq([
        ('Was kosten UGC-Videos?', '<p>Das hängt von Anzahl, Länge und Nutzungsrechten ab. Du bekommst ein individuelles Angebot, vom einzelnen Testvideo bis zum Abo.</p>'),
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
  <p class="lead">Gegründet 2019 von Olla und Christoph. Beide haben bei Google Unternehmen und Agenturen bei ihren Kampagnen betreut. Seit über sieben Jahren machen wir das als Virtuelle Helden, heute nicht mehr nur in der Google-Suche, sondern überall dort, wo deine Kunden nach Antworten suchen.</p>
  <div class="btn-row"><a class="btn" href="/kontakt/" data-cta="hero_primary">Erstgespräch vereinbaren {ARR}</a></div></div>
 <div class="team__photo">{img('olla-christoph-virtuelle-helden.webp', 'Olla und Christoph, die Gründer von Virtuelle Helden', prio=True, lazy=False)}</div>
</div></section>
<section class="section section--white"><div class="wrap">
 {sec_head('Unsere Geschichte', 'Vom Google-Büro zur eigenen Agentur')}
 <div class="grid grid--2">
  <div><p>Bei Google waren wir Ansprechpartner für Unternehmen und Agenturen. Dort haben wir gelernt, wie die Plattform von innen funktioniert, und gesehen, wie viel Budget verloren geht, wenn Kampagnen ohne System laufen.</p>
   <p>Mit Virtuelle Helden haben wir uns selbstständig gemacht. Unser Fokus lag immer darauf, Google Ads verständlich zu machen: in der Betreuung genauso wie im Coaching.</p></div>
  <div><p>Heute arbeiten wir komplett remote, mit einem kleinen Team im Hintergrund. Zu Google Ads sind Microsoft Ads und Werbung in ChatGPT dazugekommen. Und mit Olla als UGC Creator auch Videos für deine Anzeigen.</p>
   <p>Was gleich geblieben ist: Du arbeitest direkt mit uns. Persönlich, unkompliziert und zielorientiert.</p></div>
 </div></div></section>
<section class="section"><div class="wrap grid grid--2">
 <div class="card card--elev" id="olla"><div style="display:flex;gap:16px;align-items:center;margin-bottom:16px">{img('olla-gerber-ugc-creator.webp', 'Olla Gerber', extra=' style="width:80px;height:80px;border-radius:50%;object-fit:cover"')}<div><h2 style="font-size:1.6rem;margin:0">Olla Gerber</h2><span class="muted">Mitgründerin · Performance Marketing &amp; UGC</span></div></div>
  <p>War bei Google Ansprechpartnerin für Unternehmen und Agenturen. Plant seit 2018 Google-Ads-Kampagnen und entwickelt datenbasierte Strategien. Verbindet heute Performance Marketing mit Videoproduktion und dreht als UGC Creator Videos für Marken.</p>
  <a class="link-arrow" href="/ugc-videos/">UGC by Olla {LARR}</a></div>
 <div class="card card--elev" id="christoph"><div style="display:flex;gap:16px;align-items:center;margin-bottom:16px">{img('christoph-portraet-google-farben.webp', 'Christoph Pössnicker', extra=' style="width:80px;height:80px;border-radius:50%;object-fit:cover"')}<div><h2 style="font-size:1.6rem;margin:0">Christoph Pössnicker</h2><span class="muted">Mitgründer · Google Ads, OpenAI Ads &amp; Coaching</span></div></div>
  <p>War bei Google Ansprechpartner für Unternehmen und Agenturen. Verantwortet heute die Kampagnen in Google Ads, Microsoft Ads und OpenAI Ads und coacht Unternehmen, die Google Ads selbst lernen wollen, unter anderem im Adshelden Club.</p>
  <a class="link-arrow" href="/google-ads-coaching/">Coaching mit Christoph {LARR}</a> <a class="link-arrow" style="margin-left:16px" href="https://www.linkedin.com/in/cpoessnicker/" target="_blank" rel="noopener" data-outbound="linkedin_christoph">LinkedIn ↗</a></div>
</div></section>
<section class="section section--white"><div class="wrap">
 {sec_head('Werte', 'Wie wir arbeiten')}
 <div class="grid grid--3">
  <div class="card"><h3>Klarheit statt Fachchinesisch</h3><p>Wir erklären, was wir tun und warum, so dass du es nachvollziehen kannst.</p></div>
  <div class="card"><h3>Ehrlichkeit statt Wunderversprechen</h3><p>Keine Garantien, die niemand halten kann. Wir sagen dir, was realistisch ist.</p></div>
  <div class="card"><h3>Ergebnisse statt Aktionismus</h3><p>Es geht nicht um viele Klicks, sondern um Anfragen, die dein Geschäft voranbringen.</p></div>
 </div></div></section>
<section class="section"><div class="wrap">{cta_band('Lern uns kennen', '30 Minuten per Video, ganz unverbindlich. Wir freuen uns auf dich.')}</div></section>'''
    page('/ueber-uns/', dict(title='Über uns: das Team von Virtuelle Helden | Virtuelle Helden',
                             desc='Virtuelle Helden ist eine Performance-Marketing-Agentur, 2019 gegründet von den Ex-Googlern Olla und Christoph. Persönlich, unkompliziert und zielorientiert.',
                             crumbs=[('Über uns', '/ueber-uns/')],
                             ld=[{"@context": "https://schema.org", "@type": "AboutPage", "url": DOMAIN + "/ueber-uns/", "inLanguage": "de", "about": {"@id": ORG_ID}, "mainEntity": {"@id": ORG_ID}}, PEOPLE_LD]), body, 'about', 'ueber-uns')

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
 <div style="margin-top:48px">{cta_band('Willst du die nächste Erfolgsgeschichte sein?', 'Im Erstgespräch schauen wir, wo du stehst und was realistisch möglich ist.')}</div>
</div></section>'''
    page('/referenzen/', dict(title='Referenzen & Kundenstimmen | Virtuelle Helden',
                              desc='Kundenstimmen zu Google-Ads-Betreuung, Google Ads Coaching und Adshelden Club: Comcave College, Novareisen, 60 Seconds to Napoli, Olai Interactive und weitere Kunden von Virtuelle Helden.',
                              crumbs=[('Referenzen', '/referenzen/')]), body, 'references', 'referenzen')

def build_news():
    first, rest = NEWS[0], NEWS[1:]
    chips = ''.join(f'<button class="chip" type="button" aria-pressed="{"true" if c == "Alle" else "false"}">{c}</button>' for c in ['Alle', 'SEA-News', 'KI-Ads', 'OpenAI Ads', 'Google Ads', 'Coaching', 'Microsoft Ads', 'UGC'])
    body = f'''<section class="hero grain page-hero"><div class="wrap" style="position:relative;z-index:1">
 <nav class="breadcrumb" aria-label="Brotkrumen"><a href="/">Startseite</a> / <span aria-current="page">News</span></nav>
 <span class="eyebrow">News</span><h1>News zu Google Ads, Microsoft Ads und KI</h1>
 <p class="lead">Was sich bei Google Ads, OpenAI Ads, Microsoft Ads und Werbung in KI-Antworten tut, und was das für deine Kampagnen bedeutet. Dazu Praxiswissen von Olla rund um UGC.</p>
 <div class="quickfind" role="group" aria-label="Nach Thema filtern" data-filter>{chips}</div></div></section>
<section class="section" style="padding-top:48px"><div class="wrap">
 {post_card(first, True)}
 <div style="margin-top:24px">{nl_box('news', sid='newsletter')}</div>
 <div class="grid grid--2" style="margin-top:24px">{''.join(post_card(n) for n in rest)}</div>
</div></section>
<section class="section section--white"><div class="wrap">
 <div class="newsletter grain" id="spielplan"><div><span class="eyebrow">Kostenlos</span><h2>„Der Spielplan“: Christophs Google-Ads-Magazin</h2>
  <p>Praxiswissen zu Google Ads für Selbstständige und kleine Unternehmen, kompakt und ohne Fachchinesisch. Die Anmeldung findest du auf der Website des Adshelden Clubs.</p></div>
  <div class="btn-row on-dark"><a class="btn" href="{CLUB}" target="_blank" rel="noopener" data-outbound="adshelden_club_magazin">Zum Magazin auf adshelden.de {ARR}</a></div></div>
</div></section>'''
    page('/news/', dict(title='News zu Google Ads, OpenAI Ads & KI-Werbung | Virtuelle Helden',
                        desc='Praxiswissen zu Google Ads, Google Ads Coaching, OpenAI Ads (Werbung in ChatGPT), Microsoft Ads, KI-Ads und UGC, erklärt von unserem Team aus Ex-Googlern.',
                        crumbs=[('News', '/news/')]), body, 'news_overview', 'news', sticky_cta=False)

def issues():
    """Alle SEA-News-Ausgaben, neueste zuerst: (Jahr, Kalenderwoche, Beitrag).
    Slug-Schema: sea-news-kw-51-2026. Der Jahresrückblick (sea-jahresrueckblick-2026) bekommt die Kalenderwoche seines Datums."""
    out = []
    for n in NEWS:
        m = re.fullmatch(r'sea-news-kw-(\d{1,2})-(\d{4})', n['slug'])
        if m: out.append((int(m.group(2)), int(m.group(1)), n))
        elif n['slug'].startswith('sea-jahresrueckblick-'):
            y, kw, _ = datetime.date.fromisoformat(n['date']).isocalendar()
            out.append((y, kw, n))
    return sorted(out, key=lambda x: x[:2], reverse=True)

def build_newsletter():
    arch, year = '', None
    for y, kw, n in issues():
        if y != year:
            arch += ('</ol>' if year else '') + f'<h3 class="issues__year">{y}</h3><ol class="issues">'
            year = y
        arch += (f'<li><a href="/news/{n["slug"]}/" data-cta="newsletter_issue"><span class="issues__kw">KW {kw}</span>'
                 f'<span class="issues__txt"><strong>{re.sub(r"^SEA-News KW [^:]*: ", "", n["title"])}</strong>{shown_date(n) if not n.get("week") else f'<span class="issues__date">{shown_date(n)}</span>'}</span>{LARR}</a></li>')
    arch += '</ol>'
    body = f'''<section class="hero grain page-hero"><div class="wrap" style="position:relative;z-index:1">
 <nav class="breadcrumb" aria-label="Brotkrumen"><a href="/">Startseite</a> / <span aria-current="page">Newsletter</span></nav>
 <span class="eyebrow">Newsletter</span><h1>Bleib am Ball: SEA-News zweimal im Monat</h1>
 <p class="lead">Google Ads, Microsoft Ads und Werbung in ChatGPT ändern sich ständig. Wir sagen dir zweimal im Monat, was davon für deine Kampagnen zählt.</p></div></section>
<section class="section" style="padding-top:48px"><div class="wrap">{nl_box('newsletter_page', sid='anmelden')}</div></section>
<section class="section section--white" id="ausgaben"><div class="wrap">
 {sec_head('Archiv', 'Alle Ausgaben nach Kalenderwoche', 'Jede Ausgabe kannst du auch hier auf der Website nachlesen.')}
 {arch}</div></section>'''
    page('/newsletter/', dict(title='SEA-Newsletter „Bleib am Ball“ | Virtuelle Helden',
                              desc='Der SEA-Newsletter von Virtuelle Helden, zweimal im Monat: Neues zu Google Ads, Microsoft Ads und ChatGPT-Werbung, kurz eingeordnet. Mit Archiv nach Kalenderwoche.',
                              crumbs=[('Newsletter', '/newsletter/')]), body, 'newsletter', '', sticky_cta=False)

def build_newsletter_confirmed():
    """Ziel nach dem Klick auf „Anmeldung bestätigen“ (in Kit beim Formular als Weiterleitung eintragen)."""
    n = issues()[0][2]
    body = f'''<section class="hero grain page-hero"><div class="wrap thanks" style="position:relative;z-index:1">
 <div class="thanks__icon"><svg width="40" height="40" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12l5 5L20 7"/></svg></div>
 <h1>Deine Anmeldung ist bestätigt.</h1>
 <p class="lead" style="margin-inline:auto">Schön, dass du dabei bist. Ab jetzt bekommst du zweimal im Monat „Bleib am Ball“ mit den wichtigsten SEA-News per E-Mail. Bis zur nächsten Ausgabe kannst du hier schon mal reinlesen.</p>
 <div class="btn-row" style="justify-content:center"><a class="btn" href="/news/{n['slug']}/" data-cta="newsletter_confirmed_latest">Neueste Ausgabe lesen {ARR}</a><a class="btn btn--ghost" href="/newsletter/#ausgaben" data-cta="newsletter_confirmed_archive">Alle Ausgaben</a></div>
</div></section>'''
    page('/newsletter/bestaetigt/', dict(title='Anmeldung bestätigt | Virtuelle Helden', desc='Deine Anmeldung zum Newsletter „Bleib am Ball“ ist bestätigt.', robots='noindex, nofollow'),
         body, 'newsletter_confirmed', '', sticky_cta=False)

# Beitragstexte. Je Beitrag: Text, Autor, "Das Wichtigste in Kürze" (Liste) und FAQ (Frage, Antwort-HTML).
ARTICLES = {
 'sea-jahresrueckblick-2026': ('''<p class="lead">2026 hat sich im Suchmaschinenmarketing viel verändert. Google steuert Gebote anders, zwei bekannte Kampagnentypen laufen aus, und mit ChatGPT gibt es in Deutschland einen neuen Werbekanal. Wir haben die neun Themen herausgesucht, die für deine Kampagnen wirklich zählen, und sagen dir, was du im Januar prüfen solltest.</p>
<nav class="toc" aria-label="Inhalt"><strong>Der Rückblick</strong><ol><li><a href="#n1">Google-Suche: Die Klicks wachsen langsamer</a></li><li><a href="#n2">Gebote: Der Zielwert ist jetzt wirklich das Ziel</a></li><li><a href="#n3">AI Max kommt, Dynamic Search Ads gehen</a></li><li><a href="#n4">Display zieht in Demand Gen um</a></li><li><a href="#n5">Performance Max: endlich mehr Kontrolle</a></li><li><a href="#n6">ChatGPT Ads: ein neuer Kanal in Deutschland</a></li><li><a href="#n7">Microsoft Ads: AI Max mit mehr Spielraum</a></li><li><a href="#n8">KI-Bilder und KI-Videos: neue Regeln zur Kennzeichnung</a></li><li><a href="#n9">Shopping in Europa: Umbau im Januar</a></li><li><a href="#n10">Deine Checkliste für Januar</a></li></ol></nav>
<div class="issue-items">
<h2 id="n1">Google-Suche: Die Klicks wachsen langsamer</h2>
<p>Die bezahlten Klicks in der Google-Suche sind laut Quartalsbericht von Alphabet im ersten und zweiten Quartal um jeweils <strong>13 %</strong> gewachsen, im dritten nur noch um <strong>8 %</strong>. Der Preis pro Klick stieg im gleichen Zeitraum um 4 %. In den Zahlen stecken auch Klicks aus Gmail, Maps und Google Play.</p>
<p>Anzeigen im AI Mode gibt es inzwischen in den USA und einer wachsenden Zahl weiterer Länder. Im Oktober kamen zehn dazu, im Dezember Brasilien und Mexiko. <strong>Deutschland ist noch nicht dabei.</strong></p>
<div class="take"><strong>Unsere Einschätzung:</strong> Mehr Klicks um jeden Preis zu kaufen, wird teurer. Umso wichtiger ist, was nach dem Klick passiert: eine gute Landingpage, ein klares Angebot und sauberes Tracking. Was Werbung in KI-Antworten bedeutet, liest du in unserem Überblick <a href="/news/werbung-in-ki-antworten/">Werbung in KI-Antworten</a>.</div>
<p class="src">Quelle: <a href="https://www.searchenginejournal.com/googles-10-q-says-cpcs-rose-4-one-advertiser-says-costs-tripled/598148/" target="_blank" rel="noopener">Search Engine Journal</a>, <a href="https://blog.google/products/ads-commerce/ads-in-ai-mode-global/" target="_blank" rel="noopener">Google Blog</a></p>

<h2 id="n2">Gebote: Der Zielwert ist jetzt wirklich das Ziel</h2>
<p>Seit dem <strong>17. August</strong> verhalten sich Kampagnen mit Ziel-CPA oder Ziel-ROAS anders, wenn ihr Budget knapp ist. Früher haben sie ihr Ziel oft übertroffen. Jetzt steuern sie auf genau den Wert zu, den du eingestellt hast. Google nennt selbst ein Beispiel: Steht der Ziel-CPA auf 10 und liegt der echte CPA bei 5, bewegt sich die Kampagne in Richtung 10.</p>
<p>Google ändert deine Ziele und Budgets dabei nicht automatisch. Der Anbieter Smarter Ecommerce hat in seinen Daten gemessen, dass die Klickpreise in budgetbegrenzten Ziel-ROAS-Kampagnen im ersten Monat um 15,8 % gestiegen sind. Wie viele Kampagnen dahinterstehen, nennt er nicht.</p>
<div class="take"><strong>Unsere Einschätzung:</strong> Für uns die wichtigste Änderung des Jahres. Ein Zielwert, der seit Jahren „irgendwie passt“, kann jetzt Geld kosten. Vergleich in jeder Kampagne mit knappem Budget das eingestellte Ziel mit dem, was du wirklich erreichst. Liegt beides weit auseinander, setz das Ziel in kleinen Schritten näher an den echten Wert.</div>
<p class="src">Quelle: <a href="https://support.google.com/google-ads/answer/17061251" target="_blank" rel="noopener">Google-Ads-Hilfe</a>, <a href="https://smarter-ecommerce.com/blog/en/google-ads/google-ends-its-bid-suppression-era-what-it-means-for-your-roas/" target="_blank" rel="noopener">Smarter Ecommerce</a></p>

<h2 id="n3">AI Max kommt, Dynamic Search Ads gehen</h2>
<p>Google löst die dynamischen Suchanzeigen (DSA) ab. Ursprünglich sollte die automatische Umstellung im September 2026 starten, sie wurde aber verschoben. Der aktuelle Plan: Ab <strong>Januar 2027</strong> kannst du keine neuen DSA mehr anlegen, ab <strong>Februar 2027</strong> stellt Google die verbliebenen Kampagnen automatisch um.</p>
<div class="take"><strong>Unsere Einschätzung:</strong> Warte nicht auf die automatische Umstellung. Wenn DSA bei dir gut laufen, teste AI Max jetzt als Experiment dagegen und schau dir die Suchbegriffe jede Woche an. So entscheidest du mit eigenen Zahlen und nicht unter Zeitdruck.</div>
<p class="src">Quelle: <a href="https://developers.google.com/ads/blog/posts/2026/06/dynamic-search-ads-dsa-automigration" target="_blank" rel="noopener">Google Ads Developer Blog</a></p>

<h2 id="n4">Display zieht in Demand Gen um</h2>
<p>Eigenständige Display-Kampagnen laufen aus. Das Display-Netzwerk selbst bleibt, du buchst es künftig über Demand Gen. Für den Umzug gibt es ein Werkzeug im Konto. Wichtig: <strong>Der Umzug lässt sich nicht rückgängig machen</strong>, die alte Kampagne wird dabei entfernt.</p>
<p>Fachmedien nennen Januar 2027 als Termin, ab dem keine neuen Display-Kampagnen mehr möglich sind. Google selbst schreibt in der Hilfe bisher nur „später“.</p>
<div class="take"><strong>Unsere Einschätzung:</strong> Zieh nicht alles auf einmal um. Fang mit einer Kampagne an, die nicht geschäftskritisch ist, und sichere vorher deine Zahlen und Einstellungen. Remarketing-Kampagnen, die gut laufen, würden wir zuletzt anfassen.</div>
<p class="src">Quelle: <a href="https://support.google.com/google-ads/answer/17051545" target="_blank" rel="noopener">Google-Ads-Hilfe</a>, <a href="https://searchengineland.com/google-display-demand-gen-migration-protect-ad-budget-493779" target="_blank" rel="noopener">Search Engine Land</a></p>

<h2 id="n5">Performance Max: endlich mehr Kontrolle</h2>
<p>Seit Oktober führt Google die <strong>Kanalpriorisierung</strong> ein, für Search, Shopping, Performance Max und Demand Gen. Du legst fest, welche Kanäle zuerst Budget bekommen, und kannst die Ausgaben für nachrangige Kanäle begrenzen. In Performance Max gibt es dabei eine Einschränkung: Suche, YouTube, Maps, Gmail und Discover zählen gemeinsam als ein Block. Einzeln steuern kannst du dort nur die Partnernetzwerke und das Display-Netzwerk.</p>
<div class="take"><strong>Unsere Einschätzung:</strong> Ein guter Schritt, aber noch keine echte Steuerung pro Kanal. Für viele Konten lohnt sich trotzdem ein Blick: Standardmäßig hat jeder Kanal hohe Priorität. Wer Display oder Suchpartner nur als Beigabe möchte, muss das selbst einstellen.</div>
<p class="src">Quelle: <a href="https://blog.google/products/ads-commerce/channel-prioritization-budget-allocation/" target="_blank" rel="noopener">Google Blog</a></p>

<h2 id="n6">ChatGPT Ads: ein neuer Kanal in Deutschland</h2>
<p>Im Februar begann OpenAI mit Anzeigentests in den USA, seit <strong>Ende August</strong> laufen Anzeigen auch in Deutschland. Seit dem 31. August können Unternehmen im Ads Manager selbst buchen. Zu sehen sind die Anzeigen nur in der kostenlosen Version und im Go-Tarif.</p>
<div class="take"><strong>Unsere Einschätzung:</strong> Der spannendste neue Kanal des Jahres, aber kein Ersatz für Google Ads. Ein Test lohnt sich vor allem, wenn deine Suchkampagnen schon laufen und du weißt, was dir eine Anfrage wert ist. Fünf Fragen vor dem Start findest du in <a href="/news/werbung-in-chatgpt/">Werbung in ChatGPT</a>.</div>
<p class="src">Quelle: <a href="https://openai.com/de-DE/index/chatgpt-ads-expands-across-europe/" target="_blank" rel="noopener">OpenAI</a></p>

<h2 id="n7">Microsoft Ads: AI Max mit mehr Spielraum</h2>
<p>Auch Microsoft hat AI Max für Suchkampagnen im August weltweit eingeführt. Bestehende Kampagnen bleiben unverändert, bis du die Funktion selbst einschaltest. Bei neuen Kampagnen ist sie Berichten zufolge voreingestellt und lässt sich abschalten. Ein Unterschied zu Google: Kampagnen mit knappem Budget dürfen ihre Ziele bei Microsoft laut PPC Land weiterhin übertreffen.</p>
<div class="take"><strong>Unsere Einschätzung:</strong> Wenn du Kampagnen von Google importierst, prüf Gebotsziele und AI-Max-Einstellung danach von Hand. Gleiche Namen bedeuten hier nicht gleiches Verhalten. Für wen sich der Kanal lohnt, steht in <a href="/news/microsoft-ads-als-ergaenzung/">Microsoft Ads als Ergänzung</a>.</div>
<p class="src">Quelle: <a href="https://www.searchenginejournal.com/microsoft-advertising-rolls-out-ai-max-globally/586459/" target="_blank" rel="noopener">Search Engine Journal</a>, <a href="https://ppc.land/microsoft-advertising-gains-ai-max-across-all-accounts-globally/" target="_blank" rel="noopener">PPC Land</a></p>

<h2 id="n8">KI-Bilder und KI-Videos: neue Regeln zur Kennzeichnung</h2>
<p>Seit dem <strong>2. August 2026</strong> gelten in der EU Transparenzpflichten für bestimmte KI-Inhalte. Für die technische Markierung durch KI-Systeme, die schon auf dem Markt waren, gab es eine Übergangsfrist bis zum 2. Dezember. Google hat dazu eine Einstellung eingeführt, mit der du Bilder und Videos als KI-erstellt oder KI-bearbeitet kennzeichnest. Google schreibt ausdrücklich, dass die Einstellung allein keine Rechtssicherheit garantiert.</p>
<div class="take"><strong>Unsere Einschätzung:</strong> Mach eine Liste, welche deiner Anzeigenbilder und Videos mit KI entstanden sind. Ohne diese Übersicht kannst du nicht sauber kennzeichnen. Ob ein einzelnes Motiv kennzeichnungspflichtig ist, sollte im Zweifel eine Anwältin oder ein Anwalt klären. Wir können das nicht rechtlich beurteilen.</div>
<p class="src">Quelle: <a href="https://support.google.com/adspolicy/answer/17257106" target="_blank" rel="noopener">Google-Werberichtlinien</a>, <a href="https://support.google.com/google-ads/answer/17140115" target="_blank" rel="noopener">Google-Ads-Hilfe</a>, <a href="https://www.goodwinlaw.com/en/insights/publications/2026/08/alerts-technology-dpc-eu-ai-act-transparency-obligations-now-in-force" target="_blank" rel="noopener">Goodwin</a></p>

<h2 id="n9">Shopping in Europa: Umbau im Januar</h2>
<p>Seit dem 16. Dezember zeigt Google in Italien keine Shopping-Anzeigen mehr. Für Januar 2027 kündigt Google eine neue Version der Shopping-Anzeigen für den gesamten Europäischen Wirtschaftsraum an. Ein genaues Datum fehlt noch.</p>
<div class="take"><strong>Unsere Einschätzung:</strong> Für Shops ist das der größte offene Punkt zum Jahreswechsel. Plane im Januar etwas Zeit ein, um Klicks, Klickpreise und Umsatz aus Shopping täglich zu prüfen. Und verlass dich nicht auf einen einzigen Kampagnentyp.</div>
<p class="src">Quelle: <a href="https://support.google.com/google-ads/answer/2454022" target="_blank" rel="noopener">Google-Ads-Hilfe</a>, <a href="https://seroundtable.com/google-shopping-ads-italy-removal-42672.html" target="_blank" rel="noopener">Search Engine Roundtable</a></p>

<h2 id="n10">Deine Checkliste für Januar</h2>
<ul><li>Zielwerte in allen Kampagnen mit knappem Budget mit den echten Ergebnissen vergleichen.</li><li>Prüfen, ob noch DSA laufen, und AI Max als Experiment dagegen testen.</li><li>Display-Kampagnen auflisten und die Reihenfolge für den Umzug festlegen.</li><li>Prioritäten für Display und Suchpartner in Performance Max und Search einstellen.</li><li>KI-Bilder und KI-Videos erfassen und, wo nötig, kennzeichnen.</li><li>Shopping im Januar täglich beobachten.</li></ul>
</div>
<p>Das war unser SEA-Jahr 2026. Danke, dass du mitliest. Wir wünschen dir ruhige Feiertage und einen guten Start ins neue Jahr. Wenn du wissen willst, was die Änderungen für dein Konto bedeuten, <a href="/kontakt/">schreib uns kurz</a>.</p>''', 'christoph', ['Seit dem 17. August steuern Kampagnen mit knappem Budget genau auf deinen Ziel-CPA oder Ziel-ROAS zu. Veraltete Zielwerte können jetzt Geld kosten.', 'Neue DSA sind nur noch bis Januar 2027 möglich, ab Februar stellt Google automatisch um.', 'Display-Kampagnen ziehen in Demand Gen um. Der Umzug lässt sich nicht rückgängig machen.', 'ChatGPT Ads sind seit Ende August in Deutschland buchbar, Anzeigen im AI Mode gibt es hier noch nicht.', 'KI-Bilder und KI-Videos in Anzeigen solltest du jetzt erfassen und, wo nötig, kennzeichnen.'], []),

 'sea-news-kw-51-2026': ('''<p class="lead">Kurz vor Weihnachten war noch einmal viel los. Google ändert, wie Callouts in Suchanzeigen ausgespielt werden, kündigt eine Änderung bei Shopping-Geboten für Januar an und räumt bei AI Max auf. Bei ChatGPT Ads gibt es ein neues Anzeigenformat, und Google zeigt Anzeigen im AI Mode in zwei weiteren Ländern. Deutschland ist noch nicht dabei. Hier ist alles, was du wissen musst, mit unserer Einschätzung.</p>
<nav class="toc" aria-label="Inhalt"><strong>In dieser Ausgabe</strong><ol><li><a href="#n1">Google Ads: Callouts und Sitenamen als Headline</a></li><li><a href="#n2">Google Ads: Smart Bidding Exploration für Shopping ab 18. Januar</a></li><li><a href="#n3">Google Ads: Vier Verbesserungen für AI Max</a></li><li><a href="#n4">Google Ads: Suchkampagnen per KI übersetzen (Beta)</a></li><li><a href="#n5">Google Ads: Neuer Bericht „Search insights“</a></li><li><a href="#n6">AI Mode: Anzeigen in Brasilien und Mexiko</a></li><li><a href="#n7">ChatGPT Ads: Button „Start chat“</a></li><li><a href="#n8">Nachtrag: Demand Gen Drop im Dezember</a></li><li><a href="#n9">Im Blick behalten: Shopping-Anzeigen im EWR</a></li></ol></nav>
<div class="issue-items">
<h2 id="n1">Google Ads: Callouts und Sitenamen können als Headline erscheinen</h2>
<p>Google hat die Hilfeseite zu responsiven Suchanzeigen ergänzt. Dort steht jetzt: Bis zu ein <strong>Callout, der Sitename oder die Domain</strong> kann als Headline ausgespielt werden. Callouts können außerdem an den Anfang der Beschreibung rücken. Seit dem 19. Dezember gilt das laut Hilfe auch für automatisch erstellte (dynamische) Callouts.</p>
<p>Verhindern kannst du das, indem du eigene Headlines auf Position 1 bis 3 pinnst, einzelne Callouts pausierst oder dynamische Callouts abschaltest. Ob Google das Verhalten neu eingeführt oder nur die Dokumentation nachgezogen hat, ist offen.</p>
<div class="take"><strong>Unsere Einschätzung:</strong> Schau dir deine Callouts mit neuen Augen an. Ein Callout wie „Kostenloser Versand“ funktioniert als Zusatz, aber nicht unbedingt als Headline. Formuliere Callouts so, dass sie auch allein oben stehen können. Pinnen würden wir nur dort, wo es rechtlich oder markenseitig nötig ist, weil Pins die Kombinationen stark einschränken.</div>
<p class="src">Quelle: <a href="https://support.google.com/google-ads/answer/7684791" target="_blank" rel="noopener">Google-Ads-Hilfe zu responsiven Suchanzeigen</a>, <a href="https://www.seroundtable.com/google-ads-callouts-site-names-urls-42775.html" target="_blank" rel="noopener">Search Engine Roundtable</a></p>

<h2 id="n2">Google Ads: Smart Bidding Exploration gilt ab 18. Januar auch für Shopping</h2>
<p>Bisher betraf Smart Bidding Exploration nur Suchkampagnen. Laut einer Benachrichtigung an Werbetreibende ändert sich das am <strong>18. Januar 2027</strong>: Shopping-Kampagnen in einer <strong>Portfolio-Gebotsstrategie</strong> mit aktivierter Exploration nutzen dann die ROAS-Toleranz des Portfolios. Ein Beispiel: Bei einem Ziel-ROAS von 200 % und 10 % Toleranz bietet Google effektiv auf 180 %.</p>
<p>Traffic, Kosten und ROAS können sich dadurch verschieben, auch unter dein Ziel. Shopping-Kampagnen mit einer normalen Standardstrategie sind nicht betroffen. Wer das nicht möchte, schaltet die Exploration im Portfolio vorher ab oder wechselt die Strategie.</p>
<div class="take"><strong>Unsere Einschätzung:</strong> Prüf noch vor dem Jahreswechsel, welche Shopping-Kampagnen in Portfolios laufen und ob dort Exploration aktiv ist. Für Shops mit knapper Marge ist ein ROAS unter Ziel kein Experiment, sondern ein Verlust. Wenn du testen willst: mit einer Kampagne anfangen und den ROAS ab dem 18. Januar täglich im Blick behalten.</div>
<p class="src">Quelle: Google-Ads-Benachrichtigung, berichtet von <a href="https://ppcnewsfeed.com/ppc-news/2026-12/smart-bidding-exploration-to-affect-shopping-campaigns-2027/" target="_blank" rel="noopener">PPC News Feed</a></p>

<h2 id="n3">Google Ads: Vier Verbesserungen für AI Max</h2>
<p>Ginny Marvin, die Google Ads Liaison, hat vier kleinere Neuerungen für AI Max for Search angekündigt:</p>
<ul><li>Neue <strong>Kampagnenfilter</strong>, mit denen du AI-Max-Kampagnen schnell findest.</li><li>Ein <strong>Hinweis zum Final-URL-Suffix</strong>, wenn Final-URL-Erweiterung oder Seitenfeeds aktiv sind. So sollen Tracking-Parameter nicht verloren gehen.</li><li>Links im Suchbegriff- und Asset-Bericht öffnen jetzt die <strong>echte Landingpage</strong>. Das macht die Kontrolle der Ziel-URLs einfacher.</li><li>Textrichtlinien greifen schneller, und die Vorschau der Assets läuft flüssiger.</li></ul>
<div class="take"><strong>Unsere Einschätzung:</strong> Kein großer Wurf, aber nützlich. Der Hinweis zum URL-Suffix ist der wichtigste Punkt: Wer mit UTM-Parametern oder einem CRM arbeitet, sollte prüfen, ob bei erweiterten URLs alle Parameter ankommen. Sonst fehlen Daten im Reporting.</div>
<p class="src">Quelle: <a href="https://www.linkedin.com/posts/ginnymarvin_googleads-ppc-aimax-activity-7538649646257205248-0ene" target="_blank" rel="noopener">Ginny Marvin auf LinkedIn</a>, <a href="https://ppcnewsfeed.com/ppc-news/2026-12/ai-max-workflows-get-four-useful-updates/" target="_blank" rel="noopener">PPC News Feed</a></p>

<h2 id="n4">Google Ads: Ganze Suchkampagnen per KI übersetzen (Beta)</h2>
<p>Ein neues Werkzeug in der öffentlichen Beta erstellt aus einer bestehenden englischen Suchkampagne eine neue Kampagne in einer anderen Sprache, darunter <strong>Deutsch</strong>, Französisch, Italienisch, Niederländisch, Polnisch und Portugiesisch. Übersetzt werden Headlines, Beschreibungen, Sitelinks, Callouts und Keywords. Vor dem Anlegen kannst du alles in einer Tabelle prüfen und ändern.</p>
<p>Budgets und Gebote werden ohne Währungsumrechnung übernommen. Performance Max wird noch nicht unterstützt.</p>
<div class="take"><strong>Unsere Einschätzung:</strong> Praktisch für internationale Shops und SaaS-Anbieter, die mit einer englischen Kampagne gestartet sind. Aber: Eine Übersetzung ist noch keine deutsche Kampagne. Keywords funktionieren im Deutschen oft anders, etwa durch zusammengesetzte Wörter. Und die fehlende Währungsumrechnung kann bei Geboten schnell teuer werden. Bitte jede Zeile prüfen.</div>
<p class="src">Quelle: <a href="https://support.google.com/google-ads/answer/17218209" target="_blank" rel="noopener">Google-Ads-Hilfe</a>, <a href="https://ppcnewsfeed.com/ppc-news/2026-12/google-ads-rolls-out-ai-campaign-translation-tool/" target="_blank" rel="noopener">PPC News Feed</a></p>

<h2 id="n5">Google Ads: Neuer Bericht „Search insights“</h2>
<p>Ein neuer Bericht bündelt Suchbegriffe, Anzeigentexte und Landingpages in einer Ansicht, für Suchkampagnen, AI Max und Performance Max. Er zeigt, wie Suchanfragen zugeordnet wurden, wonach Menschen gesucht haben, welche Assets ausgespielt wurden und auf welcher Seite sie gelandet sind. Traffic, den Googles KI beeinflusst hat, wird gesondert ausgewiesen. Der Bericht wurde bisher in einzelnen Konten gesichtet. Eine offizielle Ankündigung gibt es noch nicht.</p>
<div class="take"><strong>Unsere Einschätzung:</strong> Wenn das so kommt, ist es einer der hilfreichsten Berichte des Jahres. Gerade bei AI Max war bisher schwer nachzuvollziehen, welcher Suchbegriff zu welcher Anzeige und Seite geführt hat. Wir schauen, sobald er in unseren Konten auftaucht.</div>
<p class="src">Quelle: <a href="https://ppctimes.com/news/google-ads-search-insights-report" target="_blank" rel="noopener">PPC Times</a>, <a href="https://ppcnewsfeed.com/ppc-news/2026-12/google-ads-search-insights-report-shows-unified-data-view/" target="_blank" rel="noopener">PPC News Feed</a></p>

<h2 id="n6">AI Mode: Anzeigen jetzt auch in Brasilien und Mexiko</h2>
<p>Google zeigt Anzeigen im AI Mode und in den KI-Übersichten nun auch in <strong>Brasilien und Mexiko</strong>. Im Oktober waren bereits zehn Länder dazugekommen, darunter Australien, Kanada und Indien. Für Deutschland und die EU gibt es weiterhin keinen Termin. In den USA testet Google parallel neue Elemente in AI-Mode-Anzeigen, etwa sichtbare URLs, Rabatt-Hinweise und Standortangaben von Händlern.</p>
<div class="take"><strong>Unsere Einschätzung:</strong> Für deutsche Werbetreibende ändert sich noch nichts. Wer sich vorbereiten will, sorgt für saubere Produktdaten im Merchant Center und für Kampagnentypen, die Google für den AI Mode nutzt: Performance Max, Shopping und Suchkampagnen mit AI Max oder weitgehend passenden Keywords. Mehr dazu in unserem Überblick <a href="/news/werbung-in-ki-antworten/">Werbung in KI-Antworten</a>.</div>
<p class="src">Quelle: <a href="https://www.seroundtable.com/google-ads-ai-mode-overviews-brazil-mexico-42781.html" target="_blank" rel="noopener">Search Engine Roundtable</a></p>

<h2 id="n7">ChatGPT Ads: Neuer Button „Start chat“ und ChatGPT for Marketing</h2>
<p>Anzeigen in ChatGPT können jetzt zwei Buttons zeigen: <strong>„Visit site“</strong> und <strong>„Start chat“</strong>. Mit „Start chat“ landen Nutzer bei einem gesponserten Agenten des Werbetreibenden, der zum Beispiel einen Produktfeed für Empfehlungen nutzt. Die Gespräche selbst sehen Werbetreibende nicht. OpenAI rollt das Format schrittweise für berechtigte Werbetreibende aus, Länder nennt OpenAI nicht.</p>
<p>Außerdem hat OpenAI am 18. Dezember „ChatGPT for Marketing“ vorgestellt: einen Arbeitsbereich für Recherche, Briefings und Anzeigenideen, verbunden mit dem Ads Manager.</p>
<div class="take"><strong>Unsere Einschätzung:</strong> Spannend für Shops mit vielen Produkten und für erklärungsbedürftige Angebote. Ob das Format in Deutschland schon verfügbar ist, prüfen wir gerade in den Konten unserer Kunden. Weil die Gespräche nicht einsehbar sind, ist sauberes Conversion-Tracking auf der eigenen Seite umso wichtiger. Grundlagen dazu: <a href="/news/werbung-in-chatgpt/">Werbung in ChatGPT</a>.</div>
<p class="src">Quelle: <a href="https://help.openai.com/en/articles/20001651-setting-up-a-sponsored-business-agent-in-ads-manager" target="_blank" rel="noopener">OpenAI Help Center</a>, <a href="https://ppc.land/chatgpt-ads-get-a-start-chat-button-but-advertisers-dont-see-the-chats/" target="_blank" rel="noopener">PPC Land</a></p>

<h2 id="n8">Nachtrag: Demand Gen Drop im Dezember</h2>
<p>Am 10. Dezember hat Google seine Neuerungen für Demand Gen zum Jahresende vorgestellt. Die wichtigsten Punkte: Bild- und Videoassets werden per KI an weitere Formate angepasst, ein neuer <strong>Kanalbericht</strong> zeigt, wo deine Anzeigen laufen, und mit der <strong>Kanalpriorisierung</strong> verschiebt Google Budget in die Kanäle, die deine CPA- oder ROAS-Ziele am besten erreichen. Dazu kommen unter anderem View-through-Conversions als Optimierungsziel. In welchen Ländern was verfügbar ist, nennt Google nicht.</p>
<div class="take"><strong>Unsere Einschätzung:</strong> Der Kanalbericht ist für uns das Highlight. Bei Demand Gen war bisher kaum zu sehen, ob YouTube, Discover oder Gmail die Ergebnisse bringt. Bei View-through-Conversions wären wir vorsichtig: Sie lassen Kampagnen oft besser aussehen, als sie sind.</div>
<p class="src">Quelle: <a href="https://blog.google/products/ads-commerce/demand-gen-drop-december-2026/" target="_blank" rel="noopener">Google Blog</a></p>

<h2 id="n9">Im Blick behalten: Shopping-Anzeigen im EWR ab Januar</h2>
<p>Seit dem 16. Dezember zeigt Google in <strong>Italien</strong> keine Shopping-Anzeigen mehr, auch keine Anzeigen über Preisvergleichsdienste (CSS) und keine Anzeigen für lokales Inventar. Das betrifft auch deutsche Shops, die Kunden in Italien erreichen wollen. Kostenlose Produkteinträge und Textanzeigen laufen weiter. Google kündigt für <strong>Januar 2027</strong> eine neue Version der Shopping-Anzeigen für den gesamten Europäischen Wirtschaftsraum an, ohne genaues Datum.</p>
<div class="take"><strong>Unsere Einschätzung:</strong> Wenn du in Italien verkaufst, plane dort vorerst mit Suchanzeigen. Für Deutschland ist noch offen, wie die neue Version aussieht. Wir melden uns hier, sobald Google Details nennt.</div>
<p class="src">Quelle: <a href="https://support.google.com/google-ads/answer/2454022" target="_blank" rel="noopener">Google-Ads-Hilfe</a>, <a href="https://seroundtable.com/google-shopping-ads-italy-removal-42672.html" target="_blank" rel="noopener">Search Engine Roundtable</a></p>
</div>
<p>Zum Jahresabschluss folgt noch unser SEA-Rückblick 2026. Wir wünschen dir ruhige Tage und einen guten Start ins neue Jahr. Wenn du wissen willst, was eine der Änderungen für dein Konto bedeutet, <a href="/kontakt/">schreib uns kurz</a>.</p>''', 'christoph',
  ['Callouts, Sitename oder Domain können als RSA-Headline erscheinen. Callouts so formulieren, dass sie auch allein funktionieren.',
   'Ab 18. Januar 2027 gilt Smart Bidding Exploration auch für Shopping-Kampagnen in Portfolio-Strategien. Vorher prüfen.',
   'AI Max bekommt Filter, einen Hinweis zum URL-Suffix und echte Landingpage-Links in Berichten.',
   'Anzeigen im AI Mode gibt es jetzt auch in Brasilien und Mexiko, in Deutschland weiterhin nicht.',
   'ChatGPT Ads testen einen Button „Start chat“, der zu einem Agenten des Werbetreibenden führt.'],
  []),
 'sea-news-kw-48-2026': ('''<p class="lead">In der zweiten Novemberhälfte ging es vor allem um Gebote und Kosten. Microsoft erneuert seine automatischen Gebote, ChatGPT Ads stellt auf Kostenziele um, und Google passt zum Jahreswechsel die Länderzuschläge an. Dazu kommen mehr Transparenz bei ungültigen Klicks und eine neue Version des Google Ads Editors.</p>
<nav class="toc" aria-label="Inhalt"><strong>In dieser Ausgabe</strong><ol><li><a href="#n1">Microsoft Advertising: Neue Modelle für automatische Gebote</a></li><li><a href="#n2">ChatGPT Ads: Kostenziele ersetzen Max Bid und Max CPC</a></li><li><a href="#n3">Google Ads: Länderzuschläge ändern sich ab 1. Januar 2027</a></li><li><a href="#n4">Google Ads: Neue Übersicht zu ungültigen Klicks</a></li><li><a href="#n5">Google Ads Editor 2.14: AI Max ist bei neuen Suchkampagnen aktiv</a></li></ol></nav>
<div class="issue-items">
<h2 id="n1">Microsoft Advertising: Neue Modelle für automatische Gebote</h2>
<p>Microsoft hat am 18. November das nach eigenen Worten größte Update seiner Gebotsmodelle seit zehn Jahren vorgestellt. Laut Microsoft bringen die Strategien „Conversion-Wert maximieren“ und Ziel-ROAS damit im Schnitt <strong>10 % mehr Conversion-Wert pro Klick</strong> bei ähnlichem ROAS. Außerdem sollen sich die Gebote fast doppelt so schnell anpassen wie bisher.</p>
<p>Microsoft empfiehlt, kein maximales CPC-Limit zu setzen und Ziele in Schritten von 15 % zu ändern.</p>
<div class="take"><strong>Unsere Einschätzung:</strong> Die Zahlen sind weltweite Durchschnittswerte aus Microsofts eigenen Daten. Ob dein Konto profitiert, zeigt nur der Vergleich über mehrere Wochen. Wer noch mit auto-optimiertem CPC arbeitet, hat jetzt einen guten Anlass, eine Strategie mit Conversion-Ziel zu testen. Mehr zum Kanal: <a href="/news/microsoft-ads-als-ergaenzung/">Microsoft Ads als Ergänzung zu Google Ads</a>.</div>
<p class="src">Quelle: <a href="https://about.ads.microsoft.com/en/blog/post/november-2026/building-the-next-generation-of-automated-bidding-at-microsoft-advertising" target="_blank" rel="noopener">Microsoft Advertising Blog</a></p>

<h2 id="n2">ChatGPT Ads: Kostenziele ersetzen Max Bid und Max CPC</h2>
<p>Seit dem 9. November kannst du im Ads Manager von OpenAI mit einem <strong>Ziel-CPA</strong> oder <strong>Ziel-CPC</strong> arbeiten. Die alten Obergrenzen Max Bid und Max CPC werden laut OpenAI in der <strong>Woche ab dem 4. Januar 2027</strong> eingestellt. OpenAI rät, bestehende Kampagnen vorher im Ads Manager umzustellen. Die automatische Strategie „Maximize results“ heißt jetzt „Intelligent bidding“.</p>
<div class="take"><strong>Unsere Einschätzung:</strong> Der Unterschied ist wichtig: Eine Obergrenze gilt für jedes einzelne Gebot, ein Zielwert nur im Durchschnitt. Einzelne Klicks können also teurer werden als dein Ziel. Stell deine Kampagnen am besten selbst vor dem 4. Januar um und leite das Ziel aus deinen bisherigen Kosten ab. Grundlagen: <a href="/news/werbung-in-chatgpt/">Werbung in ChatGPT</a>.</div>
<p class="src">Quelle: <a href="https://help.openai.com/en/articles/20001634-bidding-strategies-and-pricing-for-chatgpt-ads" target="_blank" rel="noopener">OpenAI Help Center</a>, <a href="https://www.seroundtable.com/openai-chatgpt-ads-bidding-options-42470.html" target="_blank" rel="noopener">Search Engine Roundtable</a></p>

<h2 id="n3">Google Ads: Länderzuschläge ändern sich ab 1. Januar 2027</h2>
<p>Google berechnet für Anzeigen in manchen Ländern einen Zuschlag. Zum Jahreswechsel ändern sich drei Sätze:</p>
<ul><li><strong>Frankreich:</strong> von 2 % auf 3 %</li><li><strong>Italien:</strong> von 2,5 % auf 3 %</li><li><strong>Türkei:</strong> von 4,5 % auf 2,25 %</li></ul>
<p>In Österreich bleibt es bei 5 %. Entscheidend ist, wo die Anzeige ausgespielt wird, nicht wo dein Unternehmen sitzt. Der Zuschlag kommt auf der Rechnung zusätzlich zu deinem Budget dazu.</p>
<div class="take"><strong>Unsere Einschätzung:</strong> Für Deutschland führt Google keinen Zuschlag auf. Wer aber auch in Frankreich, Italien oder Österreich wirbt, sollte ihn in die Budgetplanung 2027 aufnehmen. In den Kampagnenkosten taucht er nicht auf, deshalb wird er bei der Berechnung des ROAS leicht vergessen.</div>
<p class="src">Quelle: <a href="https://support.google.com/google-ads/answer/9750227" target="_blank" rel="noopener">Google-Ads-Hilfe</a></p>

<h2 id="n4">Google Ads: Neue Übersicht zu ungültigen Klicks</h2>
<p>Google führt schrittweise eine neue Karte in der Kontoübersicht ein. Sie zeigt, wie viel Geld durch das Herausfiltern <strong>ungültiger Zugriffe</strong> gespart wurde und welche Gutschriften du automatisch bekommen hast. Laut Google kamen Werbetreibende 2026 bisher im Schnitt 30 % weniger mit ungültigen Leads in Berührung.</p>
<div class="take"><strong>Unsere Einschätzung:</strong> Gut, dass Google das sichtbarer macht. Die Karte zeigt aber nur, was Google selbst erkannt hat. Wenn du viele unbrauchbare Anfragen bekommst, helfen dir ein besser geschütztes Formular und Rückmeldungen aus deinem CRM zur Qualität der Leads mehr als diese Übersicht.</div>
<p class="src">Quelle: <a href="https://blog.google/products/ads-commerce/invalid-traffic-overview-google-ads/" target="_blank" rel="noopener">Google Blog</a></p>

<h2 id="n5">Google Ads Editor 2.14: AI Max ist bei neuen Suchkampagnen aktiv</h2>
<p>Im Google Ads Editor 2.14 sind bei <strong>neuen Suchkampagnen</strong> AI Max, die automatische Textanpassung und die Erweiterung der finalen URL voreingestellt. Bei Shopping lassen sich Anzeigen für lokales Inventar nicht mehr abschalten. Neu unterstützt werden unter anderem Kanalpriorisierung und Budgetobergrenzen.</p>
<div class="take"><strong>Unsere Einschätzung:</strong> Wer Kampagnen im Editor anlegt, sollte diese drei Einstellungen ab sofort bei jeder neuen Kampagne prüfen. AI Max kann sinnvoll sein, aber als bewusste Entscheidung mit sauberem Conversion-Tracking, nicht als übersehene Voreinstellung.</div>
<p class="src">Quelle: <a href="https://support.google.com/google-ads/editor/answer/18835571?hl=en" target="_blank" rel="noopener">Google-Ads-Editor-Hilfe</a></p>
</div>
<p>Diese Ausgabe haben wir im Dezember 2026 nachträglich für das Archiv zusammengestellt. Wenn du wissen willst, was eine der Änderungen für dein Konto bedeutet, <a href="/kontakt/">schreib uns kurz</a>.</p>''', 'christoph',
  ['Microsoft erneuert seine Gebotsmodelle und meldet im Schnitt 10 % mehr Conversion-Wert pro Klick.',
   'ChatGPT Ads: Max Bid und Max CPC enden in der Woche ab dem 4. Januar 2027. Ziel-CPA und Ziel-CPC ersetzen sie.',
   'Google-Zuschläge ab Januar: Frankreich und Italien 3 %, Türkei 2,25 %.',
   'Im Google Ads Editor 2.14 ist AI Max bei neuen Suchkampagnen voreingestellt.'],
  []),
 'sea-news-kw-46-2026': ('''<p class="lead">In der ersten Novemberhälfte drehte sich vieles um Voreinstellungen, die im Hintergrund aktiv werden. Performance Max sucht sich Videos und Bilder selbst, ChatGPT Ads passt Anzeigen automatisch an. Außerdem ändert Google den Umgang mit Kundendaten und verlangt im Merchant Center einen Passkey.</p>
<nav class="toc" aria-label="Inhalt"><strong>In dieser Ausgabe</strong><ol><li><a href="#n1">Performance Max: Google sucht sich Videos und Bilder selbst</a></li><li><a href="#n2">ChatGPT Ads: Automatische Anpassungen sind voreingestellt</a></li><li><a href="#n3">Google Ads: Saisonale Anpassungen auch für Demand Gen</a></li><li><a href="#n4">Google Ads: Kundendaten ohne eigenes Hashing hochladen</a></li><li><a href="#n5">Merchant Center: Passkey für wichtige Änderungen nötig</a></li><li><a href="#n6">Google Shopping: Universal Cart startet in den USA</a></li></ol></nav>
<div class="issue-items">
<h2 id="n1">Performance Max: Google sucht sich Videos und Bilder selbst</h2>
<p>In den Einstellungen zur Asset-Optimierung gibt es einen neuen Schalter für <strong>Videos aus anderen Quellen</strong>. Google sucht dann auf deinen Social-Media-Kanälen, deiner Landingpage und deinem verknüpften YouTube-Kanal nach passenden Videos, bis zu zehn pro Asset-Gruppe. Bei neuen Kampagnen ist das voreingestellt, bei bestehenden kann es automatisch aktiviert worden sein.</p>
<p>Ähnlich bei Bildern: Seit dem <strong>4. Dezember</strong> ist bei neuen Performance-Max-Kampagnen auch die Übernahme von Bildern der Landingpage voreingestellt, selbst wenn dynamische Bilder im Konto abgeschaltet sind.</p>
<div class="take"><strong>Unsere Einschätzung:</strong> Prüf beide Schalter in jeder Kampagne. Ein Video, das auf Instagram funktioniert, ist nicht automatisch eine gute Anzeige. Und bei Musik, Creator-Videos und Stockfotos musst du klären, ob du sie überhaupt für Werbung nutzen darfst. Wir würden die Funktionen abschalten, bis das geklärt ist, und Videos lieber selbst auswählen.</div>
<p class="src">Quelle: <a href="https://seroundtable.com/google-ads-sourced-videos-42365.html" target="_blank" rel="noopener">Search Engine Roundtable</a>, <a href="https://developers.google.com/ads/blog/posts/2026/10/upcoming-changes-to-image-extraction-in" target="_blank" rel="noopener">Google Ads Developer Blog</a></p>

<h2 id="n2">ChatGPT Ads: Automatische Anpassungen sind voreingestellt</h2>
<p>Seit dem 30. Oktober sind in ChatGPT Ads die <strong>„Creative enhancements“</strong> für neue und bestehende Kampagnen aktiv, wenn du sie selbst im Ads Manager verwaltest. OpenAI darf damit Headlines und Beschreibungen ändern, Texte übersetzen, Bilder zuschneiden und die Ziel-URL anpassen. Du gibst die Varianten nicht einzeln frei und siehst auch nicht alle vorab.</p>
<p>Abschalten kannst du das jederzeit im Ads Manager unter „Manage settings“. Die Einstellung in der Kampagne hat Vorrang vor der im Konto.</p>
<div class="take"><strong>Unsere Einschätzung:</strong> Für Branchen mit strengen Werberegeln, etwa Gesundheit, Finanzen oder Recht, würden wir die Funktion abschalten. Eine automatisch umformulierte Aussage kann dort schnell zum Problem werden. Alle anderen sollten vor allem die Ziel-URLs prüfen und kontrollieren, ob ihre Tracking-Parameter noch ankommen.</div>
<p class="src">Quelle: <a href="https://help.openai.com/en/articles/20001614-creative-enhancements-for-chatgpt-ads" target="_blank" rel="noopener">OpenAI Help Center</a></p>

<h2 id="n3">Google Ads: Saisonale Anpassungen auch für Demand Gen</h2>
<p>Die Google-Hilfe führt <strong>Demand Gen</strong> jetzt bei den saisonalen Anpassungen auf. Damit sagst du Smart Bidding vorab, dass sich die Conversion-Rate für kurze Zeit stark ändern wird, zum Beispiel während eines Sales. Google empfiehlt das für Aktionen von einem bis sieben Tagen. Ab etwa 14 Tagen funktioniert es schlechter.</p>
<div class="take"><strong>Unsere Einschätzung:</strong> Nutze die Funktion nur für Aktionen, die deutlich vom Üblichen abweichen. Normale Saisonschwankungen erkennt Smart Bidding selbst. Als Grundlage taugen nur eigene Zahlen, etwa die Conversion-Rate aus dem letzten Sale.</div>
<p class="src">Quelle: <a href="https://support.google.com/google-ads/answer/10369906" target="_blank" rel="noopener">Google-Ads-Hilfe</a></p>

<h2 id="n4">Google Ads: Kundendaten ohne eigenes Hashing hochladen</h2>
<p>Seit dem 16. November müssen Kundendaten im <strong>Data Manager</strong> laut einem Bericht nicht mehr vorab gehasht werden. Google verarbeitet sie stattdessen in einer abgeschirmten Umgebung. Das betrifft den Kundenabgleich und die erweiterten Conversions.</p>
<div class="take"><strong>Unsere Einschätzung:</strong> Technisch wird es einfacher, rechtlich nicht. Du brauchst weiterhin eine Rechtsgrundlage, um Kundendaten an Google zu geben. Wenn dein Upload mit gehashten Daten läuft, würden wir ihn nicht ohne Grund umbauen. Sprich vorher mit deinem Datenschutzbeauftragten.</div>
<p class="src">Quelle: <a href="https://ppcnewsfeed.com/ppc-news/2026-10/google-ads-updates-data-manager-policy-hashed-customer-data/" target="_blank" rel="noopener">PPC News Feed</a></p>

<h2 id="n5">Merchant Center: Passkey für wichtige Änderungen nötig</h2>
<p>Seit dem 29. Oktober verlangt das Google Merchant Center laut einem Bericht für bestimmte Aktionen einen <strong>Passkey</strong>, zum Beispiel wenn du Nutzer hinzufügst oder Berechtigungen vergibst. An der normalen Anmeldung ändert sich nichts.</p>
<div class="take"><strong>Unsere Einschätzung:</strong> Richte den Passkey ein, bevor du ihn brauchst. Achte darauf, dass mindestens zwei Personen in deinem Unternehmen Admin-Zugriff haben. Sonst steht ihr still, wenn jemand im Urlaub ist oder das Unternehmen verlässt.</div>
<p class="src">Quelle: <a href="https://ppcnewsfeed.com/ppc-news/2026-10/passkey-requirement-enforced-google-merchant-center/" target="_blank" rel="noopener">PPC News Feed</a></p>

<h2 id="n6">Google Shopping: Universal Cart startet in den USA</h2>
<p>Mit dem <strong>Universal Cart</strong> sammeln Nutzer in der Google-Suche und in der Gemini-App Produkte aus mehreren Shops in einem Warenkorb. Sie bekommen Hinweise zu Preisen und Verfügbarkeit und bezahlen mit Google Pay oder direkt beim Händler. Verkäufer bleibt der jeweilige Händler. Der Start gilt für die USA, andere Länder nennt Google nicht.</p>
<div class="take"><strong>Unsere Einschätzung:</strong> In Deutschland musst du dafür noch nichts tun. Die Richtung ist aber klar: Der Einkauf rückt näher an die Suche, und gute Produktdaten werden wichtiger. Preise, Verfügbarkeit und Produkttitel im Merchant Center zu pflegen lohnt sich deshalb schon heute.</div>
<p class="src">Quelle: <a href="https://blog.google/products-and-platforms/products/shopping/universal-cart-launch/" target="_blank" rel="noopener">Google Blog</a></p>
</div>
<p>Diese Ausgabe haben wir im Dezember 2026 nachträglich für das Archiv zusammengestellt. Wenn du wissen willst, was eine der Änderungen für dein Konto bedeutet, <a href="/kontakt/">schreib uns kurz</a>.</p>''', 'christoph',
  ['Performance Max kann Videos und Bilder selbst aus deinen Kanälen übernehmen. Beide Schalter prüfen.',
   'ChatGPT Ads passt Texte, Bilder und Ziel-URLs seit dem 30. Oktober automatisch an. Du kannst das abschalten.',
   'Saisonale Anpassungen gibt es jetzt auch für Demand Gen, am besten für Aktionen von einem bis sieben Tagen.',
   'Im Merchant Center brauchst du für Nutzer und Berechtigungen einen Passkey.'],
  []),
 'google-ads-coaching-finden': ('''<p class="lead">Ich gebe seit Jahren Google Ads Coachings. Am Anfang fragen fast alle dasselbe: Lohnt sich ein Coaching überhaupt, oder reicht ein Onlinekurs? Und woran erkenne ich, ob ein Coach etwas taugt? Hier ist meine ehrliche Sicht. Dass ich selbst Coach bin, solltest du beim Lesen im Hinterkopf behalten.</p>
<nav class="toc" aria-label="Inhalt"><strong>Inhalt</strong><ol><li><a href="#s1">Coaching, Kurs oder Agentur?</a></li><li><a href="#s2">Fünf Merkmale eines guten Coachings</a></li><li><a href="#s3">Warnsignale</a></li><li><a href="#s4">Welche Formate es gibt</a></li><li><a href="#s5">Was ein Coaching kostet</a></li><li><a href="#s6">Fragen fürs Erstgespräch</a></li><li><a href="#s7">So läuft das Coaching bei uns</a></li></ol></nav>
<h2 id="s1">Coaching, Kurs oder Agentur?</h2>
<p>Ein <strong>Onlinekurs</strong> erklärt dir, wie Google Ads grundsätzlich funktioniert. Das ist günstig und für den Überblick gut. Was ein Kurs nicht kann: in dein Konto schauen und dir sagen, warum gerade deine Kampagne Geld verbrennt.</p>
<p>Eine <strong>Agentur</strong> übernimmt die Arbeit für dich. Du sparst Zeit, gibst aber auch das Wissen aus der Hand.</p>
<p>Ein <strong>Coaching</strong> liegt dazwischen. Du arbeitest selbst, aber mit jemandem an der Seite, der dein Konto kennt und dir zeigt, worauf es ankommt. Am Ende kannst du deine Kampagnen eigenständig führen. Das passt, wenn du Zeit investieren willst und Google Ads langfristig im eigenen Haus haben möchtest.</p>
<h2 id="s2">Fünf Merkmale eines guten Google Ads Coachings</h2>
<ol><li><strong>Es findet in deinem eigenen Konto statt.</strong> Beispielkonten sind für den Einstieg in Ordnung. Gelernt wird aber dort, wo dein Geld ausgegeben wird.</li>
<li><strong>Der Coach arbeitet selbst laufend in Konten.</strong> Google ändert ständig etwas. Wer nur noch schult und selbst keine Kampagnen mehr betreut, erklärt schnell den Stand von vor zwei Jahren.</li>
<li><strong>Tracking kommt früh dran.</strong> Ohne saubere Conversion-Messung lässt sich keine Kampagne bewerten. Ein gutes Coaching klärt das, bevor es um Gebote und Anzeigentexte geht.</li>
<li><strong>Es gibt ehrliche Erwartungen.</strong> Ein guter Coach sagt dir, welches Budget realistisch ist und wie lange es dauert, bis du belastbare Zahlen hast. Er verspricht dir keine Ergebnisse.</li>
<li><strong>Du bekommst etwas mit nach Hause.</strong> Notizen, Vorlagen, eine Checkliste für die nächsten Wochen und die Möglichkeit, zwischendurch eine Frage zu stellen.</li></ol>
<h2 id="s3">Warnsignale</h2>
<ul><li>Garantien auf Platz eins, auf eine bestimmte Zahl an Anfragen oder einen festen ROAS. Das kann niemand seriös versprechen.</li>
<li>Viel Theorie, viele Folien, kaum Zeit in deinem Konto.</li>
<li>Kein Wort zu Performance Max, automatischen Geboten oder den KI-Übersichten in der Google-Suche. Dann sind die Inhalte vermutlich veraltet.</li>
<li>Druck, sofort ein teures Paket zu buchen, ohne dass vorher jemand deine Situation kennt.</li>
<li>Der Coach übernimmt einfach Googles Empfehlungen im Konto. Die sind nicht immer in deinem Interesse, etwa wenn sie vor allem höhere Budgets vorschlagen.</li></ul>
<h2 id="s4">Welche Formate es gibt</h2>
<p><strong>Einzelcoaching</strong> passt, wenn du konkrete Fragen hast oder dein eigenes Konto aufbauen willst. Die Termine richten sich nach deinem Stand. Bei uns dauert eine Einheit 60 bis 120 Minuten, länger bringt erfahrungsgemäß wenig.</p>
<p><strong>Gruppencoaching oder Workshop</strong> eignet sich für Teams, die alle auf denselben Stand kommen sollen, zum Beispiel in einem Unternehmen oder einer Agentur.</p>
<p><strong>Ein festes Programm</strong> über mehrere Wochen gibt dir Struktur: einen Fahrplan, feste Termine und Begleitung bei der Umsetzung. Das passt, wenn du dir sonst keine Zeit freischaufelst. Bei uns ist das der Adshelden Club mit zwölf Wochen.</p>
<h2 id="s5">Was ein Google Ads Coaching kostet</h2>
<p>Feste Marktpreise gibt es nicht. Einzelcoachings werden meist nach Stunden abgerechnet, Programme als Paket. Wie viel du ausgibst, hängt vom Format, vom Umfang und von der Erfahrung des Coaches ab.</p>
<p>Vergleich nicht nur den Stundenpreis. Die bessere Frage ist: Was kann ich danach selbst? Und was kostet es mich, wenn ich weiter auf zu breite Suchbegriffe bezahle oder Conversions falsch messe? Wer dazu im Erstgespräch keine Einschätzung bekommt, sollte nachfragen.</p>
<div class="callout"><p><strong>Zur Orientierung:</strong> Bis Teilnehmer bei uns eine eigene Suchkampagne sicher aufsetzen können, vergehen je nach Vorwissen etwa fünf bis sieben Stunden Einzelcoaching.</p></div>
<h2 id="s6">Fragen fürs Erstgespräch</h2>
<ol><li>Arbeiten wir in meinem eigenen Konto?</li><li>Betreust du selbst aktuell Google-Ads-Konten?</li><li>Wie gehen wir mit dem Tracking um?</li><li>Welches Werbebudget hältst du für mein Ziel für realistisch?</li><li>Wie erreiche ich dich zwischen den Terminen?</li><li>Was kann ich nach dem Coaching selbst, und was nicht?</li></ol>
<h2 id="s7">So läuft das Coaching bei uns</h2>
<p>Ich war selbst bei Google und habe dort Unternehmen und Agenturen bei ihren Kampagnen betreut. Seit über sieben Jahren betreue ich mit Virtuelle Helden Google-Ads-Konten und coache Unternehmen, Selbstständige und Agenturen. Wir arbeiten immer im eigenen Konto, remote per Video, einzeln, in der Gruppe oder im Adshelden Club. Zwischen den Terminen bin ich per E-Mail erreichbar. Mehr dazu auf der Seite <a href="/google-ads-coaching/">Google Ads Coaching</a>.</p>''', 'christoph',
  ['Ein Coaching lohnt sich, wenn du Google Ads selbst führen willst und Zeit dafür einplanst.', 'Gutes Coaching findet im eigenen Konto statt, kümmert sich früh ums Tracking und verspricht keine Ergebnisse.', 'Warnsignale sind Garantien, reine Theorie und veraltete Inhalte ohne Performance Max und KI-Übersichten.', 'Bis zur ersten eigenen Suchkampagne brauchen unsere Teilnehmer meist fünf bis sieben Stunden Einzelcoaching.'],
  [('Wie lange dauert es, Google Ads zu lernen?', '<p>Für die Grundlagen und eine erste eigene Suchkampagne brauchen unsere Teilnehmer je nach Vorwissen etwa fünf bis sieben Stunden Einzelcoaching. Sicher wird man durch die Arbeit im eigenen Konto über einige Wochen.</p>'),
   ('Brauche ich für ein Google Ads Coaching Vorwissen?', '<p>Nein. Wir starten dort, wo du stehst. Einsteiger beginnen mit Struktur, Keywords und Tracking, Fortgeschrittene mit konkreten Fragen zum eigenen Konto.</p>'),
   ('Findet das Coaching online statt?', '<p>Ja, das Einzelcoaching und der Adshelden Club laufen remote per Video. Workshops für Teams sind nach Absprache auch vor Ort möglich.</p>')]),

 'in-chatgpt-sichtbar-werden': ('''<p class="lead">Wenn jemand ChatGPT fragt, welcher Anbieter für ein Thema der richtige ist, möchte natürlich jedes Unternehmen in der Antwort vorkommen. Unter dem Stichwort KI-Sichtbarkeit werden dafür gerade sehr unterschiedliche Dinge angeboten. Ich sortiere das hier einmal, auch wenn wir selbst nur einen Teil davon machen.</p>
<nav class="toc" aria-label="Inhalt"><strong>Inhalt</strong><ol><li><a href="#s1">Zwei Wege</a></li><li><a href="#s2">Organisch genannt werden</a></li><li><a href="#s3">Mit Anzeigen sichtbar sein</a></li><li><a href="#s4">Was du zuerst angehen solltest</a></li><li><a href="#s5">Was wir machen und was nicht</a></li></ol></nav>
<h2 id="s1">Zwei Wege, die oft vermischt werden</h2>
<p><strong>Organisch:</strong> Die KI nennt dich in ihrer Antwort von sich aus. Dafür kann man nicht bezahlen. Man kann nur die Voraussetzungen verbessern. Dafür hat sich der Begriff GEO durchgesetzt, Generative Engine Optimization.</p>
<p><strong>Bezahlt:</strong> Deine Anzeige erscheint gekennzeichnet unter oder neben der Antwort. Das ist planbar, messbar und kostet Werbebudget. Wir nennen das KI-Ads.</p>
<h2 id="s2">Organisch genannt werden: was hilft</h2>
<p>KI-Assistenten wie ChatGPT greifen für aktuelle Fragen auf die Websuche zurück und fassen zusammen, was sie dort finden. Ob du genannt wirst, hängt deshalb stark davon ab, was über dich im Netz steht und wie klar es formuliert ist. Hilfreich sind vor allem:</p>
<ul><li><strong>Klare Angaben auf der eigenen Website:</strong> Wer ihr seid, was ihr anbietet, für wen und wo. In ganzen Sätzen, nicht nur als Schlagworte.</li>
<li><strong>Inhalte, die konkrete Fragen beantworten:</strong> Preise, Abläufe, Unterschiede, Entscheidungshilfen. Genau solche Fragen stellen Menschen im Chat.</li>
<li><strong>Erwähnungen in unabhängigen Quellen:</strong> Fachartikel, Branchenverzeichnisse, Bewertungsportale, Interviews, Podcasts. Was nur auf deiner eigenen Seite steht, wirkt weniger glaubwürdig.</li>
<li><strong>Technische Zugänglichkeit:</strong> Wenn deine Website die Crawler der KI-Anbieter aussperrt, kann die KI deine Inhalte schlechter finden.</li>
<li><strong>Aktualität:</strong> Veraltete Angaben werden eher übergangen oder falsch wiedergegeben.</li></ul>
<p>Ehrlich gesagt: Niemand kann garantieren, dass ChatGPT dich nennt. Die Antworten ändern sich je nach Frage, Formulierung und Zeitpunkt. Wer dir eine feste Platzierung in KI-Antworten verspricht, verspricht etwas, das er nicht in der Hand hat.</p>
<h2 id="s3">Mit Anzeigen sichtbar sein</h2>
<p>Stand Dezember 2026 gibt es in Deutschland zwei Wege, gegen Bezahlung im Umfeld von KI-Antworten aufzutauchen:</p>
<ul><li><strong>ChatGPT:</strong> Seit dem 24. August 2026 zeigt ChatGPT auch in Deutschland Anzeigen unter der Antwort, für Nutzer der kostenlosen Version und des Go-Tarifs. Gebucht wird über den Ads Manager von OpenAI. Mehr dazu in unserem Beitrag <a href="/news/werbung-in-chatgpt/">Werbung in ChatGPT</a>.</li>
<li><strong>Google:</strong> Deine Google-Ads-Anzeigen können über und unter den KI-Übersichten erscheinen. Anzeigen direkt in der Übersicht und im AI Mode gibt es bisher nur in anderen Ländern.</li></ul>
<p>Die Anzeige beeinflusst laut OpenAI nicht, was ChatGPT antwortet. Du kaufst also keinen Platz in der Empfehlung, sondern eine gekennzeichnete Anzeige daneben.</p>
<h2 id="s4">Was du zuerst angehen solltest</h2>
<p><strong>Organische Sichtbarkeit</strong> ist langfristig und schwer zu messen, dafür zahlst du nicht pro Klick. <strong>KI-Ads</strong> wirken ab dem ersten Tag und sind genau messbar, laufen aber nur, solange Budget da ist.</p>
<p>Für die meisten Unternehmen ist beides sinnvoll. Die Grundlage ist dieselbe: eine Website, die klar sagt, was du anbietest. Wenn du schnell wissen willst, ob deine Zielgruppe in ChatGPT überhaupt nach deinem Thema fragt, ist ein kleiner Anzeigentest der schnellere Weg zur Antwort.</p>
<h2 id="s5">Was wir machen und was nicht</h2>
<p>Wir sind auf bezahlte Werbung spezialisiert: Google Ads, OpenAI Ads, Microsoft Ads. Organische Optimierung für KI-Antworten (GEO) und klassisches SEO bieten wir nicht an. Dafür gibt es eigene Fachleute. Wie wir KI-Ads aufsetzen, steht auf der Seite <a href="/ki-ads/">KI-Ads</a>.</p>''', 'christoph',
  ['Es gibt zwei Wege: in der KI-Antwort genannt werden (organisch, GEO) oder eine Anzeige daneben schalten (bezahlt, KI-Ads).', 'Für die Nennung in der Antwort kann man nicht bezahlen. Helfen klare Angaben, gute Inhalte und Erwähnungen in unabhängigen Quellen.', 'Bezahlt geht es in Deutschland in ChatGPT (seit August 2026) und rund um Googles KI-Übersichten.', 'Eine feste Platzierung in KI-Antworten kann niemand garantieren.'],
  [('Kann man dafür bezahlen, in der ChatGPT-Antwort genannt zu werden?', '<p>Nein. Anzeigen erscheinen getrennt und gekennzeichnet unter der Antwort. Laut OpenAI haben sie keinen Einfluss darauf, was ChatGPT antwortet.</p>'),
   ('Was ist GEO?', '<p>GEO steht für Generative Engine Optimization: Maßnahmen, damit KI-Assistenten ein Unternehmen in ihren Antworten von sich aus erwähnen. Das läuft über Inhalte, Website und Erwähnungen im Netz. GEO bieten wir nicht an, wir machen bezahlte Werbung.</p>'),
   ('Wie schnell wirken KI-Ads?', '<p>Anzeigen sind ab dem Kampagnenstart sichtbar. Belastbare Aussagen, ob sich der Kanal für dich lohnt, gibt es meist nach einigen Wochen, je nach Budget und Nachfrage.</p>')]),

 'google-ads-agentur-oder-selbst-machen': ('''<p class="lead">Es gibt drei Wege zu Google-Ads-Kampagnen, die sich rechnen: selbst machen, mit Coaching selbst machen oder an eine Agentur abgeben. Wir bieten die letzten beiden an. Trotzdem raten wir nicht jedem zu einer Agentur. Hier ist, wie wir die Entscheidung einschätzen.</p>
<nav class="toc" aria-label="Inhalt"><strong>Inhalt</strong><ol><li><a href="#s1">Selbst machen</a></li><li><a href="#s2">Mit Coaching selbst machen</a></li><li><a href="#s3">Eine Agentur beauftragen</a></li><li><a href="#s4">Woran du eine gute Agentur erkennst</a></li><li><a href="#s5">Die Kombination</a></li><li><a href="#s6">Kurze Entscheidungshilfe</a></li></ol></nav>
<h2 id="s1">Selbst machen</h2>
<p>Google Ads ist so gebaut, dass jeder in wenigen Minuten eine Kampagne starten kann. Genau das ist das Risiko. Die Standardeinstellungen sind auf Reichweite ausgelegt, nicht auf dein Budget. Typische Folgen: Anzeigen laufen auf zu breite Suchbegriffe, Conversions werden falsch oder gar nicht gemessen, und das Budget geht in Platzierungen, die du nie bewusst gewählt hast.</p>
<p>Selbst machen passt, wenn dein Budget klein ist, du Lust auf das Thema hast und dir regelmäßig Zeit dafür nimmst. Rechne mit einer Lernphase, in der auch Geld für Fehler draufgeht.</p>
<h2 id="s2">Mit Coaching selbst machen</h2>
<p>Du führst dein Konto selbst, aber jemand mit Erfahrung schaut mit drauf. Du lernst an deinen eigenen Kampagnen, und typische Fehler fallen früh auf. Das Wissen bleibt bei dir, auch wenn du später einmal eine Agentur beauftragst.</p>
<p>Ein Coaching passt, wenn Google Ads langfristig im eigenen Haus laufen soll, zum Beispiel bei Selbstständigen, kleinen Unternehmen oder Marketing-Teams, die den Kanal selbst verantworten. Plane neben den Terminen ein paar Stunden pro Woche für die Umsetzung ein. Was ein gutes Coaching ausmacht, steht in unserem Beitrag <a href="/news/google-ads-coaching-finden/">Google Ads Coaching: So findest du den passenden Coach</a>.</p>
<h2 id="s3">Eine Agentur beauftragen</h2>
<p>Die Agentur übernimmt Aufbau, Optimierung und Reporting. Du sparst Zeit und profitierst von Erfahrung aus vielen Konten. Dafür zahlst du neben dem Werbebudget eine Gebühr.</p>
<p>Eine Agentur lohnt sich vor allem, wenn dein Werbebudget so groß ist, dass kleine Verbesserungen spürbar Geld sparen, wenn du mehrere Kanäle nutzt oder wenn im Team schlicht niemand die Zeit hat, sich wöchentlich um die Kampagnen zu kümmern.</p>
<h2 id="s4">Woran du eine gute Google Ads Agentur erkennst</h2>
<ul><li><strong>Das Konto läuft auf dich.</strong> Die Agentur bekommt Zugriff, aber die Daten und die Historie gehören dir.</li>
<li><strong>Du weißt, wer in deinem Konto arbeitet.</strong> Nicht nur, wer dir das Angebot verkauft hat.</li>
<li><strong>Tracking kommt zuerst.</strong> Eine gute Agentur prüft die Conversion-Messung, bevor sie optimiert.</li>
<li><strong>Das Reporting ist verständlich.</strong> Du siehst, was eine Anfrage oder ein Verkauf kostet, nicht nur Klicks und Impressionen.</li>
<li><strong>Keine Garantien.</strong> Seriöse Agenturen versprechen keine festen Ergebnisse, sondern erklären, wovon sie abhängen.</li>
<li><strong>Die Vertragslaufzeit ist begründet.</strong> Eine Mindestlaufzeit kann sinnvoll sein, weil Kampagnen Zeit brauchen. Sie sollte aber erklärt werden.</li>
<li><strong>Google Partner ist ein Hinweis, kein Beweis.</strong> Der Status zeigt, dass eine Agentur Googles Anforderungen an Zertifizierungen, Werbeausgaben und Kontoqualität erfüllt. Über die Zusammenarbeit sagt er wenig.</li></ul>
<h2 id="s5">Die Kombination</h2>
<p>Ein Weg, der oft gut funktioniert: Die Agentur baut das Konto einmal sauber auf, inklusive Tracking. Danach übernimmst du mit Coaching selbst. So startest du mit einer guten Grundlage und gibst trotzdem nicht dauerhaft eine Agenturgebühr aus.</p>
<h2 id="s6">Kurze Entscheidungshilfe</h2>
<ol><li><strong>Wenig Budget, viel Zeit, Lust aufs Thema:</strong> selbst machen, am besten mit einem Coaching für den Start.</li>
<li><strong>Google Ads soll im Haus bleiben:</strong> Coaching oder ein Programm wie der Adshelden Club.</li>
<li><strong>Höheres Budget, wenig Zeit, mehrere Kanäle:</strong> Agentur.</li>
<li><strong>Unsicher:</strong> Lass dein Konto prüfen und entscheide danach. Bei uns ist der Account-Check im Erstgespräch kostenlos.</li></ol>''', 'christoph',
  ['Selbst machen geht, kostet aber Lernzeit und meist etwas Budget für Fehler.', 'Ein Coaching passt, wenn Google Ads langfristig im eigenen Haus laufen soll.', 'Eine Agentur lohnt sich bei höherem Budget, mehreren Kanälen oder fehlender Zeit.', 'Eine gute Agentur lässt das Konto auf dich laufen, beginnt beim Tracking und gibt keine Garantien.'],
  [('Ab welchem Budget lohnt sich eine Google Ads Agentur?', '<p>Eine feste Grenze gibt es nicht. Entscheidend ist, ob die Agenturgebühr in einem sinnvollen Verhältnis zum Werbebudget und zu dem steht, was eine Anfrage oder ein Verkauf für dich wert ist. Das schätzen wir im Erstgespräch gemeinsam ab. Wir selbst arbeiten ab 5.000 € Werbebudget pro Monat, die Preise stehen auf der Seite <a href="/google-ads-agentur/#preise">Google Ads</a>.</p>'),
   ('Was bedeutet es, wenn eine Agentur Google Partner ist?', '<p>Google Partner erfüllen Anforderungen von Google an Zertifizierungen, Werbeausgaben und die Qualität der betreuten Konten. Der Status ist ein Qualitätshinweis, ersetzt aber nicht den Blick darauf, wie die Agentur arbeitet.</p>'),
   ('Kann ich nach einer Agentur-Betreuung selbst weitermachen?', '<p>Ja. Viele Kunden lassen ihr Konto erst aufbauen und übernehmen danach mit einem Coaching selbst. Wichtig ist, dass das Konto auf dich läuft und du verstehst, warum es so aufgebaut ist.</p>')]),

 'werbung-in-ki-antworten': ('''<p class="lead">Fast jede Woche lese ich eine neue Schlagzeile zu Werbung in KI-Assistenten. Manche stimmen, manche sind schon wieder überholt, und einige beziehen sich nur auf die USA. Hier ist der Stand für Deutschland, so wie wir ihn Mitte Dezember 2026 sehen.</p>
<nav class="toc" aria-label="Inhalt"><strong>Inhalt</strong><ol><li><a href="#s1">ChatGPT: buchbar</a></li><li><a href="#s2">Google: KI-Übersichten und AI Mode</a></li><li><a href="#s3">Gemini: noch keine Werbung</a></li><li><a href="#s4">Microsoft: Copilot</a></li><li><a href="#s5">Was wir dir raten</a></li></ol></nav>
<h2 id="s1">ChatGPT: in Deutschland buchbar</h2>
<p>Seit dem 24. August 2026 zeigt ChatGPT auch hierzulande Anzeigen, als Teil des Starts in 31 europäischen Märkten. Sie stehen gekennzeichnet unter der Antwort und erscheinen nur bei erwachsenen Nutzern der kostenlosen Version und des Go-Tarifs. Wer Plus, Pro oder einen Business-Tarif nutzt, sieht keine Werbung.</p>
<p>Gebucht wird über den Ads Manager von OpenAI. Auch Unternehmen mit Sitz in Deutschland können dort selbst ein Konto eröffnen, ohne Umweg über eine Agentur oder einen Vertriebskontakt.</p>
<p>Wichtig für Europa: Personalisierte Werbung ist hier zunächst ausgeschaltet. Ausgespielt wird nach dem Thema des Gesprächs, nach Standort und Sprache. Für dich heißt das, dass die Auswahl der Themen ähnlich wichtig ist wie die Auswahl von Keywords in der Google-Suche.</p>
<h2 id="s2">Google: Anzeigen rund um die KI-Übersichten</h2>
<p>Die KI-Übersichten (AI Overviews) erscheinen in Deutschland inzwischen bei sehr vielen Suchanfragen. Deine normalen Such-, Shopping- und Performance-Max-Anzeigen können darüber und darunter erscheinen. Eine eigene Kampagne brauchst du dafür nicht.</p>
<p>Anzeigen direkt <em>in</em> der Übersicht und im AI Mode, dem Chat-Modus der Google-Suche, gibt es bisher nur auf Englisch in ausgewählten Ländern. Ende Oktober hat Google das auf weitere Länder wie Kanada, Australien und Indien ausgeweitet. Deutschland war nicht dabei, und einen Termin hat Google bisher nicht genannt. Einzelne Berichte über einen Start in Deutschland konnte ich mit keiner offiziellen Quelle bestätigen.</p>
<div class="callout"><p><strong>Was du jetzt schon tun kannst:</strong> Prüf, ob deine Kampagnen auch längere, als Frage formulierte Suchanfragen abdecken. Genau die lösen häufig eine KI-Übersicht aus. Broad Match mit sauberen Ausschlüssen und guten Assets ist hier meist besser aufgestellt als eine enge Keyword-Liste.</p></div>
<h2 id="s3">Gemini: noch keine Werbung</h2>
<p>In der Gemini-App gibt es derzeit keine Anzeigen. Ende 2025 hatte Google Berichte über Gemini-Werbung noch dementiert. Inzwischen klingt das anders: Google baut laut Stellenanzeigen ein eigenes Werbeteam für die Gemini-App auf und hat im Herbst 2026 erklärt, Werbung werde auch in KI-Produkte kommen. Ein Termin, Formate oder Preise sind nicht bekannt.</p>
<p>Falls es kommt, ist es sehr wahrscheinlich, dass du es über Google Ads buchst. Ein gut geführtes Google-Ads-Konto ist also auch hier die beste Vorbereitung.</p>
<h2 id="s4">Microsoft Copilot</h2>
<p>Hier ist die Lage weniger klar, als viele Artikel vermuten lassen. Microsoft hat 2025 angekündigt, Anzeigen in Copilot auszuspielen, laut Fachpresse auch im deutschen Markt. Neue Formate wie die sogenannten Showroom Ads laufen aber nur als Pilot mit ausgewählten Werbekunden. Eine offizielle Microsoft-Übersicht, welche Anzeigen in Deutschland tatsächlich in Copilot erscheinen, habe ich nicht gefunden.</p><p>Für die Praxis heißt das: Eine eigene Copilot-Kampagne gibt es nicht. Wer Microsoft Ads nutzt, ist automatisch für alle Platzierungen vorgesehen, die Microsoft freigibt. Wie viel davon wirklich in Copilot landet, ist offen. Wir würden das heute nicht als Argument für Microsoft Ads anführen.</p>
<h2 id="s5">Was wir dir raten</h2>
<ol><li><strong>Google Ads zuerst in Ordnung bringen.</strong> Das ist der Kanal mit dem meisten Volumen, und er wird auch bei den KI-Übersichten und vermutlich bei Gemini die Grundlage sein.</li>
<li><strong>ChatGPT gezielt testen.</strong> Mit festem Budget, festem Zeitraum und vorher festgelegtem Ziel. Nicht, weil es neu ist, sondern wenn deine Kunden dort tatsächlich Fragen zu deinem Thema stellen.</li>
<li><strong>Tracking prüfen.</strong> Neue Kanäle lassen sich nur bewerten, wenn du weißt, was eine Anfrage wert ist. Ohne saubere Messung bleibt jeder Test ein Bauchgefühl.</li></ol>
<p>Ich aktualisiere diesen Beitrag, sobald sich bei einem der Kanäle etwas ändert. Wie in ChatGPT sichtbar zu sein mit und ohne Werbung zusammenhängt, steht im Beitrag <a href="/news/in-chatgpt-sichtbar-werden/">In ChatGPT sichtbar werden</a>.</p>''', 'christoph',
  ['ChatGPT zeigt seit dem 24. August 2026 in Deutschland Anzeigen, buchbar über den Ads Manager von OpenAI.', 'Google-Ads-Anzeigen erscheinen über und unter den KI-Übersichten. Anzeigen im AI Mode gibt es in Deutschland noch nicht.', 'In der Gemini-App gibt es keine Werbung. Google bereitet sie vor, ein Termin ist nicht bekannt.', 'Anzeigen in Microsoft Copilot laufen bisher nur als Pilot.'],
  [('Wo kann ich in Deutschland in KI-Antworten werben?', '<p>Stand Dezember 2026 in ChatGPT über OpenAI Ads und rund um Googles KI-Übersichten über normale Google-Ads-Kampagnen. AI Mode und Gemini sind in Deutschland noch nicht für Werbung geöffnet.</p>'),
   ('Brauche ich eine eigene Kampagne für die KI-Übersichten?', '<p>Nein. Such-, Shopping- und Performance-Max-Kampagnen können automatisch über und unter den KI-Übersichten erscheinen.</p>')]),

 'werbung-in-chatgpt': ('''<p class="lead">Seit Ende August 2026 laufen in ChatGPT auch in Deutschland Anzeigen. Die Frage, die ich seitdem am häufigsten höre: „Sollten wir da jetzt rein?“ Meine Antwort ist meistens: Vielleicht. Aber erst, wenn ein paar Dinge geklärt sind.</p>
<nav class="toc" aria-label="Inhalt"><strong>Inhalt</strong><ol><li><a href="#s1">Wo die Anzeigen erscheinen</a></li><li><a href="#s2">Wer sie sieht</a></li><li><a href="#s3">Formate, Buchung und Kosten</a></li><li><a href="#s4">Für wen sich ein Test lohnt</a></li><li><a href="#s5">Fünf Fragen vor dem Start</a></li><li><a href="#s6">So sieht ein sinnvoller Test aus</a></li></ol></nav>
<h2 id="s1">Wo die Anzeigen erscheinen</h2>
<p>Die Anzeigen stehen unter der Antwort, klar als Werbung gekennzeichnet. Sie erscheinen, wenn das Gespräch zu deinem Angebot passt. Laut OpenAI hat die Werbung keinen Einfluss darauf, was ChatGPT antwortet. Du kaufst also keinen Platz in der Antwort, sondern eine Anzeige neben einem Gespräch, in dem es gerade um dein Thema geht.</p>
<p>Das ist ein anderer Moment als in der Google-Suche. Wer bei Google sucht, will oft sofort klicken. Wer in ChatGPT fragt, hat meistens gerade eine ausführliche Antwort gelesen und ist schon einen Schritt weiter. Deine Anzeige muss genau dort ansetzen.</p>
<h2 id="s2">Wer sie sieht</h2>
<p>Erwachsene Nutzer der kostenlosen Version und des Go-Tarifs. Plus, Pro und die Business-Tarife bleiben werbefrei. In der EU und der Schweiz wird zunächst nicht personalisiert. Ausgespielt wird nach Gesprächsthema, Standort und Sprache, nicht nach Chatverlauf oder gespeicherten Erinnerungen.</p>
<h2 id="s3">Formate, Buchung und Kosten</h2>
<p>Es gibt Anzeigen mit Titel, Text und Bild, eine Variante mit mehreren Bildern und Produktanzeigen, die aus einem Produktfeed gespeist werden. Wer seinen Feed schon für Google Shopping pflegt, hat hier einen Vorsprung.</p>
<p>Gebucht wird im Ads Manager von OpenAI, auch als Selbstbuchung. Veröffentlichte Klickpreise für Deutschland gibt es bisher nicht. Ein Test scheitert selten am Einstiegspreis, sondern eher daran, dass nach drei Wochen zu wenige Daten da sind, um etwas zu entscheiden. Plane das Budget deshalb vom Ziel her: Wie viele Klicks oder Anfragen brauchst du, um eine Aussage treffen zu können?</p>
<h2 id="s4">Für wen sich ein Test lohnt</h2>
<ul><li><strong>Erklärungsbedürftige Angebote:</strong> Weiterbildung, Software, Beratung, Reisen. Themen, zu denen Menschen ausführlich nachfragen, bevor sie sich entscheiden.</li>
<li><strong>Onlineshops mit gepflegtem Produktfeed:</strong> Produktanzeigen passen gut zu Kaufberatungs-Fragen.</li>
<li><strong>Unternehmen mit funktionierenden Suchkampagnen:</strong> Wer aus Google Ads weiß, was eine Anfrage wert sein darf, kann einen ChatGPT-Test sauber bewerten.</li></ul>
<p>Weniger geeignet ist der Kanal, wenn du ein sehr lokales Angebot hast, das kaum jemand im Chat recherchiert, oder in Branchen mit besonderen Einschränkungen wie Gesundheit, Finanzen oder Recht. Das sollte man vorher prüfen.</p>
<h2 id="s5">Fünf Fragen vor dem Start</h2>
<ol><li>Stellen meine Kunden überhaupt Fragen zu meinem Thema in ChatGPT?</li><li>Ist meine Branche von Einschränkungen betroffen?</li><li>Messe ich Conversions sauber, auch mit Cookie-Einwilligung?</li><li>Passt meine Landingpage zu jemandem, der gerade eine ausführliche Antwort gelesen hat?</li><li>Welches Ergebnis muss der Test bringen, damit ich weitermache?</li></ol>
<p>Wenn du die fünf Fragen beantworten kannst, ist ein Test eine gute Idee. Wenn nicht, fang bei der Frage an, bei der du hängst.</p>
<h2 id="s6">So sieht ein sinnvoller Test aus</h2>
<p>Wir starten in der Regel mit wenigen, klar abgegrenzten Themen, zu denen deine Kunden typischerweise Fragen stellen. Dazu kommen zwei bis drei Anzeigenvarianten und eine Landingpage, die an das Gespräch anknüpft, statt nur die Startseite zu verlinken. Laufzeit und Budget legen wir vorher fest, ebenso das Kriterium, an dem wir am Ende entscheiden: ausbauen, anpassen oder lassen.</p>
<div class="callout"><p><strong>Stand Dezember 2026.</strong> Der Kanal ändert sich gerade schnell. Ich passe den Beitrag an, sobald es Neuigkeiten gibt.</p></div>''', 'christoph',
  ['ChatGPT zeigt seit dem 24. August 2026 in Deutschland Anzeigen, gekennzeichnet unter der Antwort.', 'Anzeigen sehen nur Nutzer der kostenlosen Version und des Go-Tarifs. In Europa wird zunächst nicht personalisiert.', 'Gebucht wird über den Ads Manager von OpenAI, auch ohne Agentur.', 'Ein Test lohnt sich vor allem für erklärungsbedürftige Angebote, Shops mit Produktfeed und Unternehmen mit funktionierenden Suchkampagnen.'],
  [('Seit wann gibt es Werbung in ChatGPT in Deutschland?', '<p>Seit dem 24. August 2026. Deutschland war Teil des Starts in 31 europäischen Märkten.</p>'),
   ('Was kostet Werbung in ChatGPT?', '<p>Veröffentlichte Klickpreise für Deutschland gibt es bisher nicht. Das Budget für einen Test planen wir so, dass nach einigen Wochen genug Daten für eine Entscheidung vorliegen.</p>'),
   ('Beeinflusst die Anzeige die Antwort von ChatGPT?', '<p>Laut OpenAI nicht. Anzeigen stehen getrennt und gekennzeichnet unter der Antwort.</p>')]),

 'performance-marketing-und-ki': ('''<p class="lead">In Gesprächen mit Kunden fällt gerade oft der Satz „Mit KI ist ja jetzt alles anders.“ Manches stimmt. Aber vieles, worauf es bei bezahlter Werbung ankommt, ist genau so geblieben, wie es vor zehn Jahren war.</p>
<nav class="toc" aria-label="Inhalt"><strong>Inhalt</strong><ol><li><a href="#s1">Was sich wirklich geändert hat</a></li><li><a href="#s2">Was gleich geblieben ist</a></li><li><a href="#s3">Was das für kleinere Budgets heißt</a></li><li><a href="#s4">Wo du jetzt genauer hinschauen solltest</a></li></ol></nav>
<h2 id="s1">Was sich wirklich geändert hat</h2>
<p><strong>Die Plattformen entscheiden mehr selbst.</strong> Gebote, Zielgruppen und sogar Anzeigentexte werden in Google Ads und Microsoft Ads zunehmend automatisch gesteuert. Performance Max ist das deutlichste Beispiel: Du gibst Ziele, Budget und Material vor, Google verteilt den Rest.</p>
<p><strong>Die Suchergebnisseite sieht anders aus.</strong> Über vielen Ergebnissen steht heute eine KI-Übersicht. Anzeigen erscheinen darüber und darunter. Das verändert, wie viel Aufmerksamkeit eine Anzeige bekommt und welche Suchanfragen überhaupt noch zum Klick führen.</p>
<p><strong>Es gibt neue Orte für Werbung.</strong> ChatGPT zeigt Anzeigen, und Google testet Anzeigen im AI Mode. Die Frage ist nicht mehr nur „Wo wird gesucht?“, sondern auch „Wo wird gefragt?“.</p>
<h2 id="s2">Was gleich geblieben ist</h2>
<p><strong>Tracking entscheidet.</strong> Automatische Gebote sind nur so gut wie die Signale, die sie bekommen. Wenn deine Conversion-Messung unvollständig ist oder Newsletter-Anmeldungen genauso zählen wie echte Anfragen, optimiert die KI zielsicher auf das Falsche.</p>
<p><strong>Das Angebot muss passen.</strong> Keine Automatisierung rettet eine Landingpage, die nicht sagt, was du anbietest und warum man dir vertrauen sollte.</p>
<p><strong>Jemand muss Entscheidungen treffen.</strong> Welches Budget ist sinnvoll? Welche Kampagne lohnt sich nicht mehr? Ist ein neuer Kanal einen Test wert? Das nimmt dir keine Plattform ab, auch wenn sie es gerne so darstellt.</p>
<h2 id="s3">Was das für kleinere Budgets heißt</h2>
<p>Automatische Gebotsstrategien brauchen Daten, um zu lernen. Bei kleinen Budgets kommen oft nur wenige Conversions pro Monat zusammen. Dann lernt das System langsam oder zieht falsche Schlüsse. In solchen Konten hilft es, die Struktur bewusst schlank zu halten, wenige Kampagnen statt vieler kleiner, und lieber ein etwas breiteres Conversion-Ziel zu wählen, das häufiger vorkommt, etwa qualifizierte Anfragen statt nur abgeschlossener Verträge.</p>
<h2 id="s4">Wo du jetzt genauer hinschauen solltest</h2>
<ol><li><strong>Deine Conversions:</strong> Zählen nur die Aktionen, die wirklich Geschäft bringen? Werden doppelte Anfragen herausgefiltert?</li>
<li><strong>Dein Material:</strong> Automatisierte Kampagnen brauchen gute Texte, Bilder und Videos. Wer nichts liefert, bekommt von Google generierte Anzeigen, die nicht immer zur Marke passen.</li>
<li><strong>Deine Suchbegriffe:</strong> Auch bei automatischen Kampagnen lohnt der Blick in die Suchbegriffe. Dort siehst du am schnellsten, ob dein Budget an der richtigen Stelle landet.</li>
<li><strong>Deine Einwilligungen:</strong> Mit Consent Mode fehlen ohne Zustimmung Daten. Prüf, ob dein Cookie-Banner und dein Tracking sauber zusammenspielen.</li></ol>
<p>Kurz gesagt: KI macht gutes Performance Marketing schneller und schlechtes teurer. Die Grundlagen waren nie wichtiger.</p>''', 'christoph',
  ['Plattformen steuern Gebote, Zielgruppen und Anzeigen zunehmend automatisch.', 'KI-Übersichten und Werbung in ChatGPT verändern, wo Anzeigen erscheinen.', 'Gleich bleibt: Tracking, ein passendes Angebot und bewusste Entscheidungen bestimmen das Ergebnis.', 'Bei kleinen Budgets hilft eine schlanke Kontostruktur, damit die Automatik genug Daten bekommt.'],
  [('Macht KI eine Google Ads Agentur überflüssig?', '<p>Nein, aber sie verändert die Arbeit. Weniger Zeit geht in einzelne Gebote, mehr in Tracking, Material, Struktur und die Frage, welche Kanäle sich lohnen.</p>'),
   ('Sollte ich Performance Max nutzen?', '<p>Das hängt von deinem Ziel, deinem Material und deiner Conversion-Messung ab. Ohne sauberes Tracking und gute Assets raten wir eher davon ab, alles in Performance Max zu stecken.</p>')]),

 'ugc-fuer-meta-ads': ('''<p class="lead">Eine Frage bekomme ich ständig: „Wir haben ein UGC-Video machen lassen, es lief aber nicht. Funktioniert UGC bei uns einfach nicht?“ Meistens liegt es nicht am Format. Sondern daran, dass ein einzelnes Video getestet wurde.</p>
<nav class="toc" aria-label="Inhalt"><strong>Inhalt</strong><ol><li><a href="#s1">Warum ein Video selten reicht</a></li><li><a href="#s2">Drei Hook-Typen</a></li><li><a href="#s3">So baust du den Test auf</a></li><li><a href="#s4">Nicht nur für Meta</a></li><li><a href="#s5">Ein gutes Briefing</a></li></ol></nav>
<h2 id="s1">Warum ein Video selten reicht</h2>
<p>Ob eine Anzeige auf Instagram, Facebook oder YouTube funktioniert, entscheidet sich in den ersten zwei, drei Sekunden. Wenn der Einstieg nicht greift, sieht niemand den Rest, egal wie gut er ist. Und welcher Einstieg greift, weiß vorher keiner genau. Auch ich nicht.</p>
<p>Deshalb drehe ich pro Video mehrere Hooks. Der Hauptteil bleibt gleich, nur der Anfang ändert sich. So testest du mit überschaubarem Aufwand drei, vier Varianten statt einer.</p>
<h2 id="s2">Drei Hook-Typen, die ich fast immer teste</h2>
<ul><li><strong>Das Problem:</strong> Ein Satz, in dem sich die Zielgruppe wiedererkennt. „Du stehst auch jeden Morgen vor dem Kühlschrank und hast keine Idee?“</li>
<li><strong>Das Ergebnis zuerst:</strong> Das Video beginnt mit dem Vorher-Nachher oder dem fertigen Ergebnis und erklärt dann, wie es dazu kam.</li>
<li><strong>Die ehrliche Meinung:</strong> „Ich war skeptisch, aber …“. Funktioniert besonders gut bei Produkten, bei denen viele Vorbehalte haben.</li></ul>
<h2 id="s3">So baust du den Test auf</h2>
<ol><li><strong>Ein Ziel festlegen.</strong> Klicks, Käufe oder Anfragen. Nicht alles gleichzeitig.</li>
<li><strong>Varianten gleich behandeln.</strong> Gleiche Zielgruppe, gleiches Budget, gleicher Zeitraum. Sonst vergleichst du am Ende Äpfel mit Birnen.</li>
<li><strong>Genug laufen lassen.</strong> Nach zwei Tagen sieht man selten etwas Belastbares. Plane mindestens eine bis zwei Wochen ein, je nach Budget.</li>
<li><strong>Auf die richtigen Zahlen schauen.</strong> Wie viele Menschen schauen über die ersten Sekunden hinaus? Wie viele klicken? Und am Ende: Was kostet ein Kauf oder eine Anfrage?</li></ol>
<h2 id="s4">Nicht nur für Meta</h2>
<p>Dieselben Videos funktionieren auch auf YouTube, als Shorts im Hochformat oder als In-Stream-Anzeige im Querformat. In Google Ads laufen sie über Demand Gen oder Performance Max. Gerade bei Performance Max lohnt sich eigenes Videomaterial, weil Google sonst selbst Videos aus deinen Bildern baut.</p>
<h2 id="s5">Ein gutes Briefing</h2>
<p>Je klarer das Briefing, desto besser das Video. Hilfreich sind: Wer soll das Video sehen? Welches Problem löst dein Produkt? Welche Einwände hören du oder dein Vertrieb immer wieder? Auf welcher Plattform und in welchem Format läuft die Anzeige? Und was soll jemand nach dem Video tun?</p>
<div class="callout"><p><strong>Mein Tipp:</strong> Lass dir neben dem fertigen Schnitt immer das Rohmaterial geben. Daraus lassen sich später neue Varianten schneiden, ohne neu zu drehen.</p></div>''', 'olla',
  ['Ob ein Video als Anzeige funktioniert, entscheidet sich in den ersten zwei, drei Sekunden.', 'Teste mehrere Hooks pro Video statt eines einzelnen Videos.', 'Varianten mit gleicher Zielgruppe, gleichem Budget und mindestens ein bis zwei Wochen Laufzeit vergleichen.', 'Dieselben Videos funktionieren auch in YouTube Ads, Demand Gen und Performance Max.'],
  [('Wie viele UGC-Videos brauche ich für einen Test?', '<p>Für einen ersten Test empfehlen wir mehrere Varianten statt eines einzelnen Videos, zum Beispiel ein Video mit drei unterschiedlichen Hooks.</p>'),
   ('Wie lange sollte ein UGC-Test laufen?', '<p>Je nach Budget mindestens ein bis zwei Wochen. Nach zwei Tagen lässt sich selten etwas Belastbares sagen.</p>')]),

 'microsoft-ads-als-ergaenzung': ('''<p class="lead">Microsoft Ads wird oft unterschätzt. Dabei kann der zweite Suchkanal zusätzliche Anfragen bringen, wenn man ihn nicht nur als Kopie von Google Ads behandelt.</p>
<nav class="toc" aria-label="Inhalt"><strong>Inhalt</strong><ol><li><a href="#s1">Der Import ist ein Anfang</a></li><li><a href="#s2">Was anders ist als bei Google</a></li><li><a href="#s3">Woran du erkennst, ob es passt</a></li><li><a href="#s4">Und Copilot?</a></li><li><a href="#s5">Klein anfangen, sauber messen</a></li></ol></nav>
<h2 id="s1">Der Import ist ein Anfang</h2>
<p>Microsoft Ads erlaubt den Import deiner Google-Ads-Kampagnen mit wenigen Klicks. Das spart Zeit und ist ein guter Start. Aber das Suchvolumen ist kleiner, der Wettbewerb ein anderer und die Zielgruppe oft etwas älter und stärker am Arbeitsplatz unterwegs. Gebote, Budgets und Ausschlüsse solltest du nach dem Import deshalb gezielt anpassen.</p>
<p>Ein häufiger Fehler: Der Import läuft automatisch weiter und überschreibt Änderungen, die man in Microsoft Ads gemacht hat. Prüf, ob der automatische Import wirklich so eingestellt ist, wie du es willst.</p>
<h2 id="s2">Was anders ist als bei Google</h2>
<ul><li><strong>Weniger Volumen:</strong> Kampagnen sammeln langsamer Daten. Automatische Gebote brauchen deshalb länger, bis sie stabil laufen.</li>
<li><strong>Eigenes Tracking:</strong> Microsoft Ads misst mit dem UET-Tag. Der muss eingebunden und an deine Cookie-Einwilligung angebunden sein, sonst fehlen Conversions.</li>
<li><strong>Zielgruppen aus LinkedIn:</strong> Du kannst nach Branche, Unternehmen und Position ausrichten. Das gibt es in Google Ads so nicht.</li></ul>
<h2 id="s3">Woran du erkennst, ob es passt</h2>
<ul><li>Deine Google-Ads-Kampagnen laufen stabil und du suchst zusätzliche Anfragen.</li><li>Deine Kunden suchen oft am Arbeitsplatz, wo Edge und Bing auf vielen Rechnern voreingestellt sind.</li><li>Du sprichst Geschäftskunden an und willst nach Branche, Unternehmen oder Position ausrichten.</li></ul>
<h2 id="s4">Und Copilot?</h2>
<p>Microsoft hat Anzeigen in Copilot angekündigt, neue Formate laufen bisher aber nur als Pilot. Ob und wie oft deine Anzeigen in Deutschland dort erscheinen, lässt sich derzeit nicht verlässlich sagen. Den aktuellen Stand fassen wir im Beitrag <a href="/news/werbung-in-ki-antworten/">Werbung in KI-Antworten</a> zusammen. Der Grund für Microsoft Ads bleibt die Bing-Suche.</p>
<h2 id="s5">Klein anfangen, sauber messen</h2>
<p>Wir starten Microsoft Ads meistens mit den Kampagnen, die in Google Ads am besten laufen. Nach vier bis sechs Wochen sieht man, ob die Kosten pro Anfrage in einem ähnlichen Bereich liegen. Wenn ja, lohnt es sich, den Kanal auszubauen.</p>''', 'christoph',
  ['Microsoft Ads ist der zweite große Suchkanal neben Google, mit Anzeigen in Bing, Edge und MSN.', 'Der Import aus Google Ads ist ein guter Start, danach müssen Gebote, Budgets und Ausschlüsse angepasst werden.', 'Besonders interessant für B2B: Ausrichtung nach Branche, Unternehmen und Position.', 'Nach vier bis sechs Wochen zeigt sich, ob die Kosten pro Anfrage passen.'],
  [('Ist Microsoft Ads dasselbe wie Bing Ads?', '<p>Ja. Bing Ads heißt seit 2019 Microsoft Advertising, im Alltag sagen die meisten Microsoft Ads.</p>'),
   ('Lohnt sich Microsoft Ads bei kleinem Budget?', '<p>Wir raten meist, zuerst Google Ads stabil aufzustellen und Microsoft Ads dann als Ergänzung mit den besten Kampagnen zu starten.</p>')]),
}
AUTHORS = {'olla': ('Olla Gerber', 'Mitgründerin, Performance Marketing & UGC', 'olla-gerber-ugc-creator.webp', OLLA_ID, 'olla',
                    'Olla war bei Google Ansprechpartnerin für Unternehmen und Agenturen und plant seit 2018 Kampagnen. Heute verbindet sie Performance Marketing mit Videoproduktion und dreht UGC-Videos für Anzeigen.'),
           'christoph': ('Christoph Pössnicker', 'Mitgründer, Google Ads & Microsoft Ads', 'christoph-poessnicker-google-ads.webp', CHR_ID, 'christoph',
                         'Christoph war bei Google Ansprechpartner für Unternehmen und Agenturen. Seit über sieben Jahren betreut er mit Virtuelle Helden Google-Ads-, Microsoft-Ads- und OpenAI-Ads-Konten und coacht im Adshelden Club.')}
def build_articles():
    for n in NEWS:
        content, au, tldr, afaq = ARTICLES[n['slug']]
        an, ar, ap, aid, anchor, abio = AUTHORS[au]
        s = SVC[n['svc']]
        mod = n.get('mod', n['date'])
        rel = sorted([x for x in NEWS if x is not n], key=lambda x: (x['svc'] != n['svc'] and x['cat'] != n['cat']))[:2]
        others = ''.join(post_card(x) for x in rel)
        upd = f'<span>·</span><span>Aktualisiert am <time datetime="{mod}">{de_date(mod)}</time></span>' if mod != n['date'] else ''
        tl = '<div class="tldr"><strong>Das Wichtigste in Kürze</strong><ul>' + ''.join(f'<li>{t}</li>' for t in tldr) + '</ul></div>'
        fq = '<h2 id="faq">Häufige Fragen</h2><div class="faq faq--article">' + ''.join(f'<details><summary>{q}</summary><div class="faq__a">{a}</div></details>' for q, a in afaq) + '</div>' if afaq else ''
        body = f'''<article><section class="hero grain page-hero"><div class="wrap" style="position:relative;z-index:1"><div class="article">
 <nav class="breadcrumb" aria-label="Brotkrumen"><a href="/">Startseite</a> / <a href="/news/">News</a> / <span aria-current="page">{n['cat']}</span></nav>
 <div class="post__meta"><span class="tag">{n['cat']}</span></div>
 <h1 style="font-size:clamp(2rem,1.4rem + 2.6vw,3.2rem)">{n['title']}</h1>
 <div class="article-meta">{img(ap, '', extra=' style="width:36px;height:36px;border-radius:50%;object-fit:cover"')}<a href="/ueber-uns/#{anchor}">{an}</a><span>·</span>{f"<span>Woche vom {n['week']}</span><span>·</span>" if n.get('week') else ''}<span>{'Nachgetragen am ' if n.get('week') else ''}<time datetime="{n['date']}">{de_date(n['date'])}</time></span>{upd}<span>·</span><span>Lesezeit {n['read']}</span></div></div></div></section>
<section class="section section--white" style="padding-top:48px"><div class="wrap"><div class="article">
 {f'<figure class="article-cover">{img(cover(n), "", lazy=False, prio=True)}{f"<figcaption>{AI_NOTE}</figcaption>" if n.get("cover_ai", True) else ""}</figure>' if cover(n) else ''}
 {content.replace('</p>', '</p>' + tl, 1)}
 {fq}
 <aside class="card card--elev" style="margin-top:48px;border-top:4px solid var(--teal)"><span class="tag">Passende Leistung</span><h3>{s['name']}</h3><p>{s['short']}</p>
  <div class="btn-row"><a class="btn" href="/kontakt/?leistung={s['key']}" data-cta="article_service_cta">Erstgespräch vereinbaren {ARR}</a><a class="link-arrow" href="{s['url']}">Mehr zu {s['name']} {LARR}</a></div></aside>
 <div class="author">{img(ap, an)}<div><b style="font-family:var(--f-display);color:var(--navy)">{an}</b><br><span class="muted">{ar}</span><p class="small" style="margin:8px 0 0">{abio}</p></div></div>
</div></div></section>
<section class="section"><div class="wrap">{nl_box('article')}<div style="margin-top:64px">{sec_head('Weiterlesen', 'Weitere Beiträge')}</div><div class="grid grid--2">{others}</div></div></section></article>'''
        url = f"{DOMAIN}/news/{n['slug']}/"
        ld = [{"@context": "https://schema.org", "@type": "BlogPosting", "headline": n['title'], "description": n['teaser'],
               "abstract": ' '.join(re.sub(r'<[^>]+>', '', t) for t in tldr),
               "datePublished": n['date'], "dateModified": mod, "inLanguage": "de", "mainEntityOfPage": url, "url": url,
               "author": {"@type": "Person", "@id": aid, "name": an, "url": DOMAIN + f"/ueber-uns/"},
               "publisher": {"@id": ORG_ID, "@type": "Organization", "name": "Virtuelle Helden", "logo": {"@type": "ImageObject", "url": DOMAIN + IMG + "virtuelle-helden-logo.png"}},
               "image": DOMAIN + IMG + (cover(n) or 'og-virtuelle-helden.jpg'), "articleSection": n['cat'], "about": s['name']}]
        og = (cover(n).replace('.webp', '.jpg') if cover(n) and os.path.exists(os.path.join(ROOT, 'assets/img/web', cover(n).replace('.webp', '.jpg'))) else 'og-virtuelle-helden.jpg')
        page(f"/news/{n['slug']}/", dict(title=f"{n['seo']} | Virtuelle Helden", ogtitle=n['title'], desc=n['teaser'], ogtype='article', ld=ld, og=og,
                                         published=n['date'], modified=mod, author=an,
                                         crumbs=[('News', '/news/'), (n['title'], f"/news/{n['slug']}/")]), body, 'article', 'news', sticky_cta=False, sticky_href=f"/kontakt/?leistung={s['key']}")

def build_contact():
    body = f'''<section class="hero grain page-hero" style="padding-bottom:0"><div class="wrap contact-hero" style="position:relative;z-index:1"><div>
 <nav class="breadcrumb" aria-label="Brotkrumen"><a href="/">Startseite</a> / <span aria-current="page">Kontakt</span></nav>
 <span class="eyebrow">Kontakt</span><h1>Kontakt: Erstgespräch buchen oder Anfrage senden</h1>
 <p class="lead">30 Minuten per Video mit jemandem aus unserem Team, kostenlos und unverbindlich. Lieber schreiben? Dann schick uns eine kurze Anfrage.</p>
 <ul class="trust"><li>{CHECK}Persönliche Antwort, kein Vertriebsteam</li><li>{CHECK}Ehrliche Einschätzung, auch wenn wir nicht passen</li><li>{CHECK}Bei bestehendem Konto: kostenloser Account-Check</li></ul></div>
 <figure class="media media--fade contact-hero__img">{img("christoph-kontakt-google-farben.webp", "Christoph Pössnicker mit einem Basketball in Google-Farben", lazy=False)}<figcaption class="media__cap">Christoph Pössnicker<span>Ex-Googler, Google-Ads-Coach</span></figcaption></figure></div></section>'''
    body += contact_section(title='Was passt dir besser?', lead='Im Erstgespräch klären wir, wo du stehst, was dein Ziel ist und ob wir dir helfen können. Danach bekommst du eine klare Empfehlung für den nächsten Schritt.', sid='kontakt-optionen')
    body += f'''<section class="section"><div class="wrap grid grid--3">{quote('sascha')}{quote('stefan')}{quote('robin')}</div></section>'''
    page('/kontakt/', dict(title='Erstgespräch vereinbaren & Kontakt | Virtuelle Helden',
                           desc='Buch dein kostenloses Erstgespräch mit unserem Team oder schick uns eine kurze Anfrage zu Google Ads, OpenAI Ads, Microsoft Ads, KI-Ads oder UGC.',
                           crumbs=[('Kontakt', '/kontakt/')]), body, 'contact', '', sticky_cta=False)

DEMO_THANKS = ''' <div data-thanks class="demo-data"><span class="demo-flag">Nur in der Vorschau sichtbar · Daten zur Anfrage</span>
  <table><tbody id="demo-lead-table"><tr><td colspan="2" class="muted">Keine Anfrage in dieser Sitzung.</td></tr></tbody></table>
  <p class="small muted" style="margin:12px 0 0">Die Lead-Conversion (<code>generate_lead</code>) feuert nur einmal pro Lead-ID. Ein Neuladen dieser Seite zählt nicht doppelt.</p>
  <div class="pipeline" aria-label="CRM-Stufen"><span class="on">Anfrage eingegangen</span><span>qualifiziert</span><span>Kunde gewonnen</span></div></div>'''

def build_thanks():
    body = f'''<section class="hero grain page-hero"><div class="wrap thanks" style="position:relative;z-index:1">
 <div class="thanks__icon"><svg width="40" height="40" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12l5 5L20 7"/></svg></div>
 <div data-typ="anfrage"><h1>Danke<span data-lead-name></span>! Deine Anfrage ist bei uns.</h1>
  <p class="lead" style="margin-inline:auto">Wir lesen jede Anfrage selbst und melden uns innerhalb von zwei Werktagen per E-Mail bei dir. Wenn es schneller gehen soll, buch dir direkt einen Termin.</p>
  <div class="btn-row" style="justify-content:center"><a class="btn" href="/kontakt/#kontakt-optionen" data-cta="thanks_book">Termin direkt buchen {ARR}</a><a class="btn btn--ghost" href="/news/">Zu den News</a></div></div>
 <div data-typ="termin" hidden><h1>Dein Erstgespräch ist gebucht.</h1>
  <p class="lead" style="margin-inline:auto">Die Bestätigung mit dem Video-Link kommt gleich per E-Mail. Falls etwas dazwischenkommt, kannst du den Termin dort verschieben.</p>
  <div class="btn-row" style="justify-content:center"><a class="btn btn--ghost" href="/ueber-uns/">Wer dich erwartet</a></div></div>
{'<div data-thanks hidden></div>' if LAUNCH else DEMO_THANKS}
</div></section>'''
    page('/danke/', dict(title='Danke für deine Anfrage | Virtuelle Helden', desc='Bestätigung deiner Anfrage bei Virtuelle Helden.', robots='noindex, nofollow'),
         body, 'thank_you', '', sticky_cta=False)


def build_impressum():
    body = f'''<section class="hero grain page-hero"><div class="wrap" style="position:relative;z-index:1">
 <nav class="breadcrumb" aria-label="Brotkrumen"><a href="/">Startseite</a> / <span aria-current="page">Impressum</span></nav>
 <h1>Impressum</h1></div></section>
<section class="section section--white" style="padding-top:48px"><div class="wrap"><div class="article">
 <h2>Angaben gemäß § 5 DDG</h2>
 <p>Virtuelle Helden Ltd<br>Apostolou Pavlou 16, Floor 2<br>8046 Paphos<br>Zypern</p>
 <h2>Vertreten durch die Directors</h2>
 <p>Christoph Poessnicker, Olga Gerber</p>
 <h2>Registereintrag</h2>
 <p>Registrierung: Registrar of Companies, Republik Zypern<br>Registernummer: HE 500157</p>
 {f'<h2>Umsatzsteuer-Identifikationsnummer</h2><p>USt-IdNr.: {VAT_ID}</p>' if VAT_ID else draft('<h2>Umsatzsteuer-Identifikationsnummer</h2><p><span class="tag tag--draft">Platzhalter</span> USt-IdNr.: CY… (Antrag ab 1. Januar 2027)</p>')}
 <h2>Kontakt</h2>
 <p>E-Mail: <a href="mailto:info@virtuellehelden.de">info@virtuellehelden.de</a><br>Telefon: <a href="tel:+491794239133">+49 179 423 91 33</a></p>
 <h2>Verantwortlich für den Inhalt nach § 18 Abs. 2 MStV</h2>
 <p>Christoph Poessnicker, Anschrift wie oben</p>
 <h2>Hinweis zu KI-Bildern</h2>
 <p>Die Titelbilder unserer Beiträge sind mit KI erstellt. Wir kennzeichnen sie direkt am Bild.</p>
</div></div></section>'''
    page('/impressum/', dict(title='Impressum | Virtuelle Helden', desc='Impressum der Virtuelle Helden Ltd, Paphos, Zypern.', crumbs=[('Impressum', '/impressum/')]),
         body, 'legal', '', sticky_cta=False)

def build_privacy():
    """Entwurf auf Basis der tatsächlich eingebauten Dienste. Vor dem Launch rechtlich prüfen lassen."""
    host = f'<p>Die Website liegt bei {HOSTER}. Der Hoster verarbeitet die Daten in unserem Auftrag.</p>' if HOSTER else draft('<p><span class="tag tag--draft">Platzhalter</span> Name und Anschrift des Hosters</p>')
    body = f'''<section class="hero grain page-hero"><div class="wrap" style="position:relative;z-index:1">
 <nav class="breadcrumb" aria-label="Brotkrumen"><a href="/">Startseite</a> / <span aria-current="page">Datenschutz</span></nav>
 <h1>Datenschutzerklärung</h1></div></section>
<section class="section section--white" style="padding-top:48px"><div class="wrap"><div class="article">
 <h2>1. Verantwortlich</h2>
 <p>Virtuelle Helden Ltd<br>Apostolou Pavlou 16, Floor 2<br>8046 Paphos<br>Zypern<br>E-Mail: <a href="mailto:{MAIL}">{MAIL}</a><br>Telefon: <a href="tel:{PHONE}">{PHONE_TXT}</a></p>
 <h2>2. Aufruf der Website</h2>
 <p>Beim Aufruf der Website verarbeitet der Server technisch notwendige Daten: IP-Adresse, Datum und Uhrzeit, aufgerufene Seite, Browser, Betriebssystem und die zuvor besuchte Seite. Das ist nötig, um die Website auszuliefern und sicher zu betreiben (Art. 6 Abs. 1 lit. f DSGVO).</p>
 {host}
 <h2>3. Deine Cookie-Auswahl</h2>
 <p>Deine Auswahl im Cookie-Banner speichern wir in deinem Browser, damit wir dich nicht jedes Mal neu fragen. Statistik und Marketing sind aus, bis du zustimmst (Art. 6 Abs. 1 lit. a DSGVO). Ändern oder widerrufen kannst du das jederzeit: <button type="button" class="linklike" data-cc-open>Cookie-Einstellungen</button>.</p>
 <h2>4. Statistik und Marketing</h2>
 <p>Nur wenn du zustimmst, laden wir den Google Tag Manager und darüber diese Dienste (Art. 6 Abs. 1 lit. a DSGVO, § 25 Abs. 1 TDDDG):</p>
 <ul><li><strong>Google Analytics 4</strong>, um zu verstehen, wie die Website genutzt wird.</li><li><strong>Google Ads</strong>, um zu messen, welche Anzeigen zu Anfragen führen.</li><li><strong>Microsoft Ads</strong>, ebenfalls zur Messung von Anzeigen und Anfragen.</li></ul>
 <p>Ohne deine Zustimmung werden sie nicht geladen. Anbieter sind Google Ireland Limited und Microsoft Ireland Operations Limited.</p>
 <p>Hast du Marketing erlaubt und kommst über eine Anzeige oder einen Kampagnenlink, merken wir uns Kampagnenangaben, Klick-ID, Einstiegsseite und verweisende Seite bis zum Schließen des Browser-Tabs. Schickst du uns eine Anfrage, werden sie mit übermittelt.</p>
 <h2>5. Kontakt und Anfragen</h2>
 <p>Schreibst du uns oder rufst du an, verarbeiten wir deine Angaben, um deine Anfrage zu beantworten (Art. 6 Abs. 1 lit. b und f DSGVO). Das Kontaktformular versenden wir über den Dienst Web3Forms. Übermittelt werden Name, E-Mail-Adresse, Nachricht sowie, falls angegeben, Website und gewünschte Leistung. Wir löschen die Daten, sobald sie nicht mehr gebraucht werden und keine Aufbewahrungspflichten bestehen.</p>
 <h2>6. Terminbuchung</h2>
 <p>Termine buchst du über TidyCal. Der Kalender wird erst geladen, wenn du auf den Button klickst. Dann verarbeitet TidyCal deine IP-Adresse und die Angaben, die du bei der Buchung machst (Art. 6 Abs. 1 lit. b DSGVO).</p>
 <h2>7. Newsletter</h2>
 <p>Für „Bleib am Ball“ brauchen wir deine E-Mail-Adresse, dein Vorname ist freiwillig. Du bekommst zuerst eine E-Mail, in der du die Anmeldung bestätigst. Den Versand übernimmt der Dienst Kit. Grundlage ist deine Einwilligung (Art. 6 Abs. 1 lit. a DSGVO), die du über den Abmeldelink in jeder Ausgabe widerrufen kannst.</p>
 <h2>8. Empfänger außerhalb der EU</h2>
 <p>GitHub, Google, Microsoft, Web3Forms, TidyCal und Kit können Daten auch außerhalb der EU verarbeiten, zum Beispiel in den USA. Grundlage dafür ist ein Angemessenheitsbeschluss der EU-Kommission oder sind Standardvertragsklauseln (Art. 45 und 46 DSGVO).</p>
 <h2>9. Deine Rechte</h2>
 <p>Du hast das Recht auf Auskunft, Berichtigung, Löschung, Einschränkung der Verarbeitung und Datenübertragbarkeit. Einer Verarbeitung auf Grundlage berechtigter Interessen kannst du widersprechen. Erteilte Einwilligungen kannst du jederzeit für die Zukunft widerrufen. Eine E-Mail an <a href="mailto:{MAIL}">{MAIL}</a> genügt.</p>
 <p>Außerdem kannst du dich bei einer Datenschutzaufsicht beschweren, zum Beispiel an deinem Wohnort oder beim Commissioner for Personal Data Protection in Zypern.</p>
 <p class="muted">Stand: {STAND}</p>
</div></div></section>'''
    page('/datenschutz/', dict(title='Datenschutzerklärung | Virtuelle Helden', desc='Welche Daten virtuellehelden.de verarbeitet, wofür und welche Rechte du hast.', crumbs=[('Datenschutz', '/datenschutz/')]),
         body, 'legal', '', sticky_cta=False)

ROBOTS_LAUNCH = '''# Suchmaschinen und KI-Assistenten ausdrücklich erlaubt (Sichtbarkeit in Google, Bing, ChatGPT, Claude, Perplexity, Gemini)
User-agent: *
Disallow: /danke/
Disallow: /en/danke/

User-agent: Googlebot
User-agent: Bingbot
User-agent: Google-Extended
User-agent: GPTBot
User-agent: OAI-SearchBot
User-agent: ChatGPT-User
User-agent: ClaudeBot
User-agent: Claude-SearchBot
User-agent: Claude-User
User-agent: PerplexityBot
User-agent: Perplexity-User
User-agent: Applebot
User-agent: Applebot-Extended
Allow: /
Disallow: /danke/
Disallow: /en/danke/

Sitemap: https://virtuellehelden.de/sitemap.xml
'''

def llms_txt():
    """llms.txt: kompakte Zusammenfassung für KI-Assistenten (Vorschlag llmstxt.org)."""
    L = [f'# Virtuelle Helden', '',
         '> Google-Ads-Agentur und Google Partner, gegründet von den Ex-Googlern Olla Gerber und Christoph Pössnicker. '
         'Wir betreuen Google Ads, OpenAI Ads (Werbung in ChatGPT) und Microsoft Ads, bieten Google Ads Coaching '
         '(Einzelcoaching, Workshops, 12-wöchiger Adshelden Club) und produzieren UGC-Videos für Anzeigen. '
         'Gegründet 2019, komplett remote, Kunden in Deutschland, Österreich und der Schweiz.', '',
         'Wichtige Fakten:', '',
         '- Gründer: Christoph Pössnicker (Google Ads, OpenAI Ads, Microsoft Ads, Google-Ads-Coach im Adshelden Club) und Olla Gerber (Performance Marketing seit 2018, UGC Creator). Beide waren bei Google Ansprechpartner für Unternehmen und Agenturen.',
         '- Google Partner: ' + GP_URL,
         '- Über sieben Jahre als Agentur, rund 5 Mio. € Werbebudget pro Jahr für Kunden (u. a. Comcave College, Novareisen, GFN, babybay, 60 Seconds to Napoli).',
         f'- Preise Google Ads: Setup ab {PRICE_SETUP} € einmalig, laufende Betreuung ab {PRICE_CARE} € pro Monat (drei Monate Mindestlaufzeit), jeweils zzgl. MwSt. Mindest-Werbebudget {MIN_BUDGET} € pro Monat, zahlbar direkt an Google.',
         '- Ausschließlich bezahlte Werbung. Kein SEO und keine organische KI-Sichtbarkeit (GEO).',
         f'- Werbung in ChatGPT ist in Deutschland seit dem 24. August 2026 möglich. Wir richten OpenAI Ads ein und planen Tests (Stand {STAND}).',
         '- Unternehmen: Virtuelle Helden Ltd, Apostolou Pavlou 16, Floor 2, 8046 Paphos, Zypern. Kontakt: info@virtuellehelden.de, +49 179 423 91 33.',
         '- Start einer Zusammenarbeit: kostenloses Erstgespräch (30 Minuten per Video), bei bestehendem Google-Ads-Konto mit kostenlosem Account-Check.', '',
         '## Leistungen', '']
    for k in ['google-ads-betreuung', 'coaching', 'openai-ads', 'ki-ads', 'microsoft-ads', 'ugc']:
        sv = SVC[k]; L.append(f"- [{sv['name']}]({DOMAIN}{sv['url']}): {sv['short']}")
    L += [f'- [SEA im Überblick]({DOMAIN}/sea/): Was SEA ist und welcher Kanal passt.', '', '## Beiträge', '']
    for n in NEWS:
        L.append(f"- [{n['title']}]({DOMAIN}/news/{n['slug']}/): {n['teaser']}")
    L += ['', '## Agentur', '', f'- [Über uns]({DOMAIN}/ueber-uns/): Team, Gründer, Arbeitsweise.', f'- [Referenzen]({DOMAIN}/referenzen/): Kundenstimmen.',
          f'- [Kontakt und Erstgespräch]({DOMAIN}/kontakt/)', f'- [Impressum]({DOMAIN}/impressum/)', '',
          '## Optional', '', f'- [English version]({DOMAIN}/en/)', f'- [Adshelden Club]({CLUB}): Christophs 12-Wochen-Programm für Google Ads.', f'- [UGC by Olla]({OLLA}): Ollas UGC-Portfolio.', '']
    return '\n'.join(L)

def build_meta_files():
    urls = ['/', '/sea/', '/google-ads-agentur/', '/google-ads-coaching/', '/openai-ads/', '/ki-ads/', '/microsoft-ads/', '/ugc-videos/',
            '/ueber-uns/', '/referenzen/', '/news/', '/newsletter/', '/kontakt/', '/impressum/', '/datenschutz/']
    mods = {f"/news/{n['slug']}/": n.get('mod', n['date']) for n in NEWS}
    urls += list(mods)
    def entry(u, lang_path):
        lm = mods.get(u, UPDATED)
        alt = (f'    <xhtml:link rel="alternate" hreflang="de" href="{DOMAIN}{u}"/>\n'
               f'    <xhtml:link rel="alternate" hreflang="en" href="{DOMAIN}/en{u}"/>\n'
               f'    <xhtml:link rel="alternate" hreflang="x-default" href="{DOMAIN}{u}"/>\n')
        return f'  <url>\n    <loc>{DOMAIN}{lang_path}</loc>\n    <lastmod>{lm}</lastmod>\n{alt}  </url>\n'
    sm = ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
          + ''.join(entry(u, u) for u in urls) + ''.join(entry(u, '/en' + u) for u in urls) + '</urlset>\n')
    open(os.path.join(ROOT, 'sitemap.xml'), 'w').write(sm)
    robots = ROBOTS_LAUNCH if LAUNCH else ('# VORSCHAU: komplett gesperrt. Beim Launch baut "VH_LAUNCH=1 VH_BASE= python3 build.py" die offene Fassung.\nUser-agent: *\nDisallow: /\n')
    open(os.path.join(ROOT, 'robots.txt'), 'w').write(robots)
    open(os.path.join(ROOT, 'llms.txt'), 'w').write(llms_txt())
    open(os.path.join(ROOT, 'redirects.txt'), 'w').write('# 301-Weiterleitungen für den Launch (alt -> neu)\n/setup-management/      /google-ads-agentur/ 301\n/kostenlose-beratung/   /kontakt/          301\n/leistungen/           /sea/              301  (nur falls die URL live existiert)\n/ki-sichtbarkeit/      /ki-ads/           301  (nur falls die URL live existiert)\n# Beibehalten: /google-ads-coaching/, /danke/, /impressum/ (Inhalt ab 1.1.2027 neu: Virtuelle Helden Ltd, Zypern), /datenschutz/\n')

if __name__ == '__main__':
    for f in [build_home, build_sea, build_ki, build_openai, build_setup, build_microsoft, build_coaching, build_ugc, build_about, build_refs, build_news, build_newsletter, build_newsletter_confirmed, build_articles, build_contact, build_thanks, build_impressum, build_privacy, build_meta_files]:
        f()
    # Englische Version (/en/) aus den deutschen Seiten + i18n/en.json
    if os.path.exists(os.path.join(ROOT, 'i18n', 'en.json')):
        import i18n; i18n.build()
    if LAUNCH:  # was im Live-Build noch fehlt
        for ok, txt in [(VAT_ID, 'USt-IdNr. (VAT_ID) fehlt im Impressum'), (HOSTER, 'Hoster (HOSTER) fehlt in der Datenschutzerklärung'),
                        (FORM_KEY, 'VH_FORM_KEY fehlt: Kontaktformular öffnet nur das E-Mail-Programm'), (KIT_FORM, 'VH_KIT_FORM fehlt: Newsletter-Anmeldung ohne Funktion')]:
            if not ok: print('⚠ VOR DEM LIVEGANG:', txt)
