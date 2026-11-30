#!/usr/bin/env python3
"""Рисует подложку карты для сборника: content/<сборник>/map.svg.

Нужен один раз (и если захочется перерисовать стиль). Точки рассказов на подложку
ставит build.py из map.json, так что новые рассказы добавляются без этого скрипта.

Данные (скачать в папку, указанную аргументом):
  adm1.geojson   — регионы Грузии, geoBoundaries GEO ADM1 simplified (CC BY 4.0)
                   https://media.githubusercontent.com/media/wmgeolab/geoBoundaries/main/releaseData/gbOpen/GEO/ADM1/geoBoundaries-GEO-ADM1_simplified.geojson
  adm0.geojson   — соседние страны, Natural Earth 10m admin 0 (общественное достояние)
  rivers.geojson, rivers_eu.geojson — реки, Natural Earth 10m (общественное достояние)

  pip install shapely
  python3 make_map.py ~/geo content/10-za-odnim-stolom
"""
import json, math, os, sys
from shapely.geometry import shape, box, LineString, mapping
from shapely.ops import unary_union

GEO, COL = sys.argv[1], sys.argv[2]
F = json.load(open(os.path.join(COL, "map.json"), encoding="utf-8"))["frame"]
LON0, LON1, LAT0, LAT1, W = F["lon0"], F["lon1"], F["lat0"], F["lat1"], F["width"]
K = W / ((LON1 - LON0) * math.cos(math.radians((LAT0 + LAT1) / 2)))
H = round((LAT1 - LAT0) * K)
KX = K * math.cos(math.radians((LAT0 + LAT1) / 2))


def xy(lon, lat):
    return (lon - LON0) * KX, (LAT1 - lat) * K


def path(geom, tol=0.0):
    """shapely → атрибут d (в координатах svg)"""
    if tol:
        geom = geom.simplify(tol, preserve_topology=True)
    out = []
    def ring(coords, close):
        pts = [xy(*c[:2]) for c in coords]
        if len(pts) < 2:
            return
        out.append("M" + "L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + ("Z" if close else ""))
    def walk(g):
        t = g.geom_type
        if t == "Polygon":
            ring(g.exterior.coords, True)
            for i in g.interiors:
                ring(i.coords, True)
        elif t == "LineString":
            ring(g.coords, False)
        elif t.startswith("Multi") or t == "GeometryCollection":
            for p in g.geoms:
                walk(p)
    walk(geom)
    return "".join(out)


frame = box(LON0 - .3, LAT0 - .3, LON1 + .3, LAT1 + .3)

# регионы Грузии (geoBoundaries: Абхазия и Цхинвальский регион — в составе Грузии)
RU = {"Abkhazia": "Абхазия", "Kakheti": "Кахети", "Kvemo Kartli": "Квемо-Картли", "Tbilisi": "Тбилиси",
      "Mtskheta-Mtianeti": "Мцхета-Мтианети", "Samtskhe–Javakheti": "Самцхе-Джавахети", "Adjara": "Аджария",
      "Guria": "Гурия", "Shida Kartli": "Шида-Картли", "Imereti": "Имерети",
      "Racha-Lechkhumi and Kvemo Svaneti": "Рача-Лечхуми и Квемо-Сванети",
      "Samegrelo-Zemo Svaneti": "Самегрело-Земо-Сванети"}
# где подписать регион (lon, lat): у некоторых центр неудачный
LABEL = {"Абхазия": (40.95, 43.08), "Кахети": (45.85, 41.55), "Квемо-Картли": (44.35, 41.33),
         "Мцхета-Мтианети": (44.95, 42.42), "Самцхе-Джавахети": (43.35, 41.45), "Аджария": (42.05, 41.58),
         "Гурия": (42.2, 41.93), "Шида-Картли": (43.85, 42.08), "Имерети": (42.95, 42.0),
         "Рача-Лечхуми и Квемо-Сванети": (43.15, 42.7), "Самегрело-Земо-Сванети": (42.2, 42.75)}
regions = []
for f in json.load(open(os.path.join(GEO, "adm1.geojson")))["features"]:
    regions.append((RU[f["properties"]["shapeName"]], shape(f["geometry"]).buffer(0)))
georgia = unary_union([g for _, g in regions]).buffer(0.002).buffer(-0.002)

# соседи
NB = {"Russia": "Россия", "Turkey": "Турция", "Armenia": "Армения", "Azerbaijan": "Азербайджан"}
NBL = {"Россия": (44.2, 43.45), "Турция": (42.0, 41.12), "Армения": (44.5, 41.05), "Азербайджан": (45.85, 41.02)}
nbs = []
for f in json.load(open(os.path.join(GEO, "adm0.geojson")))["features"]:
    n = f["properties"].get("ADMIN")
    if n in NB:
        g = shape(f["geometry"]).buffer(0).intersection(frame).difference(georgia)
        nbs.append((NB[n], g))

# реки
RIV = {"Kura": "Кура", "Rioni": "Риони", "Alazani": "Алазани", "Iori": "Иори", "Khrami": "Храми",
       "Terek": "Терек", "Çoruh": "Чорохи"}
RIVL = {"Кура": (43.35, 41.93, -12), "Риони": (42.25, 42.19, 8), "Алазани": (45.95, 41.86, 35)}
rivers = []
for fn in ("rivers.geojson", "rivers_eu.geojson"):
    for f in json.load(open(os.path.join(GEO, fn)))["features"]:
        n = f["properties"].get("name")
        if n in RIV:
            g = shape(f["geometry"]).intersection(frame)
            if not g.is_empty:
                rivers.append(g)

# Большой Кавказ: штрихи-«горки» вдоль главного хребта (схема, не топография)
RIDGE = [(40.25, 43.36), (40.9, 43.27), (41.6, 43.13), (42.4, 42.98), (43.2, 42.8), (43.9, 42.67),
         (44.5, 42.57), (45.1, 42.45), (45.7, 42.2), (46.2, 41.95)]
ridge = LineString([xy(*p) for p in RIDGE])
hills = []
n = int(ridge.length // 13)
for i in range(n):
    p = ridge.interpolate(i * 13 + 6)
    off = 7 if i % 2 else -5
    x, y = p.x, p.y + off
    hills.append(f"M{x-5:.1f},{y+3:.1f}L{x:.1f},{y-4:.1f}L{x+5:.1f},{y+3:.1f}")
# Малый Кавказ и Джавахетское нагорье — пореже
LESSER = [(42.0, 41.55), (42.6, 41.62), (43.2, 41.7), (43.7, 41.62), (44.0, 41.5)]
lesser = LineString([xy(*p) for p in LESSER])
for i in range(int(lesser.length // 22)):
    p = lesser.interpolate(i * 22 + 8)
    x, y = p.x, p.y + (5 if i % 2 else -3)
    hills.append(f"M{x-4:.1f},{y+2.5:.1f}L{x:.1f},{y-3:.1f}L{x+4:.1f},{y+2.5:.1f}")


def text(cls, lon, lat, s, rot=0):
    x, y = xy(lon, lat)
    r = f' transform="rotate({rot} {x:.0f} {y:.0f})"' if rot else ""
    return f'<text class="{cls}" x="{x:.0f}" y="{y:.0f}"{r}>{s}</text>'


parts = [f'<svg class="gmap" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" role="img" '
         f'aria-label="Карта Грузии с местами рассказов">',
         f'<rect class="sea" width="{W}" height="{H}"/>']
parts += [f'<path class="nb" d="{path(g, .01)}"/>' for _, g in nbs]
parts += [f'<path class="rg" d="{path(g, .004)}"/>' for _, g in regions]
parts.append(f'<path class="ge" d="{path(georgia, .004)}"/>')
parts.append('<path class="rv" d="' + "".join(path(g, .005) for g in rivers) + '"/>')
parts.append('<path class="mt" d="' + "".join(hills) + '"/>')
parts += [text("nbl", *NBL[n], n) for n, _ in nbs if n in NBL]
parts.append(text("seal", 40.55, 42.05, "Чёрное море"))
parts += [text("rgl", *LABEL[n], n) for n, _ in regions if n in LABEL]
parts += [text("rvl", lon, lat, n, rot) for n, (lon, lat, rot) in RIVL.items()]
tx, ty = xy(44.98, 41.735)
parts.append(f'<text class="cap" x="{tx:.0f}" y="{ty:.0f}" style="text-anchor:start">Тбилиси</text>')
parts.append("</svg>")
open(os.path.join(COL, "map.svg"), "w", encoding="utf-8").write("\n".join(parts) + "\n")
print(f"{COL}/map.svg: {W}×{H}, {os.path.getsize(os.path.join(COL, 'map.svg')) // 1024} КБ")
