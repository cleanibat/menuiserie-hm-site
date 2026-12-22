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
FOCUS = {'accueil-cuisine': (54, 50), 'terrasse-angle': (24, 55), 'terrasse-avant': (50, 60), 'piece-apres': (55, 60), 'piece-travaux': (40, 45), 'grenier-avant': (50, 55), 'cuisine-claire': (45, 60), 'cuisine-claire-large': (50, 60), 'portes-blanches': (40, 55), 'dressing-chene-haut': (40, 55), 'dressing-chene-face': (45, 50), 'plafond-bois': (50, 40),
         'atelier-scie': (50, 60), 'biblio-fenetre': (45, 55), 'biblio-fenetre-haut': (50, 60), 'armoire-bois': (50, 62),
         'cuisine-ilot': (50, 75), 'cuisine-blanche': (50, 62), 'sous-escalier': (40, 55), 'banc-apres': (50, 60), 'banc-avant': (50, 60),
         'couloir-portes': (50, 60), 'sejour-parquet': (50, 68), 'salon-parquet': (50, 65), 'bureau-clair': (55, 55), 'bureau-orange': (55, 60),
         'table-chene': (50, 48), 'cuisine-pierre': (50, 60), 'ilot-niches': (50, 70)}

def u(p=''): return BASE + p.lstrip('/')
def absu(p=''): return DOMAIN + '/' + p.lstrip('/')

# ------------------------------------------------------------------ icônes (traits simples, 24 px)
ICONS = {
    'star': '<path d="M12 2.8l2.8 5.9 6.4.8-4.7 4.5 1.2 6.4L12 17.3l-5.7 3.1 1.2-6.4L2.8 9.500l6.4-.8z" fill="currentColor" stroke="none"/>',
    'phone': '<path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2"/>',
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
GLOGO = open(os.path.join(ROOT, 'src/google.svg')).read().strip()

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

# ------------------------------------------------------------------ tête de page
def head(title, desc, path, schema=None, index=True, preload=None):
    canon = absu(path)
    robots = 'noindex, nofollow' if PREVIEW else ('index, follow, max-image-preview:large' if index else 'noindex, follow')
    if GTM_ID and not PREVIEW:
        gtm = """<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments)}(function(){var c=null;try{c=JSON.parse(localStorage.getItem('hm_cookies')||'null');if(c&&Date.now()-c.t>15552e6)c=null}catch(e){}var v=c&&c.ok?'granted':'denied';gtag('consent','default',{ad_storage:v,ad_user_data:v,ad_personalization:v,analytics_storage:v,wait_for_update:c?0:500});gtag('set','ads_data_redaction',true);window.hmCookies=c})();</script>
""" + f"""<script>(function(w,d,s,l,i){{w[l]=w[l]||[];w[l].push({{'gtm.start':new Date().getTime(),event:'gtm.js'}});var f=d.getElementsByTagName(s)[0],j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;j.src='https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);}})(window,document,'script','dataLayer','{GTM_ID}');</script>"""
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
<link rel="preload" href="{u('assets/fonts/fraunces.woff2')}" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{u('assets/fonts/dm-sans-400.woff2')}" as="font" type="font/woff2" crossorigin>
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
NAV = [('Mobilier sur mesure', 'mobilier-sur-mesure/'), ('Menuiserie intérieure', 'menuiserie-interieure/'), ('Extérieur bois', 'menuiserie-exterieure/'),
       ('Réalisations', 'realisations/'), ('Professionnels', 'professionnels/'), ('Contact', 'contact/')]

def logo(blanc=False):
    n = 'logo-hm-blanc' if blanc else 'logo-hm'
    return f'<img src="{u(f"assets/img/{n}.png")}" width="130" height="90" alt="Menuiserie HM">'

def header(current='', lp=False):
    tel = f'<a class="hdr-tel" href="tel:{PHONE_INTL}" aria-label="Appeler le {PHONE_DISPLAY}">{ico("phone")}<span>{PHONE_DISPLAY}</span></a>'
    if lp:
        return f"""<header class="hdr hdr-lp" id="top"><a class="brand" href="#top" aria-label="Menuiserie HM">{logo()}</a><div class="hdr-act">{tel}</div></header>"""
    links = ''.join(f'<a href="{u(p)}"{" aria-current=page" if p == current else ""}>{E(n)}</a>' for n, p in NAV)
    return f"""<header class="hdr"><a class="brand" href="{u()}" aria-label="Menuiserie HM, accueil">{logo()}</a>
<nav class="nav" id="nav" aria-label="Menu principal">{links}<a class="nav-x" href="{NEWOOD}" rel="noopener">Newood, le sur mesure en kit</a></nav>
<div class="hdr-act">{tel}<a class="btn" href="{u('contact/')}#devis">Devis gratuit</a>
<button class="burger" type="button" aria-controls="nav" aria-expanded="false" aria-label="Ouvrir le menu">{ico('menu')}{ico('close')}</button></div></header>"""

def mbar():
    return f"""<div class="mbar" role="navigation" aria-label="Contact rapide"><a href="tel:{PHONE_INTL}">{ico('phone')}<span>Appeler</span></a>
<a class="mbar-cta" href="#devis">Devis gratuit</a></div>"""

def bandeau():
    if not GTM_ID or PREVIEW: return ''
    return f"""<div class="ck" id="cookies" role="dialog" aria-label="Cookies" hidden><p>Nous utilisons des cookies Google pour savoir quelles publicités amènent des demandes de devis. <a href="{u('confidentialite/')}">En savoir plus</a></p><div><button class="btn btn-l" type="button" data-ck="0">Refuser</button><button class="btn" type="button" data-ck="1">Accepter</button></div></div>"""

def footer(lp=False):
    year = datetime.date.today().year
    nav = '' if lp else '<div><b>Le site</b>' + ''.join(f'<a href="{u(p)}">{E(n)}</a>' for n, p in NAV) + '</div>'
    return f"""<footer class="ftr"><div class="ftr-grid"><div class="ftr-brand">{logo(True)}<p>Menuisier à Heusy : mobilier sur mesure et menuiserie intérieure autour de Theux, Spa et Stavelot.</p></div>{nav}
<div><b>Contact</b><a href="tel:{PHONE_INTL}">{PHONE_DISPLAY}</a><a href="mailto:{EMAIL}">{EMAIL}</a></div>
<div><b>Atelier</b><span>{ADDRESS[0]}<br>{ADDRESS[1]} {ADDRESS[2]}</span><span>Du lundi au vendredi<br>7 h 30 à 17 h 30</span></div></div>
<div class="ftr-bottom"><span>© {year} {BRAND}, {TVA}</span><a href="{FACEBOOK}" rel="noopener">Facebook</a><a href="{INSTAGRAM}" rel="noopener">Instagram</a><a href="{u('mentions-legales/')}">Mentions légales</a><a href="{u('confidentialite/')}">Confidentialité</a>{'<a href="#cookies" data-ck-open>Cookies</a>' if GTM_ID and not PREVIEW else ''}</div></footer>
{mbar()}
{bandeau()}</body></html>"""

def page(path, title, desc, body, current='', lp=False, home=False, index=True, schema=None, preload=None, sitemap=True):
    for a, b in ((' ?', '\u00a0?'), (' !', '\u00a0!'), (' :', '\u00a0:'), ('« ', '«\u00a0'), (' »', '\u00a0»'), (' €', '\u00a0€'), ('7 h 30', '7\u00a0h\u00a030')): body = body.replace(a, b)
    content = head(title, desc, path, schema=schema, index=index and not lp, preload=preload)
    content += f'<body class="{"is-lp" if lp else "is-home" if home else ""}"><a class="skip" href="#main">Aller au contenu</a>{header(current, lp)}<main id="main">{body}</main>{footer(lp)}'
    if 'id="devis"' not in body: content = content.replace('href="#devis"', f'href="{u("contact/")}#devis"')
    write(path, content, sitemap=sitemap and index and not lp)

def write(path, content, sitemap=True):
    dest = os.path.join(OUT, path, 'index.html') if path and not path.endswith('.html') else os.path.join(OUT, path or 'index.html')
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    open(dest, 'w').write(content)
    if sitemap: SITEMAP.append(path)

# ------------------------------------------------------------------ blocs
ALTS = {
    'terrasse-angle': 'Structure de terrasse en bois sur poteaux, le long d’une maison en briques', 'terrasse-facade': 'Structure de terrasse en bois vue du jardin',
    'terrasse-solives': 'Solives d’une terrasse en bois vues du dessus', 'terrasse-avant': 'Le terrain et les fondations avant la terrasse',
    'terrasse-montage': 'Montage des premiers poteaux et poutres', 'terrasse-dessus': 'Structure de terrasse à hauteur des pièces de vie',
    'piece-travaux': 'Pièce en travaux, murs et plafond en cours de finition', 'piece-apres': 'La même pièce terminée, avec cuisine et îlot en bois',
    'grenier-avant': 'Grenier avant les travaux, charpente et plancher d’origine', 'grenier-pendant': 'Le même grenier pendant les travaux, cloisons en panneaux de bois',
    'portes-blanches': 'Palier avec portes intérieures blanches et parquet clair', 'parquet-palier': 'Parquet clair posé sur un palier', 'cuisine-claire': 'Cuisine blanche en L, plan de travail en bois',
    'cuisine-claire-large': 'Cuisine blanche sur mesure devant une grande fenêtre', 'cuisine-claire-detail': 'Façades blanches et four intégré, plan de travail en bois', 'atelier-caissons': 'Caissons d’une bibliothèque en cours de fabrication dans l’atelier',
    'accueil-cuisine': 'Cuisine sur mesure à façades bois contre un mur en pierre, réalisée par Menuiserie HM',
    'biblio-portes-fermees': 'Bibliothèque murale sur mesure, toutes portes fermées', 'biblio-portes-ouvertes': 'La même bibliothèque, portes et tiroirs ouverts',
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

def crumbs(items):
    return '<nav class="crumbs" aria-label="Fil d’Ariane">' + ''.join(
        f'<a href="{u(p)}">{E(n)}</a>' if i < len(items) - 1 else f'<span aria-current="page">{E(n)}</span>' for i, (n, p) in enumerate(items)) + '</nav>'

def im(n, sizes, eager=False): return img(n, ALTS[n], sizes=sizes, eager=eager)

def oks(items=('Visite et métré gratuits', 'Réponse sous 48 h ouvrables', 'Posé par notre équipe')):
    return '<ul class="oks">' + ''.join(f'<li>{ico("check")}{x}</li>' for x in items) + '</ul>'

def mosaique(photos, legende=''):
    """Photos arrondies du haut de page, avec la note Google posée dessus."""
    n = len(photos)
    f = ''.join(f'<figure>{im(p, "(max-width: 980px) 60vw, 400px" if i == 0 else "(max-width: 980px) 40vw, 280px", eager=i == 0)}' + (f'<figcaption class="cap">{legende}</figcaption>' if legende and i == n - 1 else '') + '</figure>' for i, p in enumerate(photos))
    return f'<div class="mos n{n}">{f}{badge()}</div>'

def phead(h1, lead, photos, crumb, btn='Demander un devis gratuit'):
    """Haut des pages intérieures."""
    return f"""<section class="top"><div class="top-t">{crumbs(crumb)}<h1>{h1}</h1><p>{lead}</p><div class="duo-b"><a class="btn" href="#devis">{btn}</a><a class="btn btn-l" href="tel:{PHONE_INTL}">{ico('phone')}{PHONE_DISPLAY}</a></div>{oks()}</div>{mosaique(photos)}</section>"""

def etoiles(): return f'<span class="et" aria-hidden="true">{ico("star") * 5}</span>'

def badge():
    return f'<div class="bdg">{GLOGO}<strong>{GOOGLE_NOTE}</strong><span>{etoiles()}Avis Google</span></div>'

def avis():
    """Un témoignage en grand, les autres autour. Le nombre d'avis n'est pas affiché (demande d'Aymeric, 19/12/2026)."""
    c = ''
    for k, (a, s, t, fort) in enumerate(AVIS):
        txt = E(t)
        if fort: txt = txt.replace(E(fort), f'<em>{E(fort)}</em>')
        c += f'<figure class="v{k + 1}">{etoiles()}<blockquote>{txt}</blockquote><figcaption><span class="ini" aria-hidden="true">{E(a[0].upper())}</span><span><b>{E(a)}</b>{E(s)}</span>{GLOGO}</figcaption></figure>'
    return f"""<section class="sec alt avis"><div class="hd-l"><h2>Ce que nos clients <em>en disent</em></h2><div class="av-n">{GLOGO}<strong>{GOOGLE_NOTE}</strong>{etoiles()}<span>sur Google</span></div></div><div class="av">{c}</div></section>"""

def coord():
    L = [('phone', 'Téléphone', f'<a href="tel:{PHONE_INTL}">{PHONE_DISPLAY}</a>'), ('mail', 'E-mail', f'<a href="mailto:{EMAIL}">{EMAIL}</a>'), ('pin', 'Atelier de Heusy', f'{ADDRESS[0]}, {ADDRESS[1]} {ADDRESS[2]}'), ('clock', 'Horaires', 'Du lundi au vendredi, 7 h 30 à 17 h 30')]
    return '<ul class="coord">' + ''.join(f'<li>{ico(i)}<span><small>{a}</small><b>{b}</b></span></li>' for i, a, b in L) + '</ul>'



def ouvrir(h='Fermée, elle disparaît. <em>Ouverte, elle range tout.</em>', cls='alt'):
    sz = '(max-width: 980px) 100vw, 640px'
    return f"""<section class="sec {cls}"><div class="duo open" data-open><figure class="duo-f open-ph">{im('biblio-portes-fermees', sz)}<div class="open-top">{im('biblio-portes-ouvertes', sz)}</div></figure><div class="duo-t"><h2>{h}</h2><p>Cette bibliothèque entoure la fenêtre du salon. Portes fermées, elle se fond dans le mur. Derrière, il y a de quoi ranger toute une pièce, borne d’arcade comprise.</p>
<button class="btn" type="button" aria-pressed="false" data-on="Refermer les portes" data-off="Ouvrir les portes">Ouvrir les portes</button></div></div></section>"""

def compare(h='Un dessous d’escalier devenu <em>banc d’entrée</em>', p='Le mur abîmé a disparu derrière un banc, des rangements fermés et un habillage en tasseaux. Faites glisser pour comparer.', lien=True, cls=''):
    sz = '(max-width: 980px) 100vw, 640px'
    return f"""<section class="sec {cls}"><div class="duo inv"><div class="duo-t"><h2>{h}</h2><p>{p}</p>{f'<a class="lien" href="{u("realisations/")}">Voir toutes les réalisations {ico("arrow")}</a>' if lien else ''}</div>
<div class="duo-f cmp">{img('cmp-apres', 'Dessous d’escalier après les travaux', sizes=sz)}<div class="cmp-av">{img('cmp-avant', 'Dessous d’escalier avant les travaux', sizes=sz)}</div>
<span class="tag">Avant</span><span class="tag tag-ap">Après</span><span class="cmp-bar" aria-hidden="true"></span><input type="range" min="0" max="100" value="52" aria-label="Comparer avant et après"></div></div></section>"""

def bande(items, h='Quelques <em>réalisations</em>', cls=''):
    """Photos à faire défiler."""
    f = ''.join(f'<figure class="{c}">{im(n, "(max-width: 620px) 280px, 620px" if c == "l1" else "360px")}<figcaption class="cap">{t}</figcaption></figure>' for n, t, c in items)
    nom = h.replace('<em>', '').replace('</em>', '')
    return f"""<section class="sec bande {cls}" data-bande><div class="hd-l"><h2>{h}</h2><div class="fl"><button type="button" aria-label="Photos précédentes" data-d="-1">{ico('arrow')}</button><button type="button" aria-label="Photos suivantes" data-d="1">{ico('arrow')}</button></div></div><div class="bande-s" tabindex="0" role="region" aria-label="{nom}">{f}</div></section>"""

BANDE = [('cuisine-pierre', 'Cuisine contre un mur en pierre', 't1'), ('table-chene', 'Table en chêne', 't3'), ('bureau-orange', 'Bureau sur mesure', 't2'),
         ('biblio-ouverte', 'Bibliothèque murale', 'l1'), ('sous-escalier', 'Placard sous escalier', 't3'), ('dressing-chene-haut', 'Dressing en chêne', 't1'),
         ('cuisine-claire-large', 'Cuisine blanche et bois', 'l1'), ('portes-blanches', 'Portes et parquet', 't3'), ('bureau-clair', 'Cabinet professionnel', 't1')]

def atelier(cls='alt'):
    return f"""<section class="sec {cls}"><div class="duo"><div class="feat-f atel-f"><figure class="feat-g">{im('biblio-montage', '(max-width: 980px) 90vw, 560px')}<figcaption class="cap">Assemblée</figcaption></figure><figure class="feat-p">{im('atelier-caissons', '(max-width: 980px) 40vw, 250px')}<figcaption class="cap">Les caissons</figcaption></figure></div><div class="duo-t"><h2>Tout sort de <em>notre atelier de Heusy</em></h2><p>Vos meubles y sont découpés et assemblés, puis nous venons les poser. Ici, une bibliothèque : d’abord les caissons, puis le meuble monté une première fois avant de partir chez son propriétaire.</p>
<div class="adr">{ico('pin')}<div><b>{ADDRESS[0]}, {ADDRESS[1]} {ADDRESS[2]}</b><span>Du lundi au vendredi, de 7 h 30 à 17 h 30</span></div></div><a class="btn" href="tel:{PHONE_INTL}">{ico('phone')}Appeler l’atelier</a></div></div></section>"""

def steps(items=None, h='De la première visite <em>à la pose</em>', cls=''):
    li = ''.join(f'<li><h3>{E(t)}</h3><p>{E(p)}</p>{f"<span class=pay>{E(pay)}</span>" if pay else ""}</li>' for t, p, pay in (items or ETAPES))
    return f'<section class="sec steps {cls}"><div class="hd"><h2>{h}</h2></div><ol>{li}</ol></section>'

def faq(items, h='Les questions <em>qu’on nous pose</em>'):
    return f'<section class="sec"><div class="faq-in"><div class="hd"><h2>{h}</h2><p>Une autre question ? Appelez-nous, nous répondons du lundi au vendredi.</p><a class="lien" href="tel:{PHONE_INTL}">{ico("phone")}{PHONE_DISPLAY}</a></div><div class="faq">' + ''.join(f'<details><summary>{E(q)}</summary><p>{E(a)}</p></details>' for q, a in items) + '</div></div></section>'

def zone(cls='alt'):
    li = ''.join(f'<li>{E(v)}</li>' for v in ZONE_VILLES)
    return f"""<section class="sec zone {cls}" id="zone"><div class="zone-in"><div><h2>Nous venons <em>jusque chez vous</em></h2><p>Environ 30 km autour de l’atelier, entre le pays de Herve, la vallée de l’Ourthe et les Hautes Fagnes.</p><ul>{li}</ul><p>Votre commune n’est pas dans la liste ? <a href="tel:{PHONE_INTL}">Appelez-nous</a>, nous vous dirons si c’est possible.</p></div><figure>{ZONE_SVG}</figure></div></section>"""

def exterieur():
    return f"""<section class="sec"><div class="duo"><figure class="duo-f">{im('terrasse-angle', '(max-width: 980px) 100vw, 640px')}</figure><div class="duo-t"><h2>Et dehors, <em>terrasses et bardages</em></h2><p>Nous réalisons aussi des projets extérieurs en bois : terrasses, bardages et carports, dessinés selon votre maison et votre terrain.</p><a class="lien" href="{u('menuiserie-exterieure/')}">Voir les projets extérieurs {ico('arrow')}</a></div></div></section>"""

def deux():
    return f"""<section class="sec" ><div class="deux"><a class="deux-a" href="{u('professionnels/')}"><div><h2>Vous êtes professionnel ?</h2><p>Architectes, entreprises générales, horeca, collectivités : nous réalisons vos plans.</p><span class="lien">Espace professionnels {ico('arrow')}</span></div><figure>{im('bureau-face', '(max-width: 620px) 100vw, 250px')}</figure></a>
<a class="deux-b" href="{NEWOOD}" rel="noopener"><div><img src="{u('assets/img/logo-newood-clair.png')}" width="420" height="84" alt="Newood" loading="lazy"><h2>Vous préférez monter vous-même ?</h2><p>Newood, notre sur mesure en kit. Vous composez le meuble en 3D, nous le découpons à l’atelier.</p><span class="lien">Découvrir Newood {ico('arrow')}</span></div></a></div></section>"""

def feature(id_, h, txt, pts, grande, petite, btn, flip=False, legendes=('', '')):
    cap = [f'<figcaption class="cap">{x}</figcaption>' if x else '' for x in legendes]
    li = ''.join(f'<li>{ico("check")}{x}</li>' for x in pts)
    return f"""<section class="feat{' flip' if flip else ''}" id="{id_}"><div class="feat-f"><figure class="feat-g">{im(grande, '(max-width: 980px) 90vw, 560px')}{cap[0]}</figure><figure class="feat-p">{im(petite, '(max-width: 980px) 40vw, 250px')}{cap[1]}</figure></div><div class="feat-t"><h2>{h}</h2><p>{txt}</p><ul>{li}</ul><a class="btn" href="#devis">{btn}</a></div></section>"""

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
<p class="fhelp">Une idée suffit, nous en reparlons pendant la visite.</p>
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

def quote(source, preset='', h='Parlez-nous <em>de votre projet</em>', form=None, p='Nous vous rappelons pour convenir d’une visite, gratuite et sans engagement.'):
    return f"""<section class="quote"><div class="quote-t"><h2>{h}</h2><p>{p}</p>{coord()}</div>
{form or form_card(source, preset)}</section>"""

# ------------------------------------------------------------------ pages
def build_home():
    cartes = ''.join(f'<a href="{u(h)}">{im(n, "(max-width: 980px) 50vw, 520px")}<div><h3>{E(t)}</h3><p>{E(d)}</p><span class="go">{ico("arrow")}</span></div></a>' for t, d, n, h in CARTES)
    body = f"""<section class="top"><div class="top-t"><span class="kic">{ico('pin')}Atelier à Heusy, province de Liège</span><h1>Votre menuisier <em>à&nbsp;Heusy, Theux et&nbsp;Spa</em></h1><p>Cuisines, dressings, bibliothèques, portes et parquets sur mesure. Nous prenons les mesures chez vous, fabriquons dans notre atelier et venons poser.</p>
<div class="duo-b"><a class="btn" href="#devis">Demander un devis gratuit</a><a class="btn btn-l" href="tel:{PHONE_INTL}">{ico('phone')}{PHONE_DISPLAY}</a></div>{oks()}</div>{mosaique(['accueil-cuisine', 'dressing-chene-haut', 'biblio-montage'], 'Dans notre atelier')}</section>
<section class="sec serv"><div class="hd"><h2>Ce que nous faisons <em>chez vous</em></h2><p>Chaque pièce est dessinée pour vos murs, vos hauteurs et ce que vous avez à ranger.</p></div><div class="srv">{cartes}</div></section>
{avis()}{bande(BANDE[1:] + BANDE[:1])}{atelier()}{compare()}{steps(cls='alt')}{faq(FAQ_MOBILIER[:1] + FAQ_MOBILIER[2:3] + FAQ_MOBILIER[4:])}{zone()}{deux()}{quote('Accueil')}"""
    page('', 'Menuisier en province de Liège · Mobilier sur mesure · Menuiserie HM',
         'Menuiserie HM : dressings, cuisines, bibliothèques, portes et parquets sur mesure, fabriqués dans notre atelier de Heusy (Theux) et posés en province de Liège. Visite et devis gratuits.',
         body, home=True, schema=[org_schema()], preload='accueil-cuisine')

def build_mobilier():
    C = [('Accueil', ''), ('Mobilier sur mesure', 'mobilier-sur-mesure/')]
    body = phead('Des meubles sur mesure, <em>fabriqués à Heusy</em>', 'Cuisines, dressings, bibliothèques et meubles TV, fabriqués à Heusy et posés par notre équipe.', ['cuisine-pierre', 'armoire-bois'], C)
    body += feature('cuisines', 'Votre cuisine, <em>dessinée pour votre pièce</em>', 'Nous partons de votre façon de cuisiner. Caissons et façades sont fabriqués à l’atelier, puis nous posons l’ensemble.',
                    ['Plan de travail et électroménager intégré', 'Eau et électricité coordonnées avec nos partenaires', 'Un seul interlocuteur jusqu’à la pose'], 'cuisine-claire', 'cuisine-claire-detail', 'Devis pour ma cuisine')
    body += feature('dressings', 'Un dressing <em>jusqu’au plafond</em>', 'Un modèle standard s’arrête à une hauteur fixe. Le nôtre monte jusqu’en haut, suit la pente du toit et s’adapte à ce que vous rangez.',
                    ['Penderies, tiroirs, étagères à chaussures', 'Portes battantes ou coulissantes', 'Poignées et finitions au choix'], 'dressing-chene-haut', 'dressing-chene-face', 'Devis pour mon dressing', True)
    body += f'<div id="meubles">{ouvrir(cls="")}</div>' + bande([x for x in BANDE if x[0] not in ('cuisine-pierre', 'portes-blanches', 'cuisine-claire-large')], 'Bureaux, tables <em>et rangements</em>', 'alt')
    body += f"""<section class="sec mats"><div class="hd"><h2>Quatre matériaux, <em>selon l’usage</em></h2></div><dl>{''.join(f'<div><dt>{E(t)}</dt><dd>{E(d)}</dd></div>' for t, d, _ in MATERIAUX)}</dl></section>
{avis()}{steps()}{atelier()}{faq(FAQ_MOBILIER)}{zone()}{quote('Mobilier sur mesure', h='Décrivez-nous <em>votre meuble</em>')}"""
    page('mobilier-sur-mesure/', 'Meuble sur mesure, dressing et cuisine · Province de Liège · Menuiserie HM',
         'Dressings, cuisines, bibliothèques, meubles TV et salles de bain sur mesure, fabriqués dans notre atelier de Heusy et posés en province de Liège. Visite et devis gratuits.',
         body, current='mobilier-sur-mesure/', preload='cuisine-pierre', schema=[org_schema(), faq_schema(FAQ_MOBILIER), crumb_schema(C)])

def build_interieur():
    C = [('Accueil', ''), ('Menuiserie intérieure', 'menuiserie-interieure/')]
    body = phead('Portes, parquets et <em>habillages bois</em>', 'La même équipe pour les portes, les sols et les finitions, assortis à vos meubles.', ['banc-apres', 'cadre-cuisine'], C)
    body += feature('portes', 'Des portes <em>pour chaque ouverture</em>', 'Dans les maisons anciennes, les ouvertures ont rarement une taille courante. Nous posons des portes standards ou nous les fabriquons à la bonne mesure.',
                    ['Portes battantes ou coulissantes', 'Chambranles et ébrasements ajustés sur place', 'Cadres vitrés intérieurs en bois'], 'portes-blanches', 'cadre-vitre', 'Devis pour mes portes')
    body += feature('parquets', 'Un parquet <em>assorti à vos meubles</em>', 'Massif, contrecollé ou flottant : nous posons le sol avec ses plinthes et ses finitions.',
                    ['Plinthes et seuils compris', 'Toute la maison ou une seule pièce', 'Conseil selon le support et l’usage'], 'salon-parquet', 'parquet-palier', 'Devis pour mon parquet', True)
    G = [('grenier-avant', 'Avant'), ('grenier-pendant', 'Pendant'), ('couloir-portes', 'Après')]
    body += f"""<section class="sec" id="parachevement"><div class="hd-l"><div class="hd" style="margin:0"><h2>Cloisons, plafonds et greniers <em>à aménager</em></h2><p>Diviser une grande chambre en deux, aménager un grenier, refaire un plafond : nous réalisons aussi le parachèvement, avant de poser vos portes, vos sols et vos meubles.</p></div><a class="btn" href="#devis">Devis pour mon parachèvement</a></div>
<div class="trio">{''.join(f'<figure>{im(n, "(max-width: 620px) 100vw, 400px")}<figcaption class="cap">{t}</figcaption></figure>' for n, t in G)}</div><p class="trio-l">Un grenier vide devenu un étage : cloisons, plafonds, portes et parquet par la même équipe.</p></section>"""
    body += f"""<div id="habillages">{compare('Le bois sur les murs, les plafonds <em>et sous l’escalier</em>', 'Tasseaux, lames et niches sont dessinés avec le reste de la pièce. Ici, un dessous d’escalier devenu banc d’entrée. Faites glisser pour comparer.', cls='alt')}</div>
{exterieur()}{avis()}{steps()}{faq(FAQ_INTERIEUR)}{zone()}{quote('Menuiserie intérieure', 'Portes ou parquet')}"""
    page('menuiserie-interieure/', 'Menuiserie intérieure · Portes, parquets, habillages bois · Liège · Menuiserie HM',
         'Portes intérieures sur mesure, parquets massifs ou contrecollés et habillages bois posés par notre équipe autour de Theux, Spa et Stavelot. Visite et devis gratuits.',
         body, current='menuiserie-interieure/', preload='banc-apres', schema=[org_schema(), faq_schema(FAQ_INTERIEUR), crumb_schema(C)])

def build_exterieur():
    C = [('Accueil', ''), ('Extérieur bois', 'menuiserie-exterieure/')]
    T = [('Terrasses', 'Structure seule ou terrasse complète, au sol ou en hauteur selon votre terrain.'),
         ('Bardages', 'Un habillage en bois pour une façade, un pignon ou une extension.'),
         ('Carports', 'Un abri en bois à vos dimensions, assorti à la maison.')]
    S = [('Votre demande', 'Par le formulaire ou au téléphone. Des photos du terrain nous aident.', None), ('Visite et métré', 'Nous venons voir la maison, le terrain et les accès. Gratuit.', None),
         ('Devis détaillé', 'Chaque poste est chiffré clairement.', None), ('Préparation', 'Choix du bois et planning convenus avec vous.', None), ('Pose et réception', 'Notre équipe monte l’ouvrage et le vérifie avec vous.', None)]
    E3 = [('terrasse-avant', 'Le terrain préparé'), ('terrasse-montage', 'Poteaux et poutres'), ('terrasse-dessus', 'Structure posée')]
    body = phead('Terrasses, bardages et carports <em>en bois</em>', 'Des projets extérieurs dessinés pour votre maison, avec le même soin que vos meubles.', ['terrasse-angle', 'terrasse-solives'], C)
    body += f"""<section class="sec mats mats-3"><div class="hd"><h2>Ce que nous réalisons <em>dehors</em></h2></div><dl>{''.join(f'<div><dt>{E(t)}</dt><dd>{E(d)}</dd></div>' for t, d in T)}</dl></section>
<section class="sec alt"><div class="hd"><h2>Une structure de terrasse <em>à hauteur du salon</em></h2><p>Le jardin est en contrebas. Nous avons monté la structure en bois qui longe toute la maison : poteaux, poutres et solives.</p></div><div class="trio">{''.join(f'<figure>{im(n, "(max-width: 620px) 100vw, 400px")}<figcaption class="cap">{t}</figcaption></figure>' for n, t in E3)}</div></section>
{steps(S, 'Du premier appel <em>à la pose</em>')}{avis()}{faq(FAQ_EXTERIEUR)}{zone()}{quote('Menuiserie extérieure', 'Terrasse ou bardage', h='Parlez-nous de <em>votre extérieur</em>')}"""
    page('menuiserie-exterieure/', 'Terrasse en bois, bardage et carport · Province de Liège · Menuiserie HM',
         'Terrasses en bois, bardages et carports réalisés par Menuiserie HM autour de Theux, Spa et Stavelot. Visite, métré et devis gratuits.',
         body, current='menuiserie-exterieure/', preload='terrasse-angle', schema=[org_schema(), faq_schema(FAQ_EXTERIEUR), crumb_schema(C)])

def build_realisations():
    C = [('Accueil', ''), ('Réalisations', 'realisations/')]
    def pr(cls, h, p, names):
        return f'<article class="pr {cls}"><h2>{h}</h2><p>{p}</p><div class="pr-g">' + ''.join(f'<figure>{im(n, "(max-width: 900px) 100vw, 50vw")}</figure>' for n in names) + f'</div></article>'
    body = phead('Nos dernières <em>réalisations</em>', 'Des meubles et des aménagements dessinés, fabriqués et posés par notre équipe.', ['table-chene', 'cuisine-ilot'], C, 'Parler de mon projet')
    body += ouvrir('Bibliothèque <em>autour d’une fenêtre</em>', '') + f"""<section class="sec prs">
{pr('a', 'Cuisine et rangements assortis', 'Cuisine en angle contre le mur en pierre, îlot et armoire murale.', ['cuisine-pierre', 'armoire-bois', 'ilot-niches'])}
{pr('a', 'Cuisine blanche, plan de travail en bois', 'Façades sans poignées, four intégré et colonnes jusqu’au plafond.', ['cuisine-claire-large', 'cuisine-claire', 'cuisine-claire-detail'])}
{pr('b', 'Deux bureaux, deux ambiances', 'Plan de travail, tiroirs et rangements adaptés à chaque poste.', ['bureau-orange', 'bureau-clair'])}</section>
{compare('Banc d’entrée <em>sous escalier</em>', 'Un banc, des rangements fermés et un habillage en tasseaux, à la place d’un mur abîmé. Faites glisser pour comparer.', False, 'alt')}
<section class="sec prs">
{pr('c', 'Cuisine blanche et placards sous l’escalier', 'Les deux se suivent dans le même passage.', ['sous-escalier', 'cuisine-blanche'])}
{pr('a', 'Grenier aménagé', 'Avant, pendant et après : cloisons, plafonds, portes et parquet.', ['grenier-avant', 'grenier-pendant', 'couloir-portes'])}
{pr('b', 'Séjour rénové', 'Parquet et plinthes.', ['sejour-parquet', 'salon-parquet'])}
{pr('b', 'Grande table en chêne', 'Plateau aux angles arrondis, pied habillé avec une trappe.', ['table-chene', 'table-detail'])}
{pr('c', 'Dressing en chêne', 'Portes, niches et tiroirs sur toute la longueur du mur.', ['dressing-chene-face', 'dressing-chene-haut'])}
{pr('a', 'Structure de terrasse en bois', 'Poteaux, poutres et solives le long de la maison, avant la pose du plancher.', ['terrasse-facade', 'terrasse-solives', 'terrasse-dessus'])}
{pr('b', 'Portillon refait', 'L’ancien portillon à gauche, le nouveau à droite.', ['portillon-avant', 'portillon-apres'])}</section>
{quote('Réalisations', h='Le prochain projet <em>est le vôtre</em>')}"""
    page('realisations/', 'Réalisations : cuisines, bibliothèques, bureaux sur mesure · Menuiserie HM',
         'Cuisines, bibliothèques, dressings, bureaux, tables et parquets réalisés par Menuiserie HM en province de Liège, avec photos avant et après.',
         body, current='realisations/', preload='table-chene', schema=[org_schema(), crumb_schema(C)])

def build_pro():
    C = [('Accueil', ''), ('Professionnels', 'professionnels/')]
    D = [('Architectes et bureaux d’études', 'Nous réalisons vos plans : lecture des détails, validation des finitions, pose coordonnée avec les autres corps de métier.'),
         ('Entreprises générales', 'Menuiserie intérieure et mobilier en sous-traitance, sur plans et dans votre planning.'),
         ('Horeca et commerces', 'Comptoirs, banquettes, étagères et habillages prévus pour un usage intensif.'),
         ('Collectivités', 'Rangements, casiers, bancs et comptoirs d’accueil pour crèches, écoles et bâtiments publics.')]
    S = [('Vos plans', 'Plans, détails et cahier des charges. Réponse sous 48 heures ouvrables.', None), ('Offre de prix', 'Un chiffrage poste par poste, avec nos remarques techniques.', None),
         ('Validation', 'Matériaux, finitions et détails d’exécution validés avec vous.', None), ('Fabrication', 'Dans notre atelier de Heusy, selon le planning convenu.', None), ('Pose et réception', 'Coordonnée avec les autres corps de métier.', None)]
    body = phead('Agencement sur mesure <em>pour les professionnels</em>', 'Architectes, entreprises générales, horeca et collectivités : un atelier et une équipe pour réaliser vos plans, en province de Liège et au Luxembourg.', ['bureau-face', 'bureau-orange'], C, 'Envoyer vos plans')
    body += f"""<section class="sec mats"><div class="hd"><h2>Nous travaillons <em>avec</em></h2></div><dl>{''.join(f'<div><dt>{E(t)}</dt><dd>{E(d)}</dd></div>' for t, d in D)}</dl></section>
{bande([x for x in BANDE if x[0] in ('bureau-orange', 'bureau-clair', 'biblio-ouverte', 'table-chene', 'cuisine-pierre')], cls='alt')}{atelier('')}{steps(S, 'Du plan <em>à la réception</em>', 'alt')}{quote('', h='Un projet <em>à chiffrer</em>', form=pro_form(), p='Envoyez-nous vos plans. Nous revenons vers vous sous 48 heures ouvrables avec nos questions ou un premier chiffrage.')}"""
    page('professionnels/', 'Menuiserie et agencement sur mesure pour les professionnels · Menuiserie HM',
         'Agencements intérieurs, mobilier fixe et menuiserie sur plans pour architectes, entreprises générales, horeca et collectivités, en province de Liège et au Luxembourg.',
         body, current='professionnels/', preload='bureau-face', schema=[org_schema(), crumb_schema(C)])

def build_contact():
    body = f"""<section class="quote contact"><div class="quote-t">{crumbs([('Accueil', ''), ('Contact', 'contact/')])}<h1>Parlons de <em>votre projet</em></h1><p>La visite et le devis sont gratuits. Nous répondons sous 48 heures ouvrables.</p>
{coord()}</div>
{form_card('Contact')}</section>{zone('')}"""
    page('contact/', 'Contact et devis gratuit · Menuiserie HM · Theux', 'Contactez Menuiserie HM à Theux (Heusy) : téléphone, e-mail ou formulaire de devis. Visite et devis gratuits.',
         body, current='contact/', schema=[org_schema()])

def build_lp(lp):
    body = f"""<section class="lp"><div class="lp-t"><h1>{lp['h1'].replace('strong>', 'em>')}</h1><p>{lp['lead']}</p>{oks()}<div class="lp-ph"><figure>{im(lp['photo'], '(max-width: 980px) 100vw, 620px', eager=True)}</figure>{badge()}</div></div>{form_card(lp['source'], lp['preset'])}</section>
{avis()}{compare(lien=False) if 'interieure' in lp['slug'] else ouvrir(cls='')}{bande([x for x in BANDE if x[0] in lp['bande']], 'Fabriqués et posés <em>par notre équipe</em>', 'alt')}
{steps()}{atelier()}{faq(FAQ_INTERIEUR if 'interieure' in lp['slug'] else FAQ_MOBILIER)}{zone()}
<section class="fin"><div class="fin-b"><h2>La visite et le devis sont gratuits</h2><a class="btn" href="#devis">Demander mon devis</a><p>Un budget de moins de 1 000 € ? <a href="{NEWOOD}" rel="noopener">Newood, notre sur mesure en kit</a>, est fait pour vous.</p></div></section>"""
    page(lp['slug'], lp['title'], lp['desc'], body, lp=True, index=False, preload=lp['photo'])

def simple(path, title, desc, h1, content, index=True):
    page(path, title, desc, f'<section class="sec"><div class="prose"><h1>{h1}</h1>{content}</div></section>', index=index)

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
<h2>Cookies</h2><p>Avec votre accord, Google Tag Manager et Google Ads déposent des cookies qui nous indiquent quelles annonces amènent des demandes de devis. Sans accord, aucun cookie publicitaire n’est déposé. Votre choix est gardé six mois et vous pouvez le changer à tout moment avec le lien « Cookies » en bas de page.</p>""")

def build_merci():
    page('merci/', 'Merci · Menuiserie HM', 'Votre demande de devis est bien envoyée.', f"""<section class="fin"><div class="fin-b"><h1>Merci, votre demande est envoyée</h1><p>Nous vous recontactons sous 48 heures ouvrables pour fixer la visite.</p>
<a class="btn btn-w" href="{u()}">Retour à l’accueil</a></div></section>""", index=False)

def build_404():
    page('404.html', 'Page introuvable · Menuiserie HM', 'Page introuvable.', f'<section class="fin"><div class="fin-b"><h1>Page introuvable</h1><p>Cette page n’existe pas ou a été déplacée.</p><a class="btn btn-w" href="{u()}">Retour à l’accueil</a></div></section>', index=False)

HTACCESS = """ErrorDocument 404 /404.html
Options -Indexes
RewriteEngine On
RewriteCond %{HTTPS} off
RewriteRule ^ https://%{HTTP_HOST}%{REQUEST_URI} [L,R=301]
RewriteCond %{HTTP_HOST} ^menuiserie-hm\\.be$ [NC]
RewriteRule ^ https://www.menuiserie-hm.be%{REQUEST_URI} [L,R=301]
# Fichiers privés du formulaire, au cas où ils seraient déposés ici
<FilesMatch "^(agence_|leads_).*\\.(json|csv)$">
  Require all denied
</FilesMatch>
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
    os.makedirs(os.path.join(OUT, 'assets/css')); os.makedirs(os.path.join(OUT, 'assets/js'))
    shutil.copy(os.path.join(ROOT, 'src/site.css'), os.path.join(OUT, 'assets/css/site.css'))
    shutil.copy(os.path.join(ROOT, 'src/site.js'), os.path.join(OUT, 'assets/js/site.js'))
    shutil.copy(os.path.join(ROOT, 'favicon.ico'), os.path.join(OUT, 'favicon.ico'))
    build_home(); build_mobilier(); build_interieur(); build_exterieur(); build_realisations(); build_pro(); build_contact()
    for lp in LPS: build_lp(lp)
    build_legal(); build_merci(); build_404(); build_files()
    n = sum(len(f) for _, _, f in os.walk(OUT))
    print(f'{"Aperçu" if PREVIEW else "Production"} : {OUT} ({n} fichiers, {len(SITEMAP)} pages indexables)')

if __name__ == '__main__':
    main()
