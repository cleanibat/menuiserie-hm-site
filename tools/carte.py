#!/usr/bin/env python3
"""Carte de la zone d'intervention de Menuiserie HM -> src/zone.svg

Fond : communes belges 2019 (topojson, github.com/mathiasleroy/Belgium-Geographic-Data).
Zone colorée : communes francophones dont le centre est à moins de RAYON_KM de l'atelier (Heusy, Theux),
Verviers et Dison restent dans la zone : l'atelier (Heusy) est dans la commune de Verviers. Les exclusions
d'Hugo (Liège centre, Verviers, Dison) concernent le ciblage des pubs, pas la carte du site.
"""
import json, math, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ATELIER = (5.885, 50.572)          # Heusy (commune de Verviers), approximatif
RAYON_KM = 31
EXCLUES = {'Liège'}   # Liège ville : hors zone d'intervention affichée
# Communauté germanophone : site en français seulement
GERMANO = {'Eupen', 'Kelmis', 'La Calamine', 'Lontzen', 'Raeren', 'Bütgenbach', 'Büllingen', 'Amel', 'Amblève',
           'Sankt Vith', 'Saint-Vith', 'Burg-Reuland', 'Bullange', 'Butgenbach', 'Burg Reuland', 'Sankt-Vith'}
REPERES = ['Theux', 'Spa', 'Stavelot', 'Malmedy', 'Trois-Ponts', 'Aywaille', 'Jalhay', 'Stoumont',
           'Sprimont', 'Esneux', 'Waimes', 'Herve', 'Comblain-au-Pont', 'Chaudfontaine', 'Lierneux']

def km(a, b):
    dx = (a[0] - b[0]) * 111.32 * math.cos(math.radians(50.5)); dy = (a[1] - b[1]) * 110.57
    return math.hypot(dx, dy)

def decode(topo):
    arcs = []
    if 'transform' in topo:
        sx, sy = topo['transform']['scale']; tx, ty = topo['transform']['translate']
        for arc in topo['arcs']:
            x = y = 0; pts = []
            for dx, dy in arc:
                x += dx; y += dy; pts.append((x * sx + tx, y * sy + ty))
            arcs.append(pts)
    else:
        arcs = [[(p[0], p[1]) for p in arc] for arc in topo['arcs']]
    def ring(idx):
        out = []
        for i in idx:
            a = arcs[i] if i >= 0 else arcs[~i][::-1]
            out.extend(a if not out else a[1:])
        return out
    feats = []
    for g in list(topo['objects'].values())[0]['geometries']:
        polys = g['arcs'] if g['type'] == 'MultiPolygon' else [g['arcs']]
        feats.append((g['properties'], [[ring(r) for r in p] for p in polys]))
    if 'transform' not in topo:
        # Arcs en coordonnées projetées : on cale une transformation linéaire sur les centres (cx, cy) des communes
        xs, ys, los, las = [], [], [], []
        for props, polys in feats:
            pts = [q for poly in polys for r in poly for q in r]
            xs.append(sum(q[0] for q in pts) / len(pts)); ys.append(sum(q[1] for q in pts) / len(pts))
            los.append(props['cx']); las.append(props['cy'])
        def fit(u, v):
            n = len(u); mu = sum(u) / n; mv = sum(v) / n
            a = sum((x - mu) * (y - mv) for x, y in zip(u, v)) / sum((x - mu) ** 2 for x in u)
            return a, mv - a * mu
        ax, bx = fit(xs, los); ay, by = fit(ys, las)
        feats = [(props, [[[(q[0] * ax + bx, q[1] * ay + by) for q in r] for r in poly] for poly in polys]) for props, polys in feats]
    return feats

def main():
    feats = decode(json.load(open(os.path.join(ROOT, 'tools/belgique-communes.topo.json'))))
    # cadre : environ 55 x 42 km centré un peu à l'ouest de l'atelier
    lon0, lon1, lat0, lat1 = 5.30, 6.32, 50.19, 50.73
    W = 800; kx = W / ((lon1 - lon0) * math.cos(math.radians(50.5))); H = round((lat1 - lat0) * kx)
    def P(p): return ((p[0] - lon0) * math.cos(math.radians(50.5)) * kx, (lat1 - p[1]) * kx)
    def path(polys, name=''):
        d = ''
        for poly in polys:
            for r in poly:
                pts = [P(p) for p in r]
                if name == 'Weismes': pts = [q for q in pts if not (q[0] > 706 and q[1] < 260)]   # bande de l'ancien chemin de fer, large de quelques mètres
                aire = abs(sum(x1 * y2 - x2 * y1 for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]))) / 2
                if aire < 400: continue   # enclaves minuscules le long de la frontière allemande
                d += 'M' + 'L'.join(f'{x:.1f},{y:.1f}' for x, y in pts) + 'Z'
        return d
    zone, autres, labels = [], [], []
    for props, polys in feats:
        cx, cy = props['cx'], props['cy']
        if not (lon0 - .2 < cx < lon1 + .2 and lat0 - .2 < cy < lat1 + .2): continue
        name = props['namefr']
        inzone = km((cx, cy), ATELIER) <= RAYON_KM and name not in EXCLUES and name not in GERMANO and str(props['NISCODE_2019'])[0] in '68' and (str(props['NISCODE_2019']).startswith('63') or cy < 50.615)
        (zone if inzone else autres).append((name, path(polys, name)))
        if name in REPERES and inzone:
            x, y = P((cx, cy)); labels.append((name, x, y))
    ax, ay = P(ATELIER)
    svg = [f'<svg class="zone-map" viewBox="0 0 {W} {H}" role="img" aria-labelledby="zt"><title id="zt">Zone d\'intervention de Menuiserie HM autour de l\'atelier de Heusy (Theux)</title>']
    svg.append(f'<rect class="bg" width="{W}" height="{H}"/>')
    svg.append('<g class="c-out">' + ''.join(f'<path d="{d}"/>' for _, d in autres) + '</g>')
    svg.append('<g class="c-in">' + ''.join(f'<path d="{d}"><title>{n}</title></path>' for n, d in zone) + '</g>')
    for n, x, y in labels:
        svg.append(f'<g class="lbl"><circle cx="{x:.0f}" cy="{y:.0f}" r="3"/><text x="{x + 7:.0f}" y="{y + 4:.0f}">{n}</text></g>')
    svg.append(f'<g class="atelier"><circle cx="{ax:.0f}" cy="{ay:.0f}" r="16"/><circle cx="{ax:.0f}" cy="{ay:.0f}" r="6"/>'
               f'<text x="{ax + 22:.0f}" y="{ay - 10:.0f}">Atelier · Heusy</text></g>')
    # Liège et Verviers en repère discret (hors zone colorée)
    for n, (lo, la) in (('Liège', (5.573, 50.633)), ('Allemagne', (6.27, 50.62))):
        x, y = P((lo, la)); svg.append(f'<g class="lbl lbl-out"><text x="{x:.0f}" y="{y:.0f}" text-anchor="middle">{n}</text></g>')
    svg.append('</svg>')
    open(os.path.join(ROOT, 'src/zone.svg'), 'w').write(''.join(svg))
    print(len(zone), 'communes dans la zone :', ', '.join(sorted(n for n, _ in zone)))

if __name__ == '__main__':
    main()
