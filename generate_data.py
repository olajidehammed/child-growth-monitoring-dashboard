"""Generate fictional longitudinal visits on the exact reference grid."""
import csv,random
from growth import ROOT,read_reference,value_at_z

def generate():
    ref=read_reference();rng=random.Random(20261205);rows=[]
    heights=[80,85,90,95,100,105,110]
    for child in range(1,25):
        sex=1 if child%2 else 2
        offset=-2.5 if child%5==0 else rng.uniform(-1.4,1.0)
        weight_offset=-2.6 if child%7==0 else rng.uniform(-1.4,1.1)
        for age in (760,1080,1440,1800):
            h0=value_at_z(offset+rng.uniform(-.25,.25),ref['HAZ',sex,age])
            height=min(heights,key=lambda h:abs(h-h0))
            weight=round(value_at_z(weight_offset+rng.uniform(-.4,.4),ref['WHZ',sex,height]),2)
            rows.append(dict(child_id=f'C{child:03}',sex=sex,age_days=age,height_cm=height,weight_kg=weight,measure='h',oedema='n'))
    return rows
if __name__=='__main__':
    rows=generate()
    with (ROOT/'data/visits.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
