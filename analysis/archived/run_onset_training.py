"""Evaluate seasonal forecast addition and lag removal on the 2020–2024 rolling tests."""
from itertools import product
from pathlib import Path
import argparse
import hashlib
import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score, roc_auc_score, brier_score_loss
from archived.final_vegetation_anomaly_reproducibility import MONTH_FEATURES, FULL_DYNAMIC, make_pipeline

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--output-dir', type=Path, default=Path('results'))
parser.add_argument('--onset-only-training', action='store_true')
args = parser.parse_args()
archive = Path(__file__).resolve().parent / 'archived'
out = args.output_dir.resolve()
out.mkdir(parents=True, exist_ok=True)
model_input = archive / 'model_ready_common_support.csv'
d = pd.read_csv(model_input)
key = ['year','month','adm1','lc_name']
target = 'negative_veg_anomaly'
base = MONTH_FEATURES + FULL_DYNAMIC
old_weather = ['temp_z_lag3', 'precip_z_lag3']
seasonal_weather = ['temperature_z', 'precipitation_z']
reduced = [column for column in base if column not in old_weather]
features_by_variant = {
    'antecedent': base,
    'forecast_shift': reduced + seasonal_weather,
    'drop_only': reduced,
    'additive': base + seasonal_weather,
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
        if args.onset_only_training:
            tr = tr.loc[tr.ndvi_z_lag1.ge(-1)]
            assert tr[target].nunique() == 2
        for model in ['RF','XGBoost']:
            for name, predictors in features_by_variant.items():
                xs = ['lc_name'] + predictors
                assert len(xs) == len(set(xs))
                assert tr[xs].notna().all().all() and te[xs].notna().all().all()
                pipe=make_pipeline(model,predictors).set_params(model__n_jobs=2)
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
                metrics.append(dict(**row, training_n=len(tr), training_events=int(tr[target].sum())))
        print(f'Completed {start=} {year=}',flush=True)
pred=pd.concat(records,ignore_index=True)
identifiers = key + ['variant', 'start', 'model']
assert pred.groupby(key).size().eq(16).all()
assert not pred.duplicated(identifiers).any()
reference = pd.read_csv(archive / 'predictions.csv')
replay_variants = ['antecedent', 'forecast_shift']
replay = pred[pred.variant.isin(replay_variants)].merge(
    reference[reference.variant.isin(replay_variants)],
    on=identifiers,
    how='outer',
    validate='one_to_one',
    indicator=True,
    suffixes=('_replay', '_archive'),
)
assert replay._merge.eq('both').all()
assert replay[f'{target}_replay'].eq(replay[f'{target}_archive']).all()
assert replay.ndvi_z_lag1_replay.eq(replay.ndvi_z_lag1_archive).all()
replay['absolute_difference'] = (replay.p_replay - replay.p_archive).abs()
audit = replay.groupby(['model', 'variant']).absolute_difference.agg(['size', 'max'])
print(audit.to_string(), flush=True)
if not args.onset_only_training:
    assert audit['max'].le(1e-7).all(), 'Archived probabilities were not reproduced.'
    audit.to_csv(out / 'replay_audit.csv')
(out / 'input_sha256.txt').write_text(hashlib.sha256(model_input.read_bytes()).hexdigest() + '\n')
pred.to_csv(out / 'predictions.csv', index=False)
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
        comparisons = [
            ('forecast_shift', 'antecedent'),
            ('additive', 'antecedent'),
            ('drop_only', 'antecedent'),
            ('forecast_shift', 'drop_only'),
        ]
        for v,baseline in comparisons:
            delta=(table[v]-table[baseline])*(-1 if metric.endswith('brier') else 1)
            dif=delta.to_numpy(); loo=(dif.sum()-dif)/4
            lo,hi=np.quantile(dif[comb].mean(axis=1),[.025,.975])
            comparison=dict(start=start,model=model,metric=metric,variant=v,baseline=baseline)
            rows.append(dict(**comparison,mean_delta=dif.mean(),positive_years=int((dif>0).sum()),p025=lo,p975=hi,loo_min=loo.min(),loo_max=loo.max()))
            paired.extend(dict(**comparison,year=yr,delta=x,other_four_mean=l) for yr,x,l in zip(table.index,dif,loo))
pd.DataFrame(rows).to_csv(out/'paired_summary.csv',index=False)
pd.DataFrame(paired).to_csv(out/'paired_years.csv',index=False)
