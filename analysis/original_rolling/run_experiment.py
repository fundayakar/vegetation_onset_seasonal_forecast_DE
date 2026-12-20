"""Run with the common-support model CSV as the first argument. Outputs beside this script."""
from itertools import product
from pathlib import Path
import sys
import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score, roc_auc_score, brier_score_loss
from final_vegetation_anomaly_reproducibility import MONTH_FEATURES, FULL_DYNAMIC, make_pipeline

out = Path(__file__).resolve().parent
d = pd.read_csv(sys.argv[1])
key = ['year','month','adm1','lc_name']
target = 'negative_veg_anomaly'
base = MONTH_FEATURES + FULL_DYNAMIC
specs = {
    'antecedent': [],
    'forecast_shift': [('temp_z_lag3','temperature_z'),('precip_z_lag3','precipitation_z')],
    'concurrent_shift': [('temp_z_lag3','temp_z'),('precip_z_lag3','precip_z')],
    'forecast_temp_shift': [('temp_z_lag3','temperature_z')],
    'forecast_precip_shift': [('precip_z_lag3','precipitation_z')],
}
assert len(d)==2688 and d.year.between(2017,2024).all() and not d.duplicated(key).any()
assert d[target].eq(d.ndvi_z.lt(-1)).all()
assert d.groupby('year').size().eq(336).all()
records = []
metrics = []
for start in [2017,2018]:
    for year in range(2020,2025):
        tr=d.loc[d.year.between(start,year-1)]
        te=d.loc[d.year.eq(year)]
        assert len(te)==336 and len(tr)==336*(year-start)
        for model in ['RF','XGBoost']:
            for name, replacements in specs.items():
                cols=[c for c in base if c not in dict(replacements)]+[v for _,v in replacements]
                xs=['lc_name']+cols
                assert len(cols)==len(set(cols))==len(base)
                assert tr[xs].notna().all().all() and te[xs].notna().all().all()
                pipe=make_pipeline(model,cols).set_params(model__n_jobs=2)
                pipe.fit(tr[xs],tr[target])
                prob=pipe.predict_proba(te[xs])[:,1]
                assert np.isfinite(prob).all() and np.all((prob>=0)&(prob<=1))
                pred=te[key+[target,'ndvi_z_lag1']].assign(p=prob,start=start,model=model,variant=name)
                records.append(pred)
                row=dict(start=start,year=year,model=model,variant=name)
                for subset,prefix in [(pred,'all'),(pred[pred.ndvi_z_lag1>=-1],'onset')]:
                    y=subset[target]; p=subset.p
                    for metric,fn in [('ap',average_precision_score),('auc',roc_auc_score),('brier',brier_score_loss)]:
                        row[f'{prefix}_{metric}']=fn(y,p)
                    row[f'{prefix}_n']=len(y); row[f'{prefix}_events']=int(y.sum())
                metrics.append(row)
        print(f'Completed {start=} {year=}',flush=True)
pred=pd.concat(records,ignore_index=True)
assert pred.groupby(key).size().eq(20).all() and not pred.duplicated(key+['variant','start','model']).any()
pred.to_csv(out/'predictions.csv',index=False)
annual=pd.DataFrame(metrics)
annual.to_csv(out/'annual.csv',index=False)
scorecols=[c for c in annual if c.endswith(('_ap','_auc','_brier'))]
macro=annual.groupby(['start','model','variant'])[scorecols].mean().reset_index()
macro.to_csv(out/'five_year_means.csv',index=False)
comb=np.array(list(product(range(5),repeat=5)))
rows=[]; paired=[]
for (start,model),block in annual.groupby(['start','model']):
    for metric in scorecols:
        table=block.pivot(index='year',columns='variant',values=metric).sort_index()
        comparisons=[(v,'antecedent') for v in specs if v!='antecedent']
        comparisons.extend([('concurrent_shift','forecast_shift'),('forecast_temp_shift','forecast_precip_shift')])
        for v,baseline in comparisons:
            delta=(table[v]-table[baseline])*(-1 if metric.endswith('brier') else 1)
            dif=delta.to_numpy(); loo=(dif.sum()-dif)/4
            lo,hi=np.quantile(dif[comb].mean(axis=1),[.025,.975])
            comparison=dict(start=start,model=model,metric=metric,variant=v,baseline=baseline)
            rows.append(dict(**comparison,mean_delta=dif.mean(),positive_years=int((dif>0).sum()),p025=lo,p975=hi,loo_min=loo.min(),loo_max=loo.max()))
            paired.extend(dict(**comparison,year=yr,delta=x,other_four_mean=l) for yr,x,l in zip(table.index,dif,loo))
pd.DataFrame(rows).to_csv(out/'paired_summary.csv',index=False)
pd.DataFrame(paired).to_csv(out/'paired_years.csv',index=False)
