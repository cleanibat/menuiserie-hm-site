#!/usr/bin/env python3
"""Prépare les images du site depuis sources/ : WebP 480/960/1600 (sans agrandir), logos, favicon, image de partage.

Photos réelles de Menuiserie HM (ancien site menuiserie-hm.com et newood.be) :
  dressing-chene-*   dressing en chêne posé (photo TrustUp, filigrane retiré par recadrage)
  plafond-bois       habillage bois d'un plafond (haut de la photo, le bas montre la salle en travaux)
  atelier-scie       atelier de Heusy (image de la vidéo newood.be)
Photos du Drive d'Hugo (19/12/2026) : toutes les autres. Copiées en 1800 px sans EXIF ni GPS (maisons de clients).
"""
import os, json
from PIL import Image, ImageEnhance

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'sources')
OUT = os.path.join(ROOT, 'assets/img')
os.makedirs(OUT, exist_ok=True)

# nom : (fichier source, recadrage (gauche, haut, droite, bas) en fraction ou None)
PHOTOS = {
    'dressing-chene-face': ('dressing-chene-face.webp', (0, 0, 1, 0.93)),
    'dressing-chene-haut': ('dressing-chene-haut.webp', None),
    'dressing-chene-porte': ('dressing-chene-duo.webp', (0.5, 0, 1, 1)),
    'plafond-bois': ('habillage-salle-4.webp', (0, 0, 1, 0.56)),
    'atelier-scie': ('atelier-scie.jpg', (0, 0.12, 1, 0.92)),
    'biblio-large': ('biblio-large.jpg', (0, 0.06, 1, 0.97)),
    'biblio-montage': ('biblio-montage.jpg', (0, 0.12, 1, 0.87)),
    'biblio-portes-fermees': ('biblio-portes-fermees.jpg', None),
    'biblio-portes-ouvertes': ('biblio-portes-ouvertes.jpg', None),
    'accueil-cuisine': ('accueil-cuisine.jpg', None),
    'cmp-avant': ('cmp-avant.jpg', None),
    'cmp-apres': ('cmp-apres.jpg', None),
    'biblio-fenetre': ('biblio-fenetre.jpg', None),
    'biblio-fenetre-haut': ('biblio-fenetre-haut.jpg', None),
    'biblio-ouverte': ('biblio-ouverte.jpg', None),
    'biblio-atelier': ('biblio-atelier.jpg', (0, 0.24, 1, 0.74)),
    'cuisine-pierre': ('cuisine-pierre.jpg', (0, 0, 1, 0.87)),
    'cuisine-ilot': ('cuisine-ilot.jpg', None),
    'armoire-bois': ('armoire-bois.jpg', None),
    'ilot-niches': ('ilot-niches.jpg', None),
    'cuisine-blanche': ('cuisine-blanche.jpg', None),
    'sous-escalier': ('sous-escalier.jpg', None),
    'banc-avant': ('banc-avant.jpg', None),
    'banc-apres': ('banc-apres.jpg', None),
    'portillon-avant': ('portillon-avant.jpg', None),
    'portillon-apres': ('portillon-apres.jpg', None),
    'table-chene': ('table-chene.jpg', None),
    'table-detail': ('table-detail.jpg', None),
    'bureau-clair': ('bureau-clair.jpg', None),
    'bureau-orange': ('bureau-orange.jpg', None),
    'sejour-parquet': ('sejour-parquet.jpg', None),
    'salon-parquet': ('salon-parquet.jpg', None),
    'couloir-portes': ('couloir-portes.jpg', None),
    'bureau-face': ('bureau-face.jpg', None),
    'cadre-cuisine': ('cadre-cuisine.jpg', None),
    'cadre-vitre': ('cadre-vitre.jpg', None),
    'terrasse-angle': ('terrasse-angle.jpg', None),
    'terrasse-facade': ('terrasse-facade.jpg', None),
    'terrasse-solives': ('terrasse-solives.jpg', None),
    'terrasse-avant': ('terrasse-avant.jpg', None),
    'terrasse-montage': ('terrasse-montage.jpg', None),
    'terrasse-dessus': ('terrasse-dessus.jpg', None),
    'piece-travaux': ('piece-travaux.jpg', None),
    'piece-apres': ('piece-apres.jpg', None),
    'grenier-avant': ('grenier-avant.jpg', None),
    'grenier-pendant': ('grenier-pendant.jpg', None),
    'portes-blanches': ('portes-blanches.jpg', None),
    'parquet-palier': ('parquet-palier.jpg', None),
    'cuisine-claire': ('cuisine-claire.jpg', None),
    'cuisine-claire-large': ('cuisine-claire-large.jpg', None),
    'cuisine-claire-detail': ('cuisine-claire-detail.jpg', None),
    'atelier-caissons': ('atelier-caissons.jpg', None),
}
# Correction d'exposition légère pour les photos prises dans une pièce sombre
LUM = {'grenier-avant': 1.2, 'accueil-cuisine': 1.06, 'biblio-portes-fermees': 1.12, 'biblio-portes-ouvertes': 1.12, 'biblio-large': 1.14, 'biblio-ouverte': 1.08, 'biblio-fenetre-haut': 1.1, 'cuisine-pierre': 1.06}
WIDTHS = (480, 960, 1600, 2400)

def crop(im, box):
    if not box: return im
    w, h = im.size
    l, t, r, b = box
    return im.crop((round(l * w), round(t * h), round(r * w), round(b * h)))

def main():
    sizes = {}
    for name, (f, box) in PHOTOS.items():
        im = crop(Image.open(os.path.join(SRC, f)).convert('RGB'), box)
        if name in LUM: im = ImageEnhance.Brightness(im).enhance(LUM[name])
        w, h = im.size
        sizes[name] = [w, h]
        made = [tw for tw in WIDTHS if tw < w] + ([w] if w <= WIDTHS[-1] else [])
        for tw in made:
            out = im if tw == w else im.resize((tw, round(h * tw / w)), Image.LANCZOS)
            out.save(os.path.join(OUT, f'{name}-{tw}.webp'), 'WEBP', quality=82, method=6)
        sizes[name].append(made)
        print(name, (w, h), made)
    json.dump(sizes, open(os.path.join(OUT, 'sizes.json'), 'w'))

    # Logos : original (fond clair) et version claire pour fonds sombres, recadrés au plus juste
    logo = Image.open(os.path.join(SRC, 'logo-hm.webp')).convert('RGBA')
    px = logo.load(); W, H = logo.size
    dark = Image.new('RGBA', logo.size, (0, 0, 0, 0)); dp = dark.load()
    light = Image.new('RGBA', logo.size, (0, 0, 0, 0)); lp = light.load()
    for y in range(H):
        for x in range(W):
            r, g, b, a = px[x, y]
            lum = (r * 299 + g * 587 + b * 114) / 1000
            orange = r > 150 and g < 150 and b < 110 and r - b > 90
            if orange:
                dp[x, y] = (r, g, b, 255); lp[x, y] = (r, g, b, 255)
            elif lum < 200:
                alpha = int(min(255, (200 - lum) * 255 / 170))
                dp[x, y] = (24, 22, 20, alpha); lp[x, y] = (246, 242, 236, alpha)
    bbox = dark.getbbox()
    for im, n in ((dark, 'logo-hm'), (light, 'logo-hm-clair')):
        c = im.crop(bbox); c.thumbnail((520, 520), Image.LANCZOS); c.save(os.path.join(OUT, f'{n}.png'), optimize=True)
        print(n, c.size)
    # Favicon et icônes : le monogramme sur fond clair
    mono = dark.crop(bbox)
    for s in (180, 192, 512):
        bg = Image.new('RGBA', (s, s), (255, 255, 255, 255))
        m = mono.copy(); m.thumbnail((int(s * 0.78), int(s * 0.78)), Image.LANCZOS)
        bg.alpha_composite(m, ((s - m.width) // 2, (s - m.height) // 2))
        bg.convert('RGB').save(os.path.join(OUT, f'icon-{s}.png'))
    bg = Image.new('RGBA', (48, 48), (255, 255, 255, 255)); m = mono.copy(); m.thumbnail((42, 42), Image.LANCZOS)
    bg.alpha_composite(m, ((48 - m.width) // 2, (48 - m.height) // 2))
    bg.convert('RGB').save(os.path.join(ROOT, 'favicon.ico'), sizes=[(48, 48)])

    # Image de partage 1200x630 : photo du dressing + logo clair sur bandeau sombre
    og = Image.new('RGB', (1200, 630), (28, 26, 24))
    ph = crop(Image.open(os.path.join(SRC, 'dressing-chene-haut.webp')).convert('RGB'), (0, 0.18, 1, 0.82))
    ph = ph.resize((700, round(ph.height * 700 / ph.width)), Image.LANCZOS)
    og.paste(ph.crop((0, (ph.height - 630) // 2, 700, (ph.height - 630) // 2 + 630)), (500, 0))
    lg = light.crop(bbox); lg.thumbnail((340, 340), Image.LANCZOS)
    og.paste(lg, (80, (630 - lg.height) // 2), lg)
    og.save(os.path.join(OUT, 'og-menuiserie-hm.jpg'), quality=84)

if __name__ == '__main__':
    main()
