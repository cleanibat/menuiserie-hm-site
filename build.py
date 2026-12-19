#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Générateur du site Menuiserie HM (menuiserie-hm.be).

  python3 build.py              -> dist/  (production : indexable, formulaire envoyé à contact.php)
  python3 build.py --preview    -> docs/  (aperçu GitHub Pages /menuiserie-hm-site/, noindex, envoi simulé)

Pages SEO avec menu + landing pages Google Ads /devis/<service>/ sans menu (noindex).
"""
import os, sys, json, shutil, html, datetime, hashlib
ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ROOT, 'src'))
from data import *  # noqa

PREVIEW = '--preview' in sys.argv
BASE = '/menuiserie-hm-site/' if PREVIEW else '/'
OUT = os.path.join(ROOT, 'docs' if PREVIEW else 'dist')
TODAY = datetime.date.today().isoformat()
SIZES = json.load(open(os.path.join(ROOT, 'assets/img/sizes.json')))
VER = hashlib.md5((open(os.path.join(ROOT, 'src/site.css')).read() + open(os.path.join(ROOT, 'src/site.js')).read()).encode()).hexdigest()[:8]
ZONE_SVG = open(os.path.join(ROOT, 'src/zone.svg')).read()
E = html.escape
SITEMAP = []
# Point de cadrage (object-position) par photo
FOCUS = {'dressing-chene-haut': (40, 55), 'dressing-chene-face': (45, 50), 'plafond-bois': (50, 40),
         'atelier-scie': (50, 60), 'biblio-fenetre': (45, 55), 'biblio-fenetre-haut': (50, 60), 'armoire-bois': (50, 62),
         'cuisine-ilot': (50, 75), 'cuisine-blanche': (50, 62), 'sous-escalier': (40, 55), 'banc-apres': (50, 60), 'banc-avant': (50, 60),
         'couloir-portes': (50, 60), 'sejour-parquet': (50, 68), 'salon-parquet': (50, 65), 'bureau-clair': (55, 55), 'bureau-orange': (55, 60),
         'table-chene': (50, 48), 'cuisine-pierre': (50, 60), 'ilot-niches': (50, 70)}

def u(p=''): return BASE + p.lstrip('/')
def absu(p=''): return DOMAIN + '/' + p.lstrip('/')

# ------------------------------------------------------------------ icônes (traits simples, 24 px)
ICONS = {
    'phone': '<path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2"/>',
    'wa': '<path d="M3 21l1.6-4.7A8.5 8.5 0 1 1 7.8 19.6z"/><path d="M9 9.5c0 3 2.5 5.5 5.5 5.5l1-1.6-2-1-1 .8a4 4 0 0 1-2.2-2.2l.8-1-1-2z"/>',
    'arrow': '<path d="M5 12h14M13 6l6 6-6 6"/>',
    'check': '<path d="M5 12.5l4.5 4.5L19 7.5"/>',
    'menu': '<path d="M4 7h16M4 12h16M4 17h16"/>',
    'close': '<path d="M6 6l12 12M18 6L6 18"/>',
    'pin': '<path d="M12 21s-7-6.2-7-11.5a7 7 0 0 1 14 0C19 14.8 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.5"/>',
    'mail': '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 7l9 6 9-6"/>',
    'clock': '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    'saw': '<path d="M3 17h13l5-5H8z"/><path d="M6 17v3M14 17v3"/>',
    'ruler': '<path d="M3 16L16 3l5 5L8 21z"/><path d="M7 12l2 2M10 9l2 2M13 6l2 2"/>',
    'reply': '<path d="M10 8L4 13l6 5"/><path d="M4 13h10a6 6 0 0 1 6 6"/>',
    'calendar': '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/>',
    'upload': '<path d="M12 16V4M7 9l5-5 5 5"/><path d="M4 16v3a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-3"/>',
}
def ico(n, cls='i'): return f'<svg class="{cls}" viewBox="0 0 24 24" aria-hidden="true">{ICONS[n]}</svg>'
REAS_ICONS = ['saw', 'ruler', 'reply', 'calendar']

# ------------------------------------------------------------------ images
def srcset(name):
    return ', '.join(f"{u(f'assets/img/{name}-{w}.webp')} {w}w" for w in SIZES[name][2])

def img(name, alt='', sizes='(max-width: 760px) 100vw, 50vw', eager=False, cls=''):
    w, h, widths = SIZES[name]
    src = max([x for x in widths if x <= 960] or widths[:1])
    attrs = 'fetchpriority="high"' if eager else 'loading="lazy" decoding="async"'
    fx, fy = FOCUS.get(name, (50, 50))
    style = f' style="object-position:{fx}% {fy}%"' if (fx, fy) != (50, 50) else ''
    c = f' class="{cls}"' if cls else ''
    return f'<img{c} src="{u(f"assets/img/{name}-{src}.webp")}" srcset="{srcset(name)}" sizes="{sizes}" width="{w}" height="{h}" alt="{E(alt)}" {attrs}{style}>'

def video_atelier(cls='atelier-video'):
    return (f'<video class="{cls}" src="{u("assets/video/atelier.mp4")}" poster="{u("assets/video/atelier.webp")}" '
            'muted loop playsinline preload="none" data-autoplay aria-label="Notre atelier de Heusy : la scie à format"></video>')

# ------------------------------------------------------------------ tête de page
def head(title, desc, path, schema=None, index=True, preload=None):
    canon = absu(path)
    robots = 'noindex, nofollow' if PREVIEW else ('index, follow, max-image-preview:large' if index else 'noindex, follow')
    if GTM_ID and not PREVIEW:
        gtm = f"""<script>(function(w,d,s,l,i){{w[l]=w[l]||[];w[l].push({{'gtm.start':new Date().getTime(),event:'gtm.js'}});var f=d.getElementsByTagName(s)[0],j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;j.src='https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);}})(window,document,'script','dataLayer','{GTM_ID}');</script>"""
    else:
        gtm = '<!-- Google Tag Manager : renseigner GTM_ID dans src/data.py -->'
    ld = ''.join('<script type="application/ld+json">' + json.dumps(s, ensure_ascii=False, separators=(',', ':')) + '</script>\n' for s in (schema or []))
    pre = ''
    if preload:
        w = max([x for x in SIZES[preload][2] if x <= 960] or SIZES[preload][2])
        pre = f'<link rel="preload" as="image" href="{u(f"assets/img/{preload}-{w}.webp")}" imagesrcset="{srcset(preload)}" imagesizes="(max-width: 900px) 100vw, 40vw" fetchpriority="high">\n'
    return f"""<!DOCTYPE html>
<html lang="fr-BE">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<meta name="robots" content="{robots}">
<link rel="canonical" href="{canon}">
<meta name="theme-color" content="#ffffff">
<meta property="og:type" content="website">
<meta property="og:locale" content="fr_BE">
<meta property="og:site_name" content="{BRAND}">
<meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(desc)}">
<meta property="og:url" content="{canon}">
<meta property="og:image" content="{absu('assets/img/og-menuiserie-hm.jpg')}">
<link rel="icon" href="{u('favicon.ico')}" sizes="48x48">
<link rel="icon" href="{u('assets/img/icon-192.png')}" type="image/png" sizes="192x192">
<link rel="apple-touch-icon" href="{u('assets/img/icon-180.png')}">
<link rel="preload" href="{u('assets/fonts/instrument.woff2')}" as="font" type="font/woff2" crossorigin>
{pre}<link rel="stylesheet" href="{u('assets/css/site.css')}?v={VER}">
<script src="{u('assets/js/site.js')}?v={VER}" defer></script>
{gtm}
{ld}</head>
"""

def org_schema():
    return {
        "@context": "https://schema.org", "@type": "HomeAndConstructionBusiness", "@id": DOMAIN + "/#entreprise",
        "name": BRAND, "url": DOMAIN + "/", "telephone": PHONE_INTL, "email": EMAIL,
        "logo": absu('assets/img/logo-hm.png'), "image": absu('assets/img/og-menuiserie-hm.jpg'),
        "description": "Menuiserie intérieure et mobilier sur mesure haut de gamme en province de Liège : dressings, cuisines, bibliothèques, portes, parquets et agencements, fabriqués dans notre atelier de Heusy.",
        "address": {"@type": "PostalAddress", "streetAddress": ADDRESS[0], "postalCode": ADDRESS[1], "addressLocality": ADDRESS[2], "addressCountry": "BE"},
        "vatID": TVA,
        "openingHoursSpecification": [{"@type": "OpeningHoursSpecification", "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"], "opens": "07:30", "closes": "17:30"}],
        "areaServed": [{"@type": "City", "name": v} for v in ZONE_VILLES],
        "sameAs": [FACEBOOK, INSTAGRAM],
    }

def faq_schema(items):
    return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in items]}

def crumb_schema(items):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": absu(p)} for i, (n, p) in enumerate(items)]}

# ------------------------------------------------------------------ en-tête, pied de page
NAV = [('Mobilier sur mesure', 'mobilier-sur-mesure/'), ('Menuiserie intérieure', 'menuiserie-interieure/'),
       ('Réalisations', 'realisations/'), ('Professionnels', 'professionnels/'), ('Contact', 'contact/')]

def logo():
    return f'<img src="{u("assets/img/logo-hm.png")}" width="130" height="90" alt="Menuiserie HM">'

def header(current='', lp=False):
    tel = f'<a class="hdr-tel" href="tel:{PHONE_INTL}" aria-label="Appeler le {PHONE_DISPLAY}">{ico("phone")}<span>{PHONE_DISPLAY}</span></a>'
    if lp:
        return f"""<header class="hdr hdr-lp" id="top"><div class="w hdr-in"><a class="brand" href="#top" aria-label="Menuiserie HM">{logo()}</a>
<div class="hdr-act">{tel}<a class="btn btn-sm" href="#devis">Devis gratuit</a></div></div></header>"""
    links = ''.join(f'<a href="{u(p)}"{" aria-current=page" if p == current else ""}>{E(n)}</a>' for n, p in NAV)
    return f"""<header class="hdr"><div class="w hdr-in"><a class="brand" href="{u()}" aria-label="Menuiserie HM, accueil">{logo()}</a>
<nav class="nav" id="nav" aria-label="Menu principal">{links}<a class="nav-newood" href="{NEWOOD}" rel="noopener">Newood, le sur mesure en kit</a></nav>
<div class="hdr-act">{tel}<a class="btn btn-sm" href="{u('contact/')}#devis">Devis gratuit</a>
<button class="burger" type="button" aria-controls="nav" aria-expanded="false" aria-label="Ouvrir le menu">{ico('menu')}{ico('close')}</button></div></div></header>"""

def mbar():
    return f"""<div class="mbar" role="navigation" aria-label="Contact rapide"><a href="tel:{PHONE_INTL}">{ico('phone')}<span>Appeler</span></a>
<a href="{WHATSAPP}" rel="noopener">{ico('wa')}<span>WhatsApp</span></a><a class="mbar-cta" href="#devis">Devis gratuit</a></div>"""

def footer(lp=False):
    year = datetime.date.today().year
    nav = '' if lp else '<div class="ftr-col">' + ''.join(f'<a href="{u(p)}">{E(n)}</a>' for n, p in NAV) + '</div>'
    return f"""<footer class="ftr"><div class="w"><div class="ftr-grid">
<div class="ftr-brand">{logo()}<p>Mobilier et menuiserie intérieure sur mesure, dessinés, fabriqués et posés par la même équipe.</p></div>
{nav}
<div class="ftr-col"><a href="tel:{PHONE_INTL}">{PHONE_DISPLAY}</a><a href="{WHATSAPP}" rel="noopener">WhatsApp</a><a href="mailto:{EMAIL}">{EMAIL}</a></div>
<div class="ftr-col"><span>{ADDRESS[0]}<br>{ADDRESS[1]} {ADDRESS[2]}</span><span>{HOURS[0].upper() + HOURS[1:]}</span></div></div>
<div class="ftr-bottom"><span>© {year} {BRAND}, {TVA}</span><span><a href="{FACEBOOK}" rel="noopener">Facebook</a><a href="{INSTAGRAM}" rel="noopener">Instagram</a><a href="{NEWOOD}" rel="noopener">Newood</a><a href="{u('mentions-legales/')}">Mentions légales</a><a href="{u('confidentialite/')}">Confidentialité</a></span></div>
</div></footer>
{mbar()}
</body></html>"""

def page(path, title, desc, body, current='', lp=False, index=True, schema=None, preload=None, sitemap=True):
    content = head(title, desc, path, schema=schema, index=index and not lp, preload=preload)
    content += f'<body class="{"is-lp" if lp else ""}"><a class="skip" href="#main">Aller au contenu</a>{header(current, lp)}<main id="main">{body}</main>{footer(lp)}'
    if 'id="devis"' not in body: content = content.replace('href="#devis"', f'href="{u("contact/")}#devis"')
    write(path, content, sitemap=sitemap and index and not lp)

def write(path, content, sitemap=True):
    dest = os.path.join(OUT, path, 'index.html') if path and not path.endswith('.html') else os.path.join(OUT, path or 'index.html')
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    open(dest, 'w').write(content)
    if sitemap: SITEMAP.append(path)

# ------------------------------------------------------------------ blocs
ALTS = {
    'bureau-face': 'Colonne de rangement, tiroirs et lavabo dans un cabinet', 'cadre-cuisine': 'Cadre vitré en bois entre une cuisine et une entrée',
    'biblio-large': 'Bibliothèque murale sur mesure, blanche et bois, construite autour d’une fenêtre',
    'biblio-montage': 'La même bibliothèque assemblée dans l’atelier de Heusy',
    'portillon-avant': 'Ancien portillon abîmé', 'portillon-apres': 'Portillon refait',
    'biblio-fenetre-haut': 'Bibliothèque murale sur mesure, vue de côté',
    'biblio-fenetre': 'Bibliothèque murale blanche et bois autour d’une fenêtre', 'biblio-ouverte': 'Bibliothèque murale, portes et tiroirs ouverts',
    'biblio-atelier': 'Bibliothèque assemblée dans l’atelier de Heusy', 'cuisine-pierre': 'Cuisine en angle à façades bois contre un mur en pierre',
    'cuisine-ilot': 'Cuisine avec îlot, façades bois', 'armoire-bois': 'Armoire murale à quatre portes, façades bois', 'ilot-niches': 'Îlot de cuisine avec niches ouvertes',
    'cuisine-blanche': 'Cuisine blanche et bois, plan de travail noir', 'sous-escalier': 'Placard sur mesure sous un escalier',
    'banc-apres': 'Banc avec rangement et tasseaux sous un escalier', 'table-chene': 'Grande table en chêne', 'table-detail': 'Pied de table en chêne avec trappe',
    'bureau-clair': 'Bureau, rangements et lavabo dans un cabinet', 'bureau-orange': 'Bureau sur mesure bois et noir', 'sejour-parquet': 'Séjour avec parquet',
    'salon-parquet': 'Salon avec parquet', 'couloir-portes': 'Couloir avec portes intérieures et parquet', 'cadre-vitre': 'Cadre vitré intérieur en bois',
    'dressing-chene-haut': 'Dressing en chêne', 'dressing-chene-face': 'Dressing en chêne avec niches ouvertes'}

def ph(name, sizes='(max-width: 760px) 50vw, 33vw', eager=False, cls=''):
    return f'<figure class="ph {cls}">{img(name, ALTS[name], sizes=sizes, eager=eager)}</figure>'

def head2(h, p=''):
    return f'<div class="h2"><h2>{h}</h2>{f"<p>{p}</p>" if p else ""}</div>'

def link(href, t, ext=False): return f'<a class="more" href="{href}"{" rel=noopener" if ext else ""}>{t} {ico("arrow")}</a>'

def cta(t='Demander un devis', href='#devis'):
    return f'<div class="ctas"><a class="btn" href="{href}">{t}</a><a class="btn btn-2" href="tel:{PHONE_INTL}">{PHONE_DISPLAY}</a></div>'

def facts():
    F = [('Visite et métré gratuits', 'Nous venons mesurer chez vous, sans engagement.'), ('Réponse sous 48 h', 'Jours ouvrables, par téléphone ou WhatsApp.'),
         ('6 à 10 semaines', 'Délai moyen, annoncé dès la signature.'), ('Une seule équipe', 'Du dessin à la pose, le même interlocuteur.')]
    return '<ul class="facts w">' + ''.join(f'<li><strong>{t}</strong><span>{d}</span></li>' for t, d in F) + '</ul>'

def crumbs(items):
    return '<nav class="crumbs" aria-label="Fil d’Ariane">' + ''.join(
        f'<a href="{u(p)}">{E(n)}</a>' if i < len(items) - 1 else f'<span aria-current="page">{E(n)}</span>' for i, (n, p) in enumerate(items)) + '</nav>'

def top(h1, lead, photos, crumb=None, btn='Demander un devis'):
    """Haut de page : le titre d'abord, puis une très grande photo ou trois photos côte à côte."""
    wide = len(photos) == 1
    pics = ''.join(ph(n, '100vw' if wide else '(max-width: 760px) 60vw, 33vw', eager=i == 0) for i, n in enumerate(photos))
    return f"""<section class="top"><div class="w">{crumbs(crumb) if crumb else ''}<div class="top-txt"><h1>{h1}</h1><div><p class="lead">{lead}</p>{cta(btn)}</div></div></div>
<div class="{'top-wide' if wide else 'top-trio'}">{pics}</div></section>"""

def compare(avant, apres, sujet):
    """Comparateur à glisser : les deux photos doivent avoir le même cadre (tools/recaler.py)."""
    sz = '(max-width: 760px) 100vw, 50vw'
    return (f'<div class="cmp">{img(apres, sujet + " après les travaux", sizes=sz)}<div class="cmp-av">{img(avant, sujet + " avant les travaux", sizes=sz)}</div>'
            f'<span class="tag">Avant</span><span class="tag tag-ap">Après</span><span class="cmp-bar" aria-hidden="true"></span>'
            f'<input type="range" min="0" max="100" value="50" aria-label="Comparer avant et après"></div>')

def gal(names, cls=''):
    return f'<div class="gal g{len(names)} {cls}">' + ''.join(ph(n, '(max-width: 760px) 50vw, 45vw') for n in names) + '</div>'

def atelier():
    """Le même meuble à l'atelier puis chez le client."""
    return f"""<section class="sec story"><div class="w">{head2('Monté à l’atelier, puis posé chez vous', 'Cette bibliothèque a d’abord été assemblée dans notre atelier de Heusy. Elle a ensuite été posée autour de la fenêtre, avec ses niches, ses placards et ses grands tiroirs.')}
<div class="story-ph"><figure class="ph">{img('biblio-montage', ALTS['biblio-montage'], sizes='(max-width: 760px) 100vw, 45vw')}<figcaption class="tag">À l’atelier</figcaption></figure>
<figure class="ph">{img('biblio-ouverte', ALTS['biblio-ouverte'], sizes='(max-width: 760px) 100vw, 55vw')}<figcaption class="tag">Chez le client</figcaption></figure></div></div></section>"""

def steps(items=None, h='Comment se passe un projet'):
    rows = ''.join(f'<li><h3>{E(t)}</h3><p>{E(p)}{f" <b>{E(pay)}.</b>" if pay else ""}</p></li>' for t, p, pay in (items or ETAPES))
    return f"""<section class="sec"><div class="w method"><div class="method-v">{video_atelier()}</div><div><h2>{h}</h2><ol class="steps">{rows}</ol></div></div></section>"""

def faq(items, h='Questions fréquentes'):
    return f'<section class="sec"><div class="w faq-in"><h2>{h}</h2><div class="faq">' + ''.join(f'<details><summary>{E(q)}</summary><p>{E(a)}</p></details>' for q, a in items) + '</div></div></section>'

def zone():
    return f"""<section class="sec" id="zone"><div class="w zone"><div><h2>Autour de Heusy, jusqu’à Malmedy et Trois-Ponts</h2>
<p>Nous travaillons dans un rayon d’environ 30 km autour de l’atelier.</p><p class="villes">{', '.join(ZONE_VILLES)} et les communes voisines.</p></div>
<figure class="zone-fig">{ZONE_SVG}</figure></div></section>"""

def duo_pro_newood():
    return f"""<section class="sec"><div class="w pair"><a class="pan" href="{u('professionnels/')}">{ph('bureau-orange', '(max-width: 760px) 100vw, 50vw')}<h3>Vous êtes professionnel ?</h3><p>Architectes, entreprises générales, horeca et collectivités : nous réalisons vos plans, avec un devis poste par poste.</p><span class="more">Espace professionnels {ico('arrow')}</span></a>
<a class="pan" href="{NEWOOD}" rel="noopener"><figure class="ph pan-nw"><img src="{u('assets/img/logo-newood.png')}" width="420" height="105" alt="Newood" loading="lazy"></figure><h3>Votre budget est plus serré ?</h3><p>Newood, notre sur mesure en kit : vous composez le meuble en 3D, nous le découpons à l’atelier, vous le montez.</p><span class="more">Découvrir Newood {ico('arrow')}</span></a></div></section>"""

def form_card(source, preset='', title='Votre devis gratuit', sub='Réponse sous 48 heures ouvrables. Gratuit et sans engagement.'):
    action = '#' if PREVIEW else u('contact.php')
    chips = ''.join(f'<label class="chip"><input type="radio" name="Projet" value="{E(p)}" required{" checked" if p == preset else ""}><span>{E(p)}</span></label>' for p in PROJETS)
    budgets = ''.join(f'<label class="chip chip-wide"><input type="radio" name="Budget" value="{E(b)}" required{f" data-{k}" if k else ""}><span>{E(b)}</span></label>' for b, k in BUDGETS)
    delais = ''.join(f'<option>{E(d)}</option>' for d in DELAIS)
    return f"""<div class="fcard" id="devis">
<div class="fcard-hd"><h2>{title}</h2><p>{sub}</p><ol class="fprog" aria-hidden="true"><li class="on"></li><li></li><li></li><li></li></ol></div>
<div class="ferr" hidden role="alert"></div>
<form id="devis-form" class="fsteps" method="post" action="{action}" enctype="multipart/form-data" novalidate data-preview="{1 if PREVIEW else 0}" data-merci="{u('merci/')}">
<fieldset class="fstep is-on" data-step="1"><legend>1. Votre projet</legend><div class="chips">{chips}</div>
<div class="fnav"><button class="btn btn-block" type="button" data-next>Continuer {ico('arrow')}</button></div></fieldset>
<fieldset class="fstep" data-step="2"><legend>2. Votre budget envisagé</legend>
<p class="fhelp">Repère : un dressing sur mesure fabriqué et posé se situe en général entre 3 000 et 6 000 €.</p>
<div class="chips chips-2">{budgets}</div>
<div class="fnewood" hidden><strong>Pour un budget de moins de 1 000 €, Newood est fait pour vous.</strong>
<p>En dessous de ce montant, nous ne pouvons pas nous déplacer pour un projet sur mesure posé. Avec Newood, vous composez votre meuble en 3D, il est découpé dans notre atelier et livré en kit.</p>
<a class="btn btn-block" href="{NEWOOD}" rel="noopener">Découvrir Newood {ico('arrow')}</a></div>
<div class="fnav"><button class="lnk" type="button" data-prev>Retour</button><button class="btn" type="button" data-next>Continuer {ico('arrow')}</button></div></fieldset>
<fieldset class="fstep" data-step="3"><legend>3. Où et quand</legend>
<label class="fld"><span>Commune du chantier</span><input name="Commune" autocomplete="address-level2" required placeholder="Ex. Spa"></label>
<label class="fld"><span>Quand souhaitez-vous démarrer ?</span><select name="Délai" required><option value="">Choisir</option>{delais}</select></label>
<label class="fld"><span>Votre projet en quelques mots <em>(facultatif)</em></span><textarea name="Message" rows="3" placeholder="Pièce, dimensions approximatives, style souhaité…"></textarea></label>
<label class="file">{ico('upload')}<span>Ajouter des photos de la pièce <em>(facultatif)</em></span><input type="file" name="photos[]" accept="image/*,.pdf" multiple></label>
<div class="fnav"><button class="lnk" type="button" data-prev>Retour</button><button class="btn" type="button" data-next>Continuer {ico('arrow')}</button></div></fieldset>
<fieldset class="fstep" data-step="4"><legend>4. Vos coordonnées</legend>
<label class="fld"><span>Nom et prénom</span><input name="Nom" autocomplete="name" required></label>
<label class="fld"><span>Téléphone</span><input name="Téléphone" type="tel" autocomplete="tel" inputmode="tel" required placeholder="04xx xx xx xx"></label>
<label class="fld"><span>E-mail <em>(facultatif)</em></span><input name="Email" type="email" autocomplete="email"></label>
<label class="opt"><input type="checkbox" name="WhatsApp" value="Oui"><span>Je préfère être recontacté par WhatsApp</span></label>
<input type="hidden" name="Source" value="{E(source)}"><input type="hidden" name="gclid"><input type="hidden" name="utm"><input type="hidden" name="_t">
<div class="hp" aria-hidden="true"><label>Site web<input name="website" tabindex="-1" autocomplete="off"></label></div>
<div class="fnav"><button class="lnk" type="button" data-prev>Retour</button><button class="btn" type="submit">Envoyer ma demande {ico('arrow')}</button></div>
<p class="fmini">Vos coordonnées servent uniquement à vous recontacter pour ce projet. <a href="{u('confidentialite/')}">Confidentialité</a></p></fieldset>
</form></div>"""

def pro_form():
    action = '#' if PREVIEW else u('contact.php')
    metiers = ''.join(f'<option>{m}</option>' for m in ['Architecte', 'Bureau d’études', 'Entreprise générale', 'Collectivité', 'Horeca ou commerce', 'Autre'])
    return f"""<div class="fcard" id="devis"><div class="fcard-hd"><h2>Envoyez-nous vos plans</h2><p>Nous revenons vers vous sous 48 heures ouvrables.</p></div>
<div class="ferr" hidden role="alert"></div>
<form id="devis-form" class="fsimple" method="post" action="{action}" enctype="multipart/form-data" novalidate data-preview="{1 if PREVIEW else 0}" data-merci="{u('merci/')}">
<div class="frow"><label class="fld"><span>Vous êtes</span><select name="Métier" required><option value="">Choisir</option>{metiers}</select></label>
<label class="fld"><span>Société</span><input name="Société" autocomplete="organization"></label></div>
<div class="frow"><label class="fld"><span>Nom et prénom</span><input name="Nom" autocomplete="name" required></label>
<label class="fld"><span>Téléphone</span><input name="Téléphone" type="tel" autocomplete="tel" required></label></div>
<div class="frow"><label class="fld"><span>E-mail</span><input name="Email" type="email" autocomplete="email" required></label>
<label class="fld"><span>Lieu du projet</span><input name="Commune" required></label></div>
<label class="fld"><span>Votre projet</span><textarea name="Message" rows="4" required placeholder="Type de bâtiment, postes à chiffrer, planning…"></textarea></label>
<label class="file">{ico('upload')}<span>Joindre plans ou cahier des charges <em>(PDF ou images)</em></span><input type="file" name="photos[]" accept="image/*,.pdf" multiple></label>
<input type="hidden" name="Projet" value="Projet professionnel"><input type="hidden" name="Source" value="Professionnels"><input type="hidden" name="gclid"><input type="hidden" name="utm"><input type="hidden" name="_t">
<div class="hp" aria-hidden="true"><label>Site web<input name="website" tabindex="-1" autocomplete="off"></label></div>
<button class="btn btn-block" type="submit">Envoyer ma demande {ico('arrow')}</button></form></div>"""

def quote(source, preset='', h='Parlez-nous de votre projet', form=None, p='Quatre questions, moins d’une minute. Nous vous rappelons pour fixer la visite et le métré, gratuits et sans engagement.'):
    return f"""<section class="sec alt quote-sec"><div class="w quote"><div class="quote-txt"><h2>{h}</h2><p>{p}</p>
<p>Vous préférez écrire ?<br><a class="more" href="{WHATSAPP}" rel="noopener">Envoyez une photo de la pièce sur WhatsApp {ico('arrow')}</a></p></div>
{form or form_card(source, preset)}</div></section>"""

# ------------------------------------------------------------------ pages
def build_home():
    T = [('cuisine-pierre', 'Cuisines', 'mobilier-sur-mesure/#cuisines'), ('armoire-bois', 'Dressings et placards', 'mobilier-sur-mesure/#dressings'),
         ('biblio-fenetre-haut', 'Bibliothèques et meubles TV', 'mobilier-sur-mesure/#meubles'), ('bureau-clair', 'Bureaux', 'mobilier-sur-mesure/#meubles'),
         ('sous-escalier', 'Rangements sous escalier', 'mobilier-sur-mesure/#meubles'), ('couloir-portes', 'Portes et parquets', 'menuiserie-interieure/')]
    tiles = ''.join(f'<a class="tl" href="{u(h)}">{ph(n, "(max-width: 760px) 50vw, 33vw")}<h3>{t}</h3></a>' for n, t, h in T)
    body = top('Mobilier sur mesure, fabriqué dans notre atelier de Heusy', 'Cuisines, dressings, bibliothèques, portes et parquets. Nous dessinons, fabriquons et posons chez vous, de Theux à Spa, Stavelot et Malmedy.', ['biblio-large'])
    body += facts()
    body += f"""<section class="sec"><div class="w">{head2('Ce que nous fabriquons', 'Chaque meuble est dessiné pour la pièce où il va vivre.')}<div class="tls">{tiles}</div></div></section>
<section class="sec alt"><div class="w cmp-sec">{compare('cmp-avant', 'cmp-apres', 'Dessous d’escalier')}<div><h2>D’un dessous d’escalier à un banc d’entrée</h2>
<p>Un banc, des rangements fermés et un habillage en tasseaux, à la place d’un mur abîmé. Glissez pour comparer.</p>{link(u('realisations/'), 'Toutes les réalisations')}</div></div></section>
{atelier()}{steps()}{duo_pro_newood()}{zone()}{quote('Accueil')}"""
    page('', 'Menuisier en province de Liège · Mobilier sur mesure · Menuiserie HM',
         'Menuiserie HM : dressings, cuisines, bibliothèques, portes et parquets sur mesure, fabriqués dans notre atelier de Heusy (Theux) et posés en province de Liège. Visite et devis gratuits.',
         body, schema=[org_schema()], preload='biblio-large')

def feature(id_, h, txt, pts, photos, btn, flip=False):
    li = ''.join(f'<li>{x}</li>' for x in pts)
    pics = ''.join(ph(n, '(max-width: 760px) 50vw, 30vw') for n in photos)
    return f"""<section class="sec{' alt' if flip else ''}" id="{id_}"><div class="w feat{' flip' if flip else ''}"><div class="feat-ph f{len(photos)}">{pics}</div>
<div class="feat-txt"><h2>{h}</h2><p>{txt}</p><ul>{li}</ul><a class="btn" href="#devis">{btn}</a></div></div></section>"""

def build_mobilier():
    body = top('Meubles sur mesure en province de Liège', 'Cuisines, dressings, bibliothèques et meubles TV, dessinés pour votre pièce, fabriqués à Heusy et posés par notre équipe.',
               ['cuisine-pierre', 'armoire-bois', 'biblio-fenetre-haut'], [('Accueil', ''), ('Mobilier sur mesure', 'mobilier-sur-mesure/')])
    body += facts()
    body += feature('cuisines', 'Cuisines', 'Nous dessinons votre cuisine selon votre pièce et votre façon de cuisiner, puis nous la fabriquons et la posons entièrement.',
                    ['Caissons et façades fabriqués à l’atelier', 'Plan de travail et électroménager intégré', 'Eau et électricité coordonnées avec nos partenaires'], ['cuisine-blanche', 'cuisine-ilot'], 'Devis pour ma cuisine')
    body += feature('dressings', 'Dressings et placards', 'Un dressing standard s’arrête à une hauteur fixe. Le nôtre monte jusqu’au plafond, suit la pente du toit et s’adapte à ce que vous rangez.',
                    ['Penderies, tiroirs, étagères à chaussures', 'Portes battantes ou coulissantes', 'Poignées et finitions au choix'], ['dressing-chene-haut', 'dressing-chene-face'], 'Devis pour mon dressing', True)
    body += f"""<section class="sec" id="meubles"><div class="w">{head2('Bibliothèques, bureaux, tables et rangements', 'Meubles TV, salles de bain, entrées, têtes de lit : si la pièce est compliquée, le sur mesure a d’autant plus de sens.')}
{gal(['biblio-ouverte', 'table-chene', 'sous-escalier', 'bureau-orange', 'banc-apres'])}<p class="after">{link(u('realisations/'), 'Toutes les réalisations')}</p></div></section>
<section class="sec alt"><div class="w">{head2('Les matériaux', 'Nous vous conseillons selon l’usage, l’humidité de la pièce et votre budget.')}<dl class="mats">{''.join(f'<div><dt>{E(t)}</dt><dd>{E(d)}</dd></div>' for t, d, _ in MATERIAUX)}</dl></div></section>
{steps()}{faq(FAQ_MOBILIER)}{zone()}{quote('Mobilier sur mesure', h='Votre meuble sur mesure')}"""
    page('mobilier-sur-mesure/', 'Meuble sur mesure, dressing et cuisine · Province de Liège · Menuiserie HM',
         'Dressings, cuisines, bibliothèques, meubles TV et salles de bain sur mesure, fabriqués dans notre atelier de Heusy et posés en province de Liège. Visite et devis gratuits.',
         body, current='mobilier-sur-mesure/', preload='cuisine-pierre',
         schema=[org_schema(), faq_schema(FAQ_MOBILIER), crumb_schema([('Accueil', ''), ('Mobilier sur mesure', 'mobilier-sur-mesure/')])])

def build_interieur():
    body = top('Portes, parquets et habillages bois', 'Une seule équipe pour les portes, les sols et les finitions, assortis à vos meubles, en province de Liège.',
               ['sejour-parquet', 'banc-apres', 'cadre-vitre'], [('Accueil', ''), ('Menuiserie intérieure', 'menuiserie-interieure/')])
    body += facts()
    body += feature('portes', 'Portes intérieures', 'Dans les maisons anciennes, les ouvertures ont rarement une taille courante. Nous posons des portes standards ou nous les fabriquons à la bonne mesure.',
                    ['Portes battantes ou coulissantes', 'Chambranles et ébrasements ajustés sur place', 'Cadres vitrés intérieurs en bois'], ['couloir-portes', 'cadre-cuisine'], 'Devis pour mes portes')
    body += feature('parquets', 'Parquets', 'Nous posons des parquets massifs, contrecollés ou flottants, avec les plinthes et les finitions.',
                    ['Assortis à vos portes et à vos meubles', 'Plinthes et seuils compris', 'Pose dans toute la maison ou pièce par pièce'], ['salon-parquet'], 'Devis pour mon parquet', True)
    body += f"""<section class="sec" id="habillages"><div class="w cmp-sec">{compare('cmp-avant', 'cmp-apres', 'Dessous d’escalier')}<div><h2>Habillages bois</h2><p>Murs, plafonds en lames, tasseaux et niches : nous les dessinons avec le reste de la pièce. Ici, un habillage en tasseaux autour d’un banc de rangement.</p>
<p>Nous réalisons aussi les cloisons, les faux plafonds et l’aménagement de grenier qui accompagnent vos meubles. À l’extérieur : terrasses en bois, bardages, carports et pergolas.</p></div></div></section>
{steps()}{faq(FAQ_INTERIEUR)}{zone()}{quote('Menuiserie intérieure', 'Portes ou parquet')}"""
    page('menuiserie-interieure/', 'Menuiserie intérieure · Portes, parquets, habillages bois · Liège · Menuiserie HM',
         'Portes intérieures sur mesure, parquets massifs ou contrecollés et habillages bois posés par notre équipe autour de Theux, Spa et Stavelot. Visite et devis gratuits.',
         body, current='menuiserie-interieure/', preload='sejour-parquet',
         schema=[org_schema(), faq_schema(FAQ_INTERIEUR), crumb_schema([('Accueil', ''), ('Menuiserie intérieure', 'menuiserie-interieure/')])])

def build_realisations():
    P = [('Bibliothèque murale autour d’une fenêtre', 'Portes, grands tiroirs et niches bois, assemblés une première fois à l’atelier.', ['biblio-large', 'biblio-ouverte', 'biblio-montage'], 'lead'),
         ('Cuisine et rangements assortis', 'Cuisine en angle contre le mur en pierre, îlot et armoire murale.', ['cuisine-pierre', 'cuisine-ilot', 'armoire-bois', 'ilot-niches'], ''),
         ('Bureaux et cabinets', 'Plans de travail, tiroirs et rangements adaptés à chaque poste.', ['bureau-orange', 'bureau-clair', 'bureau-face'], ''),
         ('Cuisine blanche et bois', 'La cuisine et les placards sous l’escalier se suivent dans le même passage.', ['cuisine-blanche', 'sous-escalier'], ''),
         ('Grande table en chêne', 'Plateau aux angles arrondis, pied habillé avec une trappe.', ['table-chene', 'table-detail'], ''),
         ('Séjour rénové', 'Parquet, plinthes et portes intérieures.', ['sejour-parquet', 'salon-parquet', 'couloir-portes'], ''),
         ('Portillon refait', 'L’ancien portillon à gauche, le nouveau à droite.', ['portillon-avant', 'portillon-apres'], ''),
         ('Dressing en chêne', 'Portes, niches et tiroirs sur toute la longueur du mur.', ['dressing-chene-haut', 'dressing-chene-face'], '')]
    body = f"""<section class="top top-only"><div class="w">{crumbs([('Accueil', ''), ('Réalisations', 'realisations/')])}<div class="top-txt"><h1>Réalisations</h1><div><p class="lead">Des meubles et des aménagements dessinés, fabriqués et posés par notre équipe.</p></div></div></div></section>
<section class="sec sec-first"><div class="w cmp-sec">{compare('cmp-avant', 'cmp-apres', 'Dessous d’escalier')}<div><h2>Banc d’entrée sous escalier</h2><p>Un banc, des rangements fermés et un habillage en tasseaux. Glissez pour comparer avant et après.</p></div></div></section>"""
    small = []
    def flush():
        nonlocal body, small
        if small: body += '<section class="sec proj"><div class="w pair-proj">' + ''.join(small) + '</div></section>'; small = []
    for t, d, n, c in P:
        if len(n) == 2:
            small.append(f'<article>{gal(n)}<h2>{E(t)}</h2><p>{E(d)}</p></article>')
            if len(small) == 2: flush()
        else:
            flush(); body += f'<section class="sec proj"><div class="w"><article>{gal(n, c)}<h2>{E(t)}</h2><p>{E(d)}</p></article></div></section>'
    flush()
    body += quote('Réalisations')
    page('realisations/', 'Réalisations : cuisines, bibliothèques, bureaux sur mesure · Menuiserie HM',
         'Cuisines, bibliothèques, dressings, bureaux, tables et parquets réalisés par Menuiserie HM en province de Liège, avec photos avant et après.',
         body, current='realisations/', schema=[org_schema(), crumb_schema([('Accueil', ''), ('Réalisations', 'realisations/')])])

def build_pro():
    D = [('Architectes et bureaux d’études', 'Nous réalisons vos plans : lecture des détails, validation des finitions, pose coordonnée avec les autres corps de métier.'),
         ('Entreprises générales', 'Menuiserie intérieure et mobilier en sous-traitance, sur plans et dans votre planning.'),
         ('Horeca et commerces', 'Comptoirs, banquettes, étagères et habillages prévus pour un usage intensif.'),
         ('Collectivités', 'Rangements, casiers, bancs et comptoirs d’accueil pour crèches, écoles et bâtiments publics.')]
    S = [('Vos plans', 'Plans, détails et cahier des charges. Réponse sous 48 heures ouvrables.', None), ('Offre de prix', 'Un chiffrage poste par poste, avec nos remarques techniques.', None),
         ('Validation', 'Matériaux, finitions et détails d’exécution validés avec vous.', None), ('Fabrication', 'Dans notre atelier de Heusy, selon le planning convenu.', None), ('Pose et réception', 'Coordonnée avec les autres corps de métier.', None)]
    body = top('Agencement sur mesure pour les professionnels', 'Architectes, entreprises générales, horeca et collectivités : un atelier et une équipe pour réaliser vos plans, en province de Liège et au Grand-Duché de Luxembourg.',
               ['bureau-clair', 'biblio-fenetre-haut', 'bureau-orange'], [('Accueil', ''), ('Professionnels', 'professionnels/')], 'Envoyer vos plans')
    body += f"""<section class="sec"><div class="w">{head2('Pour qui nous travaillons')}<dl class="mats">{''.join(f'<div><dt>{E(t)}</dt><dd>{E(d)}</dd></div>' for t, d in D)}</dl></div></section>
{atelier()}{steps(S, 'Du plan à la réception')}{quote('', h='Un projet à chiffrer ?', form=pro_form(), p='Envoyez-nous vos plans. Nous revenons vers vous sous 48 heures ouvrables avec nos questions ou un premier chiffrage.')}"""
    page('professionnels/', 'Menuiserie et agencement sur mesure pour les professionnels · Menuiserie HM',
         'Agencements intérieurs, mobilier fixe et menuiserie sur plans pour architectes, entreprises générales, horeca et collectivités, en province de Liège et au Luxembourg.',
         body, current='professionnels/', preload='bureau-clair', schema=[org_schema(), crumb_schema([('Accueil', ''), ('Professionnels', 'professionnels/')])])

def build_contact():
    body = f"""<section class="sec quote-sec contact"><div class="w quote"><div class="quote-txt">{crumbs([('Accueil', ''), ('Contact', 'contact/')])}<h1>Contact</h1><p class="lead">La visite et le devis sont gratuits. Nous répondons sous 48 heures ouvrables.</p>
<dl class="coord"><div><dt>Téléphone</dt><dd><a href="tel:{PHONE_INTL}">{PHONE_DISPLAY}</a></dd></div><div><dt>WhatsApp</dt><dd><a href="{WHATSAPP}" rel="noopener">Envoyer une photo de la pièce</a></dd></div>
<div><dt>E-mail</dt><dd><a href="mailto:{EMAIL}">{EMAIL}</a></dd></div><div><dt>Adresse</dt><dd>{ADDRESS[0]}, {ADDRESS[1]} {ADDRESS[2]}<br>Atelier à Heusy</dd></div><div><dt>Horaires</dt><dd>{HOURS[0].upper() + HOURS[1:]}</dd></div></dl></div>
{form_card('Contact')}</div></section>{zone()}"""
    page('contact/', 'Contact et devis gratuit · Menuiserie HM · Theux', 'Contactez Menuiserie HM à Theux (Heusy) : téléphone, WhatsApp, e-mail ou formulaire de devis. Visite et devis gratuits.',
         body, current='contact/', schema=[org_schema()])

def build_lp(lp):
    body = f"""<section class="lp"><div class="w lp-in"><div class="lp-head"><h1>{lp['h1'].replace('<strong>', '').replace('</strong>', '')}</h1><p class="lead">{lp['lead']}</p></div>
<div class="lp-form">{form_card(lp['source'], lp['preset'])}</div>{ph(lp['photo'], '(max-width: 900px) 100vw, 50vw', eager=True, cls='lp-ph')}</div></section>
{facts()}<section class="sec"><div class="w">{head2('Fabriqués et posés par notre équipe')}{gal(lp['galerie'])}</div></section>
{atelier()}{steps()}{faq(FAQ_INTERIEUR if 'interieure' in lp['slug'] else FAQ_MOBILIER)}{zone()}
<section class="sec lp-end"><div class="w"><h2>La visite et le devis sont gratuits</h2>{cta('Demander mon devis')}<p>Un budget de moins de 1 000 € ? <a href="{NEWOOD}" rel="noopener">Newood, notre sur mesure en kit</a>, est fait pour vous.</p></div></section>"""
    page(lp['slug'], lp['title'], lp['desc'], body, lp=True, index=False, preload=lp['photo'])

def simple(path, title, desc, h1, content, index=True):
    page(path, title, desc, f'<section class="sec"><div class="w prose"><h1>{h1}</h1>{content}</div></section>', index=index)

def build_legal():
    simple('mentions-legales/', 'Mentions légales · Menuiserie HM', 'Mentions légales du site de Menuiserie HM.', 'Mentions légales', f"""
<h2>Éditeur</h2><p>{BRAND}, {ADDRESS[0]}, {ADDRESS[1]} {ADDRESS[2]}, Belgique.<br>Numéro d’entreprise et de TVA : {TVA}.<br>Téléphone : {PHONE_DISPLAY} · E-mail : {EMAIL}.<br>Responsable de la publication : Hugo Michel.</p>
<h2>Hébergement</h2><p>OVH SAS, 2 rue Kellermann, 59100 Roubaix, France.</p>
<h2>Propriété intellectuelle</h2><p>Les textes, photos et logos de ce site appartiennent à {BRAND}. Toute reproduction sans accord écrit est interdite.</p>""")
    simple('confidentialite/', 'Confidentialité · Menuiserie HM', 'Politique de confidentialité de Menuiserie HM.', 'Confidentialité', f"""
<h2>Données collectées</h2><p>Quand vous demandez un devis, nous recevons votre nom, votre téléphone, votre commune, votre e-mail si vous le donnez, la description de votre projet et vos photos éventuelles.</p>
<h2>Utilisation</h2><p>Ces données servent uniquement à vous recontacter et à établir votre devis. Elles ne sont ni vendues ni cédées.</p>
<h2>Durée de conservation</h2><p>Trois ans après notre dernier échange, sauf obligation légale (facturation).</p>
<h2>Vos droits</h2><p>Vous pouvez demander l’accès, la rectification ou la suppression de vos données à {EMAIL}. Vous pouvez aussi introduire une réclamation auprès de l’Autorité de protection des données (autoriteprotectiondonnees.be).</p>
<h2>Mesure d’audience</h2><p>Ce site peut utiliser des outils de mesure d’audience et de suivi publicitaire (Google) qui ne s’activent qu’avec votre accord.</p>""")

def build_merci():
    body = f"""<section class="sec msg"><div class="w"><h1>Merci, votre demande est envoyée</h1><p class="lead">Nous vous recontactons sous 48 heures ouvrables pour fixer la visite et le métré. En attendant, des photos de la pièce nous aident à la préparer.</p>
<div class="ctas"><a class="btn" href="{WHATSAPP}" rel="noopener">Envoyer des photos sur WhatsApp</a><a class="btn btn-2" href="{u()}">Retour à l’accueil</a></div></div></section>"""
    page('merci/', 'Merci · Menuiserie HM', 'Votre demande de devis est bien envoyée.', body, index=False)

def build_404():
    page('404.html', 'Page introuvable · Menuiserie HM', 'Page introuvable.', f'<section class="sec msg"><div class="w"><h1>Page introuvable</h1><p class="lead">Cette page n’existe pas ou a été déplacée.</p><div class="ctas"><a class="btn" href="{u()}">Retour à l’accueil</a></div></div></section>', index=False)

HTACCESS = """ErrorDocument 404 /404.html
Options -Indexes
RewriteEngine On
RewriteCond %{HTTPS} off
RewriteRule ^ https://%{HTTP_HOST}%{REQUEST_URI} [L,R=301]
RewriteCond %{HTTP_HOST} ^menuiserie-hm\\.be$ [NC]
RewriteRule ^ https://www.menuiserie-hm.be%{REQUEST_URI} [L,R=301]
# Adresses de l'ancien site menuiserie-hm.com (si le .com est un jour redirigé ici)
RewriteRule ^fr/page/accueil/?$ / [L,R=301]
RewriteRule ^fr/page/meuble-sur-mesure/?$ /mobilier-sur-mesure/ [L,R=301]
RewriteRule ^fr/page/menuiserie-interieure/?$ /menuiserie-interieure/ [L,R=301]
RewriteRule ^fr/page/service/?$ /professionnels/ [L,R=301]
RewriteRule ^fr/page/contact/?$ /contact/ [L,R=301]
RewriteRule ^fr/page/configurateur-3d-newood/?$ https://newood.be/ [L,R=301]
<IfModule mod_expires.c>
  ExpiresActive On
  ExpiresByType image/webp "access plus 1 year"
  ExpiresByType image/png "access plus 1 year"
  ExpiresByType video/mp4 "access plus 1 year"
  ExpiresByType font/woff2 "access plus 1 year"
  ExpiresByType text/css "access plus 1 year"
  ExpiresByType application/javascript "access plus 1 year"
</IfModule>
<IfModule mod_deflate.c>
  AddOutputFilterByType DEFLATE text/html text/css application/javascript image/svg+xml
</IfModule>
<IfModule mod_headers.c>
  Header always set X-Content-Type-Options "nosniff"
  Header always set Referrer-Policy "strict-origin-when-cross-origin"
  Header always set Strict-Transport-Security "max-age=31536000"
</IfModule>
"""

def build_files():
    if PREVIEW:
        open(os.path.join(OUT, 'robots.txt'), 'w').write('User-agent: *\nDisallow: /\n')
        open(os.path.join(OUT, '.nojekyll'), 'w').write('')
    else:
        open(os.path.join(OUT, 'robots.txt'), 'w').write(f'User-agent: *\nAllow: /\nDisallow: /devis/\nDisallow: /merci/\n\nSitemap: {DOMAIN}/sitemap.xml\n')
        open(os.path.join(OUT, '.htaccess'), 'w').write(HTACCESS)
        shutil.copy(os.path.join(ROOT, 'src/contact.php'), os.path.join(OUT, 'contact.php'))
    urls = ''.join(f'<url><loc>{absu(p)}</loc><lastmod>{TODAY}</lastmod><priority>{"1.0" if p == "" else "0.8"}</priority></url>' for p in SITEMAP)
    open(os.path.join(OUT, 'sitemap.xml'), 'w').write(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n')

def main():
    if os.path.exists(OUT): shutil.rmtree(OUT)
    os.makedirs(OUT)
    shutil.copytree(os.path.join(ROOT, 'assets/img'), os.path.join(OUT, 'assets/img'), ignore=shutil.ignore_patterns('sizes.json'))
    shutil.copytree(os.path.join(ROOT, 'assets/fonts'), os.path.join(OUT, 'assets/fonts'))
    shutil.copytree(os.path.join(ROOT, 'assets/video'), os.path.join(OUT, 'assets/video'))
    os.makedirs(os.path.join(OUT, 'assets/css')); os.makedirs(os.path.join(OUT, 'assets/js'))
    shutil.copy(os.path.join(ROOT, 'src/site.css'), os.path.join(OUT, 'assets/css/site.css'))
    shutil.copy(os.path.join(ROOT, 'src/site.js'), os.path.join(OUT, 'assets/js/site.js'))
    shutil.copy(os.path.join(ROOT, 'favicon.ico'), os.path.join(OUT, 'favicon.ico'))
    build_home(); build_mobilier(); build_interieur(); build_realisations(); build_pro(); build_contact()
    for lp in LPS: build_lp(lp)
    build_legal(); build_merci(); build_404(); build_files()
    n = sum(len(f) for _, _, f in os.walk(OUT))
    print(f'{"Aperçu" if PREVIEW else "Production"} : {OUT} ({n} fichiers, {len(SITEMAP)} pages indexables)')

if __name__ == '__main__':
    main()
