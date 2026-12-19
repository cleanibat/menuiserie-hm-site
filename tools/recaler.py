#!/usr/bin/env python3
"""Cale deux photos du même endroit sur un même cadre (homographie sur 4 repères communs).
  - banc sous escalier : « avant » sur « après », pour le comparateur à glisser
  - bibliothèque : « ouverte » sur « fermée », pour le bouton qui ouvre les portes"""
import os, sys
from PIL import Image
S = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'sources')

def coef(src, dst, k):
    """Coefficients PIL : pour un point du cadre d'arrivée (dst), où lire dans la photo de départ (src)."""
    M = []
    for (X, Y), (x, y) in zip(src, dst):
        X, Y, x, y = X * k, Y * k, x * k, y * k
        M += [[x, y, 1, 0, 0, 0, -X * x, -X * y, X], [0, 0, 0, x, y, 1, -Y * x, -Y * y, Y]]
    for i in range(8):
        p = max(range(i, 8), key=lambda r: abs(M[r][i])); M[i], M[p] = M[p], M[i]
        v = M[i][i]; M[i] = [q / v for q in M[i]]
        for r in range(8):
            if r != i: f = M[r][i]; M[r] = [a - f * b for a, b in zip(M[r], M[i])]
    return [r[-1] for r in M]

def caler(depart, arrivee, src, dst, k, cadre, sortie_d, sortie_a):
    a = Image.open(arrivee).convert('RGB'); box = tuple(round(v * k) for v in cadre)
    d = Image.open(depart).convert('RGB').transform(a.size, Image.PERSPECTIVE, coef(src, dst, k), Image.BICUBIC)
    d.crop(box).save(f'{S}/{sortie_d}.jpg', quality=88); a.crop(box).save(f'{S}/{sortie_a}.jpg', quality=88)

caler(f'{S}/banc-avant.jpg', f'{S}/banc-apres.jpg', [(615, 85), (735, 428), (200, 1045), (112, 862)],
      [(492, 58), (645, 362), (195, 950), (98, 800)], 1.5, (34, 52, 786, 1052), 'cmp-avant', 'cmp-apres')
G = sys.argv[1] if len(sys.argv) > 1 else os.path.join(S, '../../menuiserie-hm/sources/drive-hugo/grand')
if os.path.exists(f'{G}/IMG_9404.jpg'):
    caler(f'{G}/IMG_9404.jpg', f'{G}/IMG_9395.jpg', [(305, 388), (1250, 440), (1238, 820), (318, 998)],
          [(408, 420), (1403, 467), (1385, 872), (410, 988)], 2, (152, 80, 1600, 1138), 'biblio-portes-ouvertes', 'biblio-portes-fermees')
