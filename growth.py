"""Educational anthropometry engine for a documented WHO reference grid."""
import csv
import math
from pathlib import Path
ROOT = Path(__file__).resolve().parent
LIMITS = {'HAZ': (-6, 6), 'WAZ': (-6, 5), 'WHZ': (-5, 5)}

def read_reference(path=ROOT/'data/reference_grid.csv'):
    ref = {}
    with open(path, newline='', encoding='utf-8') as f:
        for row in csv.DictReader(f):
            k = (row['indicator'], int(row['sex']), float(row['key']))
            p = tuple(float(row[c]) for c in ('L','M','S'))
            if k in ref or k[0] not in LIMITS or k[1] not in (1,2) or not all(math.isfinite(x) for x in (*p,k[2])) or min(p[1:])<=0:
                raise ValueError('Invalid reference row')
            ref[k] = p
    if not ref: raise ValueError('Empty reference')
    return ref

def value_at_z(z, lms):
    l,m,s = lms
    if l==0: return m*math.exp(s*z)
    base = 1+l*s*z
    if base<=0: raise ValueError('LMS inverse outside domain')
    return m*math.exp(math.log1p(l*s*z)/l)

def zscore(value, lms, restricted=False):
    l,m,s=lms
    if not math.isfinite(value) or value<=0: raise ValueError('Measurement must be positive and finite')
    if restricted:
        lo,hi=value_at_z(-3,lms),value_at_z(3,lms)
        if value<lo: return -3+(value-lo)/(value_at_z(-2,lms)-lo)
        if value>hi: return 3+(value-hi)/(hi-value_at_z(2,lms))
    log_ratio=math.log(value/m)
    return log_ratio/s if l==0 else math.expm1(l*log_ratio)/(l*s)

def flag(indicator,z):
    lo,hi=LIMITS[indicator]
    return z<lo or z>hi

def classification(indicator,z):
    if flag(indicator,z): return 'Review: implausible score'
    names={'HAZ':'stunting','WAZ':'underweight','WHZ':'wasting'}
    if z < -3: return 'Severe '+names[indicator]
    if z < -2: return names[indicator].capitalize()
    if indicator=='WHZ' and z>3: return 'Obesity threshold'
    if indicator=='WHZ' and z>2: return 'Overweight threshold'
    return 'Not below -2 SD' if indicator!='WHZ' else 'Within -2 to +2 SD'

def assess(row,ref):
    sex=int(row['sex']); age=int(row['age_days']); height=float(row['height_cm']); weight=float(row['weight_kg'])
    if sex not in (1,2) or not 731<=age<=1825 or not 65<=height<=120 or row['measure'].lower()!='h' or row['oedema'].lower()!='n':
        raise ValueError('Outside supported age, standing-height or non-oedema scope')
    if not math.isfinite(weight) or weight<=0: raise ValueError('Invalid weight')
    out=dict(row)
    for ind,k,v in [('HAZ',age,height),('WAZ',age,weight),('WHZ',height,weight)]:
        try: p=ref[(ind,sex,k)]
        except KeyError as e: raise ValueError('Not on bundled exact reference grid; no interpolation') from e
        z=zscore(v,p,restricted=ind!='HAZ')
        out[ind]=z;out[ind+'_flag']=flag(ind,z);out[ind+'_class']=classification(ind,z)
    return out
