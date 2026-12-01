"""Extract timetable cells from a page of the TILT guide (words from pdfplumber, cell colours from a 110 dpi render)."""
import pdfplumber, re, sys, json, collections
from PIL import Image
PDF=sys.argv[1]; IMGDIR=sys.argv[2]
DPI=110; S=DPI/72
pdf=pdfplumber.open(PDF)
TIME=re.compile(r'^(\d\d:\d\d|-)$')
_img={}
def img(pn):
    if pn not in _img: _img[pn]=Image.open(f"{IMGDIR}/pg-{pn:02d}.png").convert('RGB')
    return _img[pn]

def bg(pn,w):
    im=img(pn); x0,x1,t,b=[int(v*S) for v in (w['x0']-3,w['x1']+3,w['top']-1,w['bottom']+1)]
    c=collections.Counter()
    for x in range(x0,x1):
        for y in range(t,b):
            px=im.getpixel((x,y))
            if sum(px)>450: c[(px[0]//8*8,px[1]//8*8,px[2]//8*8)]+=1
    return c.most_common(1)[0][0] if c else None

def classify(col):
    if col is None: return 'w'
    r,g,b=col
    if r>230 and g>200 and b<170: return 'Y'      # yellow
    if r>230 and g<200 and b<150: return 'O'      # orange
    if g>190 and b>180 and r<200: return 'T'      # teal/blue-ish
    if r>180 and g>200 and b<160 and r<230: return 'G' # green
    return 'w'

def table(pn, bbox, names, exclude=()):
    p=pdf.pages[pn-1]
    ws=p.extract_words(x_tolerance=1.2, keep_blank_chars=True)
    X0,Y0,X1,Y1=bbox; N0,N1=names
    toks=[w for w in ws if TIME.match(w['text'].strip()) and X0<=w['x0']<=X1 and Y0<=w['top']<=Y1 and w['x0']>N1-2]
    ws2=p.extract_words(x_tolerance=0.8)
    nm=[w for w in ws2 if N0-1<=w['x0']<N1 and Y0<=w['top']<=Y1 and not TIME.match(w['text'].strip())]
    # rows from names
    rows=[]
    for w in sorted(nm,key=lambda w:(w['top'],w['x0'])):
        if rows and abs(w['top']-rows[-1]['top'])<2.5: rows[-1]['name']+=' '+w['text']
        else: rows.append({'top':w['top'],'name':w['text']})
    # columns
    xs=sorted(set(round((w['x0']+w['x1'])/2,1) for w in toks))
    cols=[]
    for x in xs:
        if cols and x-cols[-1][-1]<=6: cols[-1].append(x)
        else: cols.append([x])
    cx=[sum(c)/len(c) for c in cols]
    grid=[[None]*len(cx) for _ in rows]; colr=[[None]*len(cx) for _ in rows]
    for w in toks:
        mid=(w['top']+w['bottom'])/2
        ri=min(range(len(rows)),key=lambda i:abs(rows[i]['top']+3-mid))
        if abs(rows[ri]['top']+3-mid)>5: print('  ! orphan token',pn,w['text'],w['x0'],w['top'],file=sys.stderr); continue
        ci=min(range(len(cx)),key=lambda i:abs(cx[i]-(w['x0']+w['x1'])/2))
        t=w['text'].strip()
        grid[ri][ci]=None if t=='-' else t
        colr[ri][ci]=classify(bg(pn,w))
    keep=[i for i,r in enumerate(rows) if not any(e in r['name'] for e in exclude)]
    return {'stops':[rows[i]['name'] for i in keep],'cx':cx,
            'grid':[grid[i] for i in keep],'colr':[colr[i] for i in keep]}

if __name__=='__main__':
    pn=int(sys.argv[3]); bbox=list(map(float,sys.argv[4].split(','))); names=list(map(float,sys.argv[5].split(',')))
    t=table(pn,bbox,names)
    print([round(c) for c in t['cx']])
    for s,g,c in zip(t['stops'],t['grid'],t['colr']):
        print(f"{s[:24]:24}", ' '.join((v or '  -  ')+(k or '?') for v,k in zip(g,c)))
