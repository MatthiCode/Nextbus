"""Convert raw extracted trips into the compact data.js used by the app."""
import json, sys
raw = json.load(open(sys.argv[1]))
RENAME = {
 'IIUUTT': 'IUT', 'Collège Les 7 Iles': 'Collège des 7 Îles', 'Collège des 7 îles': 'Collège des 7 Îles',
 'Croix de St Ugeon': 'Croix St Ugeon', 'Intermarché St-Marc': 'Intermarché St Marc',
 'Kerilly La Gare': 'Kérilly La Gare', 'Chardons': 'Les Chardons', "LTC (près de l'IUT)": 'LTC',
 'Quai d’Aiguillon': "Quai d'Aiguillon", 'Rd pt St Marc': 'Rd Pt St Marc', 'Rd Pt St-Marc': 'Rd Pt St Marc',
 'Rue des Cordiers (près du Lycée F. Le Dantec)': 'Rue des Cordiers', 'Émeraude ID': 'Emeraude ID',
 'Ile Grande Centre': 'Île Grande Centre', 'Ile Grande Pont': 'Île Grande Pont',
 'Ste Anne': 'Ste Anne (Trégastel)', 'Bourg': 'Bourg (Lanmeur)', 'Église': 'Église (Ploumilliau)',
 'Port': 'Port (Perros-Guirec)', 'Intermarché': 'Intermarché (Trébeurden)', 'Mairie/Port': 'Mairie/Port (Locquirec)',
 'Camping': 'Camping (Louannec)', 'Salle des Fêtes': 'Salle des Fêtes (Louannec)', 'Gare SNCF': 'Gare SNCF (Morlaix)',
 'Bel Air': "Bel Air (Ploulec'h)",
}
MAIRIE = {'D': 'Mairie (Trébeurden)', 'E': 'Mairie (St-Quay-Perros)', '30': 'Mairie (St-Michel-en-Grève)'}
# Column-level rules taken from the colour legends of the brochure: (page, from, first time) -> overrides
RULES = {
 (8, 'Beg Léguer / Servel', '07:25'): {'s': 1},
 (9, 'Collège Coppens', '07:17'): {'s': 1},
 (11, 'Roz ar Gavet', '12:15'): {'d': '3'},
 (13, 'Trégastel', '07:45'): {'d': '12345'},          # D PRO
 (14, 'Trégastel', '07:50'): {'d': '12345'},          # E PRO
 (21, 'Lannion', '06:25'): {'d': '12345', 's': 1},
 (21, 'Lannion', '07:30'): {'d': '12345'}, (21, 'Lannion', '08:38'): {'d': '12345'}, (21, 'Lannion', '17:45'): {'d': '12345'},
 (22, 'Morlaix', '06:25'): {'d': '12345', 's': 1},
 (22, 'Morlaix', '07:30'): {'d': '12345'}, (22, 'Morlaix', '18:30'): {'d': '12345'},
}
# Trégastel market (Monday): these stop/times are not served
MONDAY_SKIP = {('D','Ste Anne','07:45'),('D','La Corniche','07:48'),('D','Kerlannou','07:49'),
 ('D','Ste Anne','12:39'),('D','La Corniche','12:42'),('D','Kerlannou','12:43'),
 ('D','Kerlannou','09:26'),('D','La Corniche','09:27'),('D','Ste Anne','09:30'),
 ('D','Kerlannou','12:31'),('D','La Corniche','12:32'),('D','Ste Anne','12:35'),
 ('E','Ste Anne','09:35'),('E','Ste Anne','09:28'),('E','Ste Anne','12:33')}

stops, sidx, trips = [], {}, []
def sid(n):
    if n not in sidx: sidx[n] = len(stops); stops.append(n)
    return sidx[n]
for t in raw:
    seq = t['stops']; names = [s for s, _ in seq]
    if len(seq) < 2: continue
    out = []; mon = []
    for i, (n, hm) in enumerate(seq):
        if n == 'Mairie':
            if t['line'] == 'MAC':
                nb = names[max(0, i-1):i+2]
                name = 'Mairie (Louannec)' if 'Salle des Fêtes' in nb else 'Mairie (St-Quay-Perros)'
            else: name = MAIRIE[t['line']]
        else: name = RENAME.get(n, n)
        h, m = map(int, hm.split(':'))
        if (t['line'], n, hm) in MONDAY_SKIP: mon.append(len(out) // 2)
        out += [sid(name), h * 60 + m]
    tr = {'l': t['line'], 'v': t['to'], 'd': t['days'].replace('H', ''), 'x': out}
    if 'H' in t['days']: tr['H'] = 1
    if t['line'] == 'C': tr['s'] = 1
    if t['line'] == 'G': tr['s'] = 1; tr['nx'] = 1; tr['h'] = 'LTC (près de l’IUT)'
    tr.update(RULES.get((t['page'], t['frm'], seq[0][1]), {}))
    if mon: tr['m'] = mon
    mins = out[1::2]
    if not all(b >= a for a, b in zip(mins, mins[1:])):
        print('ATTENTION horaires non croissants dans le guide :', t['line'], seq, file=sys.stderr)
    trips.append(tr)
used = {(k[0], k[1], k[2]) for k in RULES}
data = {'stops': stops, 'trips': trips}
js = '// Généré par tools/finalize.py depuis le guide TILT 2026-2027 — ne pas éditer à la main\nwindow.TILT=' + json.dumps(data, ensure_ascii=False, separators=(',', ':')) + ';\n'
open(sys.argv[2], 'w').write(js)
print(len(stops), 'stops', len(trips), 'trips', len(js), 'bytes')
