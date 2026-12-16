"""Independent QP optimality and dual-form ridge audit; never imports collector."""
from pathlib import Path
from collections import defaultdict
import json,hashlib,math
import numpy as np
P=Path(__file__).resolve().parents[1]
def main():
 for n,h in json.loads((P/'STUDY_FREEZE.json').read_text())['files'].items():assert hashlib.sha256((P/n).read_bytes()).hexdigest()==h,n
 state=json.loads((P/'first-results/execution.json').read_text());assert state['state']=='complete' and state['attempted']==400 and state['qp_calls']==9400
 data=json.loads((P/'INPUTS.json').read_text());Y=np.array([x['log_gdp_per_capita'] for x in data['states']]);qp={};max_stat=0.;max_feas=0.
 for line in (P/'first-results/qp-certificates.jsonl').open():
  r=json.loads(line);target,t,j=r['key'];donors=[i for i in range(50) if i!=target];C=Y[donors,:t];targetrow=Y[target,:t];mu=np.mean(C,axis=0);C=C-mu;x=targetrow-mu
  if j is not None:C=np.delete(C,j,axis=1);x=np.delete(x,j)
  z=np.array(r['z']);dual=np.array(r['dual']);g=z[:49];theta=z[49:];a=dual[0];box=dual[1:50];v=dual[50:];stat=max(np.max(abs(a+box-C@v)),np.max(abs(theta-x+v)));feas=max(abs(g.sum()-1),float(np.maximum(-g,0).max()),float(np.maximum(g-1,0).max()),np.max(abs(theta-C.T@g)));comp=max(np.max(abs(np.minimum(box,0)*g)),np.max(abs(np.maximum(box,0)*(g-1))))
  assert stat<1e-5 and feas<2e-6 and comp<1e-5,(r['key'],stat,feas,comp)
  max_stat=max(max_stat,stat);max_feas=max(max_feas,feas);w=np.maximum(g,0);w/=sum(w);assert np.max(abs(w-g))<=2e-6;qp[target,t,j]=w
 assert len(qp)==9400
 def ridge_dual(C,x,w,lams):
  # Donor-space eigensystem, rather than collector's time-space inverse.
  eigen,U=np.linalg.eigh(C@C.T);rhs=C@(x-C.T@w)
  return np.array([w+U@((U.T@rhs)/(eigen+lam)) for lam in lams])
 max_weight=0.;max_cv=0.;rows=[]
 for line in (P/'first-results/cases.jsonl').open():
  r=json.loads(line);rows.append(r);target,t=r['target'],r['quarter_index'];donors=r['donors'];assert donors==[i for i in range(50) if i!=target];raw=Y[donors,:t];mu=raw.mean(axis=0);C=raw-mu;x=Y[target,:t]-mu;w=qp[target,t,None];L=np.linalg.norm(C,ord=2)**2;ratio=10**(-8/20);lams=np.array([L*ratio**k for k in range(-1,20)]);assert np.allclose(lams,r['lambdas'],rtol=1e-12,atol=1e-15)
  errs=[]
  for j in range(t-1):
   A=np.delete(C,j,axis=1);xx=np.delete(x,j);ws=qp[target,t,j];weights=ridge_dual(A,xx,ws,lams);errs.append((x[j]-weights@C[:,j])**2)
  E=np.array(errs);means=E.mean(axis=0);ses=E.std(axis=0,ddof=1)/math.sqrt(len(E));max_cv=max(max_cv,float(max(abs(means-np.array(r['cv_mean'])))));assert np.allclose(means,r['cv_mean'],rtol=1e-5,atol=1e-9);assert np.allclose(ses,r['cv_se'],rtol=1e-5,atol=1e-9)
  best=int(np.argmin(means));chosen=int(np.flatnonzero(means<=means[best]+ses[best])[0]);assert chosen==r['selected_index'];lam=lams[chosen];wa=ridge_dual(C,x,w,[lam])[0];uniform=np.ones(49)/49;wr=ridge_dual(C,x,uniform,[lam])[0];wc=np.array(r['models']['capped']['weights']);alpha=r['alpha'];assert 0<=alpha<=1 and np.allclose(wc,w+alpha*(wa-w),atol=1e-7,rtol=1e-7)
  neg=lambda a:float(np.maximum(-a,0).sum());assert neg(wc)<=.10000001
  if alpha<1-1e-12:assert neg(wc)>.1-1e-8 and neg(w+min(1,alpha+1e-6)*(wa-w))>.1
  else:assert neg(wa)<=.10000001
  expected={'scm':w,'ascm':wa,'capped':wc,'ridge':wr,'mean':uniform}
  for name,ww in expected.items():
   m=r['models'][name];saved=np.array(m['weights']);dif=float(np.max(abs(saved-ww)));max_weight=max(max_weight,dif);assert dif<1e-6;assert abs(saved.sum()-1)<1e-8
   pred=float(saved@Y[donors,t]);res=float(Y[target,t]-pred);assert abs(res-m['error'])<1e-12;assert abs(pred-m['prediction'])<1e-12;l1=math.fsum(abs(v) for v in saved);worst=abs(res)+.005*l1
   assert abs(worst-m['worst_absolute_error'])<1e-12
   for direction in [-1,1]:
    pert=.005*np.sign(saved)*direction;error=float(Y[target,t]-saved@(Y[donors,t]+pert));assert abs(error)<=worst+1e-10
   assert abs(max(abs(float(Y[target,t]-saved@(Y[donors,t]+.005*np.sign(saved)*d))) for d in [-1,1])-worst)<1e-10
 summary=json.loads((P/'first-results/summary.json').read_text());scores={}
 for model in rows[0]['models']:
  clean=math.sqrt(math.fsum(r['models'][model]['error']**2 for r in rows)/400);pert=math.sqrt(math.fsum(r['models'][model]['worst_absolute_error']**2 for r in rows)/400);scores[model]=pert;assert abs(clean-summary['metrics'][model]['clean_rmse'])<1e-12;assert abs(pert-summary['metrics'][model]['perturbed_rmse'])<1e-12
 delta=scores['capped']-scores['ascm'];assert abs(delta-summary['primary_delta'])<1e-12
 ds=[r['models']['capped']['worst_absolute_error']-r['models']['ascm']['worst_absolute_error'] for r in rows];assert [sum(d< -1e-10 for d in ds),sum(abs(d)<=1e-10 for d in ds),sum(d>1e-10 for d in ds)]==[summary[k] for k in ['case_wins','case_ties','case_losses']]
 rng=np.random.default_rng(20261216);indices=rng.integers(0,50,size=(10000,50));assert indices.tolist()==json.loads((P/'first-results/bootstrap-state-indices.json').read_text());state_mse={m:[math.fsum(r['models'][m]['worst_absolute_error']**2 for r in rows if r['target']==s)/8 for s in range(50)] for m in ['ascm','capped']};boot=[]
 for sample in indices:boot.append(math.sqrt(math.fsum(state_mse['capped'][s] for s in sample)/50)-math.sqrt(math.fsum(state_mse['ascm'][s] for s in sample)/50))
 boot.sort();assert np.allclose([boot[249],boot[9749]],summary['primary_ci95'],rtol=0,atol=1e-12)
 report={'passed':True,'cases':400,'qp_certificates':9400,'qp_max_stationarity':max_stat,'qp_max_feasibility':max_feas,'max_dual_ridge_weight_difference':max_weight,'max_cv_mean_difference':max_cv,'bootstrap_resamples':10000,'bootstrap_arithmetic_independently_recomputed':True,'source_freeze_unchanged':True,'native_R_execution':False};(P/'qa/independent-validation.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
