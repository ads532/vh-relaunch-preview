#!/usr/bin/env python3
"""Englische Version: Texte aus den deutschen Seiten ziehen und /en/-Seiten erzeugen.

  python3 i18n.py extract   ->  i18n/segments.json  (Schlüssel -> deutscher Text, Tags als ⟦n⟧)
  python3 i18n.py build     ->  /en/... aus den deutschen Seiten + i18n/en.json

Tags im Text werden durch Platzhalter ⟦0⟧, ⟦1⟧ … ersetzt, damit Links und Markup beim Übersetzen
unverändert bleiben. Fehlende Übersetzungen bleiben deutsch und werden gemeldet.
"""
import json, os, re, sys, hashlib
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.abspath(__file__))
I18N = os.path.join(ROOT, 'i18n')
SKIP_DIRS = {'en', 'assets', '_live', 'temporary screenshots', 'brand_assets', 'i18n', '.git'}
BLOCK = set('div p li ul ol h1 h2 h3 h4 h5 h6 section nav figure dl dt dd table tbody thead tr td th form details summary '
            'blockquote figcaption header footer aside article main select option body html head fieldset'.split())
VOID = set('area base br col embed hr img input link meta source track wbr'.split())
RAWTEXT = {'script', 'style', 'svg', 'noscript', 'textarea', 'code'}
ATTRS = ('alt', 'aria-label', 'placeholder', 'title', 'data-cat')
LETTER = re.compile(r'[A-Za-zÄÖÜäöüß]')
TAG = re.compile(r'<[^>]+>')


FAQ_ITEM = re.compile(r'<details><summary>(.*?)</summary><div class="faq__a">(.*?)</div></details>', re.S)


def plain(h):
    import html as _h
    return re.sub(r'\s+', ' ', _h.unescape(TAG.sub(' ', h))).strip().replace(' .', '.').replace(' ,', ',')


def faq_ld(src):
    """FAQPage-Daten aus den sichtbaren FAQ-Blöcken einer Seite (für DE und EN gleich)."""
    items = FAQ_ITEM.findall(src)
    if not items:
        return None
    return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": plain(q), "acceptedAnswer": {"@type": "Answer", "text": plain(a)}} for q, a in items]}


def pages():
    out = []
    for dp, dns, fns in os.walk(ROOT):
        rel = os.path.relpath(dp, ROOT)
        top = rel.split(os.sep)[0]
        if top in SKIP_DIRS:
            dns[:] = []
            continue
        dns[:] = [x for x in dns if x not in SKIP_DIRS]
        if 'index.html' in fns:
            out.append(os.path.join(dp, 'index.html'))
    return sorted(out)


class Node:
    __slots__ = ('tag', 'attrs', 'children', 'start', 'end', 'istart', 'iend', 'parent', 'text')
    def __init__(self, tag, attrs=None, parent=None):
        self.tag, self.attrs, self.parent = tag, dict(attrs or []), parent
        self.children, self.start, self.end, self.istart, self.iend, self.text = [], 0, 0, 0, 0, None


class Tree(HTMLParser):
    def __init__(self, src):
        super().__init__(convert_charrefs=False)
        self.src = src
        self.lines = [0]
        for m in re.finditer('\n', src):
            self.lines.append(m.end())
        self.root = Node('#root'); self.root.istart = 0; self.root.iend = len(src)
        self.cur = self.root
        self.feed(src); self.close()

    def off(self):
        l, c = self.getpos()
        return self.lines[l - 1] + c

    def handle_starttag(self, tag, attrs):
        o = self.off(); raw = self.get_starttag_text()
        n = Node(tag, attrs, self.cur); n.start = o; n.istart = o + len(raw)
        self.cur.children.append(n)
        if tag in VOID:
            n.end = n.iend = n.istart
        else:
            self.cur = n

    def handle_startendtag(self, tag, attrs):
        o = self.off(); raw = self.get_starttag_text()
        n = Node(tag, attrs, self.cur); n.start = o; n.istart = n.iend = n.end = o + len(raw)
        self.cur.children.append(n)

    def handle_endtag(self, tag):
        o = self.off()
        n = self.cur
        while n is not self.root and n.tag != tag:
            n = n.parent
        if n is self.root:
            return
        x = self.cur
        while x is not n:  # nicht geschlossene Tags implizit schließen
            x.iend = x.end = o; x = x.parent
        n.iend = o; n.end = o + len(f'</{tag}>')
        self.cur = n.parent

    def handle_data(self, data):
        t = Node('#text', None, self.cur); o = self.off()
        t.start = t.istart = o; t.end = t.iend = o + len(data); t.text = data
        self.cur.children.append(t)

    def handle_entityref(self, name):
        self.handle_data(f'&{name};')

    def handle_charref(self, name):
        self.handle_data(f'&#{name};')


def has_block(n):
    for c in n.children:
        if c.tag in BLOCK or (c.tag != '#text' and has_block(c)):
            return True
    return False


def text_of(n):
    if n.tag == '#text':
        return n.text
    return ''.join(text_of(c) for c in n.children)


def skip(n):
    return n.tag in RAWTEXT or n.attrs.get('translate') == 'no' or n.attrs.get('data-i18n') == 'skip'


def segments(tree):
    """Liefert (start, end) der zu übersetzenden Bereiche im Quelltext."""
    spans = []
    def walk(n):
        if n.tag != '#root' and skip(n):
            return
        if n.tag not in ('#root', 'html', 'head', 'body') and n.tag != '#text' and not has_block(n):
            if LETTER.search(TAG.sub('', text_of(n))):
                spans.append((n.istart, n.iend))
            return
        for c in n.children:
            if c.tag == '#text':
                if n.tag not in ('#root', 'html', 'head') and LETTER.search(c.text):
                    spans.append((c.istart, c.iend))
            else:
                walk(c)
    walk(tree.root)
    return spans


def tokenize(seg):
    """Tags -> ⟦n⟧, Whitespace normalisieren. Liefert (schlüssel, text, tags, lead, trail)."""
    tags = []
    def rep(m):
        tags.append(m.group(0)); return f'⟦{len(tags) - 1}⟧'
    t = TAG.sub(rep, seg)
    lead = re.match(r'\s*', t).group(0); trail = re.search(r'\s*$', t).group(0)
    core = re.sub(r'\s+', ' ', t.strip())
    return core, tags, lead, trail


def detok(text, tags):
    return re.sub(r'⟦(\d+)⟧', lambda m: tags[int(m.group(1))] if int(m.group(1)) < len(tags) else '', text)


def key(core):
    return hashlib.sha1(core.encode('utf-8')).hexdigest()[:12]


def json_strings(obj, acc):
    if isinstance(obj, dict):
        for k, v in obj.items():
            if isinstance(v, str) and k in ('h1', 'lead', 'description', 'headline', 'serviceType') and LETTER.search(v):
                acc.append(v)
            else:
                json_strings(v, acc)
    elif isinstance(obj, list):
        for v in obj:
            json_strings(v, acc)


SCRIPT_JSON = re.compile(r'(<script type="application/(?:ld\+)?json"[^>]*>)(.*?)(</script>)', re.S)
TITLE = re.compile(r'(<title>)(.*?)(</title>)', re.S)
META = re.compile(r'(<meta (?:name="description"|property="og:title"|property="og:description") content=")([^"]*)(")')
ATTR = re.compile(r'\s(' + '|'.join(ATTRS) + r')="([^"]*)"')


def collect(src):
    """Alle übersetzbaren Texte einer Seite (für extract)."""
    out = []
    body = SCRIPT_JSON.sub(lambda m: m.group(1) + ' ' * len(m.group(2)) + m.group(3), src)  # JSON aus dem Baum halten
    tree = Tree(body)
    for a, b in segments(tree):
        core, tags, _, _ = tokenize(src[a:b])
        if core:
            out.append(core)
    for m in SCRIPT_JSON.finditer(src):
        try:
            acc = []; json_strings(json.loads(m.group(2)), acc); out += acc
        except Exception:
            pass
    for m in TITLE.finditer(src): out.append(m.group(2).strip())
    for m in META.finditer(src): out.append(m.group(2).strip())
    for m in ATTR.finditer(src):
        if LETTER.search(m.group(2)): out.append(m.group(2).strip())
    return out


def extract():
    os.makedirs(I18N, exist_ok=True)
    segs = {}
    for p in pages():
        for core in collect(open(p, encoding='utf-8').read()):
            segs.setdefault(key(core), core)
    fn = os.path.join(I18N, 'segments.json')
    json.dump(segs, open(fn, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    words = sum(len(TAG.sub('', v).split()) for v in segs.values())
    print(f'{len(segs)} Segmente, ca. {words} Wörter -> {fn}')


def build():
    tr = json.load(open(os.path.join(I18N, 'en.json'), encoding='utf-8'))
    missing = set()
    def T(core):
        k = key(core)
        if k in tr and tr[k]:
            return tr[k]
        missing.add(core); return core
    base = ''
    for p in pages():
        src = open(p, encoding='utf-8').read()
        m = re.search(r'data-base="([^"]*)"', src); base = m.group(1) if m else ''
        # 1) Textbereiche (von hinten ersetzen, damit Offsets stimmen)
        body = SCRIPT_JSON.sub(lambda m: m.group(1) + ' ' * len(m.group(2)) + m.group(3), src)
        tree = Tree(body)
        out = src
        for a, b in sorted(segments(tree), reverse=True):
            core, tags, lead, trail = tokenize(src[a:b])
            if not core:
                continue
            out = out[:a] + lead + detok(T(core), tags) + trail + out[b:]
        # 2) JSON (Varianten, strukturierte Daten)
        def js(m):
            try:
                obj = json.loads(m.group(2))
            except Exception:
                return m.group(0)
            if isinstance(obj, dict) and obj.get('@type') == 'FAQPage':
                fl = faq_ld(out)  # aus den bereits übersetzten FAQ-Blöcken neu bauen
                return m.group(1) + json.dumps(fl or obj, ensure_ascii=False) + m.group(3)
            def walk(o):
                if isinstance(o, dict):
                    r = {}
                    for k, v in o.items():
                        if isinstance(v, str) and k in ('h1', 'lead', 'description', 'headline', 'serviceType') and LETTER.search(v):
                            r[k] = T(v)
                        elif isinstance(v, str) and k in ('name', 'jobTitle', 'alternateName', 'abstract'):
                            r[k] = tr.get(key(v)) or v  # weich: nur übersetzen, wenn vorhanden (Eigennamen bleiben)
                        elif k == 'inLanguage':
                            r[k] = 'en'
                        elif isinstance(v, str) and k in ('url', '@id', 'item', 'mainEntityOfPage') and v.startswith('https://virtuellehelden.de/') and '/assets/' not in v and '/en/' not in v and not v.startswith('https://virtuellehelden.de/#') and v != 'https://virtuellehelden.de/':
                            r[k] = v.replace('https://virtuellehelden.de/', 'https://virtuellehelden.de/en/', 1)
                        else:
                            r[k] = walk(v)
                    return r
                if isinstance(o, list):
                    return [walk(v) for v in o]
                return o
            return m.group(1) + json.dumps(walk(obj), ensure_ascii=False) + m.group(3)
        out = SCRIPT_JSON.sub(js, out)
        # 3) Title, Meta, Attribute
        out = META.sub(lambda m: m.group(1) + T(m.group(2).strip()) + m.group(3), out)
        out = ATTR.sub(lambda m: f' {m.group(1)}="{T(m.group(2).strip())}"' if LETTER.search(m.group(2)) else m.group(0), out)
        # 4) Sprache, Links, Canonical
        rel = '/' + os.path.relpath(os.path.dirname(p), ROOT).replace(os.sep, '/') + '/'
        rel = '/' if rel == '/./' else rel
        out = out.replace('<html lang="de"', '<html lang="en"', 1)
        out = out.replace(f'data-base="{base}"', f'data-base="{base}/en"', 1)
        out = out.replace('content="de_DE"', 'content="en_GB"')
        out = re.sub(r'(<link rel="canonical" href="https://virtuellehelden\.de)/', r'\1/en/', out)
        out = re.sub(r'(<meta property="og:url" content="https://virtuellehelden\.de)/', r'\1/en/', out)
        # interne Seitenlinks -> /en/ (nicht: Assets, Sprachumschalter, bereits /en/)
        pre = re.escape(base)
        def link(m):
            attr, path = m.group(1), m.group(2)
            if path.startswith('assets/') or path.startswith('en/') or path.startswith('en"'):
                return m.group(0)
            return f'{attr}="{base}/en/{path}'
        out = re.sub(r'(href|action)="' + pre + r'/(?!/)([^"]*)', link, out)
        # Sprachumschalter: DE-Link zeigt auf die deutsche Seite, EN ist aktiv
        out = re.sub(r'<a class="lang__opt is-active" href="[^"]*" lang="de" hreflang="de" aria-current="true">DE</a><a class="lang__opt" href="[^"]*" lang="en" hreflang="en">EN</a>',
                     f'<a class="lang__opt" href="{base}{rel}" lang="de" hreflang="de">DE</a><a class="lang__opt is-active" href="{base}/en{rel}" lang="en" hreflang="en" aria-current="true">EN</a>', out)
        dst = os.path.join(ROOT, 'en', os.path.relpath(p, ROOT))
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        open(dst, 'w', encoding='utf-8').write(out)
    print(f'EN-Seiten gebaut: {len(pages())}' + (f' · {len(missing)} Texte ohne Übersetzung' if missing else ''))
    if missing:
        json.dump(sorted(missing), open(os.path.join(I18N, 'missing.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    {'extract': extract, 'build': build}[sys.argv[1] if len(sys.argv) > 1 else 'build']()
