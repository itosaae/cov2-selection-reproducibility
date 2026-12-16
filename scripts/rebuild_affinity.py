"""Generate grouped out-of-fold predictions for the primary regression analysis."""
from pathlib import Path
import json
import numpy as np
from scipy.sparse.csgraph import connected_components
from sklearn.model_selection import KFold, GroupKFold, GridSearchCV
from sklearn.svm import SVR
from refit_affinity import encode
root=Path(__file__).resolve().parents[1]
rows=json.loads((root/'02-qc-datasets/affinity_training.json').read_text())
v=[r['variant'] for r in rows]
x=encode(v)
a=np.array([list(s) for s in v])
g=connected_components((a[:,None,:]!=a).sum(2)<=1,directed=False)[1]
y=np.log10([r['actual_kd_um'] for r in rows])
out=[]
for i in range(1):
 for f,(tr,te) in enumerate(GroupKFold(5,shuffle=True,random_state=20260821+i).split(x,y,g),1):
  assert not set(g[tr]) & set(g[te])
  m=GridSearchCV(SVR(),{'C':[1.,3.,10.],'epsilon':[.05,.1],'gamma':[.01,.03,.1]},scoring='neg_root_mean_squared_error',cv=KFold(4,shuffle=True,random_state=20260821+i*100+f))
  for j,p in zip(te,m.fit(x[tr],y[tr]).predict(x[te])):
   out.append(dict(variant=v[j],repeat=i+1,outer_fold=f,predicted_log10_kd_um=float(p)))
Path('recomputed-affinity.json').write_text(json.dumps(out,indent=2)+'\n')
