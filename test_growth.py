import csv, math, unittest, tempfile
from pathlib import Path
from growth import ROOT,read_reference,value_at_z,zscore,flag,classification,assess
from generate_data import generate
from build_demo import run

class GrowthTests(unittest.TestCase):
    def setUp(self): self.ref=read_reference()
    def test_reference_size(self): self.assertEqual(len(self.ref),42)
    def test_reference_boys_height(self): self.assertEqual(self.ref['HAZ',1,760],(1,87.946,.03541))
    def test_reference_girls_weight(self): self.assertEqual(self.ref['WAZ',2,1800],(-.3507,18.0686,.14759))
    def test_medians(self):
        for p in self.ref.values(): self.assertAlmostEqual(zscore(p[1],p),0)
    def test_lms_inverse(self):
        for p in self.ref.values():
            for z in [-3,-2,-1,0,1,2,3]: self.assertAlmostEqual(zscore(value_at_z(z,p),p,True),z,places=9)
    def test_log_limit(self): self.assertAlmostEqual(zscore(math.exp(.2)*10,(0,10,.1)),2)
    def test_height_linear(self): self.assertAlmostEqual(zscore(90,(1,100,.05)),-2)
    def test_restricted_upper(self):
        p=self.ref['WHZ',1,90]; a,b=value_at_z(2,p),value_at_z(3,p);self.assertAlmostEqual(zscore(b+2*(b-a),p,True),5)
    def test_restricted_lower(self):
        p=self.ref['WAZ',2,760]; a,b=value_at_z(-3,p),value_at_z(-2,p);self.assertAlmostEqual(zscore(a-(b-a),p,True),-4)
    def test_flags(self):
        self.assertFalse(flag('HAZ',-6));self.assertTrue(flag('HAZ',-6.01));self.assertTrue(flag('WAZ',5.01));self.assertFalse(flag('WAZ',-6));self.assertTrue(flag('WHZ',-5.01))
    def test_thresholds(self):
        self.assertEqual(classification('HAZ',-2),'Not below -2 SD');self.assertEqual(classification('HAZ',-2.01),'Stunting');self.assertEqual(classification('WAZ',-3.01),'Severe underweight');self.assertEqual(classification('WHZ',2.1),'Overweight threshold');self.assertEqual(classification('WHZ',-6),'Review: implausible score')
    def test_invalid_values(self):
        for x in [0,-1,float('nan'),float('inf')]:
            with self.assertRaises(ValueError):zscore(x,(1,100,.05))
    def test_outside_grid(self):
        for key,val in [('age_days',761),('age_days',100),('measure','l'),('oedema','y'),('height_cm',85.1)]:
            with self.assertRaises(ValueError):assess(dict(generate()[0],**{key:val}),self.ref)
    def test_synthetic_reproducibility(self):
        a=generate();self.assertEqual(a,generate());self.assertEqual(len(a),96);self.assertEqual(len({r['child_id'] for r in a}),24);self.assertEqual(len({(r['child_id'],r['age_days']) for r in a}),96)
    def test_report(self):
        with tempfile.TemporaryDirectory() as d:
            run(d);self.assertEqual((Path(d)/'index.html').read_bytes(),(ROOT/'docs/index.html').read_bytes());self.assertEqual((Path(d)/'scores.csv').read_bytes(),(ROOT/'docs/scores.csv').read_bytes())
    def test_source_fixture_integrity(self):
        for r in generate():
            a=assess(r,self.ref)
            for ind in ['HAZ','WAZ','WHZ']:self.assertTrue(math.isfinite(a[ind]))
