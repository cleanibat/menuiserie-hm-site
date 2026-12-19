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
    src = max([x for x in widths if x <= 960] or widths)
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
<meta name="theme-color" content="#1b1917">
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
<link rel="preload" href="{u('assets/fonts/outfit.woff2')}" as="font" type="font/woff2" crossorigin>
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

def logo(clair=False):
    n = 'logo-hm-clair' if clair else 'logo-hm'
    return f'<img src="{u(f"assets/img/{n}.png")}" width="130" height="90" alt="Menuiserie HM">'

def header(current='', lp=False):
    tel = f'<a class="hdr-tel" href="tel:{PHONE_INTL}">{ico("phone")}<span>{PHONE_DISPLAY}</span></a>'
    if lp:
        return f"""<header class="hdr hdr-lp"><div class="wrap hdr-in">
<a class="brand" href="#top" aria-label="Menuiserie HM">{logo()}</a>
<div class="hdr-act">{tel}<a class="btn btn-sm" href="#devis">Devis gratuit</a></div></div></header>"""
    links = ''.join(f'<a href="{u(p)}"{" aria-current=page" if p == current else ""}>{E(n)}</a>' for n, p in NAV)
    return f"""<header class="hdr"><div class="wrap hdr-in">
<a class="brand" href="{u()}" aria-label="Menuiserie HM, accueil">{logo()}</a>
<nav class="nav" id="nav" aria-label="Menu principal">{links}<a class="nav-newood" href="{NEWOOD}" rel="noopener">Newood, le sur mesure en kit</a></nav>
<div class="hdr-act">{tel}<a class="btn btn-sm" href="{u('contact/')}#devis">Devis gratuit</a>
<button class="burger" type="button" aria-controls="nav" aria-expanded="false" aria-label="Ouvrir le menu">{ico('menu')}{ico('close')}</button></div>
</div></header>"""

def mbar():
    return f"""<div class="mbar" role="navigation" aria-label="Contact rapide">
<a href="tel:{PHONE_INTL}">{ico('phone')}<span>Appeler</span></a>
<a href="{WHATSAPP}" rel="noopener">{ico('wa')}<span>WhatsApp</span></a>
<a class="mbar-cta" href="#devis">Devis gratuit</a></div>"""

def footer(lp=False):
    year = datetime.date.today().year
    cols = ''
    if not lp:
        cols = f"""<div class="ftr-col"><h3>Nos savoir-faire</h3>
<a href="{u('mobilier-sur-mesure/')}">Mobilier sur mesure</a><a href="{u('mobilier-sur-mesure/')}#dressings">Dressings et placards</a>
<a href="{u('mobilier-sur-mesure/')}#cuisines">Cuisines sur mesure</a><a href="{u('menuiserie-interieure/')}">Portes et parquets</a>
<a href="{u('menuiserie-interieure/')}#habillages">Habillages bois</a><a href="{u('professionnels/')}">Professionnels et architectes</a></div>"""
    return f"""<footer class="ftr"><div class="wrap">
<div class="ftr-grid">
<div class="ftr-brand">{logo(clair=True)}<p>Mobilier et menuiserie intérieure sur mesure, dessinés et fabriqués dans notre atelier de Heusy, posés par notre équipe en province de Liège.</p>
<p class="ftr-newood">Un petit budget ? <a href="{NEWOOD}" rel="noopener">Newood</a>, notre sur mesure en kit à monter vous-même.</p></div>
{cols}
<div class="ftr-col"><h3>Contact</h3>
<a href="tel:{PHONE_INTL}">{ico('phone')} {PHONE_DISPLAY}</a><a href="{WHATSAPP}" rel="noopener">{ico('wa')} WhatsApp</a>
<a href="mailto:{EMAIL}">{ico('mail')} {EMAIL}</a><span>{ico('pin')} {ADDRESS[0]}, {ADDRESS[1]} {ADDRESS[2]}</span>
<span>{ico('clock')} {HOURS[0].upper() + HOURS[1:]}</span></div>
</div>
<div class="ftr-bottom"><span>© {year} {BRAND} · N° d’entreprise {TVA}</span>
<span><a href="{FACEBOOK}" rel="noopener">Facebook</a> · <a href="{INSTAGRAM}" rel="noopener">Instagram</a> · <a href="{u('mentions-legales/')}">Mentions légales</a> · <a href="{u('confidentialite/')}">Confidentialité</a></span></div>
</div></footer>
{mbar()}
</body></html>"""

def page(path, title, desc, body, current='', lp=False, index=True, schema=None, preload=None, sitemap=True):
    content = head(title, desc, path, schema=schema, index=index and not lp, preload=preload)
    content += f'<body class="{"is-lp" if lp else ""}"><a class="skip" href="#main">Aller au contenu</a>{header(current, lp)}<main id="main">{body}</main>{footer(lp)}'
    write(path, content, sitemap=sitemap and index and not lp)

def write(path, content, sitemap=True):
    dest = os.path.join(OUT, path, 'index.html') if path and not path.endswith('.html') else os.path.join(OUT, path or 'index.html')
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    open(dest, 'w').write(content)
    if sitemap: SITEMAP.append(path)

# ------------------------------------------------------------------ blocs
def eyebrow(t): return f'<span class="eyebrow">{E(t)}</span>'

def intro(eb, h2, p='', cls=''):
    return f'<div class="intro {cls}">{eyebrow(eb)}<h2>{h2}</h2>{f"<p>{p}</p>" if p else ""}</div>'

def reas(dark=False):
    return '<ul class="reas">' + ''.join(f'<li>{ico(REAS_ICONS[i])}<div><strong>{E(t)}</strong><span>{E(d)}</span></div></li>' for i, (t, d) in enumerate(REASSURANCE)) + '</ul>'

def cta_pair(devis='#devis'):
    return (f'<div class="ctas"><a class="btn" href="{devis}">Demander un devis gratuit {ico("arrow")}</a>'
            f'<a class="btn btn-ghost" href="tel:{PHONE_INTL}">{ico("phone")} {PHONE_DISPLAY}</a></div>')

def steps():
    out = '<ol class="steps">'
    for i, (t, p, pay) in enumerate(ETAPES):
        out += f'<li class="step"><span class="step-n">{i + 1:02d}</span><h3>{E(t)}</h3><p>{E(p)}</p>{f"<span class=pay>{E(pay)}</span>" if pay else ""}</li>'
    return out + '</ol>'

def materiaux():
    return '<div class="mats">' + ''.join(f'<div class="mat"><span class="mat-sw sw-{k}" aria-hidden="true"></span><h3>{E(t)}</h3><p>{E(p)}</p></div>' for t, p, k in MATERIAUX) + '</div>'

ALTS = {
    'biblio-fenetre-haut': 'Bibliothèque murale sur mesure, vue de côté',
    'biblio-fenetre': 'Bibliothèque murale blanche et bois autour d’une fenêtre', 'biblio-ouverte': 'Bibliothèque murale, portes et tiroirs ouverts',
    'biblio-atelier': 'Bibliothèque assemblée dans l’atelier de Heusy', 'cuisine-pierre': 'Cuisine en angle à façades bois contre un mur en pierre',
    'cuisine-ilot': 'Cuisine avec îlot, façades bois', 'armoire-bois': 'Armoire murale à quatre portes, façades bois', 'ilot-niches': 'Îlot de cuisine avec niches ouvertes',
    'cuisine-blanche': 'Cuisine blanche et bois, plan de travail noir', 'sous-escalier': 'Placard sur mesure sous un escalier',
    'banc-apres': 'Banc avec rangement et tasseaux sous un escalier', 'table-chene': 'Grande table en chêne', 'table-detail': 'Pied de table en chêne avec trappe',
    'bureau-clair': 'Bureau, rangements et lavabo dans un cabinet', 'bureau-orange': 'Bureau sur mesure bois et noir', 'sejour-parquet': 'Séjour avec parquet',
    'salon-parquet': 'Salon avec parquet', 'couloir-portes': 'Couloir avec portes intérieures et parquet', 'cadre-vitre': 'Cadre vitré intérieur en bois',
    'dressing-chene-haut': 'Dressing en chêne', 'dressing-chene-face': 'Dressing en chêne avec niches ouvertes'}

def galerie(names, cls=''):
    """Grille de photos : la première en grand quand il y en a cinq."""
    return f'<div class="gal {cls}">' + ''.join(
        f'<figure>{img(n, ALTS[n], sizes="(max-width: 760px) 50vw, " + ("50vw" if i == 0 and len(names) == 5 else "25vw"))}</figure>' for i, n in enumerate(names)) + '</div>'

def avap(avant, apres, sujet):
    return (f'<div class="avap"><figure>{img(avant, sujet + " avant les travaux", sizes="(max-width: 760px) 50vw, 25vw")}<figcaption>Avant</figcaption></figure>'
            f'<figure>{img(apres, sujet + " après les travaux", sizes="(max-width: 760px) 50vw, 25vw")}<figcaption class="ap">Après</figcaption></figure></div>')

def build_realisations():
    P = [('Bibliothèque murale autour d’une fenêtre', 'Assemblée une première fois à l’atelier, puis posée : portes, grands tiroirs et niches bois.', ['biblio-fenetre', 'biblio-ouverte', 'biblio-atelier'], 'gal-l3'),
         ('Cuisine et rangements à façades bois', 'Cuisine en angle contre le mur en pierre, îlot et armoire murale assortis.', ['cuisine-pierre', 'cuisine-ilot', 'armoire-bois', 'ilot-niches'], 'gal-4'),
         ('Cuisine blanche et bois, placard sous escalier', 'La cuisine et les placards se suivent dans le même passage, sans espace perdu.', ['cuisine-blanche', 'sous-escalier'], 'gal-2'),
         ('Bureaux et cabinets', 'Plans de travail, tiroirs et rangements adaptés à chaque poste.', ['bureau-orange', 'bureau-clair'], 'gal-2'),
         ('Grande table en chêne', 'Plateau aux angles arrondis et pied habillé avec une trappe.', ['table-chene', 'table-detail'], 'gal-2'),
         ('Séjour rénové', 'Parquet, plinthes et portes intérieures.', ['sejour-parquet', 'salon-parquet', 'couloir-portes'], 'gal-3'),
         ('Dressing en chêne', 'Portes, niches et tiroirs sur toute la longueur du mur.', ['dressing-chene-haut', 'dressing-chene-face'], 'gal-2')]
    body = f"""<section class="phero phero-sm"><div class="wrap">{crumbs([('Accueil', ''), ('Réalisations', 'realisations/')])}{eyebrow('Réalisations')}
<h1>Nos projets, <strong>de l’atelier à chez vous</strong></h1><p class="lead">Des meubles et des aménagements dessinés, fabriqués et posés par notre équipe.</p></div></section>
<section class="sec"><div class="wrap">{intro('Avant, après', 'Le même endroit, <strong>transformé</strong>')}
<div class="avap-row"><div>{avap('banc-avant', 'banc-apres', 'Dessous d’escalier')}<h3>Banc et rangement sous escalier</h3></div>
<div>{avap('portillon-avant', 'portillon-apres', 'Portillon en bois')}<h3>Portillon refait à neuf</h3></div></div></div></section>"""
    for i, (t, d, ph, c) in enumerate(P):
        side = ' proj-side' if c == 'gal-2' else ''
        body += f'<section class="sec sec-proj{" sec-paper" if i % 2 == 0 else ""}"><div class="wrap{side}"><div class="proj-hd"><h2>{E(t)}</h2><p>{E(d)}</p></div>{galerie(ph, c)}</div></section>'
    body += quote_section('Réalisations', h2='Le prochain projet, <strong>c’est le vôtre ?</strong>')
    page('realisations/', 'Réalisations : cuisines, bibliothèques, bureaux sur mesure · Menuiserie HM',
         'Cuisines, bibliothèques, dressings, bureaux, tables et parquets réalisés par Menuiserie HM en province de Liège, avec photos avant et après.',
         body, current='realisations/', schema=[org_schema(), crumb_schema([('Accueil', ''), ('Réalisations', 'realisations/')])])

def faq(items):
    return '<div class="faq">' + ''.join(f'<details><summary>{E(q)}</summary><p>{E(a)}</p></details>' for q, a in items) + '</div>'

def zone_section(cls=''):
    villes = ''.join(f'<li>{E(v)}</li>' for v in ZONE_VILLES)
    return f"""<section class="sec sec-zone {cls}" id="zone"><div class="wrap zone">
<div class="zone-txt">{eyebrow('Zone d’intervention')}<h2>Autour de notre atelier de <strong>Heusy</strong></h2>
<p>Nous intervenons dans un rayon d’environ 30 km autour de Theux : le pays de Herve, la vallée de l’Ourthe et de l’Amblève, les Hautes Fagnes et les Ardennes liégeoises.</p>
<ul class="villes">{villes}</ul>
<p class="zone-note">Projet d’agencement en dehors de cette zone ? <a href="{u('professionnels/')}">Parlons-en</a>.</p></div>
<figure class="zone-fig">{ZONE_SVG}<figcaption><span class="lg lg-in"></span>Zone d’intervention <span class="lg lg-at"></span>Atelier</figcaption></figure>
</div></section>"""

def newood_band():
    return f"""<section class="sec-newood"><div class="wrap nw">
<div class="nw-txt"><span class="eyebrow">Un budget plus serré ?</span><h2>Newood : notre sur mesure <strong>en kit</strong>, à monter vous-même</h2>
<p>Dressings, meubles d’entrée et bibliothèques découpés dans notre atelier aux dimensions de votre mur, livrés avec leur notice. Vous composez le meuble en 3D et voyez le prix tout de suite.</p></div>
<a class="btn btn-light" href="{NEWOOD}" rel="noopener">Configurer mon meuble sur Newood {ico('arrow')}</a>
</div></section>"""

def atelier_band():
    return f"""<section class="sec sec-dark"><div class="wrap atelier">
<div class="atelier-media">{video_atelier()}</div>
<div class="atelier-txt">{eyebrow('Notre atelier')}<h2>Tout est fabriqué <strong>chez nous, à Heusy</strong></h2>
<p>Découpe, usinage, assemblage et finitions : chaque meuble sort de notre atelier, préparé pour une pose rapide et propre chez vous.</p>
<ul class="ticks"><li>{ico('check')}Un seul interlocuteur, du métré à la réception</li><li>{ico('check')}Des panneaux et une quincaillerie professionnels</li><li>{ico('check')}Un délai annoncé dès la signature</li></ul></div>
</div></section>"""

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

def quote_section(source, preset='', h2='Parlons de <strong>votre projet</strong>'):
    return f"""<section class="sec sec-quote"><div class="wrap quote">
<div class="quote-txt">{eyebrow('Devis gratuit')}<h2>{h2}</h2>
<p>Quatre questions, moins d’une minute. Nous vous rappelons pour fixer la visite et le métré, gratuits et sans engagement.</p>
<ul class="ticks"><li>{ico('check')}Réponse sous 48 heures ouvrables</li><li>{ico('check')}Visite et métré gratuits</li><li>{ico('check')}Devis détaillé poste par poste</li></ul>
<p class="quote-alt">Vous préférez écrire ? <a href="{WHATSAPP}" rel="noopener">{ico('wa')} Envoyez une photo de la pièce sur WhatsApp</a></p></div>
{form_card(source, preset)}</div></section>"""

def crumbs(items):
    return '<nav class="crumbs" aria-label="Fil d’Ariane">' + ' <span>/</span> '.join(
        f'<a href="{u(p)}">{E(n)}</a>' if i < len(items) - 1 else f'<span aria-current="page">{E(n)}</span>' for i, (n, p) in enumerate(items)) + '</nav>'

def phero(eb, h1, lead, photo, alt, crumb=None):
    """Haut de page intérieur : texte sur fond sombre, photo encadrée à droite."""
    return f"""<section class="phero"><div class="wrap phero-in">
<div class="phero-txt">{crumbs(crumb) if crumb else ''}{eyebrow(eb)}<h1>{h1}</h1><p class="lead">{lead}</p>{cta_pair()}</div>
<figure class="phero-ph">{img(photo, alt, sizes='(max-width: 900px) 100vw, 40vw', eager=True)}</figure>
</div></section><div class="reas-strip"><div class="wrap">{reas()}</div></div>"""

# ------------------------------------------------------------------ pages
def build_home():
    body = f"""<section class="hero"><div class="wrap hero-in">
<div class="hero-txt">{eyebrow('Menuisier en province de Liège')}
<h1>Mobilier et agencement <strong>sur mesure</strong>, fabriqués dans notre atelier</h1>
<p class="lead">Dressings, cuisines, bibliothèques, portes et parquets : dessinés pour votre maison, fabriqués à Heusy et posés par notre équipe, de Theux à Spa, Stavelot et Malmedy.</p>
{cta_pair('#devis')}</div>
<div class="hero-media"><figure class="hm-a">{img('biblio-fenetre-haut', 'Bibliothèque murale sur mesure autour d’une fenêtre, par Menuiserie HM', sizes='(max-width: 900px) 70vw, 30vw', eager=True)}</figure>
<figure class="hm-b">{video_atelier()}<figcaption>L’atelier, à Heusy</figcaption></figure></div>
</div></section>
<div class="reas-strip"><div class="wrap">{reas()}</div></div>

<section class="sec"><div class="wrap">{intro('Nos savoir-faire', 'Tout le bois de votre intérieur, <strong>par la même équipe</strong>')}
<div class="svc">
<a class="svc-row svc-main" href="{u('mobilier-sur-mesure/')}"><span class="svc-n">01</span><div class="svc-t"><h3>Mobilier sur mesure</h3><p>Dressings, cuisines, bibliothèques, meubles TV et salles de bain, jusqu’au plafond et sans place perdue.</p></div><figure>{img('biblio-ouverte', 'Bibliothèque murale sur mesure, portes et tiroirs ouverts', sizes='(max-width: 760px) 100vw, 30vw')}</figure>{ico('arrow', 'i svc-go')}</a>
<a class="svc-row" href="{u('menuiserie-interieure/')}"><span class="svc-n">02</span><div class="svc-t"><h3>Portes, parquets et habillages</h3><p>Portes intérieures standards ou sur mesure, parquets massifs ou contrecollés, habillages muraux et plafonds bois.</p></div><figure>{img('sejour-parquet', 'Séjour avec parquet et portes intérieures posés par Menuiserie HM', sizes='(max-width: 760px) 100vw, 30vw')}</figure>{ico('arrow', 'i svc-go')}</a>
<a class="svc-row" href="{u('professionnels/')}"><span class="svc-n">03</span><div class="svc-t"><h3>Professionnels</h3><p>Architectes, entreprises générales, horeca et collectivités : agencements sur plans, avec un devis poste par poste.</p></div><figure>{img('bureau-clair', 'Bureau et rangements sur mesure dans un cabinet professionnel', sizes='(max-width: 760px) 100vw, 30vw')}</figure>{ico('arrow', 'i svc-go')}</a>
</div></div></section>

<section class="sec sec-paper"><div class="wrap split">
<div>{intro('Pour les particuliers', 'Des meubles faits pour <strong>vos murs</strong>, au millimètre près', 'Sous un escalier, sous une pente de toit, autour d’une fenêtre : là où un meuble standard laisse de la place perdue, nous dessinons un meuble qui utilise chaque centimètre.')}
<ul class="ticks"><li>{ico('check')}Bois massif ou panneaux, selon l’usage et votre budget</li><li>{ico('check')}Des maisons rarement d’équerre : chaque meuble est ajusté sur place</li><li>{ico('check')}Une première idée suffit : une photo de la pièce et quelques mesures</li></ul>
<a class="btn" href="{u('mobilier-sur-mesure/')}">Le mobilier sur mesure {ico('arrow')}</a></div>
<figure class="split-ph tall">{img('sous-escalier', 'Placard sur mesure sous un escalier', sizes='(max-width: 760px) 100vw, 35vw')}</figure>
</div></section>

<section class="sec"><div class="wrap">{intro('Réalisations', 'Des projets <strong>fabriqués et posés</strong> par notre équipe')}
{galerie(['biblio-fenetre', 'cuisine-ilot', 'bureau-orange', 'cuisine-blanche', 'table-chene'])}
<div class="ctas"><a class="btn" href="{u('realisations/')}">Voir toutes les réalisations {ico('arrow')}</a></div></div></section>
<section class="sec sec-paper"><div class="wrap split">
<div>{intro('Avant, après', 'Un dessous d’escalier <strong>devenu une entrée</strong>', 'Un mur abîmé et un espace perdu, remplacés par un banc avec rangement et un habillage en tasseaux.')}
<a class="btn" href="#devis">Parler de mon projet {ico('arrow')}</a></div>
{avap('banc-avant', 'banc-apres', 'Dessous d’escalier')}</div></section>

{atelier_band()}

<section class="sec"><div class="wrap">{intro('Notre méthode', 'Votre projet en <strong>cinq étapes</strong>', 'Un déroulé clair, un délai annoncé et un paiement réparti sur le chantier.')}{steps()}</div></section>

<section class="sec sec-paper"><div class="wrap">{intro('Matériaux', 'Le bon matériau pour <strong>chaque usage</strong>')}{materiaux()}</div></section>

{zone_section()}
{newood_band()}
<section class="sec sec-dark"><div class="wrap pro-band">
<div>{eyebrow('Professionnels')}<h2>Un atelier taillé pour les <strong>projets d’envergure</strong></h2>
<p>Agencements complets, mobilier pour crèches, écoles et bâtiments publics, réalisations pour architectes et bureaux d’études : nous travaillons sur plans, dans le respect de votre planning.</p></div>
<a class="btn btn-light" href="{u('professionnels/')}">Espace professionnels {ico('arrow')}</a></div></section>
{quote_section('Accueil')}"""
    page('', 'Menuisier en province de Liège · Mobilier sur mesure · Menuiserie HM',
         'Menuiserie HM : dressings, cuisines, bibliothèques, portes et parquets sur mesure, fabriqués dans notre atelier de Heusy (Theux) et posés en province de Liège. Visite et devis gratuits.',
         body, current='', schema=[org_schema()], preload='biblio-fenetre-haut')

def build_mobilier():
    tiles = ''.join(f'<li class="tile"><h3>{E(t)}</h3><p>{E(p)}</p></li>' for t, p, _ in MOBILIER)
    body = phero('Mobilier sur mesure', 'Meubles sur mesure en <strong>province de Liège</strong>',
                 'Dressings, cuisines, bibliothèques et meubles TV, dessinés pour votre pièce, fabriqués dans notre atelier de Heusy et posés chez vous.',
                 'biblio-fenetre', 'Bibliothèque murale sur mesure autour d’une fenêtre', [('Accueil', ''), ('Mobilier sur mesure', 'mobilier-sur-mesure/')])
    body += f"""<section class="sec"><div class="wrap">{intro('Ce que nous fabriquons', 'Du rangement d’entrée à <strong>l’agencement complet</strong>', 'Chaque pièce est dessinée pour votre intérieur, fabriquée dans notre atelier et posée par notre équipe.')}
<ul class="tiles">{tiles}</ul></div></section>

<section class="sec sec-paper" id="dressings"><div class="wrap split">
<div>{intro('Dressings et placards', 'Chaque centimètre utilisé, <strong>même sous une pente</strong>', 'Un dressing standard s’arrête à une hauteur fixe et laisse des vides sur les côtés. Le nôtre monte jusqu’au plafond, suit la pente du toit et s’adapte à ce que vous rangez.')}
<ul class="ticks"><li>{ico('check')}Penderies longues et courtes, tiroirs, étagères à chaussures</li><li>{ico('check')}Portes battantes ou coulissantes, poignées au choix</li><li>{ico('check')}Intérieur mélaminé, façades en plaqué bois ou laquées</li></ul>
<a class="btn" href="#devis">Devis pour mon dressing {ico('arrow')}</a></div>
<div class="duo duo-eq"><figure>{img('armoire-bois', 'Armoire murale sur mesure, quatre portes façades bois', sizes='(max-width: 760px) 50vw, 25vw')}</figure><figure>{img('dressing-chene-haut', 'Dressing sur mesure en chêne avec niches et tiroirs', sizes='(max-width: 760px) 50vw, 20vw')}</figure></div>
</div></section>

<section class="sec" id="cuisines"><div class="wrap split split-rev">
<div class="duo duo-eq"><figure>{img('cuisine-ilot', 'Cuisine sur mesure avec îlot, façades bois', sizes='(max-width: 760px) 50vw, 25vw')}</figure><figure>{img('cuisine-blanche', 'Cuisine sur mesure blanche et bois, plan de travail noir', sizes='(max-width: 760px) 50vw, 25vw')}</figure></div>
<div>{intro('Cuisines', 'Dessinées, fabriquées et posées <strong>par la même équipe</strong>', 'Nous dessinons votre cuisine selon votre pièce et votre façon de cuisiner, fabriquons caissons et façades dans notre atelier, puis posons l’ensemble : plan de travail, électroménager intégré, finitions.')}
<p class="note">Pour l’eau et l’électricité, nous coordonnons des artisans partenaires : vous gardez un seul interlocuteur.</p>
<a class="btn" href="#devis">Devis pour ma cuisine {ico('arrow')}</a></div>
</div></section>

<section class="sec sec-paper"><div class="wrap">{intro('Bibliothèques, bureaux, tables', 'Le meuble <strong>dessiné pour la pièce</strong>')}
{galerie(['biblio-ouverte', 'table-chene', 'bureau-orange', 'sous-escalier', 'banc-apres'])}
<div class="ctas"><a class="btn" href="{u('realisations/')}">Voir toutes les réalisations {ico('arrow')}</a></div></div></section>
<section class="sec"><div class="wrap">{intro('Matériaux', 'Le bon matériau pour <strong>chaque usage</strong>', 'Bois massif ou panneaux, nous vous conseillons selon l’usage, l’humidité de la pièce et votre budget.')}{materiaux()}</div></section>
{atelier_band()}
<section class="sec"><div class="wrap">{intro('Notre méthode', 'Du métré <strong>à la pose</strong>')}{steps()}</div></section>
<section class="sec sec-paper"><div class="wrap narrow">{intro('Questions fréquentes', 'Tout savoir sur votre <strong>meuble sur mesure</strong>')}{faq(FAQ_MOBILIER)}</div></section>
{zone_section()}
{newood_band()}
{quote_section('Mobilier sur mesure', h2='Votre meuble <strong>sur mesure</strong>')}"""
    page('mobilier-sur-mesure/', 'Meuble sur mesure, dressing et cuisine · Province de Liège · Menuiserie HM',
         'Dressings, cuisines, bibliothèques, meubles TV et salles de bain sur mesure, fabriqués dans notre atelier de Heusy et posés en province de Liège. Visite et devis gratuits.',
         body, current='mobilier-sur-mesure/', preload='biblio-fenetre',
         schema=[org_schema(), faq_schema(FAQ_MOBILIER), crumb_schema([('Accueil', ''), ('Mobilier sur mesure', 'mobilier-sur-mesure/')])])

def build_interieur():
    body = phero('Menuiserie intérieure', 'Portes, parquets et habillages, <strong>posés avec soin</strong>',
                 'Portes intérieures, parquets et habillages bois fabriqués ou posés par notre équipe en province de Liège, assortis à vos meubles.',
                 'sejour-parquet', 'Séjour rénové avec parquet posé par Menuiserie HM', [('Accueil', ''), ('Menuiserie intérieure', 'menuiserie-interieure/')])
    body += f"""<section class="sec" id="portes"><div class="wrap split">
<div>{intro('Portes intérieures', 'À la mesure de <strong>chaque ouverture</strong>', 'Nous posons vos portes intérieures, standards ou fabriquées sur mesure dans notre atelier quand l’ouverture n’a pas une taille courante, ce qui arrive souvent dans les maisons anciennes.')}
<ul class="ticks"><li>{ico('check')}Portes battantes ou coulissantes</li><li>{ico('check')}Chambranles et ébrasements ajustés sur place</li><li>{ico('check')}Assorties à vos meubles et à vos sols</li></ul></div>
<figure class="split-ph">{img('couloir-portes', 'Couloir avec portes intérieures et parquet', sizes='(max-width: 760px) 100vw, 45vw')}</figure>
</div></section>
<section class="sec sec-paper" id="parquets"><div class="wrap split split-rev">
<figure class="split-ph">{img('salon-parquet', 'Salon avec parquet posé par Menuiserie HM', sizes='(max-width: 760px) 100vw, 45vw')}</figure>
<div>{intro('Parquets', 'Massifs, contrecollés ou flottants', 'Nous posons des parquets assortis à vos meubles et à vos portes, avec des plinthes et des finitions soignées.')}
<a class="btn" href="#devis">Devis pour mon parquet {ico('arrow')}</a></div>
</div></section>
<section class="sec" id="habillages"><div class="wrap split">
<div>{intro('Habillages bois', 'Le bois qui donne du <strong>caractère</strong> à une pièce', 'Habillages muraux, plafonds en lames, niches et mobilier intégré : nous les dessinons comme un ensemble avec le reste de la pièce.')}</div>
<figure class="split-ph">{img('banc-apres', 'Habillage en tasseaux de bois et banc sous un escalier', sizes='(max-width: 760px) 100vw, 45vw')}</figure>
</div></section>
<section class="sec sec-paper"><div class="wrap">{intro('Pour finir vos aménagements', 'Les travaux qui <strong>accompagnent</strong> vos meubles')}
<ul class="tiles tiles-3"><li class="tile"><h3>Cloisons</h3><p>Pour redécouper une pièce ou créer un dressing fermé.</p></li><li class="tile"><h3>Faux plafonds</h3><p>Pour intégrer l’éclairage et cacher les gaines.</p></li><li class="tile"><h3>Aménagement de grenier</h3><p>Isolation des rampants, habillage et rangements sous pente.</p></li></ul>
<p class="note center">À l’extérieur aussi : terrasses en bois, bardages, carports et pergolas. <a href="#devis">Demandez-nous</a>.</p></div></section>
<section class="sec"><div class="wrap narrow">{intro('Questions fréquentes', 'Portes, parquets et <strong>habillages</strong>')}{faq(FAQ_INTERIEUR)}</div></section>
{zone_section('sec-paper')}
{quote_section('Menuiserie intérieure', 'Portes ou parquet')}"""
    page('menuiserie-interieure/', 'Menuiserie intérieure · Portes, parquets, habillages bois · Liège · Menuiserie HM',
         'Portes intérieures sur mesure, parquets massifs ou contrecollés et habillages bois posés par notre équipe autour de Theux, Spa et Stavelot. Visite et devis gratuits.',
         body, current='menuiserie-interieure/', preload='sejour-parquet',
         schema=[org_schema(), faq_schema(FAQ_INTERIEUR), crumb_schema([('Accueil', ''), ('Menuiserie intérieure', 'menuiserie-interieure/')])])

def build_pro():
    domaines = [('Architectes et bureaux d’études', 'Nous réalisons vos plans au millimètre : lecture des détails, validation des finitions, pose coordonnée avec les autres corps de métier.'),
                ('Maisons haut de gamme', 'Agencement complet : cuisine, dressings, bibliothèques, portes et habillages, dessinés comme un ensemble.'),
                ('Horeca et commerces', 'Comptoirs, banquettes, étagères et habillages qui tiennent le rythme d’un usage intensif.'),
                ('Collectivités', 'Rangements, casiers, bancs et comptoirs d’accueil pour crèches, écoles et bâtiments publics.'),
                ('Sous-traitance', 'Menuiserie intérieure et mobilier pour les entreprises générales, sur plans et dans votre planning.')]
    tiles = ''.join(f'<li class="tile"><h3>{E(t)}</h3><p>{E(p)}</p></li>' for t, p in domaines)
    etapes = [('Vos plans', 'Plans, détails et cahier des charges. Réponse sous 48 heures ouvrables.'), ('Offre de prix', 'Un chiffrage poste par poste, avec nos remarques techniques.'),
              ('Validation', 'Matériaux, finitions et détails d’exécution validés avec vous.'), ('Fabrication', 'Dans notre atelier de Heusy, selon le planning convenu.'),
              ('Pose et réception', 'Coordonnée avec les autres corps de métier.')]
    st = '<ol class="steps">' + ''.join(f'<li class="step"><span class="step-n">{i + 1:02d}</span><h3>{E(t)}</h3><p>{E(p)}</p></li>' for i, (t, p) in enumerate(etapes)) + '</ol>'
    body = f"""<section class="phero phero-pro"><div class="wrap phero-in">
<div class="phero-txt">{crumbs([('Accueil', ''), ('Professionnels', 'professionnels/')])}{eyebrow('Professionnels')}
<h1>Agencement sur mesure pour <strong>les professionnels</strong></h1>
<p class="lead">Architectes, bureaux d’études, entreprises générales, horeca et collectivités : un atelier et une équipe pour réaliser vos plans au millimètre, en province de Liège et au Grand-Duché de Luxembourg. Un interlocuteur unique et un devis clair poste par poste.</p>
<div class="ctas"><a class="btn" href="#devis">Nous envoyer vos plans {ico('arrow')}</a><a class="btn btn-ghost" href="tel:{PHONE_INTL}">{ico('phone')} {PHONE_DISPLAY}</a></div></div>
<figure class="phero-ph">{img('atelier-scie', 'Atelier de Menuiserie HM à Heusy', sizes='(max-width: 900px) 100vw, 40vw', eager=True)}</figure>
</div></section>
<section class="sec"><div class="wrap">{intro('Nos domaines', 'Des projets <strong>de toutes tailles</strong>')}<ul class="tiles tiles-3">{tiles}</ul></div></section>
<section class="sec sec-paper"><div class="wrap">{intro('Réalisations', 'Des aménagements <strong>faits pour leur lieu</strong>')}{galerie(['bureau-orange', 'bureau-clair', 'biblio-fenetre-haut'], 'gal-3')}</div></section>
<section class="sec"><div class="wrap">{intro('Notre méthode', 'Un déroulé clair, <strong>du plan à la réception</strong>')}{st}</div></section>
{atelier_band()}
<section class="sec sec-quote"><div class="wrap quote">
<div class="quote-txt">{eyebrow('Offre de prix')}<h2>Un projet <strong>professionnel</strong> ?</h2><p>Envoyez-nous vos plans : nous revenons vers vous sous 48 heures ouvrables avec nos questions ou un premier chiffrage.</p>
<ul class="ticks"><li>{ico('check')}Lecture des plans et des détails</li><li>{ico('check')}Chiffrage poste par poste</li><li>{ico('check')}Fabrication dans notre atelier de Heusy</li></ul></div>
{pro_form()}</div></section>"""
    page('professionnels/', 'Menuiserie et agencement sur mesure pour les professionnels · Menuiserie HM',
         'Agencements intérieurs, mobilier fixe et menuiserie sur plans pour architectes, entreprises générales, horeca et collectivités, en province de Liège et au Luxembourg.',
         body, current='professionnels/', preload='atelier-scie',
         schema=[org_schema(), crumb_schema([('Accueil', ''), ('Professionnels', 'professionnels/')])])

def build_contact():
    body = f"""<section class="phero phero-sm"><div class="wrap">{crumbs([('Accueil', ''), ('Contact', 'contact/')])}{eyebrow('Contact')}
<h1>Parlons de <strong>votre projet</strong></h1><p class="lead">La visite et le devis sont gratuits. Réponse sous 48 heures ouvrables.</p></div></section>
<section class="sec sec-quote"><div class="wrap quote">
<div class="quote-txt"><ul class="contact-list">
<li>{ico('phone')}<div><strong>Téléphone</strong><a href="tel:{PHONE_INTL}">{PHONE_DISPLAY}</a></div></li>
<li>{ico('wa')}<div><strong>WhatsApp</strong><a href="{WHATSAPP}" rel="noopener">Envoyer une photo de la pièce</a></div></li>
<li>{ico('mail')}<div><strong>E-mail</strong><a href="mailto:{EMAIL}">{EMAIL}</a></div></li>
<li>{ico('pin')}<div><strong>Adresse</strong><span>{ADDRESS[0]}, {ADDRESS[1]} {ADDRESS[2]}</span><span class="muted">Atelier à Heusy</span></div></li>
<li>{ico('clock')}<div><strong>Horaires</strong><span>{HOURS[0].upper() + HOURS[1:]}</span></div></li></ul></div>
{form_card('Contact')}</div></section>
{zone_section('sec-paper')}"""
    page('contact/', 'Contact et devis gratuit · Menuiserie HM · Theux', 'Contactez Menuiserie HM à Theux (Heusy) : téléphone, WhatsApp, e-mail ou formulaire de devis. Visite et devis gratuits.',
         body, current='contact/', schema=[org_schema()])

def build_lp(lp):
    body = f"""<section class="lp-hero" id="top"><div class="wrap lp-in">
<div class="lp-head">{eyebrow('Menuisier en province de Liège')}<h1>{lp['h1']}</h1><p class="lead">{lp['lead']}</p></div>
<div class="lp-form">{form_card(lp['source'], lp['preset'])}</div>
<div class="lp-more"><figure class="lp-ph">{img(lp['photo'], 'Réalisation Menuiserie HM', sizes='(max-width: 900px) 100vw, 45vw', eager=True)}</figure>
{reas()}</div>
</div></section>
<section class="sec"><div class="wrap">{intro('Réalisations', 'Fabriqués et posés <strong>par notre équipe</strong>')}{galerie(lp['galerie'], 'gal-' + str(len(lp['galerie'])))}</div></section>
{atelier_band()}
<section class="sec"><div class="wrap">{intro('Notre méthode', 'Du métré <strong>à la pose</strong>')}{steps()}</div></section>
<section class="sec sec-paper"><div class="wrap">{intro('Matériaux', 'Le bon matériau pour <strong>chaque usage</strong>')}{materiaux()}</div></section>
{zone_section()}
<section class="sec sec-paper"><div class="wrap narrow">{intro('Questions fréquentes', 'Avant de <strong>demander votre devis</strong>')}{faq(FAQ_INTERIEUR if 'interieure' in lp['slug'] else FAQ_MOBILIER)}</div></section>
{newood_band()}
<section class="sec sec-dark lp-end"><div class="wrap center">{eyebrow('Devis gratuit')}<h2>Votre projet mérite <strong>un vrai sur mesure</strong></h2>
<div class="ctas center"><a class="btn" href="#devis">Demander mon devis {ico('arrow')}</a><a class="btn btn-ghost" href="tel:{PHONE_INTL}">{ico('phone')} {PHONE_DISPLAY}</a></div></div></section>"""
    page(lp['slug'], lp['title'], lp['desc'], body, lp=True, index=False, preload=lp['photo'])

def simple(path, title, desc, h1, content, index=True):
    body = f'<section class="phero phero-sm"><div class="wrap">{eyebrow(BRAND)}<h1>{h1}</h1></div></section><section class="sec"><div class="wrap narrow prose">{content}</div></section>'
    page(path, title, desc, body, index=index)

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
    body = f"""<section class="phero phero-sm merci"><div class="wrap center">{ico('check', 'i merci-i')}<h1>Merci, votre demande <strong>est bien envoyée</strong></h1>
<p class="lead">Nous vous recontactons sous 48 heures ouvrables pour fixer la visite et le métré.</p>
<p>Vous pouvez déjà nous envoyer des photos de la pièce sur WhatsApp : ça nous aide à préparer la visite.</p>
<div class="ctas center"><a class="btn" href="{WHATSAPP}" rel="noopener">{ico('wa')} Envoyer des photos</a><a class="btn btn-ghost" href="{u()}">Retour à l’accueil</a></div></div></section>"""
    page('merci/', 'Merci · Menuiserie HM', 'Votre demande de devis est bien envoyée.', body, index=False)

def build_404():
    body = f'<section class="phero phero-sm"><div class="wrap center"><h1>Page <strong>introuvable</strong></h1><p class="lead">Cette page n’existe pas ou a été déplacée.</p><div class="ctas center"><a class="btn" href="{u()}">Retour à l’accueil</a></div></div></section>'
    page('404.html', 'Page introuvable · Menuiserie HM', 'Page introuvable.', body, index=False)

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
