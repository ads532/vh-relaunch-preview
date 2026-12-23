#!/bin/sh
# Live-Paket für den Webspace bauen (aus dem letzten Commit): VH_FORM_KEY=<Key> ./live.sh
set -e
cd "$(dirname "$0")"; ROOT="$PWD"; T=$(mktemp -d)
git archive HEAD | tar -x -C "$T"
cd "$T"
VH_LAUNCH=1 VH_BASE= VH_KIT_FORM="${VH_KIT_FORM:-10370102}" python3 build.py | grep -E 'EN-Seiten|VOR DEM' || true
cat > .htaccess <<'H'
Redirect 301 /setup-management/ /google-ads-agentur/
Redirect 301 /kostenlose-beratung/ /kontakt/
Redirect 301 /leistungen/ /sea/
Redirect 301 /ki-sichtbarkeit/ /ki-ads/
H
rm -rf i18n i18n.py build.py linkcheck.py newsletter.py newsletter-vorlage.html LAUNCH.md live.sh redirects.txt .gitignore .nojekyll __pycache__
rm -f "$ROOT/virtuellehelden-live.zip"; zip -qr "$ROOT/virtuellehelden-live.zip" .
echo "Fertig: virtuellehelden-live.zip"
