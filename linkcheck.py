#!/usr/bin/env python3
"""Alle Links der gebauten Website prüfen (DE und EN): python3 linkcheck.py

Intern: Zielseite, Datei und Sprungmarke müssen lokal existieren. Extern: jede Adresse wird einmal aufgerufen.
401/403/405/429/999 heißt meist nur, dass die Seite Programme blockt: bitte von Hand ansehen.
"""
import html, os, re, sys
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from build import DOMAIN, ROOT
from newsletter import PREVIEW, status

BASE = '/vh-relaunch-preview'
SKIP = {'.git', 'assets', '_live', 'i18n', 'brand_assets', 'temporary screenshots', '__pycache__'}
pages = {}
for dp, dns, fns in os.walk(ROOT):
    dns[:] = [d for d in dns if d not in SKIP]
    if 'index.html' in fns:
        rel = os.path.relpath(dp, ROOT)
        pages['/' if rel == '.' else f'/{rel}/'] = open(os.path.join(dp, 'index.html'), encoding='utf-8').read()

bad, extern = [], defaultdict(set)
for path, src in pages.items():
    src = re.sub(r'<link rel="(?:preconnect|dns-prefetch)"[^>]*>', '', src)   # keine echten Seiten
    for u in re.findall(r'<(?:a|img|script|link)\b[^>]*?\s(?:href|src)="([^"]+)"', src):
        u = html.unescape(u)
        if u.startswith(('mailto:', 'tel:', 'data:', 'javascript:')):
            continue
        for own in (PREVIEW, DOMAIN):   # canonical und hreflang zeigen schon auf die Live-Adresse
            if u.startswith(own + '/') and own == PREVIEW:
                u = BASE + u[len(own):]
        if u.startswith('http') or u.startswith('//'):
            if not (u.startswith(DOMAIN) and (u[len(DOMAIN):].split('#')[0] in pages)):
                extern[u].add(path)
            continue
        target, _, anchor = u.partition('#')
        target = target.split('?')[0]
        if target.startswith(BASE):
            target = target[len(BASE):] or '/'
        target = target or path
        if target in pages:
            if anchor and not re.search(rf'id="{re.escape(anchor)}"', pages[target]):
                bad.append((path, u, 'Sprungmarke fehlt'))
        elif not os.path.isfile(os.path.join(ROOT, target.lstrip('/'))):
            bad.append((path, u, 'Ziel fehlt'))

with ThreadPoolExecutor(12) as pool:
    codes = dict(zip(extern, pool.map(lambda u: status(('https:' + u if u.startswith('//') else u).split('#')[0])[0], extern)))
blocked = {u: c for u, c in codes.items() if c in (401, 403, 405, 429, 999)}
bad += [(sorted(extern[u])[0], u, c or 'nicht erreichbar') for u, c in codes.items() if u not in blocked and not 200 <= c < 400]
print(f'{len(pages)} Seiten, {len(extern)} externe Adressen geprüft')
for u, c in sorted(blocked.items()):
    print(f'  von Hand prüfen ({c}): {u}  auf {sorted(extern[u])[0]}')
for p, u, why in bad:
    print(f'  KAPUTT ({why}): {u}  auf {p}')
print('Alle Links in Ordnung.' if not bad else f'{len(bad)} kaputte Links.')
sys.exit(bool(bad))
