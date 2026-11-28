/* Virtuelle Helden – Relaunch-Entwurf: Navigation, Formular, Demo-Buchung, Demo-Tracking
   DEMO: Es werden keine Daten versendet. Events landen nur in window.dataLayer + Demo-Panel. */
(function () {
  'use strict';
  var w = window, d = document;
  w.dataLayer = w.dataLayer || [];
  var SS = {
    get: function (k) { try { return JSON.parse(sessionStorage.getItem(k)); } catch (e) { return null; } },
    set: function (k, v) { try { sessionStorage.setItem(k, JSON.stringify(v)); } catch (e) {} }
  };
  var pageType = d.body.getAttribute('data-page') || 'page';

  /* ---------- Demo-Tracking ---------- */
  var log = SS.get('vh_demo_events') || [];
  function track(event, params) {
    var e = Object.assign({ event: event, page_type: pageType, page_path: location.pathname }, params || {});
    w.dataLayer.push(e);
    log.push({ t: new Date().toLocaleTimeString('de-DE'), e: e });
    if (log.length > 40) log = log.slice(-40);
    SS.set('vh_demo_events', log);
    renderPanel();
  }
  w.vhTrack = track;

  /* ---------- Kampagnenparameter & Klick-IDs (Erstkontakt + letzter Kontakt) ---------- */
  var KEYS = ['utm_source', 'utm_medium', 'utm_campaign', 'utm_term', 'utm_content', 'gclid', 'gbraid', 'wbraid', 'msclkid'];
  (function captureAttribution() {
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
  })();
  function attribution() { return { first: SS.get('vh_first_touch') || {}, last: SS.get('vh_last_touch') || SS.get('vh_first_touch') || {} }; }

  /* ---------- Navigation ---------- */
  var toggle = d.querySelector('.nav__toggle'), mnav = d.getElementById('mnav');
  if (toggle && mnav) toggle.addEventListener('click', function () {
    var open = mnav.classList.toggle('open');
    toggle.setAttribute('aria-expanded', open);
    toggle.setAttribute('aria-label', open ? 'Menü schließen' : 'Menü öffnen');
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
     z. B. /setup-management/?einstieg=betreuung  -> passende H1/Einleitung zur Anzeige */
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

  /* ---------- Anfrageformular ---------- */
  var MSG = {
    name: 'Bitte gib deinen Namen an, damit wir wissen, wen wir ansprechen.',
    email_empty: 'Bitte gib deine E-Mail-Adresse an, damit wir dir antworten können.',
    email_bad: 'Diese E-Mail-Adresse sieht unvollständig aus. Beispiel: name@firma.de',
    message: 'Beschreib dein Vorhaben kurz in ein, zwei Sätzen (mindestens 20 Zeichen).',
    website: 'Die Website-Adresse sieht ungewöhnlich aus. Beispiel: www.firma.de – oder lass das Feld leer.',
    send: 'Das hat leider nicht geklappt. Bitte versuch es gleich noch einmal oder schreib uns direkt an info@virtuellehelden.de.'
  };
  d.querySelectorAll('form[data-lead-form]').forEach(function (form) {
    var started = false, sel = form.querySelector('select[name="leistung"]');
    // Leistung vorwählen: ?leistung=… oder data-preselect der Seite
    var pre = new URLSearchParams(location.search).get('leistung') || form.getAttribute('data-preselect');
    if (sel && pre && sel.querySelector('option[value="' + pre + '"]')) sel.value = pre;

    form.addEventListener('focusin', function () {
      if (!started) { started = true; track('form_start', { form_id: form.id, service: sel ? sel.value : '' }); }
    });
    function setErr(input, msg) {
      var err = d.getElementById(input.id + '-err');
      input.setAttribute('aria-invalid', msg ? 'true' : 'false');
      if (err) { err.textContent = msg || ''; err.classList.toggle('show', !!msg); }
    }
    function validate(input) {
      var v = (input.value || '').trim(), n = input.name, m = '';
      if (n === 'name' && v.length < 2) m = MSG.name;
      if (n === 'email') m = !v ? MSG.email_empty : (/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(v) ? '' : MSG.email_bad);
      if (n === 'nachricht' && v.length < 20) m = MSG.message;
      if (n === 'website' && v && !/^(https?:\/\/)?[\w-]+(\.[\w-]+)+\S*$/.test(v)) m = MSG.website;
      setErr(input, m); return !m;
    }
    form.querySelectorAll('input,textarea').forEach(function (i) {
      i.addEventListener('blur', function () { if (i.value || i.getAttribute('aria-invalid') === 'true') validate(i); });
      i.addEventListener('input', function () { if (i.getAttribute('aria-invalid') === 'true') validate(i); });
    });
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var bad = [];
      form.querySelectorAll('input[name],textarea[name]').forEach(function (i) { if (i.type !== 'hidden' && !validate(i)) bad.push(i); });
      var sum = form.querySelector('.form__summary');
      if (bad.length) {
        sum.innerHTML = '<strong>Fast geschafft:</strong> Bitte prüf ' + (bad.length === 1 ? 'noch ein Feld' : 'noch ' + bad.length + ' Felder') + '.';
        sum.classList.add('show'); bad[0].focus();
        track('form_validation_error', { form_id: form.id, fields: bad.map(function (b) { return b.name; }).join(',') });
        return;
      }
      sum.classList.remove('show');
      var btn = form.querySelector('[type="submit"]');
      btn.disabled = true; btn.textContent = 'Wird gesendet …';
      setTimeout(function () { // DEMO: hier später fetch() an Formular-Backend / CRM
        if (d.getElementById('dt-fail') && d.getElementById('dt-fail').checked) {
          sum.innerHTML = MSG.send; sum.classList.add('show');
          btn.disabled = false; btn.innerHTML = 'Anfrage senden <span class="arr" aria-hidden="true">→</span>';
          track('form_submit_failed', { form_id: form.id }); return;
        }
        var data = new FormData(form);
        var lead = {
          lead_id: 'VH-' + Date.now().toString(36).toUpperCase(),
          type: 'anfrage', name: data.get('name'), service: data.get('leistung') || '(keine Angabe)',
          website: data.get('website') || '', source_page: location.pathname, attribution: attribution(),
          crm_stage: 'Anfrage eingegangen'
        };
        SS.set('vh_lead', lead); // keine personenbezogenen Daten in der URL
        location.href = (d.documentElement.dataset.base || '') + '/danke/?typ=anfrage';
      }, 700);
    });
  });

  /* ---------- Demo-Terminbuchung (ersetzt später TidyCal) ---------- */
  var booking = d.querySelector('[data-booking]');
  if (booking) {
    var daysEl = booking.querySelector('.days'), slotsEl = booking.querySelector('.slots'), confirm = booking.querySelector('[data-confirm]'), chosen = {};
    var base = new Date(); var added = 0, dt = new Date(base);
    var wd = ['So', 'Mo', 'Di', 'Mi', 'Do', 'Fr', 'Sa'];
    while (added < 6) {
      dt.setDate(dt.getDate() + 1);
      if (dt.getDay() === 0 || dt.getDay() === 6) continue;
      var b = d.createElement('button'); b.type = 'button'; b.className = 'day'; b.setAttribute('aria-pressed', 'false');
      b.dataset.date = dt.toLocaleDateString('de-DE', { weekday: 'long', day: 'numeric', month: 'long' });
      b.innerHTML = wd[dt.getDay()] + '<b>' + dt.getDate() + '.</b>' + (dt.getMonth() + 1) + '.';
      daysEl.appendChild(b); added++;
    }
    daysEl.addEventListener('click', function (e) {
      var b = e.target.closest('.day'); if (!b) return;
      daysEl.querySelectorAll('.day').forEach(function (x) { x.setAttribute('aria-pressed', x === b); });
      chosen.date = b.dataset.date; chosen.time = null; confirm.disabled = true;
      slotsEl.innerHTML = '';
      ['09:00', '10:30', '13:00', '14:30', '16:00', '17:30'].forEach(function (t, i) {
        if ((b.textContent.length + i) % 4 === 0) return; // ein paar Slots "belegt"
        var s = d.createElement('button'); s.type = 'button'; s.className = 'slot'; s.textContent = t + ' Uhr'; s.setAttribute('aria-pressed', 'false');
        slotsEl.appendChild(s);
      });
      if (!booking.dataset.started) { booking.dataset.started = 1; track('booking_start', { tool: 'demo (später TidyCal)' }); }
    });
    slotsEl.addEventListener('click', function (e) {
      var s = e.target.closest('.slot'); if (!s) return;
      slotsEl.querySelectorAll('.slot').forEach(function (x) { x.setAttribute('aria-pressed', x === s); });
      chosen.time = s.textContent; confirm.disabled = false;
    });
    confirm.addEventListener('click', function () {
      if (!chosen.date || !chosen.time) return;
      track('booking_click', { note: 'zählt noch NICHT als Lead' });
      SS.set('vh_lead', {
        lead_id: 'VH-T-' + Date.now().toString(36).toUpperCase(), type: 'termin', date: chosen.date, time: chosen.time,
        service: (d.querySelector('select[name="leistung"]') || {}).value || '(keine Angabe)', source_page: location.pathname,
        attribution: attribution(), crm_stage: 'Anfrage eingegangen'
      });
      location.href = (d.documentElement.dataset.base || '') + '/danke/?typ=termin';
    });
  }

  /* ---------- Danke-Seite: Lead-Conversion genau einmal ---------- */
  var thanks = d.querySelector('[data-thanks]');
  if (thanks) {
    var lead = SS.get('vh_lead'), typ = new URLSearchParams(location.search).get('typ') || 'anfrage';
    var fired = SS.get('vh_fired') || [];
    d.querySelectorAll('[data-typ]').forEach(function (el) { el.hidden = el.getAttribute('data-typ') !== typ; });
    if (lead) {
      d.querySelectorAll('[data-lead-name]').forEach(function (el) { el.textContent = lead.name ? ', ' + lead.name.split(' ')[0] : ''; });
      d.querySelectorAll('[data-lead-when]').forEach(function (el) { el.textContent = lead.date ? lead.date + ', ' + lead.time : ''; });
      if (fired.indexOf(lead.lead_id) === -1) {
        track('generate_lead', { lead_type: typ === 'termin' ? 'booking_completed' : 'form_submit_confirmed', lead_id: lead.lead_id, service: lead.service, transaction_id: lead.lead_id });
        fired.push(lead.lead_id); SS.set('vh_fired', fired);
      } else {
        track('generate_lead_skipped', { reason: 'bereits gezählt (Reload)', lead_id: lead.lead_id });
      }
      var tb = d.getElementById('demo-lead-table');
      if (tb) {
        var a = lead.attribution || {}, l = a.last || {}, f = a.first || {};
        var rows = [
          ['Lead-ID (Deduplizierung)', lead.lead_id], ['Art', typ === 'termin' ? 'Erstgespräch gebucht' : 'Schriftliche Anfrage'],
          ['Leistung', lead.service], ['Ausgangsseite', lead.source_page],
          ['Erster Kontakt', (f.utm_source || f.referrer || '–') + ' → ' + (f.landing_page || '–')],
          ['Letzter Kontakt', [l.utm_source, l.utm_medium, l.utm_campaign].filter(Boolean).join(' / ') || '(keine Kampagnenparameter)'],
          ['Klick-ID', l.gclid ? 'gclid: ' + l.gclid : l.msclkid ? 'msclkid: ' + l.msclkid : l.gbraid ? 'gbraid: ' + l.gbraid : l.wbraid ? 'wbraid: ' + l.wbraid : '–'],
          ['CRM-Stufe', lead.crm_stage + ' → qualifiziert → Kunde gewonnen']
        ];
        tb.innerHTML = rows.map(function (r) { return '<tr><td>' + r[0] + '</td><td>' + String(r[1]).replace(/</g, '&lt;') + '</td></tr>'; }).join('');
      }
    } else {
      d.querySelectorAll('[data-lead-name]').forEach(function (el) { el.textContent = ''; });
    }
  }

  /* ---------- News-Filter ---------- */
  var filter = d.querySelector('[data-filter]');
  if (filter) filter.addEventListener('click', function (e) {
    var c = e.target.closest('.chip'); if (!c) return;
    filter.querySelectorAll('.chip').forEach(function (x) { x.setAttribute('aria-pressed', x === c); });
    var cat = c.textContent.trim();
    d.querySelectorAll('.post[data-cat]').forEach(function (p) { p.hidden = cat !== 'Alle' && p.dataset.cat !== cat; });
  });

  /* ---------- Demo-Panel ---------- */
  var panel;
  function renderPanel() {
    if (!panel) return;
    panel.querySelector('.dt__count').textContent = log.length;
    panel.querySelector('ol').innerHTML = log.slice().reverse().map(function (x) {
      var p = Object.assign({}, x.e); delete p.page_path; delete p.page_type; var ev = p.event; delete p.event;
      return '<li><b>' + ev + '</b> <span class="muted">' + x.t + '</span><br><code>' + JSON.stringify(p).replace(/</g, '&lt;') + '</code></li>';
    }).join('') || '<li class="muted">Noch keine Events. Klick einen Button an.</li>';
  }
  panel = d.createElement('div'); panel.className = 'dt';
  panel.innerHTML = '<button type="button" class="dt__btn" aria-expanded="false" aria-controls="dt-panel">Demo-Tracking <span class="dt__count">0</span></button>' +
    '<div class="dt__panel" id="dt-panel" role="region" aria-label="Demo-Tracking-Protokoll"><h4>Demo: Events im dataLayer</h4>' +
    '<p class="muted" style="margin:0 0 8px">Nichts wird gesendet. Live: GTM + Consent Mode. Leads zählen erst auf /danke/.</p><ol></ol>' +
    '<label><input type="checkbox" id="dt-fail"> Versandfehler simulieren</label>' +
    '<p style="margin:8px 0 0"><a href="' + (d.documentElement.dataset.base || '') + '/setup-management/?utm_source=google&utm_medium=cpc&utm_campaign=demo_betreuung&gclid=DEMO123&einstieg=betreuung">Test: Einstieg über Google-Anzeige</a></p></div>';
  d.body.appendChild(panel);
  panel.querySelector('.dt__btn').addEventListener('click', function () {
    var o = panel.classList.toggle('open'); this.setAttribute('aria-expanded', o);
  });
  renderPanel();
  track('page_view_demo', {});
})();
