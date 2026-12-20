"""Check archived score consistency, frozen model hashes and panel reconstruction."""
from pathlib import Path
import hashlib
import json
import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score, roc_auc_score, brier_score_loss

ROOT=Path(__file__).resolve().parent
A=ROOT/"analysis"
H=ROOT/"holdout"
C=ROOT/"preprocessing/common_support"
keys=["year","month","adm1","lc_name"]
data=pd.read_csv(A/"archived/model_ready_common_support.csv")
assert len(data)==2688 and not data.duplicated(keys).any()
assert data.year.between(2017,2024).all() and data.groupby("year").size().eq(336).all()
assert data.negative_veg_anomaly.eq(data.ndvi_z.lt(-1)).all()
if (C/"results/model_ready_common_support.csv").exists():
    pd.testing.assert_frame_equal(data,pd.read_csv(C/"results/model_ready_common_support.csv"),check_exact=False,rtol=1e-12,atol=1e-12)

# Reconstruct NDVI targets and lagged anomalies from the included monthly GEE tables.
v=ROOT/"preprocessing/vegetation"
hist=pd.read_csv(v/"germany_fixedLC_2001_2024_combined.csv")
future=pd.read_csv(v/"germany_phase3_v2_2025.csv")
veg=pd.concat([hist[keys+["ndvi"]],future[keys+["ndvi"]]],ignore_index=True)
groups=["adm1","lc_name","month"]
ref=veg[veg.year.between(2001,2016)].groupby(groups).ndvi.agg(["mean","std"]).reset_index()
veg=veg.merge(ref,on=groups,validate="many_to_one").sort_values(["adm1","lc_name","year","month"])
veg["ndvi_z"]=(veg.ndvi-veg["mean"])/veg["std"]
for lag in [1,2,3]:
    veg[f"ndvi_z_lag{lag}"]=veg.groupby(["adm1","lc_name"]).ndvi_z.shift(lag)
cols=["ndvi","ndvi_z","ndvi_z_lag1","ndvi_z_lag2","ndvi_z_lag3"]
chk=data.merge(veg[keys+cols],on=keys,validate="one_to_one",suffixes=("_archive","_rebuild"))
for col in cols:
    np.testing.assert_allclose(chk[col+"_archive"],chk[col+"_rebuild"],atol=1e-10,rtol=0)
labels=pd.read_csv(H/"holdout_inputs/heldout_ndvi.csv").merge(veg[keys+["ndvi","ndvi_z"]],on=keys,validate="one_to_one",suffixes=("_archive","_rebuild"))
for col in ["ndvi","ndvi_z"]:
    np.testing.assert_allclose(labels[col+"_archive"],labels[col+"_rebuild"],atol=1e-10,rtol=0)

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
manifest=json.loads((H/"holdout_2025/manifest.json").read_text())
for fit in manifest["fits"]:
    assert sha(H/"holdout_2025"/fit["file"])==fit["sha256"]
for path,digest in json.loads((H/"final2025/input_checksums.json").read_text()).items():
    assert sha(H/path)==digest
hold=pd.read_csv(A/"diagnostics/holdout_frozen_predictions.csv")
out=pd.read_csv(H/"final2025/predictions_with_outcomes.csv")
ids=keys+["start","model","scenario"]
joined=hold.merge(out,on=ids,validate="one_to_one",suffixes=("_archive","_holdout"))
assert len(joined)==4032
np.testing.assert_allclose(joined.p_archive,joined.p_holdout,atol=1e-12,rtol=0)
assert joined.event_archive.eq(joined.event_holdout).all()
assert joined.eligible_archive.eq(joined.eligible_holdout).all()
scores=pd.read_csv(H/"final2025/metrics.csv")
for _,s in scores.iterrows():
    q=hold[(hold.start==s.start)&(hold.model==s.model)&(hold.scenario==s.scenario)]
    if s.subset=="onset": q=q[q.eligible]
    assert len(q)==s.n and q.event.sum()==s.events
    for value,fn in [(s.ap,average_precision_score),(s.auc,roc_auc_score),(s.brier,brier_score_loss)]:
        np.testing.assert_allclose(value,fn(q.event,q.p),atol=1e-12,rtol=0)

for folder in ["original_rolling","results","onset_results"]:
    pred=pd.read_csv(A/folder/"predictions.csv",float_precision="round_trip")
    annual=pd.read_csv(A/folder/"annual.csv")
    for _,s in annual.iterrows():
        q=pred[(pred.start==s.start)&(pred.year==s.year)&(pred.model==s.model)&(pred.variant==s.variant)]
        for subset,block in [("all",q),("onset",q[q.ndvi_z_lag1>=-1])]:
            y=block.negative_veg_anomaly
            assert len(y)==s[f"{subset}_n"] and y.sum()==s[f"{subset}_events"]
            for suffix,fn in [("ap",average_precision_score),("auc",roc_auc_score),("brier",brier_score_loss)]:
                # Original XGBoost Brier scores may use float32 probabilities
                # whereas CSV round-trip evaluation uses float64.
                tolerance=1e-7 if suffix=="brier" else 1e-12
                np.testing.assert_allclose(s[f"{subset}_{suffix}"],fn(y,block.p),atol=tolerance,rtol=0)
print("Verified monthly NDVI and lag reconstruction, frozen fit/input checksums, archived predictions and annual/holdout scores.")
