#!/bin/sh
# Live-Seite für GitHub Pages bauen (aus dem letzten Commit) -> Ordner _live/
# Aufruf: VH_FORM_KEY=<Web3Forms-Key> ./live.sh
set -e
cd "$(dirname "$0")"; ROOT="$PWD"; T=$(mktemp -d)
git archive HEAD | tar -x -C "$T"
cd "$T"
VH_LAUNCH=1 VH_BASE= VH_KIT_FORM="${VH_KIT_FORM:-10370102}" python3 build.py | grep -E 'EN-Seiten|VOR DEM' || true
# GitHub Pages kennt keine 301: Weiterleitungsseiten für die alten Adressen
grep -E '^/' redirects.txt | while read -r alt neu rest; do
  mkdir -p ".$alt"
  printf '<!doctype html><html lang="de"><head><meta charset="utf-8"><title>Weiterleitung</title><link rel="canonical" href="https://virtuellehelden.de%s"><meta http-equiv="refresh" content="0; url=%s"></head><body><a href="%s">Weiter zur neuen Seite</a></body></html>' "$neu" "$neu" "$neu" > ".${alt}index.html"
done
rm -rf i18n i18n.py build.py linkcheck.py newsletter.py newsletter-vorlage.html LAUNCH.md live.sh redirects.txt .gitignore __pycache__
echo virtuellehelden.de > CNAME; touch .nojekyll
mkdir -p "$ROOT/_live"
rsync -a --delete --exclude .git "$T/" "$ROOT/_live/"
echo "Fertig: _live/"
