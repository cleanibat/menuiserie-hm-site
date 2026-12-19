#!/usr/bin/env python3
"""Cale la photo « avant » du banc sous escalier sur le cadre de la photo « après », pour le comparateur à glisser.
Homographie calculée sur 4 repères communs (haut et bas du limon, angle de la porte, croisement du carrelage)."""
import os
from PIL import Image
S = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'sources')
K = 1.5   # repères relevés sur 900x1200, sources en 1350x1800
SRC = [(615, 85), (735, 428), (200, 1045), (112, 862)]
DST = [(492, 58), (645, 362), (195, 950), (98, 800)]
CADRE = (34, 52, 786, 1052)   # zone couverte par les deux photos
M = []
for (X, Y), (x, y) in zip(SRC, DST):
    X, Y, x, y = X * K, Y * K, x * K, y * K
    M += [[x, y, 1, 0, 0, 0, -X * x, -X * y, X], [0, 0, 0, x, y, 1, -Y * x, -Y * y, Y]]
for i in range(8):
    p = max(range(i, 8), key=lambda r: abs(M[r][i])); M[i], M[p] = M[p], M[i]
    v = M[i][i]; M[i] = [q / v for q in M[i]]
    for r in range(8):
        if r != i: k = M[r][i]; M[r] = [a - k * b for a, b in zip(M[r], M[i])]
box = tuple(round(v * K) for v in CADRE)
a = Image.open(f'{S}/banc-avant.jpg').transform((1350, 1800), Image.PERSPECTIVE, [r[-1] for r in M], Image.BICUBIC)
a.crop(box).save(f'{S}/cmp-avant.jpg', quality=88)
Image.open(f'{S}/banc-apres.jpg').crop(box).save(f'{S}/cmp-apres.jpg', quality=88)
