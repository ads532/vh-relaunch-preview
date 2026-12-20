# Launch-Checkliste virtuellehelden.de

## Bauen
```
VH_LAUNCH=1 VH_BASE= python3 build.py
```
Damit werden die Seiten indexierbar (`index, follow`), die Vorschau-Leiste fällt weg und
`robots.txt` erlaubt Suchmaschinen und KI-Crawler (Googlebot, Bingbot, GPTBot, OAI-SearchBot,
ClaudeBot, PerplexityBot …). `sitemap.xml` (mit lastmod + hreflang) und `llms.txt` liegen im Root.

## Vor dem Launch erledigen
- [ ] Impressum: USt-IdNr. und Telefonnummer ergänzen, rechtlich prüfen lassen
- [ ] Datenschutzerklärung auf die Virtuelle Helden Ltd umstellen
- [ ] Beitragsdaten in `NEWS` (build.py, Feld `date`) auf den echten Veröffentlichungstag setzen
- [ ] KI-Kanäle prüfen (`STAND`, `KI_CHANNELS`, OpenAI-Fakten) und `UPDATED` setzen
- [ ] LinkedIn-Profile von Christoph und Olla in `PERSON_CHR` / `PERSON_OLLA` → `sameAs` eintragen
- [ ] Formular und Buchung an echtes Backend / TidyCal anbinden, Cookie-Banner an GTM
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
