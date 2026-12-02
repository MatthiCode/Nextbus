"""Add official stop coordinates, GTFS stop ids and line shapes to data.js from the TILT GTFS feed.

Usage: python3 tools/geo_gtfs.py path/to/gtfs_dir data.js

GTFS: https://transport.data.gouv.fr/datasets/tilt-lannion-tregor-communaute
(file https://www.korrigo.bzh/ftp/OPENDATA/TILT.gtfs.zip).
A stop of data.js is matched to the GTFS stops that carry the same name AND are
served by one of the same lines, which separates homonyms ("Mairie", "Église"...).
All matching poles are kept (one per side of the road), up to 4.
Writes data['geo'] {stop: [[lat, lon], ...]}, data['gs'] {gtfs_stop_id: stop} (to read the real-time
feed) and data['sh'] {line: [shape, ...]}, each shape a flat list of lat/lon in 1e-5 degrees, the first
point absolute and the next ones as deltas, simplified to about 8 m.
"""
import csv, json, math, re, sys, unicodedata, difflib, collections, os

G, DATA = sys.argv[1], sys.argv[2]
rd = lambda f: list(csv.DictReader(open(os.path.join(G, f), encoding='utf-8-sig')))
ROUTE_TO_LINE = {'Le Macareux': 'MAC'}
# names written differently in the guide and in the GTFS (guide name -> GTFS name)
ALIAS = {
    'Ploubezre La Poste': 'La Poste', 'Beg Léguer Minihy': 'Le Minihy  (Arret à la demande suivants horaires)',
    'Beg Léguer Kerzillio': 'Kersilio', 'Beg Léguer': 'Centre de Beg Léguer', 'Beg Léguer Beg Hent': 'Beg Hent',
    'Servel Calvaire': 'Calvaire de Servel', 'Servel Bourg': 'Bourg de Servel',
    'Landrellec Carr. de Kérénoc': 'Carr. de Kérénoc', 'Île Grande Centre': "Centre de l'Ile Grande",
    'Île Grande Pont': "Pont de l'Ile Grande", 'Parking St Guirec': "Parking St Guirec de Ploumanac'h",
    'Rue du Port': "Rue du Port de Ploumanac'h", 'Parc des Sculptures': "Parc des Sculptures de Ploumanac'h",
    'Georges Clemenceau': 'Bvd Clemenceau', 'St Efflam Lan Karré': 'Lan Carré de St Efflam',
    'Paul Claudel': 'Paul Claudel  (Arret à la demande suivants horaires)',
}

def norm(s):
    s = unicodedata.normalize('NFD', s).encode('ascii', 'ignore').decode().lower()
    s = re.sub(r'\(.*?\)', ' ', s)
    s = re.sub(r"[-'’/.,]", ' ', s)
    rep = {'saint': 'st', 'sainte': 'ste', 'rond': 'rd', 'point': 'pt', 'carrefour': 'carr', 'boulevard': 'bd',
           'bvd': 'bd', 'avenue': 'av', 'za': 'zone'}
    return ' '.join(rep.get(w, w) for w in s.split() if w not in {'la', 'le', 'les', 'de', 'du', 'des', 'd', 'l', 'et'})

def dist(a, b):
    r = math.pi / 180
    return math.hypot((b[1] - a[1]) * r * math.cos((a[0] + b[0]) / 2 * r), (b[0] - a[0]) * r) * 6371000

stops = {s['stop_id']: s for s in rd('stops.txt')}
trip_line = {t['trip_id']: ROUTE_TO_LINE.get(t['route_id'], t['route_id']) for t in rd('trips.txt')}
lines_at = collections.defaultdict(set)
for st in rd('stop_times.txt'):
    lines_at[st['stop_id']].add(trip_line.get(st['trip_id']))

prefix, body = open(DATA).read().split('window.TILT=', 1)
data = json.loads(body.rstrip().rstrip(';'))
names, trips = data['stops'], data['trips']
our_lines = collections.defaultdict(set)
nb = collections.defaultdict(set)
for t in trips:
    ids = t['x'][0::2]
    for s in ids: our_lines[s].add(t['l'])
    for a, b in zip(ids, ids[1:]):
        if a != b: nb[a].add(b); nb[b].add(a)

by_name = collections.defaultdict(list)
for sid, s in stops.items():
    if s.get('location_type', '0') in ('', '0'):
        by_name[norm(s['stop_name'])].append(sid)

geo, how = {}, {}
for i, name in enumerate(names):
    k = norm(ALIAS.get(name, name))
    keys = [k] if k in by_name else difflib.get_close_matches(k, by_name.keys(), n=3, cutoff=0.75)
    for key in keys:
        ids = [sid for sid in by_name[key] if lines_at[sid] & our_lines[i]]
        if ids:
            geo[i] = [(float(stops[s]['stop_lat']), float(stops[s]['stop_lon']), s) for s in ids]
            how[i] = stops[ids[0]]['stop_name']
            break

# homonyms on the same line: keep the poles closest to the stop's route neighbours
for i, pts in geo.items():
    groups = []
    for p in pts:
        g = next((g for g in groups if dist(g[0], p) < 400), None)
        g.append(p) if g else groups.append([p])
    if len(groups) > 1:
        ref = [geo[j][0] for j in nb[i] if j in geo and j != i]
        if ref: geo[i] = min(groups, key=lambda g: min(dist(g[0], r) for r in ref))

out = {str(i): [[round(p[0], 6), round(p[1], 6)] for p in pts[:4]] for i, pts in geo.items()}
gs = {p[2]: i for i, pts in geo.items() for p in pts}
missing = [n for i, n in enumerate(names) if i not in geo]
fuzzy = {names[i]: how[i] for i in how if norm(ALIAS.get(names[i], names[i])) != norm(how[i])}
print(f'{len(out)}/{len(names)} arrêts placés', file=sys.stderr)
if fuzzy: print('noms rapprochés :', fuzzy, file=sys.stderr)
if missing: print('sans position :', missing, file=sys.stderr)
data['geo'] = out
data['gs'] = gs

# line shapes, simplified (Douglas-Peucker), identical ones dropped
def simplify(pts, tol=8.0):
    if len(pts) < 3: return pts
    lat0 = math.radians(pts[0][0]); k = 6371000 * math.pi / 180
    xy = [(p[1] * k * math.cos(lat0), p[0] * k) for p in pts]
    keep, stack = {0, len(pts) - 1}, [(0, len(pts) - 1)]
    while stack:
        a, b = stack.pop(); (x1, y1), (x2, y2) = xy[a], xy[b]
        L = math.hypot(x2 - x1, y2 - y1) or 1e-9; best, at = 0, -1
        for i in range(a + 1, b):
            x, y = xy[i]
            d = abs((x2 - x1) * (y1 - y) - (x1 - x) * (y2 - y1)) / L if L > 1e-6 else math.hypot(x - x1, y - y1)
            if d > best: best, at = d, i
        if best > tol: keep.add(at); stack += [(a, at), (at, b)]
    return [pts[i] for i in sorted(keep)]
pts = collections.defaultdict(list)
for r in rd('shapes.txt'):
    pts[r['shape_id']].append((int(r['shape_pt_sequence']), float(r['shape_pt_lat']), float(r['shape_pt_lon'])))
shape_line = {}
for t in rd('trips.txt'):
    shape_line[t['shape_id']] = ROUTE_TO_LINE.get(t['route_id'], t['route_id'])
known = {t['l'] for t in trips}
sh = collections.defaultdict(list)
for sid in sorted(pts):
    line = shape_line.get(sid)
    if line not in known: continue
    seq = [(a, b) for _, a, b in sorted(pts[sid])]
    flat, prev = [], (0, 0)
    for a, b in simplify(seq):
        q = (round(a * 1e5), round(b * 1e5)); flat += [q[0] - prev[0], q[1] - prev[1]]; prev = q
    if flat not in sh[line]: sh[line].append(flat)
data['sh'] = dict(sh)
print('tracés :', {l: len(v) for l, v in sh.items()}, sum(len(f) for v in sh.values() for f in v) // 2, 'points', file=sys.stderr)
open(DATA, 'w').write(prefix + 'window.TILT=' + json.dumps(data, ensure_ascii=False, separators=(',', ':')) + ';\n')
