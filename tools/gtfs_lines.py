"""Add the TILT lines that are not in the timetable brochure ("Marché" lines, called M) to data.js,
from the official GTFS (https://www.korrigo.bzh/ftp/OPENDATA/TILT.gtfs.zip).

Usage: python3 tools/gtfs_lines.py path/to/gtfs_dir data.js   (after tools/geo_gtfs.py)

Each M route becomes its own line (MPEN, MTRE, MROS, MLAN, MPLO). Trips keep their exact running dates
from the GTFS calendar (field "dt"). GTFS stops already in data.js (data['gs']) are reused, as is an
existing stop of the same name within 100 m; other stops are added, generic names ("Mairie", "Eglise"...)
followed by their commune (IGN Géoplateforme reverse geocoding, frozen below).
"""
import csv, json, math, os, re, sys, unicodedata, datetime, collections

G, DATA = sys.argv[1], sys.argv[2]
rd = lambda f: list(csv.DictReader(open(os.path.join(G, f), encoding='utf-8-sig')))
LINE_OF = [('MLANP', 'MLAN'), ('MLANI', 'MPLO'), ('MPEN', 'MPEN'), ('MTRE', 'MTRE'), ('MROS', 'MROS')]
# direction shown in the app ("vers ...") from the end of the GTFS headsign
DIR_NAME = {'Ploumilliau - Trédrez': 'Trédrez-Locquémeau', 'Penvenan': 'Penvénan'}
GENERIC = {'gymnase', 'mairie', 'eglise', 'la poste', 'cite', 'centre', 'ecole publique', 'ecole de voile', 'centre de vacances'}
PRETTY = {'Eglise': 'Église', 'Ecole publique': 'École publique', 'Ecole de voile': 'École de voile'}
COMMUNE = {"8931": "Plouaret", "5738": "Lanvellec", "9930": "Lanvellec", "7506": "Lannion", "7502": "Louannec", "8626": "Louannec",
    "38811": "Louannec", "38813": "Trélévern", "37322": "Trévou-Tréguignec", "7500": "Trévou-Tréguignec", "5289": "Trévou-Tréguignec",
    "5288": "Trévou-Tréguignec", "7499": "Penvénan", "7498": "Penvénan", "7116": "Penvénan", "1056": "Ploulec'h",
    "37328": "Trédrez-Locquémeau", "4125": "Trédrez-Locquémeau", "37330": "Trédrez-Locquémeau", "38802": "Trédrez-Locquémeau",
    "37325": "Trédrez-Locquémeau", "37326": "Trédrez-Locquémeau", "4131": "Trédrez-Locquémeau", "801": "Lanvellec", "800": "Lanvellec",
    "4374": "Lanvellec", "37319": "Penvénan", "37318-2": "Penvénan", "37320": "Trévou-Tréguignec", "5290": "Trévou-Tréguignec",
    "38812": "Trélévern", "38810": "Louannec", "8625": "Louannec", "7501": "Louannec", "7505": "Lannion", "1024": "Lannion",
    "1381": "Rospez", "37312": "Lannion", "4130": "Trédrez-Locquémeau", "4129": "Trédrez-Locquémeau", "9851": "Trédrez-Locquémeau",
    "4126": "Trédrez-Locquémeau", "37329": "Trédrez-Locquémeau", "4124": "Trédrez-Locquémeau", "1057": "Ploulec'h"}

def norm(s):
    s = unicodedata.normalize('NFD', s).encode('ascii', 'ignore').decode().lower()
    return ' '.join(re.sub(r"[-'’/.,()]", ' ', s).split())
def dist(a, b):
    r = math.pi / 180
    return math.hypot((b[1] - a[1]) * r * math.cos((a[0] + b[0]) / 2 * r), (b[0] - a[0]) * r) * 6371000
def simplify(pts, tol=8.0):   # same as geo_gtfs.py
    if len(pts) < 3: return pts
    lat0 = math.radians(pts[0][0]); k = 6371000 * math.pi / 180
    xy = [(p[1] * k * math.cos(lat0), p[0] * k) for p in pts]
    keep, stack = {0, len(pts) - 1}, [(0, len(pts) - 1)]
    while stack:
        a, b = stack.pop(); (x1, y1), (x2, y2) = xy[a], xy[b]
        L = math.hypot(x2 - x1, y2 - y1); best, at = 0, -1
        for i in range(a + 1, b):
            x, y = xy[i]
            d = abs((x2 - x1) * (y1 - y) - (x1 - x) * (y2 - y1)) / L if L > 1e-6 else math.hypot(x - x1, y - y1)
            if d > best: best, at = d, i
        if best > tol: keep.add(at); stack += [(a, at), (at, b)]
    return [pts[i] for i in sorted(keep)]

prefix, body = open(DATA).read().split('window.TILT=', 1)
data = json.loads(body.rstrip().rstrip(';'))
if 'gs' not in data: sys.exit('lancer tools/geo_gtfs.py avant ce script')
if any(t['l'] in {l for _, l in LINE_OF} for t in data['trips']): sys.exit('lignes M déjà présentes dans ' + DATA)
names, geo, gs = data['stops'], data['geo'], data['gs']

stops = {s['stop_id']: s for s in rd('stops.txt')}
trips = [t for t in rd('trips.txt') if t['route_id'] == 'Marché']
ids = {t['trip_id'] for t in trips}
st = collections.defaultdict(list)
for r in rd('stop_times.txt'):
    if r['trip_id'] in ids: st[r['trip_id']].append(r)

# running dates of each service
cal = {c['service_id']: c for c in rd('calendar.txt')}
exc = collections.defaultdict(dict)
for c in rd('calendar_dates.txt'): exc[c['service_id']][c['date']] = c['exception_type']
WD = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday']
def dates(sv):
    c, out = cal[sv], []
    d = datetime.datetime.strptime(c['start_date'], '%Y%m%d').date(); end = datetime.datetime.strptime(c['end_date'], '%Y%m%d').date()
    while d <= end:
        s = d.strftime('%Y%m%d'); on = c[WD[d.weekday()]] == '1'
        if exc[sv].get(s) == '2': on = False
        if on: out.append(d.isoformat())
        d += datetime.timedelta(1)
    out += [datetime.datetime.strptime(s, '%Y%m%d').date().isoformat() for s, v in exc[sv].items() if v == '1' and s not in {x.replace('-', '') for x in out}]
    return sorted(out)

def stop_index(sid):
    if sid in gs: return gs[sid]
    s = stops[sid]; ll = (float(s['stop_lat']), float(s['stop_lon'])); nm = s['stop_name'].strip()
    for i, pts in geo.items():   # same name, existing stop nearby
        if norm(names[int(i)]).startswith(norm(nm)) and min(dist(ll, p) for p in pts) < 100:
            gs[sid] = int(i); return int(i)
    name = PRETTY.get(nm, nm)
    if norm(nm) in GENERIC: name = f'{name} ({COMMUNE[sid]})'
    if name in names:   # second pole of a stop added just before
        i = names.index(name)
        if str(i) in geo and min(dist(ll, p) for p in geo[str(i)]) < 200:
            geo[str(i)].append([round(ll[0], 6), round(ll[1], 6)]); gs[sid] = i; return i
        name = f'{name} ({COMMUNE[sid]})'
    names.append(name); i = len(names) - 1
    geo[str(i)] = [[round(ll[0], 6), round(ll[1], 6)]]; gs[sid] = i
    return i

pts = collections.defaultdict(list)
for r in rd('shapes.txt'):
    pts[r['shape_id']].append((int(r['shape_pt_sequence']), float(r['shape_pt_lat']), float(r['shape_pt_lon'])))
added = collections.Counter()
for t in sorted(trips, key=lambda t: t['trip_id']):
    line = next(l for p, l in LINE_OF if t['trip_id'].replace(' ', '').startswith(p))
    v = t['trip_headsign'].split('>')[-1].strip(); v = DIR_NAME.get(v, v)
    seq = sorted(st[t['trip_id']], key=lambda r: int(r['stop_sequence']))
    x = []
    for r in seq:
        h, m, _ = map(int, r['departure_time'].split(':'))
        x += [stop_index(r['stop_id']), h * 60 + m]
    dt = dates(t['service_id'])
    days = sorted({datetime.date.fromisoformat(d).isoweekday() for d in dt})
    data['trips'].append({'l': line, 'v': v, 'd': ''.join(map(str, days)), 'x': x, 'dt': dt})
    added[line] += 1
    if t['shape_id'] in pts:
        flat, prev = [], (0, 0)
        for a, b in simplify([(a, b) for _, a, b in sorted(pts[t['shape_id']])]):
            q = (round(a * 1e5), round(b * 1e5)); flat += [q[0] - prev[0], q[1] - prev[1]]; prev = q
        sh = data.setdefault('sh', {}).setdefault(line, [])
        if flat not in sh: sh.append(flat)
print('courses ajoutées :', dict(added), '| arrêts :', len(names), file=sys.stderr)
open(DATA, 'w').write(prefix + 'window.TILT=' + json.dumps(data, ensure_ascii=False, separators=(',', ':')) + ';\n')
