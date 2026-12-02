"""Add stop coordinates to data.js from an OpenStreetMap export of bus stops.

Usage: python3 tools/geo.py osm_stops.json data.js

osm_stops.json is the JSON output of an Overpass query such as
  [out:json];(node["highway"="bus_stop"](48.55,-3.95,48.86,-3.25);
              node["public_transport"="platform"]["bus"="yes"](48.55,-3.95,48.86,-3.25););out body;
Each stop of data.js is matched to OSM nodes by name; when a name exists in several
places, the place closest to the stop's neighbours on the bus routes wins.
Stop positions: © OpenStreetMap contributors (ODbL).
"""
import json, math, re, sys, unicodedata, difflib, collections

osm = json.load(open(sys.argv[1]))['elements']
src = open(sys.argv[2]).read()
prefix, body = src.split('window.TILT=', 1)
data = json.loads(body.rstrip().rstrip(';'))
stops, trips = data['stops'], data['trips']

def norm(s):
    s = unicodedata.normalize('NFD', s).encode('ascii', 'ignore').decode().lower()
    s = re.sub(r"\(.*?\)", ' ', s)
    s = re.sub(r"[-'’/.,]", ' ', s)
    rep = {'saint': 'st', 'sainte': 'ste', 'rond': 'rd', 'point': 'pt', 'carrefour': 'carr', 'boulevard': 'bd',
           'avenue': 'av', 'ecole': 'ecole', 'college': 'college', 'centre': 'centre', 'zone': 'zone', 'za': 'zone',
           'la': '', 'le': '', 'les': '', 'de': '', 'du': '', 'des': '', 'd': '', 'l': '', 'et': ''}
    words = [rep.get(w, w) for w in s.split()]
    return ' '.join(w for w in words if w)

def dist(a, b):
    r = math.pi / 180
    x = (b[1] - a[1]) * r * math.cos((a[0] + b[0]) / 2 * r); y = (b[0] - a[0]) * r
    return math.hypot(x, y) * 6371000

# OSM nodes by normalized name (also index the part after a town prefix "Lannion - Gare")
by = collections.defaultdict(list)
for e in osm:
    n = e.get('tags', {}).get('name')
    if not n: continue
    p = (e['lat'], e['lon'])
    keys = {norm(n)}
    for part in re.split(r'\s[-–]\s|:', n):
        keys.add(norm(part))
    for k in keys:
        if k: by[k].append((p, n))

def clusters(pts, radius=350):
    out = []
    for p, n in pts:
        for c in out:
            if dist(c[0][0], p) < radius: c.append((p, n)); break
        else: out.append([(p, n)])
    return out

cands = {}
for i, name in enumerate(stops):
    k = norm(name)
    pts = by.get(k)
    if not pts:
        close = difflib.get_close_matches(k, by.keys(), n=1, cutoff=0.86)
        pts = by.get(close[0]) if close else None
    if pts: cands[i] = clusters(pts)

# neighbours on the routes
nb = collections.defaultdict(set)
for t in trips:
    ids = t['x'][0::2]
    for a, b in zip(ids, ids[1:]):
        if a != b: nb[a].add(b); nb[b].add(a)

center = lambda c: (sum(p[0] for p, _ in c) / len(c), sum(p[1] for p, _ in c) / len(c))
pos = {i: c[0] for i, c in cands.items() if len(c) == 1}
for _ in range(4):   # resolve ambiguous names from already placed neighbours
    for i, cs in cands.items():
        if len(cs) == 1: continue
        ref = [center(pos[j]) for j in nb[i] if j in pos and j != i]
        if not ref: continue
        pos[i] = min(cs, key=lambda c: min(dist(center(c), r) for r in ref))

# sanity check: drop a match that is far from all of its placed neighbours
geo, far = {}, []
for i, c in pos.items():
    ref = [center(pos[j]) for j in nb[i] if j in pos]
    if ref and min(dist(center(c), r) for r in ref) > 6000: far.append(stops[i]); continue
    geo[str(i)] = [[round(p[0], 6), round(p[1], 6)] for p, _ in c][:4]

missing = [stops[i] for i in range(len(stops)) if str(i) not in geo]
print(f'{len(geo)}/{len(stops)} arrêts placés', file=sys.stderr)
if far: print('écartés (trop loin de leurs voisins) :', far, file=sys.stderr)
if missing: print('sans position :', missing, file=sys.stderr)
data['geo'] = geo
open(sys.argv[2], 'w').write(prefix + 'window.TILT=' + json.dumps(data, ensure_ascii=False, separators=(',', ':')) + ';\n')
