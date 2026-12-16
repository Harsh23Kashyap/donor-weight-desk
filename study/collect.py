"""Prospective conditional prediction and exact donor-perturbation diagnostic."""
from pathlib import Path
import json,hashlib,time,shutil,sys
import numpy as np
import scipy.sparse as sp
import osqp
P=Path(__file__).resolve().parents[1]
def write(path,obj):path.write_text(json.dumps(obj,indent=2)+'\n')
def main():
 for n,h in json.loads((P/'STUDY_FREEZE.json').read_text())['files'].items():assert hashlib.sha256((P/n).read_bytes()).hexdigest()==h,n
 data=json.loads((P/'INPUTS.json').read_text());Y=np.array([r['log_gdp_per_capita'] for r in data['states']]);out=P/'first-results';out.mkdir(exist_ok=False);start=time.monotonic();state={'state':'running','planned':400,'attempted':0,'failed':0};write(out/'execution.json',state);cert=(out/'qp-certificates.jsonl').open('x');records=(out/'cases.jsonl').open('x');count_qp=0
 def qp(X,x,key):
  nonlocal count_qp
  n,t=X.shape;A=sp.vstack([sp.csc_matrix(np.r_[np.ones(n),np.zeros(t)][None,:]),sp.hstack([sp.eye(n),sp.csc_matrix((n,t))]),sp.hstack([-sp.csc_matrix(X.T),sp.eye(t)])],format='csc');Q=sp.diags(np.r_[np.zeros(n),np.ones(t)],format='csc');q=np.r_[np.zeros(n),-x];lo=np.r_[1,np.zeros(n),np.zeros(t)];hi=np.r_[1,np.ones(n),np.zeros(t)]
  solver=osqp.OSQP();solver.setup(P=Q,q=q,A=A,l=lo,u=hi,verbose=False,eps_abs=1e-8,eps_rel=1e-8,max_iter=100000,polishing=False,warm_starting=False);r=solver.solve(raise_error=False);count_qp+=1
  rec={'key':key,'status':r.info.status,'iterations':r.info.iter,'primal_residual':r.info.prim_res,'dual_residual':r.info.dual_res,'z':r.x.tolist() if r.x is not None else None,'dual':r.y.tolist() if r.y is not None else None};cert.write(json.dumps(rec,separators=(',',':'))+'\n');cert.flush()
  assert r.info.status=='solved' and max(r.info.prim_res,r.info.dual_res)<=2e-6,rec['status']
  w=np.maximum(r.x[:n],0);w/=sum(w);assert np.max(np.abs(w-r.x[:n]))<=2e-6
  return w
 def center(raw,target):return raw-raw.mean(axis=0),target-raw.mean(axis=0)
 def aug_all(X,x,w,lambdas):
  vals,V=np.linalg.eigh(X.T@X);res=x-X.T@w
  return np.array([w+X@(V@((V.T@res)/(vals+lam))) for lam in lambdas])
 try:
  for target in range(50):
   donors=[i for i in range(50) if i!=target]
   for t in data['prediction_indices']:
    if time.monotonic()-start>3600 or shutil.disk_usage(P).free<4*1024**3 or sum(f.stat().st_size for f in out.iterdir() if f.is_file())>1024**3:raise RuntimeError('Registered resource stop')
    raw=Y[donors,:t];xt=Y[target,:t];X,x=center(raw,xt);key=f'{target}:{t}';w=qp(X,x,[target,t,None]);lam_max=np.linalg.svd(X,compute_uv=False)[0]**2;scaler=(1e-8)**(1/20);lambdas=lam_max*scaler**np.arange(-1,20);errs=[]
    for j in range(t-1):
     keep=[k for k in range(t) if k!=j];C=X[:,keep];v=x[keep];ws=qp(C,v,[target,t,j]);ww=aug_all(C,v,ws,lambdas);errs.append((x[j]-ww@X[:,j])**2)
    errors=np.array(errs);mean=errors.mean(axis=0);se=errors.std(axis=0,ddof=1)/np.sqrt(len(errors));best=int(np.argmin(mean));idx=int(np.flatnonzero(mean<=mean[best]+se[best])[0]);lam=float(lambdas[idx]);wa=aug_all(X,x,w,[lam])[0];neg=lambda a:float(np.maximum(-a,0).sum());alpha=1.
    if neg(wa)>data['negative_mass_cap']:
     low,high=0.,1.
     for _ in range(70):
      mid=(low+high)/2
      if neg(w+mid*(wa-w))<=data['negative_mass_cap']:low=mid
      else:high=mid
     alpha=low
    wc=w+alpha*(wa-w);uniform=np.ones(49)/49;wr=aug_all(X,x,uniform,[lam])[0];weights={'scm':w,'ascm':wa,'capped':wc,'ridge':wr,'mean':uniform};models={}
    for name,ww in weights.items():
     prediction=float(ww@Y[donors,t]);residual=float(Y[target,t]-prediction);l1=float(abs(ww).sum());delta=data['delta'];witness=-delta*np.sign(ww)*(1 if residual>=0 else -1);attained=abs(float(Y[target,t]-ww@(Y[donors,t]+witness)));worst=abs(residual)+delta*l1;assert abs(attained-worst)<1e-10
     models[name]={'weights':ww.tolist(),'prediction':prediction,'error':residual,'l1':l1,'negative_mass':neg(ww),'pre_rmse':float(np.sqrt(np.mean((xt-ww@raw)**2))),'worst_absolute_error':worst,'witness_attained_error':attained}
    assert neg(wc)<=.1000000001 and abs(wc.sum()-1)<1e-8
    record={'target':target,'quarter_index':t,'quarter':data['quarters'][t],'donors':donors,'actual':float(Y[target,t]),'lambdas':lambdas.tolist(),'cv_mean':mean.tolist(),'cv_se':se.tolist(),'selected_index':idx,'alpha':alpha,'models':models};records.write(json.dumps(record,separators=(',',':'))+'\n');records.flush();state['attempted']+=1;write(out/'execution.json',state)
   print(f'{target+1}/50 states terminal',flush=True)
  state['state']='complete'
 except Exception as e:state.update(state='partial',failed=1,stop=repr(e));print('STOP',repr(e),flush=True)
 finally:cert.close();records.close();state.update(seconds=time.monotonic()-start,qp_calls=count_qp);write(out/'execution.json',state)
 print('Collection terminal',json.dumps(state),flush=True)
if __name__=='__main__':main()
