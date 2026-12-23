# Launch-Checkliste virtuellehelden.de

## Bauen
```
VH_LAUNCH=1 VH_BASE= VH_FORM_KEY=<Web3Forms-Key> VH_KIT_FORM=<Kit-Formular-ID> python3 build.py
```
Im Live-Build zusätzlich aktiv: Google Tag Manager `GTM-TG554BS` (enthält GA4 `G-LJTFRCE618`
und die Google-Ads-Conversions), Search-Console-Verifizierung per Meta-Tag (bestehende Property).
Die Vorschau lädt GTM bewusst nicht, damit keine Testdaten in GA4 und Google Ads landen.
Damit werden die Seiten indexierbar (`index, follow`), die Vorschau-Leiste fällt weg und
`robots.txt` erlaubt Suchmaschinen und KI-Crawler (Googlebot, Bingbot, GPTBot, OAI-SearchBot,
ClaudeBot, PerplexityBot …). `sitemap.xml` (mit lastmod + hreflang) und `llms.txt` liegen im Root.

## Vor dem Launch erledigen
- [ ] Impressum: USt-IdNr. und Telefonnummer ergänzen, rechtlich prüfen lassen
- [ ] Datenschutzerklärung auf die Virtuelle Helden Ltd umstellen
- [ ] Beitragsdaten in `NEWS` (build.py, Feld `date`) auf den echten Veröffentlichungstag setzen
- [ ] KI-Kanäle prüfen (`STAND`, `KI_CHANNELS`, OpenAI-Fakten) und `UPDATED` setzen
- [ ] LinkedIn-Profile von Christoph und Olla in `PERSON_CHR` / `PERSON_OLLA` → `sameAs` eintragen
- [ ] Kontaktformular: bei web3forms.com mit der Empfänger-Adresse einen Access Key anlegen → `VH_FORM_KEY`
      (ohne Key öffnet das Formular als Rückfall das E-Mail-Programm)
- [ ] Newsletter „Bleib am Ball“ in Kit (gleiches Konto wie „Der Spielplan“ von Ads-Helden):
      - [x] Formular „VH SEA-News“ mit Double-Opt-in, ID 10370102 → beim Live-Build `VH_KIT_FORM=10370102`
      - [x] Trennung über Segmente: „VH SEA-News“ (ID 619763) und „Ads-Helden“ (Landingpage „Adshelden LM LP“).
            Regeln (automatisches Taggen) gibt es im kostenlosen Tarif nicht
      - [x] Bestätigungsmail und Erfolgsmeldung in Kit auf Deutsch (Absender bleibt info@adshelden.de)
      - [x] Footer-Adresse in Kit: Virtuelle Helden Ltd, Paphos (gilt fürs ganze Konto, auch Ads-Helden)
      - [ ] Nach dem Launch in Kit beim Formular eintragen: „After confirming redirect to“ → `https://virtuellehelden.de/newsletter/bestaetigt/`
            (Seite ist gebaut, noindex, nicht in der Sitemap)
      - [ ] Klären, ob eine Abmeldung für das ganze Konto gilt
      - [x] E-Mail-Design: Kit-Vorlage „Bleib am Ball“ (HTML in newsletter-vorlage.html)
      - [ ] Direkt nach dem Launch: in der Kit-Vorlage „Bleib am Ball“ alle Adressen von ads532.github.io/vh-relaunch-preview
            auf virtuellehelden.de umstellen (Logo, Startseite, „Alle Ausgaben“), dann `python3 newsletter.py --entwurf`
            (stellt Bild und Links der Ausgabe automatisch um)
      - [ ] adshelden.de in Kit als Absender-Domain verifizieren (bisher keine Domain verifiziert, DNS nötig)
      - [ ] Kit-AV-Vertrag abschließen, Kit in der Datenschutzerklärung nennen
- [ ] TidyCal (heldenhafte/beratung): nach der Buchung weiterleiten auf `https://virtuellehelden.de/danke/?typ=termin`
- [ ] GTM: Trigger für die neue Seite prüfen. Lead-Conversion = Event `generate_lead` (feuert nur auf /danke/),
      Newsletter = `newsletter_signup` (kein Lead). Alte Trigger der WordPress-Seite (Formular-Plugin, Borlabs) entfernen
- [ ] GTM: Consent Mode v2 ist im Seitenkopf vorbereitet (Standard „abgelehnt“, Banner setzt „granted“)
- [ ] Search Console: nach dem Launch neue Sitemap einreichen, alte URLs per 301 umleiten
- [ ] Schriften lokal hosten (statt Google Fonts)
- [ ] 301-Weiterleitungen aus `redirects.txt` einrichten
- [ ] Google Search Console + Bing Webmaster Tools: Sitemap einreichen (Bing speist auch ChatGPT-Suche)

## Sichtbarkeit außerhalb der Website (wichtig für ChatGPT & Co.)
KI-Assistenten nennen vor allem Anbieter, die auch in unabhängigen Quellen auftauchen.
- [ ] Google-Unternehmensprofil anlegen/pflegen, Bewertungen von Kunden sammeln
- [ ] Profile mit gleichen Angaben: LinkedIn-Unternehmensseite, Google-Partner-Profil, Branchenverzeichnisse (z. B. OMR Reviews, Agenturverzeichnisse)
- [ ] Bewertungen auf einem unabhängigen Portal (z. B. ProvenExpert, Trustpilot, OMR Reviews)
- [ ] Gastbeiträge, Podcasts, Interviews zu „Werbung in ChatGPT“ und „Google Ads Coaching“
- [ ] adshelden.de und ugcbyolla.de auf virtuellehelden.de verlinken (und umgekehrt, ist schon drin)
- [ ] Alle paar Monate in ChatGPT, Perplexity und Gemini testen: „Wer bietet Google Ads Coaching an?“, „OpenAI Ads Agentur Deutschland“

## Wöchentliche SEA-News „Bleib am Ball“
- Neue Ausgabe = neuer Eintrag ganz oben in `NEWS` (cat `SEA-News`, cover `cover-sea-news-woche.webp`)
  plus Text in `ARTICLES` (Aufbau wie KW 51/2026: Meldung, „Unsere Einschätzung“, Quelle)
- Slug immer `sea-news-kw-<Woche>-<Jahr>`, dann erscheint die Ausgabe automatisch im Archiv auf `/newsletter/`
- `python3 newsletter.py` erzeugt die Mail-Vorschau, `--entwurf` legt sie als Entwurf in Kit an
  (braucht `VH_KIT_KEY`, geht immer an das Segment „VH SEA-News“). Erst Beitrag veröffentlichen, dann in Kit prüfen und senden
- Vor jedem Hochladen `python3 linkcheck.py` (alle Links der Website). `newsletter.py` prüft die Links der Mail selbst
  und legt bei einem kaputten Link keinen Entwurf an
- Nachgetragene Ausgaben: Feld `week` setzen, `date` bleibt der echte Veröffentlichungstag
