"""Score synthetic visits and build a self-contained browser dashboard."""
import csv,json,argparse
from pathlib import Path
from growth import ROOT,read_reference,assess,LIMITS

def run(out):
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    with (ROOT/'data/visits.csv').open(newline='',encoding='utf-8') as f: visits=list(csv.DictReader(f))
    ref=read_reference();seen=set();sexes={};rows=[]
    for v in visits:
        key=(v['child_id'],int(v['age_days']))
        if key in seen or not key[0]: raise ValueError('Duplicate or empty child/visit key')
        if key[0] in sexes and sexes[key[0]]!=v['sex']: raise ValueError('Inconsistent sex across visits')
        seen.add(key);sexes[key[0]]=v['sex'];r=assess(v,ref)
        for ind in LIMITS:r[ind]=round(r[ind],8)
        rows.append(r)
    rows.sort(key=lambda r:(r['child_id'],int(r['age_days'])))
    with (out/'scores.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    js=json.dumps(rows,separators=(',',':'),allow_nan=False).replace('<','\\u003c')
    html=(ROOT/'docs/template.html').read_text(encoding='utf-8').replace('/*__DATA__*/[]',js)
    (out/'index.html').write_text(html,encoding='utf-8')
    latest={r['child_id']:r for r in rows}
    print(f'{len(rows)} visits, {len(latest)} children')
    for i in LIMITS:
        ok=[r for r in latest.values() if not r[i+'_flag']];print(i,'valid latest',len(ok),'below -2',sum(r[i]<-2 for r in ok))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',default=str(ROOT/'docs'));a=p.parse_args();run(a.out)
