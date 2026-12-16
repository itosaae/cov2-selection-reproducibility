"""Recreate the variant-level outer splits, nested classification and screening thresholds.

Run from repository root with the classification environment. Writes to a separate
output folder. All predictions are computed from the released labels.
"""
import argparse
import csv
import json
from pathlib import Path
from scipy.sparse.csgraph import connected_components
from sklearn.model_selection import StratifiedGroupKFold

from joblib import Parallel, delayed
import numpy as np
from sklearn.base import clone
from sklearn.metrics import (average_precision_score, balanced_accuracy_score,
    brier_score_loss, confusion_matrix, f1_score, matthews_corrcoef, roc_auc_score)
from sklearn.model_selection import GridSearchCV, StratifiedKFold, cross_val_predict
from refit_classification import sequence_matrix, pipeline, TARGETS

SEED = 20260821
ROOT = Path(__file__).resolve().parents[1]
GRID = {
    'additive_logistic': {'model__C':[.03,.1,.3,1.], 'model__class_weight':[None,'balanced']},
    'pairwise_logistic': [{'model__penalty':['l1'], 'model__C':[.03,.1,.3,1.]},
                          {'model__penalty':['l2'], 'model__C':[.01,.03,.1,.3]}],
    'extra_trees': {'model__min_samples_leaf':[1,3,7], 'model__max_features':['sqrt',.5]},
    'xgboost': {'model__n_estimators':[100,250], 'model__max_depth':[2,3], 'model__learning_rate':[.03,.1]},
    'rbf_svm': {'model__C':[.1,1.,10.], 'model__gamma':['scale',.01,.1], 'model__class_weight':[None,'balanced']}
}

def split(n, seed):
    return StratifiedKFold(n, shuffle=True, random_state=seed)

def fit(entry, x, y, variants, fold):
    target, model = entry['target'], entry['model']
    p = np.empty(len(y))
    cuts = np.empty(len(y))
    est = pipeline(entry)
    scores = {'roc_auc':[], 'average_precision':[]}
    settings = []
    for f in range(1,6):
        tr, ts = np.where(fold != f)[0], np.where(fold == f)[0]
        search = GridSearchCV(clone(est), GRID[model], scoring='average_precision',
                              cv=split(4,SEED+f), error_score='raise').fit(x[tr],y[tr])
        q = cross_val_predict(clone(search.best_estimator_), x[tr], y[tr],
            cv=split(4,SEED+1000+f), method='predict_proba')[:,1]
        thresholds = np.unique(np.r_[0,q,1])
        m = np.array([matthews_corrcoef(y[tr],q>=v) for v in thresholds])
        best = thresholds[np.isclose(m,m.max())]
        h = float(best[np.argmin(abs(best-.5))])
        cuts[ts] = h
        p[ts] = search.predict_proba(x[ts])[:,1]
        scores['roc_auc'].append(roc_auc_score(y[ts],p[ts]))
        scores['average_precision'].append(average_precision_score(y[ts],p[ts]))
        settings.append(dict(outer_fold=f,threshold=h,params=search.best_params_))
    d = (p>=cuts).astype(int)
    tn,fp,fn,tp = confusion_matrix(y,d).ravel()
    metrics = dict(target=target,model=model,n=len(y),roc_auc=roc_auc_score(y,p),
                   average_precision=average_precision_score(y,p),brier_score=brier_score_loss(y,p),
                   mcc=matthews_corrcoef(y,d),balanced_accuracy=balanced_accuracy_score(y,d),
                   f1=f1_score(y,d),sensitivity=tp/(tp+fn),specificity=tn/(tn+fp))
    for key,v in scores.items():
        metrics[key+'_fold_mean'] = np.mean(v)
        metrics[key+'_fold_sd'] = np.std(v,ddof=1)
    oof = [dict(variant=v,target=target,model=model,actual=int(a),oof_probability=float(b),
                threshold_train_oof=float(c),oof_decision=int(e)) for v,a,b,c,e in zip(variants,y,p,cuts,d)]
    final = GridSearchCV(clone(est),GRID[model],scoring='average_precision',
                         cv=split(5,entry['final_tuning_cv_seed']),error_score='raise').fit(x,y)
    if final.best_params_ != entry['selected_params'] or abs(final.best_score_-entry['training_5fold_mean_average_precision'])>1e-12:
        raise ValueError('Check the final tuning settings for '+target+' '+model)
    info = dict(target=target,model=model,decision_threshold=float(np.median([row["threshold"] for row in settings])),folds=settings)
    print(target,model,metrics['roc_auc'],metrics['average_precision'],info['decision_threshold'],flush=True)
    return oof,metrics,info

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=Path('recomputed-classification'))
    parser.add_argument('--jobs', type=int, default=1)
    args=parser.parse_args()
    args.output.mkdir(parents=True,exist_ok=True)
    rows=sorted(json.loads((ROOT/'02-qc-datasets/classification_training.json').read_text()),key=lambda r:r['variant'])
    catalog=json.loads((ROOT/'04-fitted-models/model_catalog.json').read_text())['classifiers']
    variants=[r['variant'] for r in rows]
    assert len(variants)==len(set(variants))==505
    x=sequence_matrix(variants)
    groups=connected_components((x[:,None,:]!=x).sum(axis=2)<=1,directed=False)[1]
    y,folds={},{}
    for t,(key,_) in TARGETS.items():
        y[t]=np.array([r[key] for r in rows])
        folds[t]=np.zeros(len(rows),dtype=int)
        for f,(_,te) in enumerate(StratifiedGroupKFold(5,shuffle=True,random_state=SEED).split(x,y[t],groups),1):
            folds[t][te]=f
    with (args.output/'classification-outer-folds.csv').open('w',newline='') as out:
        writer=csv.writer(out)
        writer.writerow(['variant','cov1_fold','cov2_fold'])
        writer.writerows(zip(variants,folds['Co1_binding'],folds['Co2_binding']))
    result=Parallel(n_jobs=args.jobs)(delayed(fit)(e,x,y[e['target']],variants,folds[e['target']]) for e in catalog)
    for name,obj in [('classification_oof',[row for oo,_,_ in result for row in oo]),
                     ('classification_metrics',[m for _,m,_ in result]),
                     ('classifier_settings',[s for _,_,s in result])]:
        (args.output/(name+'.json')).write_text(json.dumps(obj,indent=2,allow_nan=False)+'\n')

if __name__=='__main__':
    main()
