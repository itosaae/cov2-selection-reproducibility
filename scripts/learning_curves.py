import json, sys
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import GridSearchCV, KFold, StratifiedKFold
from sklearn.svm import SVR
import sklearn

from sklearn.model_selection import StratifiedGroupKFold,GroupKFold
from scipy.sparse.csgraph import connected_components
def groups(v):
    a=np.array([list(s) for s in v])
    return connected_components((a[:,None,:]!=a).sum(2)<=1,directed=False)[1]
src = Path(__file__).resolve().parents[1] / '02-qc-datasets'
def load(name): return pd.DataFrame(json.loads((src/name).read_text()))
def encode(variants):
    aa='ACDEFGHIKLMNPQRSTVWY'
    indices=np.array([[aa.index(letter) for letter in variant] for variant in variants])
    return np.eye(20)[indices].reshape(len(indices),100)

seed=20260821
fractions=[.1,.2,.4,.6,.8,1.]
cls=load('classification_training.json').sort_values('variant')
aff=load('affinity_training.json')
assert len(cls)==cls.variant.nunique()==505 and len(aff)==aff.variant.nunique()==228
assert cls.loc[cls.variant.eq('KTGVD'),'cov1_binding'].item()==0
assert [int(cls[c].sum()) for c in ('cov1_binding','cov2_binding')]==[248,241]
rows=[]
for task in range(3):
    classification=task<2
    if classification:
        x=encode(cls.variant)
        y=cls[f'cov{task+1}_binding'].to_numpy()
        splits=(s for r in range(1) for s in StratifiedGroupKFold(5,shuffle=True,random_state=seed+r).split(x,y,groups(cls.variant)))
        model=LogisticRegression(solver='liblinear',penalty='l2',max_iter=5000,random_state=seed)
        grid={'C':[.03,.1,.3,1.], 'class_weight':[None,'balanced']}
    else:
        x=encode(aff.variant)
        y=np.log10(aff.actual_kd_um.to_numpy())
        splits=(split for rep in range(1) for split in GroupKFold(5,shuffle=True,random_state=seed+rep).split(x,y,groups(aff.variant)))
        model=SVR(kernel='rbf')
        grid={'C':[1.,3.,10.],'epsilon':[.05,.1],'gamma':[.01,.03,.1]}
    for k,(train,test) in enumerate(splits):
        rep,fold=k//5+1,k%5+1
        fixed=y[test]
        if not classification:
            order=np.random.default_rng(seed+5000+rep*100+fold).permutation(train)
        for f in fractions:
            if classification:
                rng=np.random.default_rng(seed+100000*rep+100*fold+int(f*1000))
                members=[rng.permutation(train[y[train]==label]) for label in (0,1)]
                idx=np.sort(np.concatenate([m[:len(m) if f==1 else max(4,round(len(m)*f))] for m in members]))
                inner=StratifiedKFold(4,shuffle=True,random_state=seed+task*100000+rep*1000+fold*20+int(f*10))
            else:
                idx=np.sort(order[:len(order) if f==1 else max(8,round(len(order)*f))])
                inner=KFold(4,shuffle=True,random_state=seed+rep*1000+fold*20+int(f*10))
            search=GridSearchCV(model,grid,scoring='average_precision' if classification else 'neg_root_mean_squared_error',cv=inner,error_score='raise')
            search.fit(x[idx],y[idx])
            score=roc_auc_score(fixed,search.predict_proba(x[test])[:,1]) if classification else float(np.sqrt(np.mean((fixed-search.predict(x[test]))**2)))
            rows.append(dict(task=['CoV-1 binding','CoV-2 binding','CoV-2 affinity'][task],model='Additive logistic regression' if classification else 'RBF-SVR',metric='ROC-AUC' if classification else 'RMSE',fraction=f,repeat=rep,outer_fold=fold,n_train=len(idx),score=score))
    print('complete',task,flush=True)
frame=pd.DataFrame(rows)
summary=frame.groupby(['task','model','metric','fraction'],sort=False,as_index=False).agg(training_variants=('n_train','mean'),mean=('score','mean'),sd=('score','std'),n_evaluations=('score','size'))
assert len(frame)==90 and len(summary)==18 and set(summary.n_evaluations)=={5}
summary.to_csv('learning.csv',index=False)
frame.to_csv('learning-rows.csv',index=False)
print(sklearn.__version__,summary.to_string(index=False))
