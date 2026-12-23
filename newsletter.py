#!/usr/bin/env python3
"""Neueste SEA-News-Ausgabe als E-Mail aufbereiten und als ENTWURF in Kit anlegen.

  python3 newsletter.py            ->  nur Vorschau: newsletter-vorschau.html (nichts wird übertragen)
  python3 newsletter.py --entwurf  ->  Entwurf in Kit anlegen. Es wird nichts verschickt.
Vorher werden immer alle Links der Mail aufgerufen. Ist einer kaputt, bricht das Skript ab.

Für --entwurf nötig: API-Key (v4) aus Kit, Berechtigung emails:write reicht für Entwürfe. Nie ins Repo schreiben.
Einmalig im Mac-Schlüsselbund ablegen (öffnet ein Eingabefenster, der Key wird nirgends angezeigt):
  python3 newsletter.py --schluessel
Alternativ als Umgebungsvariable VH_KIT_KEY.

Empfänger ist immer das Kit-Segment „VH SEA-News“ (alle aus dem gleichnamigen Formular).
Ohne diesen Filter ginge die Mail an ALLE Kontakte im Kit-Konto, also auch an die von Ads-Helden.
"""
import html, json, os, re, subprocess, sys, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor
from build import ARTICLES, DOMAIN, NEWS, ROOT, AI_NOTE, cover as cover_file, de_date, issues

API = 'https://api.kit.com/v4'
TEMPLATE = 'Bleib am Ball'   # Name der Vorlage in Kit
SEGMENT = 619763   # Kit-Segment „VH SEA-News“
PREVIEW = 'https://ads532.github.io/vh-relaunch-preview'
AUTHORS = {'christoph': 'Christoph Pössnicker', 'olla': 'Olla Gerber'}


def site_base():
    """Links und Bilder zeigen auf die Live-Seite, bis zum Launch auf die öffentliche Vorschau."""
    return DOMAIN if status(f'{DOMAIN}/newsletter/')[0] == 200 else PREVIEW


def status(url):
    """(HTTP-Status, Seiteninhalt). Status 0 = nicht erreichbar."""
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (Macintosh) AppleWebKit/537.36 Chrome/140 Safari/537.36'})
        with urllib.request.urlopen(req, timeout=20) as r:
            return r.status, r.read().decode('utf-8', 'replace')
    except urllib.error.HTTPError as e:
        return e.code, ''
    except OSError:
        return 0, ''


def check_links(page):
    """Alle Links und Bilder der fertigen Mail aufrufen, auch Sprungmarken. Gibt die kaputten zurück."""
    urls = sorted({html.unescape(u) for u in re.findall(r'(?:href|src)="(https?://[^"]+)"', page)})
    def one(u):
        code, text = status(u.split('#')[0])
        anchor = u.partition('#')[2]
        return u, code if code != 200 or not anchor or f'id="{anchor}"' in text else 'Sprungmarke fehlt'
    with ThreadPoolExecutor(6) as pool:
        res = list(pool.map(one, urls))
    for u, r in res:
        print(f'  {"ok    " if r == 200 else "KAPUTT"} {r}  {u}')
    return [u for u, r in res if r != 200]


# Inline-Stile, weil viele Mailprogramme nur die zuverlässig übernehmen. Farben wie in assets/css/site.css.
HEAD = "font-family:'Plus Jakarta Sans',Helvetica,Arial,sans-serif;color:#13224A;letter-spacing:-.02em;font-weight:800"
BOX = 'background:#E9F7F8;border-left:3px solid #20B3BC;padding:20px 24px;margin:0 0 28px'
BTN = ("display:inline-block;background:#20B3BC;color:#13224A;font-family:'Plus Jakarta Sans',Helvetica,Arial,sans-serif;"
       'font-weight:700;font-size:16px;line-height:20px;padding:16px 26px;border-radius:6px;text-decoration:none')
RULE = '<hr style="border:0;border-top:1px solid #DDE7EA;margin:32px 0">'


def compose(base):
    year, kw, n = issues()[0]
    content, _, tldr, _ = ARTICLES[n['slug']]
    review = n['slug'].startswith('sea-jahresrueckblick-')
    utm = f'?utm_source=kit&utm_medium=email&utm_campaign={n["slug"]}'
    link = lambda slug: html.escape(f'{base}/news/{slug}/{utm}')
    lead = re.search(r'<p class="lead">(.*?)</p>', content, re.S).group(1)
    toc = re.findall(r'<li><a href="#\w+">(.*?)</a></li>', content)
    absolute = lambda t: t.replace('href="/', f'href="{base}/')
    li = lambda items: ''.join(f'<li style="margin:0 0 9px">{absolute(x)}</li>' for x in items)
    cover = os.path.splitext(cover_file(n))[0] + '.jpg'   # JPG, weil Outlook kein WebP zeigt
    ai = n.get('cover_ai', True)
    intro = ('zum Jahresende gibt es statt der normalen Ausgabe unseren Rückblick auf das SEA-Jahr.' if review else
             'hier sind die wichtigsten SEA-News der letzten zwei Wochen: kurz erklärt und mit unserer Einschätzung, was sie für deine Kampagnen bedeuten.')
    more = ''.join(f'<p style="margin:0 0 12px"><a href="{link(m["slug"])}" style="color:#0B747A;font-weight:600;text-decoration:none">{m["title"]}</a></p>'
                   for m in NEWS if m['slug'] != n['slug'])
    more = '</p>'.join(more.split('</p>')[:4]) + '</p>'
    body = (f'<p style="margin:0 0 4px;font-size:20px;{HEAD}">Hallo,</p><p style="margin:0">{intro}</p>{RULE}'
            f'<p style="margin:0 0 8px;font-size:13px;font-weight:700;letter-spacing:.08em;text-transform:uppercase;color:#0B747A">{"Jahresrückblick" if review else f"SEA-News KW {kw}"}</p>'
            f'<h1 style="margin:0 0 8px;font-size:30px;line-height:1.2;{HEAD}">{re.sub(r"^SEA-News KW [^:]*: ", "", n["title"])}</h1>'
            f'<p style="margin:0 0 20px;font-size:14px;color:#6B7590">{AUTHORS[n["author"]]} · {de_date(n["date"])}</p>'
            f'<p style="margin:0 0 {6 if ai else 24}px"><a href="{link(n["slug"])}"><img src="{base}/assets/img/web/{cover}" width="536" alt="" style="display:block;width:100%;height:auto;border-radius:8px"></a></p>'
            + (f'<p style="margin:0 0 24px;font-size:13px;color:#6B7590">{AI_NOTE}</p>' if ai else '') +
            
            f'<p style="margin:0 0 24px">{absolute(lead)}</p>'
            f'<div style="{BOX}"><h2 style="margin:0 0 12px;font-size:19px;line-height:1.3;{HEAD}">Das Wichtigste in Kürze</h2>'
            f'<ul style="margin:0;padding-left:20px">{li(tldr)}</ul></div>'
            + (f'<h2 style="margin:0 0 12px;font-size:19px;line-height:1.3;{HEAD}">{"Darum geht es im Rückblick" if review else "Diese Woche im Beitrag"}</h2>'
               f'<ul style="margin:0 0 28px;padding-left:20px">{li(toc)}</ul>' if toc else '')
            + f'<p style="margin:0"><a class="vh-btn" href="{link(n["slug"])}" style="{BTN}">{"Ganzen Rückblick lesen" if review else "Ganze Ausgabe lesen"} &rarr;</a></p>{RULE}'
            f'<h2 style="margin:0 0 16px;font-size:19px;line-height:1.3;{HEAD}">Weitere aktuelle Beiträge</h2>{more}{RULE}'
            f'<p style="margin:0">{"Einen guten Start ins neue Jahr" if review else "Bis zur nächsten Ausgabe"}<br><strong style="color:#13224A">Dein Team von Virtuelle Helden</strong></p>')
    return dict(subject=n['title'], preview_text=re.split(r'(?<=[.!?]) ', n['teaser'])[0][:150], description=n['title'].split(':')[0], content=body)


def template(base):
    """HTML der Kit-Vorlage „Bleib am Ball“ (Kopf, Rahmen, Fußbereich)."""
    return open(os.path.join(ROOT, 'newsletter-vorlage.html'), encoding='utf-8').read().replace('{{LOGO}}', f'{base}/assets/img/web/virtuelle-helden-logo.png').replace('{{BASIS}}', base)


def kit_key():
    if os.environ.get('VH_KIT_KEY'):
        return os.environ['VH_KIT_KEY']
    try:
        return subprocess.run(['security', 'find-generic-password', '-a', 'kit', '-s', 'VH_KIT_KEY', '-w'],
                              capture_output=True, text=True).stdout.strip()
    except FileNotFoundError:   # kein Mac
        return ''


def save_key(service='VH_KIT_KEY'):
    hint = 'Neuen Kit-Schlüssel hier einfügen (Cmd+V) und auf Speichern klicken.'
    while True:
        p = subprocess.run(['osascript', '-e', f'text returned of (display dialog "{hint}" default answer "" with hidden answer '
                            'with title "Kit-Schlüssel" buttons {"Abbrechen", "Speichern"} default button "Speichern" cancel button "Abbrechen")'],
                           capture_output=True, text=True)
        if p.returncode:
            sys.exit('Abgebrochen, nichts gespeichert.')
        if re.fullmatch(r'kit_[0-9a-f]{32}', p.stdout.strip()):
            break
        hint = 'Das sieht nicht nach einem Kit-Schlüssel aus (er beginnt mit kit_). Bitte noch einmal kopieren und einfügen.'
    # Über stdin, damit der Key nicht in der Prozessliste steht
    subprocess.run(['security', '-i'], input=f'add-generic-password -U -a kit -s {service} -w {p.stdout.strip()}\n', text=True, check=True)
    print('Schlüssel im Schlüsselbund gespeichert.')


def api(key, method, path, data=None):
    req = urllib.request.Request(API + path, json.dumps(data).encode() if data else None, method=method,
                                 headers={'Content-Type': 'application/json', 'Accept': 'application/json', 'X-Kit-Api-Key': key})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        sys.exit(f'Kit hat abgelehnt ({e.code}): {e.read().decode(errors="replace")}')


def draft(mail):
    """Entwurf anlegen. Gibt es zur selben Ausgabe schon einen Entwurf, wird er überschrieben (auch Änderungen, die in Kit gemacht wurden)."""
    key = kit_key()
    if not key:
        sys.exit('Abbruch: Kein Kit-API-Key hinterlegt (siehe Kopf dieser Datei). Es wurde nichts übertragen.')
    layout = next((t['id'] for t in api(key, 'GET', '/email_templates')['email_templates'] if t['name'] == TEMPLATE), None)
    if not layout:
        sys.exit(f'Abbruch: Vorlage „{TEMPLATE}“ fehlt in Kit (HTML: newsletter-vorlage.html). Es wurde nichts übertragen.')
    data = dict(mail, email_template_id=layout, public=False, published_at=None, send_at=None,
                subscriber_filter=[{'all': [{'type': 'segment', 'ids': [SEGMENT]}], 'any': None, 'none': None}])
    same = [b for b in api(key, 'GET', '/broadcasts')['broadcasts'] if b.get('description') == mail['description']]
    old = None
    for b in same:
        full = api(key, 'GET', f'/broadcasts/{b["id"]}')['broadcast']
        if full['status'] != 'draft' or full['send_at']:
            sys.exit(f'Abbruch: Diese Ausgabe ist in Kit schon geplant oder verschickt (ID {b["id"]}).')
        old = b['id']
    b = api(key, 'PUT', f'/broadcasts/{old}', data) if old else api(key, 'POST', '/broadcasts', data)
    print(f'Entwurf in Kit {"aktualisiert" if old else "angelegt"} (ID {b["broadcast"]["id"]}). In Kit unter „Broadcasts“ prüfen und dort versenden.')


if __name__ == '__main__':
    if '--schluessel' in sys.argv[1:]:
        save_key()
        sys.exit()
    base = site_base()
    mail = compose(base)
    fp = os.path.join(ROOT, 'newsletter-vorschau.html')
    page = template(base).replace('{{ message_content }}', mail['content']).replace('{{ address }}', 'Virtuelle Helden Ltd, Apostolou Pavlou 16, Floor 2, Paphos, 8046').replace('{{ unsubscribe_url }}', '#')
    open(fp, 'w', encoding='utf-8').write(page)
    print(f'Betreff: {mail["subject"]}\nVorschau: {fp}\nLinks und Bilder: {base}')
    broken = check_links(page)
    if broken:
        sys.exit(f'Abbruch: {len(broken)} kaputte Links. Es wurde nichts übertragen.')
    if '--entwurf' in sys.argv[1:]:
        draft(mail)
