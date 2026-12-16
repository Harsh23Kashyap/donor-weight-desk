from pathlib import Path
import json,math
import numpy as np
P=Path(__file__).resolve().parents[1]
execution=json.loads((P/'first-results/execution.json').read_text());assert execution['state']=='complete' and execution['attempted']==400
rows=[json.loads(l) for l in (P/'first-results/cases.jsonl').read_text().splitlines()];models=list(rows[0]['models']);summary={'cases':400,'states':50,'quarters_per_state':8,'perturbation_delta':.005,'negative_mass_cap':.1,'metrics':{}}
for name in models:
 vals=[r['models'][name] for r in rows];summary['metrics'][name]={'clean_rmse':math.sqrt(sum(v['error']**2 for v in vals)/400),'perturbed_rmse':math.sqrt(sum(v['worst_absolute_error']**2 for v in vals)/400),'mean_l1':sum(v['l1'] for v in vals)/400,'mean_pre_rmse':sum(v['pre_rmse'] for v in vals)/400}
by_state={name:np.array([sum(r['models'][name]['worst_absolute_error']**2 for r in rows if r['target']==s)/8 for s in range(50)]) for name in ['ascm','capped']};rng=np.random.default_rng(20261216);samples=rng.integers(0,50,size=(10000,50));boot=np.sqrt(by_state['capped'][samples].mean(axis=1))-np.sqrt(by_state['ascm'][samples].mean(axis=1));boot.sort();ds=[r['models']['capped']['worst_absolute_error']-r['models']['ascm']['worst_absolute_error'] for r in rows];summary.update(primary_delta=summary['metrics']['capped']['perturbed_rmse']-summary['metrics']['ascm']['perturbed_rmse'],primary_ci95=[float(boot[249]),float(boot[9749])],case_wins=sum(d< -1e-10 for d in ds),case_ties=sum(abs(d)<=1e-10 for d in ds),case_losses=sum(d>1e-10 for d in ds),cap_activated=sum(r['alpha']<1-1e-12 for r in rows),scope='Source-formula Python implementation; no native R execution; conditional economic prediction, no causal effect inference.')
(P/'first-results/summary.json').write_text(json.dumps(summary,indent=2)+'\n');(P/'first-results/bootstrap-state-indices.json').write_text(json.dumps(samples.tolist(),separators=(',',':'))+'\n');print(json.dumps(summary,indent=2))
