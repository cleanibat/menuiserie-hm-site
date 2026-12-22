/* Menuiserie HM : menu mobile, vidéo de l'atelier, formulaire de devis en étapes, origine des visites */
(function () {
  'use strict';
  var d = document;

  // Menu mobile
  var burger = d.querySelector('.burger'), nav = d.getElementById('nav');
  if (burger && nav) burger.addEventListener('click', function () {
    var open = nav.classList.toggle('open');
    burger.setAttribute('aria-expanded', open ? 'true' : 'false');
    burger.setAttribute('aria-label', open ? 'Fermer le menu' : 'Ouvrir le menu');
  });

  // Cookies : accord ou refus, transmis à Google (Consent Mode v2)
  var ck = d.getElementById('cookies');
  if (ck && window.gtag) {
    if (!window.hmCookies) ck.hidden = false;
    ck.addEventListener('click', function (e) {
      var b = e.target.closest('[data-ck]'); if (!b) return;
      var ok = b.dataset.ck === '1', v = ok ? 'granted' : 'denied';
      try { localStorage.setItem('hm_cookies', JSON.stringify({ ok: ok, t: Date.now() })); } catch (x) {}
      window.gtag('consent', 'update', { ad_storage: v, ad_user_data: v, ad_personalization: v, analytics_storage: v });
      window.dataLayer.push({ event: 'consent_update' });
      window.hmCookies = { ok: ok };
      if (ok) garder(); else try { localStorage.removeItem('hm_origine'); } catch (x) {}
      ck.hidden = true;
    });
    d.querySelectorAll('[data-ck-open]').forEach(function (a) { a.addEventListener('click', function (e) { e.preventDefault(); ck.hidden = false; }); });
  }

  // Ombre sous l'en-tête une fois la page défilée
  var hdr = d.querySelector('.hdr');
  function ombre() { hdr.classList.toggle('scr', scrollY > 8); }
  addEventListener('scroll', ombre, { passive: true }); ombre();

  var still = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  // Comparateur avant / après
  d.querySelectorAll('.cmp').forEach(function (c) {
    var r = c.querySelector('input');
    r.addEventListener('input', function () { c.style.setProperty('--x', r.value + '%'); });
  });

  // Bibliothèque : ouvrir et refermer les portes
  d.querySelectorAll('[data-open]').forEach(function (s) {
    var b = s.querySelector('button');
    function go() { var on = s.classList.toggle('on'); b.setAttribute('aria-pressed', on); b.textContent = on ? b.dataset.on : b.dataset.off; }
    b.addEventListener('click', go); s.querySelector('.open-ph').addEventListener('click', go);
  });

  // Bande de réalisations
  d.querySelectorAll('[data-bande]').forEach(function (s) {
    var z = s.querySelector('.bande-s');
    s.querySelectorAll('[data-d]').forEach(function (b) { b.addEventListener('click', function () { z.scrollBy({ left: +b.dataset.d * innerWidth * 0.6, behavior: still ? 'auto' : 'smooth' }); }); });
  });

  // Origine de la visite (gclid, utm) gardée 90 jours et jointe à la demande
  var KEY = 'hm_origine', now = Date.now(), q = new URLSearchParams(location.search);
  try {
    var gclid = q.get('gclid'), utm = ['utm_source', 'utm_medium', 'utm_campaign', 'utm_term'].map(function (k) { return q.get(k) ? k.replace('utm_', '') + '=' + q.get(k) : ''; }).filter(Boolean).join('&');
    var o = gclid || utm ? { g: gclid || '', u: utm, t: now } : null;
    if (!o) o = JSON.parse(localStorage.getItem(KEY) || 'null');
    if (o && now - o.t > 90 * 864e5) { localStorage.removeItem(KEY); o = null; }
  } catch (e) { o = null; }
  // Gardée sur l'appareil seulement avec l'accord cookies. Sans accord, elle suit le visiteur dans les liens du site.
  function garder() { try { if (o) localStorage.setItem(KEY, JSON.stringify(o)); } catch (e) {} }
  if (window.hmCookies && window.hmCookies.ok) garder();
  else if (o && (q.get('gclid') || q.get('utm_source'))) d.querySelectorAll('a[href^="/"]').forEach(function (a) {
    var l = new URL(a.href); ['gclid', 'utm_source', 'utm_medium', 'utm_campaign', 'utm_term'].forEach(function (k) { if (q.get(k)) l.searchParams.set(k, q.get(k)); }); a.href = l.pathname + l.search + l.hash;
  });

  var form = d.getElementById('devis-form');
  if (!form) return;
  var card = form.closest('.fcard'), err = card && card.querySelector('.ferr');
  if (o) { form.elements.gclid.value = o.g || ''; form.elements.utm.value = o.u || ''; }
  if (form.elements._t) form.elements._t.value = String(now);

  // Erreur renvoyée par contact.php
  var codes = { formulaire: 'Merci d’indiquer votre nom et un numéro de téléphone valide.', taille: 'Les fichiers sont trop lourds (15 Mo au total au maximum).', envoi: 'L’envoi n’a pas abouti. Appelez-nous au 0492 06 08 10 ou réessayez.' };
  if (err && q.get('erreur')) { err.textContent = codes[q.get('erreur')] || codes.envoi; err.hidden = false; }

  function bad(el, on) { (el.classList.contains('chip') ? el.closest('.chips') : el).classList.toggle('bad', on); }
  function valid(scope) {
    var ok = true, first = null, seen = {};
    scope.querySelectorAll('[required]').forEach(function (el) {
      if (el.type === 'radio') {
        if (seen[el.name]) return; seen[el.name] = 1;
        var any = scope.querySelector('input[name="' + el.name + '"]:checked');
        el.closest('.chips').classList.toggle('bad', !any);
        if (!any) { ok = false; first = first || el; }
        return;
      }
      var v = (el.value || '').trim(), good = v !== '';
      if (good && el.type === 'tel') good = v.replace(/\D/g, '').length >= 9;
      if (good && el.type === 'email') good = /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(v);
      el.classList.toggle('bad', !good);
      if (!good) { ok = false; first = first || el; }
    });
    if (first) { (first.type === 'radio' ? first.closest('.chips') : first).scrollIntoView({ block: 'center', behavior: 'smooth' }); if (first.type !== 'radio') first.focus({ preventScroll: true }); }
    return ok;
  }

  // Formulaire en étapes
  var steps = form.querySelectorAll('.fstep'), prog = card ? card.querySelectorAll('.fprog li') : [], cur = 0;
  function show(i) {
    steps[cur].classList.remove('is-on', 'anim'); cur = i; steps[cur].classList.add('is-on', 'anim');
    prog.forEach(function (li, k) { li.classList.toggle('on', k <= cur); });
    var r = card.getBoundingClientRect();
    if (r.top < 0 || r.top > innerHeight * 0.5) card.scrollIntoView({ behavior: 'smooth', block: 'start' });
  }
  form.addEventListener('click', function (e) {
    var b = e.target.closest('[data-next],[data-prev]');
    if (!b) return;
    if (b.hasAttribute('data-prev')) { show(cur - 1); return; }
    if (valid(steps[cur])) show(cur + 1);
  });
  // Choix d'un projet : on passe directement à l'étape suivante
  form.addEventListener('change', function (e) {
    var t = e.target;
    if (t.type === 'radio') t.closest('.chips').classList.remove('bad');
    if (t.name === 'Projet' && steps.length > 1 && cur === 0) setTimeout(function () { show(1); }, 180);
    if (t.name === 'Budget') {
      var petit = t.hasAttribute('data-petit'), box = form.querySelector('.fnewood'), next = steps[cur].querySelector('[data-next]');
      if (box) box.hidden = !petit;
      if (next) next.hidden = petit;
      if (!petit) setTimeout(function () { show(2); }, 180);
    }
    if (t.type === 'file') {
      var lab = t.closest('.file'), n = t.files.length;
      lab.classList.toggle('has', n > 0);
      lab.querySelector('span').textContent = n ? n + (n > 1 ? ' fichiers ajoutés' : ' fichier ajouté') : 'Ajouter des fichiers';
    }
    if (t.classList && t.classList.contains('bad') && t.value) t.classList.remove('bad');
  });

  form.addEventListener('submit', function (e) {
    var scope = steps.length ? steps[cur] : form;
    if (!valid(scope)) { e.preventDefault(); return; }
    var btn = form.querySelector('[type=submit]:not([hidden])') || form.querySelector('[type=submit]');
    if (form.dataset.preview === '1') {
      // Aperçu GitHub Pages : rien n'est envoyé
      e.preventDefault();
      location.href = form.dataset.merci + '?apercu=1';
      return;
    }
    if (btn) { btn.disabled = true; btn.textContent = 'Envoi en cours…'; }
  });
})();
