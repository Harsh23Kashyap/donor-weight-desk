from pathlib import Path
import json,hashlib,math
P=Path(__file__).resolve().parents[1]
for n,h in json.loads((P/'PUBLIC_EVIDENCE_SEAL.json').read_text()).items():assert hashlib.sha256((P/n).read_bytes()).hexdigest()==h,n
for n,h in json.loads((P/'RESULTS_SEAL.json').read_text()).items():assert hashlib.sha256((P/n).read_bytes()).hexdigest()==h,n
study=json.loads((P/'site/study.json').read_text());inputs=json.loads((P/'INPUTS.json').read_text());assert study['summary']==json.loads((P/'first-results/summary.json').read_text());assert study['quarters']==inputs['quarters'];assert study['series']==[r['log_gdp_per_capita'] for r in inputs['states']]
rows=[json.loads(l) for l in (P/'first-results/cases.jsonl').read_text().splitlines()];count=0
for i in range(50):
 bundle=json.loads((P/f'site/states/{i}.json').read_text());assert bundle['state_index']==i and bundle['state']==study['states'][i];assert bundle['cases']==[r for r in rows if r['target']==i]
 for r in bundle['cases']:
  assert r['quarter_index'] in range(20,28)
  for name,m in r['models'].items():
   assert len(m['weights'])==49 and abs(sum(m['weights'])-1)<1e-8
   prediction=math.fsum(w*study['series'][d][r['quarter_index']] for w,d in zip(m['weights'],r['donors']));assert abs(prediction-m['prediction'])<1e-12
   assert abs(abs(r['actual']-prediction)+.005*math.fsum(abs(w) for w in m['weights'])-m['worst_absolute_error'])<1e-12
  count+=1
assert count==400
assert json.loads((P/'qa/independent-validation.json').read_text())['passed'] is True
print('PASS:400savedcases/allsourceprojectionvalues/first-resultseals/2000modelpredictions')
