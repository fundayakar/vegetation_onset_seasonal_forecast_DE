"""Summarise archived rolling-origin and frozen 2025 predictions."""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score, brier_score_loss, roc_auc_score

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('rolling_predictions', type=Path)
parser.add_argument('holdout_predictions', type=Path)
parser.add_argument('training_panel', type=Path)
parser.add_argument('output_dir', type=Path)
args = parser.parse_args()
args.output_dir.mkdir(parents=True, exist_ok=True)
keys = ['year', 'month', 'adm1', 'lc_name']
event = 'negative_veg_anomaly'

rolling = pd.read_csv(args.rolling_predictions)
rolling = rolling.loc[rolling.ndvi_z_lag1.ge(-1)]
holdout = pd.read_csv(args.holdout_predictions).rename(columns={'event': event, 'scenario': 'variant'})
holdout = holdout.loc[holdout.ndvi_z_lag1.ge(-1)]
assert holdout.eligible.all()
assert rolling[keys].drop_duplicates().shape[0] == 1231
assert holdout[keys].drop_duplicates().shape[0] == 290
for frame in (rolling, holdout):
    assert frame.groupby(keys)[event].nunique().eq(1).all()
    sizes = frame.groupby(['start', 'model', 'variant']).size()
    assert sizes.eq(frame[keys].drop_duplicates().shape[0]).all()
    assert not frame.duplicated(keys + ['start', 'model', 'variant']).any()

def counts(frame, groups):
    unique = frame[keys + [event]].drop_duplicates()
    return unique.groupby(groups)[event].agg(n='size', events='sum', prevalence='mean').reset_index()

both = pd.concat([rolling, holdout], ignore_index=True)
counts(both, ['year', 'lc_name']).to_csv(args.output_dir/'onset_counts_by_land_cover.csv', index=False)
counts(holdout, ['month', 'lc_name']).to_csv(args.output_dir/'holdout_onset_counts_by_month_and_land_cover.csv', index=False)

rows = []
grouping = ['year', 'lc_name', 'start', 'model', 'variant']
for identity, group in rolling.groupby(grouping):
    y = group[event]
    n_events = int(y.sum())
    has_both = y.nunique() == 2
    rows.append(dict(zip(grouping, identity), n=len(y), events=n_events, prevalence=y.mean(),
                     ap=average_precision_score(y, group.p) if has_both else np.nan,
                     auc=roc_auc_score(y, group.p) if has_both else np.nan,
                     brier=brier_score_loss(y, group.p)))
by_class = pd.DataFrame(rows)
by_class.to_csv(args.output_dir/'annual_onset_scores_by_land_cover.csv', index=False)
paired = by_class.pivot(index=['year', 'lc_name', 'start', 'model'], columns='variant', values='ap')
delta = (paired.forecast_shift - paired.antecedent).rename('delta_ap')
summary = delta.groupby(['lc_name','start','model']).agg(mean_delta_ap='mean', scored_years='count', min_delta_ap='min', max_delta_ap='max')
summary.to_csv(args.output_dir/'paired_onset_ap_by_land_cover.csv')
train = pd.read_csv(args.training_panel)
train = train.loc[train.ndvi_z_lag1.ge(-1)]
rows = []
for (start, model, variant), group in holdout.groupby(['start', 'model', 'variant']):
    train_rate = train.loc[train.year.between(start, 2024), event].mean()
    y = group[event]
    brier = brier_score_loss(y, group.p)
    brier_ref = np.mean((y - train_rate)**2)
    rows.append(dict(start=start, model=model, variant=variant, n=len(y), events=y.sum(),
                     prevalence=y.mean(), mean_probability=group.p.mean(),
                     mean_p_when_onset=group.loc[y.eq(1), 'p'].mean(),
                     mean_p_when_no_onset=group.loc[y.eq(0), 'p'].mean(),
                     ap=average_precision_score(y, group.p), auc=roc_auc_score(y, group.p),
                     brier=brier, training_onset_prevalence=train_rate,
                     reference_brier=brier_ref, brier_skill=1-brier/brier_ref))
pd.DataFrame(rows).to_csv(args.output_dir/'holdout_onset_probability_diagnostics.csv', index=False)
