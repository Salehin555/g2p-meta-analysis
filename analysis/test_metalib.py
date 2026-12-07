"""Validation of metalib.fit_3level: (1) recovery of known parameters in simulation, (2) speed."""
import numpy as np, time
from metalib import fit_3level, pooled
rng = np.random.default_rng(1)
def sim(m=60, d=4, k=6, mu=0.03, s2s=0.004, s2d=0.002):
    y=[];v=[];S=[];D=[]
    for i in range(m):
        ui=rng.normal(0,np.sqrt(s2s))
        for j in range(rng.integers(1,d+1)):
            wj=rng.normal(0,np.sqrt(s2d))
            for _ in range(rng.integers(1,k+1)):
                vi=2*0.2/(rng.integers(30,400)-3); y.append(mu+ui+wj+rng.normal(0,np.sqrt(vi))); v.append(vi); S.append(i); D.append(f"{i}_{j}")
    return np.array(y),np.array(v),np.array(S),np.array(D)
est=[];s2=[];cover=0;R=200
t=time.time()
for r in range(R):
    y,v,S,D=sim()
    f=pooled(y,v,S,D).summary
    est.append(f['est']); s2.append((f['s2_study'],f['s2_dataset'])); cover+= f['ci_lb']<=0.03<=f['ci_ub']
s2=np.array(s2)
print(f"mean est {np.mean(est):.4f} (true 0.03); mean s2_study {s2[:,0].mean():.4f} (0.004); mean s2_dataset {s2[:,1].mean():.4f} (0.002); robust CI coverage {cover/R:.2f}; {(time.time()-t)/R:.3f}s per fit")
