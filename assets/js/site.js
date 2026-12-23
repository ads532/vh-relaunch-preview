/* Virtuelle Helden: Navigation, Terminbuchung (TidyCal),
   Newsletter (Kit), Tracking über window.dataLayer (GTM im Live-Build). */
(function () {
  'use strict';
  var w = window, d = document;
  w.dataLayer = w.dataLayer || [];
  var SS = {
    get: function (k) { try { return JSON.parse(sessionStorage.getItem(k)); } catch (e) { return null; } },
    set: function (k, v) { try { sessionStorage.setItem(k, JSON.stringify(v)); } catch (e) {} }
  };
  var pageType = d.body.getAttribute('data-page') || 'page';
  var EN = d.documentElement.lang === 'en';
  function T(de, en) { return EN ? en : de; }
  var LOC = EN ? 'en-GB' : 'de-DE';
  var PREVIEW = !!d.querySelector('.topbar__preview');
  var BASE = d.documentElement.dataset.base || '';

  /* ---------- Demo-Tracking ---------- */
  var log = (PREVIEW && SS.get('vh_demo_events')) || [];
  function track(event, params) {
    var e = Object.assign({ event: event, page_type: pageType, page_path: location.pathname }, params || {});
    w.dataLayer.push(e);
    if (!PREVIEW) return; // Protokoll nur für das Vorschau-Panel
    log.push({ t: new Date().toLocaleTimeString(LOC), e: e });
    if (log.length > 40) log = log.slice(-40);
    SS.set('vh_demo_events', log);
    renderPanel();
  }
  w.vhTrack = track;

  /* ---------- Kampagnenparameter & Klick-IDs (Erstkontakt + letzter Kontakt) ----------
     Wird erst gespeichert, wenn Marketing erlaubt ist (§ 25 TDDDG). */
  var KEYS = ['utm_source', 'utm_medium', 'utm_campaign', 'utm_term', 'utm_content', 'gclid', 'gbraid', 'wbraid', 'msclkid'];
  function captureAttribution() {
    var c = readConsent();
    if (!c || !c.marketing) return;
    var q = new URLSearchParams(location.search), found = {};
    KEYS.forEach(function (k) { if (q.get(k)) found[k] = q.get(k); });
    var now = { landing_page: location.pathname, referrer: d.referrer || '(direkt)', ts: new Date().toISOString() };
    if (Object.keys(found).length) {
      var touch = Object.assign(now, found);
      if (!SS.get('vh_first_touch')) SS.set('vh_first_touch', touch);
      SS.set('vh_last_touch', touch);
    } else if (!SS.get('vh_first_touch')) {
      SS.set('vh_first_touch', now);
    }
  }
  captureAttribution();
  function attribution() { return { first: SS.get('vh_first_touch') || {}, last: SS.get('vh_last_touch') || SS.get('vh_first_touch') || {} }; }

  /* ---------- Navigation ---------- */
  var toggle = d.querySelector('.nav__toggle'), mnav = d.getElementById('mnav');
  if (toggle && mnav) toggle.addEventListener('click', function () {
    var open = mnav.classList.toggle('open');
    toggle.setAttribute('aria-expanded', open);
    toggle.setAttribute('aria-label', open ? T('Menü schließen', 'Close menu') : T('Menü öffnen', 'Open menu'));
  });
  d.querySelectorAll('.has-drop').forEach(function (li) {
    var b = li.querySelector('button');
    var t = null, viaHover = false;
    function setOpen(o) { clearTimeout(t); li.classList.toggle('open', o); b.setAttribute('aria-expanded', o); }
    /* Klick: bei Maus-Hover bleibt das Menü offen (kein versehentliches Zuklappen), sonst umschalten */
    b.addEventListener('click', function () { if (viaHover && li.classList.contains('open')) return; setOpen(!li.classList.contains('open')); });
    li.addEventListener('mouseenter', function () { viaHover = true; setOpen(true); });
    /* Beim Verlassen kurz warten, damit diagonale Mausbewegungen das Menü nicht schließen */
    li.addEventListener('mouseleave', function () { viaHover = false; clearTimeout(t); t = setTimeout(function () { setOpen(false); }, 400); });
    d.addEventListener('click', function (e) { if (!li.contains(e.target)) setOpen(false); });
    d.addEventListener('keydown', function (e) { if (e.key === 'Escape') { li.classList.remove('open'); b.setAttribute('aria-expanded', false); } });
  });

  /* Sticky-CTA (mobil), erscheint nach dem Hero */
  var sticky = d.querySelector('.sticky-cta'), hero = d.querySelector('.hero');
  if (sticky && hero && 'IntersectionObserver' in w) {
    new IntersectionObserver(function (en) { sticky.classList.toggle('show', !en[0].isIntersecting); }).observe(hero);
  }

  /* ---------- Klick-Tracking: CTAs & externe Ziele ---------- */
  d.addEventListener('click', function (e) {
    var a = e.target.closest('[data-cta], [data-outbound]');
    if (!a) return;
    if (a.hasAttribute('data-outbound')) {
      track('outbound_click', { destination: a.getAttribute('data-outbound'), link_url: a.href, link_text: a.textContent.trim() });
    } else {
      track('cta_click', { cta_text: a.textContent.trim(), cta_location: a.getAttribute('data-cta'), link_url: a.getAttribute('href') });
    }
  });

  /* ---------- Einstiegs-Varianten (Message-Match für Landingpages) ----------
     z. B. /google-ads-agentur/?einstieg=betreuung  -> passende H1/Einleitung zur Anzeige */
  var variants = d.getElementById('hero-variants');
  if (variants) {
    var key = new URLSearchParams(location.search).get('einstieg');
    try {
      var map = JSON.parse(variants.textContent);
      if (key && map[key]) {
        var h1 = d.querySelector('[data-hero-h1]'), ld = d.querySelector('[data-hero-lead]');
        if (h1) h1.innerHTML = map[key].h1;
        if (ld) ld.textContent = map[key].lead;
        track('landing_variant', { variant: key });
      }
    } catch (err) {}
  }

  /* ---------- Terminbuchung: TidyCal, lädt erst nach Klick ----------
     Nach der Buchung leitet TidyCal auf /danke/?typ=termin weiter (in TidyCal eingestellt). */
  d.querySelectorAll('[data-booking]').forEach(function (booking) {
    var btn = booking.querySelector('[data-booking-open]'), cal = booking.querySelector('[data-booking-cal]');
    function pending() {
      SS.set('vh_lead', { lead_id: 'VH-T-' + Date.now().toString(36).toUpperCase(), type: 'termin',
        service: new URLSearchParams(location.search).get('leistung') || '(keine Angabe)', source_page: location.pathname,
        attribution: attribution(), crm_stage: 'Termin gebucht' });
    }
    var ext = booking.querySelector('[data-booking-ext]');
    if (ext) ext.addEventListener('click', function () { pending(); track('booking_start', { tool: 'tidycal', mode: 'new_tab' }); });
    if (!btn) return;
    btn.addEventListener('click', function () {
      pending();
      cal.hidden = false; btn.hidden = true;
      cal.innerHTML = '<p class="booking__load" role="status">' + T('Kalender wird geladen …', 'Loading calendar …') + '</p><div class="tidycal-embed" data-path="' + booking.getAttribute('data-tidycal') + '"></div>';
      var sc = d.createElement('script'); sc.src = 'https://asset-tidycal.b-cdn.net/js/embed.js'; sc.async = true;
      d.body.appendChild(sc);
      track('booking_start', { tool: 'tidycal', mode: 'embed' });
    });
  });

  /* ---------- Danke-Seite: Lead-Conversion genau einmal ---------- */
  var thanks = d.querySelector('[data-thanks]');
  if (thanks) {
    var lead = SS.get('vh_lead'), typ = new URLSearchParams(location.search).get('typ');
    // Terminbuchung: TidyCal leitet hierher weiter, auch wenn die Buchung in einem anderen Tab lief
    if (typ === 'termin' && (!lead || lead.type !== 'termin')) lead = { lead_id: 'VH-T-' + Date.now().toString(36).toUpperCase(), type: 'termin', service: '(keine Angabe)', source_page: 'tidycal', attribution: attribution(), crm_stage: 'Termin gebucht' };
    var fired = SS.get('vh_fired') || [];
    if (typ === 'termin' && lead) {
      if (fired.indexOf(lead.lead_id) === -1) {
        track('generate_lead', { lead_type: 'booking_completed', lead_id: lead.lead_id, service: lead.service, transaction_id: lead.lead_id });
        fired.push(lead.lead_id); SS.set('vh_fired', fired); SS.set('vh_lead', lead);
      } else {
        track('generate_lead_skipped', { reason: 'bereits gezählt (Reload)', lead_id: lead.lead_id });
      }
      var tb = d.getElementById('demo-lead-table');
      if (tb) {
        var a = lead.attribution || {}, l = a.last || {}, f = a.first || {};
        var rows = [
          [T('Lead-ID (Deduplizierung)', 'Lead ID (deduplication)'), lead.lead_id], [T('Art', 'Type'), T('Erstgespräch gebucht', 'Intro call booked')],
          [T('Leistung', 'Service'), lead.service], [T('Ausgangsseite', 'Source page'), lead.source_page],
          [T('Erster Kontakt', 'First touch'), (f.utm_source || f.referrer || '-') + ' → ' + (f.landing_page || '-')],
          [T('Letzter Kontakt', 'Last touch'), [l.utm_source, l.utm_medium, l.utm_campaign].filter(Boolean).join(' / ') || T('(keine Kampagnenparameter)', '(no campaign parameters)')],
          [T('Klick-ID', 'Click ID'), l.gclid ? 'gclid: ' + l.gclid : l.msclkid ? 'msclkid: ' + l.msclkid : l.gbraid ? 'gbraid: ' + l.gbraid : l.wbraid ? 'wbraid: ' + l.wbraid : '-'],
          [T('CRM-Stufe', 'CRM stage'), lead.crm_stage + T(' → qualifiziert → Kunde gewonnen', ' → qualified → customer won')]
        ];
        tb.innerHTML = rows.map(function (r) { return '<tr><td>' + r[0] + '</td><td>' + String(r[1]).replace(/</g, '&lt;') + '</td></tr>'; }).join('');
      }
    }
  }

  /* ---------- News-Filter ---------- */
  var filter = d.querySelector('[data-filter]');
  if (filter) filter.addEventListener('click', function (e) {
    var c = e.target.closest('.chip'); if (!c) return;
    filter.querySelectorAll('.chip').forEach(function (x) { x.setAttribute('aria-pressed', x === c); });
    var cat = c.textContent.trim(), all = c === filter.querySelector('.chip');
    d.querySelectorAll('.post[data-cat]').forEach(function (p) { p.hidden = !all && p.dataset.cat.toLowerCase() !== cat.toLowerCase(); });
  });


  /* ---------- Cookie-Banner & Consent Mode v2 ----------
     Auswahl in localStorage (vh_consent). Standard ist "abgelehnt" (siehe <head>). */
  var cc = d.getElementById('cc');
  function readConsent() { try { return JSON.parse(localStorage.getItem('vh_consent')); } catch (e) { return null; } }
  function applyConsent(c) {
    var g = function (on) { return on ? 'granted' : 'denied'; };
    if (typeof w.gtag === 'function') w.gtag('consent', 'update', { analytics_storage: g(c.statistics), ad_storage: g(c.marketing), ad_user_data: g(c.marketing), ad_personalization: g(c.marketing) });
    if (w.uetq) w.uetq.push('consent', 'update', { ad_storage: g(c.marketing) });
    if (typeof w.oaiq === 'function') w.oaiq('consent', !!c.marketing);
  }
  // Beim Widerruf die Cookies der abgewählten Dienste löschen
  function clearCookies(re) {
    d.cookie.split(';').forEach(function (x) {
      var n = x.split('=')[0].trim(); if (!re.test(n)) return;
      ['', ';domain=' + location.hostname, ';domain=.' + location.hostname.replace(/^www\./, '')].forEach(function (dom) { d.cookie = n + '=;path=/;max-age=0' + dom; });
    });
  }
  function saveConsent(c) {
    var old = readConsent() || {}, changed = !!old.statistics !== !!c.statistics || !!old.marketing !== !!c.marketing;
    c.v = 1; c.ts = new Date().toISOString();
    try { localStorage.setItem('vh_consent', JSON.stringify(c)); } catch (e) {}
    applyConsent(c); captureAttribution(); closeCC();
    if (!c.marketing) { try { sessionStorage.removeItem('vh_first_touch'); sessionStorage.removeItem('vh_last_touch'); } catch (e) {} }
    if (!c.statistics) clearCookies(/^_ga/);
    if (!c.marketing) clearCookies(/^(_gcl|__oppref|__obref)/);
    clearCookies(/^__oaiq_consent/); // alte Ablehnung im Pixel zurücksetzen, die Auswahl steht in vh_consent
    // Läuft der Tag Manager schon, greift die neue Auswahl erst nach dem Neuladen vollständig
    if (w.vhGTM && changed) { location.reload(); return; }
    if ((c.statistics || c.marketing) && w.vhLoadGTM) w.vhLoadGTM(c);
    track('consent_update', { statistics: !!c.statistics, marketing: !!c.marketing });
  }
  function openCC(withPrefs) {
    if (!cc) return;
    var c = readConsent() || {};
    cc.querySelector('[name="statistics"]').checked = !!c.statistics;
    cc.querySelector('[name="marketing"]').checked = !!c.marketing;
    showPrefs(!!withPrefs);
    cc.hidden = false; d.body.classList.add('cc-open');
  }
  function closeCC() { if (cc) { cc.hidden = true; d.body.classList.remove('cc-open'); } }
  function showPrefs(on) {
    cc.querySelector('#cc-prefs').hidden = !on;
    cc.querySelector('[data-cc="save"]').hidden = !on;
    cc.querySelector('[data-cc="settings"]').setAttribute('aria-expanded', on);
  }
  if (cc) {
    if (!readConsent()) openCC(false);
    cc.addEventListener('click', function (e) {
      var b = e.target.closest('[data-cc]'); if (!b) return;
      var a = b.getAttribute('data-cc');
      if (a === 'all') saveConsent({ statistics: true, marketing: true });
      if (a === 'necessary') saveConsent({ statistics: false, marketing: false });
      if (a === 'settings') showPrefs(cc.querySelector('#cc-prefs').hidden);
      if (a === 'save') saveConsent({ statistics: cc.querySelector('[name="statistics"]').checked, marketing: cc.querySelector('[name="marketing"]').checked });
    });
  }
  d.addEventListener('click', function (e) { if (e.target.closest('[data-cc-open]')) { e.preventDefault(); openCC(true); } });

  /* ---------- Newsletter „Bleib am Ball“ (Kit, Double-Opt-in) ---------- */
  d.querySelectorAll('form[data-nl]').forEach(function (form) {
    var msg = form.querySelector('.nl__msg'), btn = form.querySelector('[type="submit"]');
    function say(t, err) { msg.textContent = t; msg.hidden = false; msg.classList.toggle('is-err', !!err); }
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var em = form.querySelector('[name="email_address"]');
      if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test((em.value || '').trim())) { say(T('Bitte gib eine gültige E-Mail-Adresse an.', 'Please enter a valid email address.'), true); em.focus(); return; }
      var id = form.getAttribute('data-nl');
      if (!id) { say(T('Vorschau: Die Anmeldung wird zum Launch mit Kit verbunden.', 'Preview: sign-up will be connected to Kit at launch.')); track('newsletter_signup_preview', { location: form.dataset.loc }); return; }
      btn.disabled = true;
      fetch('https://app.kit.com/forms/' + id + '/subscriptions', { method: 'POST', headers: { Accept: 'application/json' }, body: new FormData(form) })
        .then(function (r) { return r.json(); })
        .then(function (j) {
          if (j && j.status === 'success') {
            form.querySelectorAll('input,button').forEach(function (x) { x.hidden = x.type !== 'hidden' ? true : x.hidden; });
            form.querySelectorAll('label,.privacy').forEach(function (x) { x.hidden = true; });
            say(T('Fast geschafft: Bitte bestätige deine Anmeldung über den Link in der E-Mail, die wir dir gerade geschickt haben.', 'Almost done: please confirm via the link in the email we just sent you.'));
            track('newsletter_signup', { location: form.dataset.loc, newsletter: 'bleib_am_ball' });
          } else if (j && j.status === 'quarantined' && /^https:\/\/app\.kit\.com\//.test(j.url || '')) {
            // Kit verlangt eine kurze Sicherheitsprüfung (Captcha), danach läuft die Anmeldung dort weiter
            say(T('Noch ein kurzer Schritt: Wir leiten dich zur Sicherheitsprüfung weiter.', 'One more quick step: we are taking you to a security check.'));
            track('newsletter_security_check', { location: form.dataset.loc });
            location.href = j.url;
          } else throw 0;
        })
        .catch(function () { btn.disabled = false; say(T('Das hat leider nicht geklappt. Bitte versuch es gleich noch einmal.', 'Sorry, that did not work. Please try again.'), true); });
    });
  });

  /* ---------- Vorschau-Panel (nur in der Vorschau, nicht im Live-Build) ---------- */
  var panel;
  function renderPanel() {
    if (!panel) return;
    panel.querySelector('.dt__count').textContent = log.length;
    panel.querySelector('ol').innerHTML = log.slice().reverse().map(function (x) {
      var p = Object.assign({}, x.e); delete p.page_path; delete p.page_type; var ev = p.event; delete p.event;
      return '<li><b>' + ev + '</b> <span class="muted">' + x.t + '</span><br><code>' + JSON.stringify(p).replace(/</g, '&lt;') + '</code></li>';
    }).join('') || '<li class="muted">' + T('Noch keine Events. Klick einen Button an.', 'No events yet. Click a button.') + '</li>';
  }
  if (!PREVIEW) return;
  panel = d.createElement('div'); panel.className = 'dt';
  panel.innerHTML = '<button type="button" class="dt__btn" aria-expanded="false" aria-controls="dt-panel">Tracking <span class="dt__count">0</span></button>' +
    '<div class="dt__panel" id="dt-panel" role="region" aria-label="' + T('Demo-Tracking-Protokoll', 'Demo tracking log') + '"><h4>' + T('Demo: Events im dataLayer', 'Demo: events in the dataLayer') + '</h4>' +
    '<p class="muted" style="margin:0 0 8px">' + T('Vorschau: GTM ist erst im Live-Build aktiv. Leads zählen erst auf /danke/.', 'Preview: GTM only runs in the live build. Leads only count on the thank-you page.') + '</p><ol></ol>' +
    '<label><input type="checkbox" id="dt-fail"> ' + T('Versandfehler simulieren', 'Simulate send error') + '</label>' +
    '<p style="margin:8px 0 0"><a href="' + (d.documentElement.dataset.base || '') + '/google-ads-agentur/?utm_source=google&utm_medium=cpc&utm_campaign=demo_betreuung&gclid=DEMO123&einstieg=betreuung">' + T('Test: Einstieg über Google-Anzeige', 'Test: arrival via Google ad') + '</a></p></div>';
  d.body.appendChild(panel);
  panel.querySelector('.dt__btn').addEventListener('click', function () {
    var o = panel.classList.toggle('open'); this.setAttribute('aria-expanded', o);
  });
  renderPanel();
  track('page_view_demo', {});
})();
