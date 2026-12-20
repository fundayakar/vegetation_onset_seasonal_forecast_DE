"""From the package root, run python final2025/evaluate.py; dependencies in README."""
from pathlib import Path
import hashlib, json
import joblib
import numpy as np
import pandas as pd
import sklearn, xgboost
from sklearn.metrics import average_precision_score, roc_auc_score, brier_score_loss
from nc_reader import open_arrays
from inspect_nc import metadata

root=Path.cwd()
out=root/'final2025'
nc=root/'upload/5cdf583b2bbd8e1593cdbdebf0863621.nc'
old=root/'previous/e87318e8eb1e051a16fa0ecef92a0e78.nc'
files=[nc,old]
def csv(folder,name):
    path=root/folder/name
    files.append(path)
    return pd.read_csv(path)
def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
keys=['year','month','adm1']; ids=keys+['lc_name']
meta=metadata(nc)
assert meta['global']['GRIB_centre']=='ecmf'
assert meta['forecast_reference_time']['units']=='seconds since 1970-01-01'
for var,unit in [('t2m','K'),('tprate','m s**-1')]:
    assert meta[var]['GRIB_dataType']=='em' and meta[var]['GRIB_system']==[51.] and meta[var]['units']==unit
weights=csv('upload','phase8_fixed_weights.csv').query('system==51 and area_m2>0')
def aggregate(path):
    with open_arrays(path) as read:
        init=pd.to_datetime(read('forecast_reference_time'),unit='s')
        assert np.array_equal(read('forecastMonth'),[2])
        lat=read('latitude'); lon=read('longitude')
        t=read('t2m')[:,0]-273.15; r=read('tprate')[:,0]
    dates=init+pd.DateOffset(months=1)
    r=r*dates.days_in_month.to_numpy()[:,None,None]*86400*1000
    assert np.isfinite(r).all() and np.isfinite(t).all() and abs(t).max()<100 and abs(r).max()<5000
    rows=[]
    for state,w in weights.groupby('adm1'):
        iy=pd.Index(lat).get_indexer(w.latitude); ix=pd.Index(lon).get_indexer(w.longitude)
        assert (iy>=0).all() and (ix>=0).all()
        fraction=w.area_m2.to_numpy()/w.area_m2.sum()
        rows.append(pd.DataFrame(dict(year=dates.year,month=dates.month,adm1=state,initialization=init,
                    target_month=dates,temp_c=t[:,iy,ix]@fraction,precip_mm=r[:,iy,ix]@fraction)))
    return pd.concat(rows,ignore_index=True)
with open_arrays(nc) as read,open_arrays(old) as prev:
    for coord in ('latitude','longitude'): np.testing.assert_array_equal(read(coord),prev(coord))
    assert pd.to_datetime(read('forecast_reference_time'),unit='s').equals(pd.date_range('2025-03-01',periods=7,freq='MS'))
state=aggregate(nc)
historical=csv('results','forecasts_and_hindcasts.csv').query('system==51')
h=historical.query("kind=='hindcast'")
assert h.year.between(2001,2016).all() and not h.duplicated(keys).any()
assert h.groupby(['month','adm1']).size().eq(16).all()
replay=aggregate(old).merge(historical.query("kind=='forecast'"),on=keys,validate='one_to_one')
assert len(replay)==224
for var in ('temp_c','precip_mm'):
    np.testing.assert_allclose(replay[var+'_x'],replay[var+'_y'],rtol=0,atol=1e-9)
for var,model_col in [('temp_c','temperature_z'),('precip_mm','precipitation_z')]:
    ref=h.groupby(['adm1','month'])[var].agg(['mean','std']).add_prefix('hind_'+var+'_')
    state=state.merge(ref,on=['adm1','month'],validate='one_to_one')
    state[var+'_anom']=state[var]-state['hind_'+var+'_mean']
    state[model_col]=state[var+'_anom']/state['hind_'+var+'_std']
assert len(state)==112 and not state.duplicated(keys).any()
state.to_csv(out/'seasonal_forecast_by_state.csv',index=False)
panel=csv('holdout_inputs','common_features.csv').merge(state[keys+['temperature_z','precipitation_z']],on=keys,validate='many_to_one')
assert len(panel)==336 and not panel.duplicated(ids).any() and not panel.isna().any().any()
folder=root/'holdout_2025'; files.append(folder/'manifest.json')
manifest=json.loads((folder/'manifest.json').read_text())
assert sklearn.__version__==manifest['sklearn'] and xgboost.__version__==manifest['xgboost']
rows=[]
for fit in manifest['fits']:
    path=folder/fit['file']
    assert digest(path)==fit['sha256']
    model=joblib.load(path); x=panel[fit['features']]
    prob=model.predict_proba(x)[:,1]
    assert np.isfinite(prob).all() and ((prob>=0)&(prob<=1)).all()
    rows.append(panel[ids+['ndvi_z_lag1']].assign(model=fit['model'],start=fit['start'],scenario=fit['scenario'],p=prob))
p=pd.concat(rows,ignore_index=True)
mk=ids+['start','model','scenario']
assert len(p)==4032 and not p.duplicated(mk).any() and p.groupby(ids).size().eq(12).all()
saved=csv('holdout_inputs','probabilities_awaiting_seasonal_forecast.csv')
check=p.merge(saved,on=mk,validate='one_to_one')
assert len(check)==2688
np.testing.assert_allclose(check.p_x,check.p_y,rtol=0,atol=1e-12)
p.to_csv(out/'locked_probabilities.csv',index=False)
# Read outcomes only after the forecasts from every frozen pipeline have been generated.
labels=csv('holdout_inputs','heldout_ndvi.csv')
p=p.merge(labels,on=ids,validate='many_to_one')
assert len(p)==4032 and not p.ndvi_z.isna().any()
p['event']=p.ndvi_z.lt(-1).astype(int); p['eligible']=p.ndvi_z_lag1.ge(-1)
p.to_csv(out/'predictions_with_outcomes.csv',index=False)
metrics=[]
for (start,model,scenario),part in p.groupby(['start','model','scenario']):
    for label,q in [('all',part),('onset',part[part.eligible])]:
        y=q.event; prob=q.p; rank=y.nunique()==2
        metrics.append(dict(start=start,model=model,scenario=scenario,subset=label,n=len(q),events=y.sum(),
                prevalence=y.mean(),ap=average_precision_score(y,prob) if rank else np.nan,
                auc=roc_auc_score(y,prob) if rank else np.nan,brier=brier_score_loss(y,prob)))
metrics=pd.DataFrame(metrics);metrics.to_csv(out/'metrics.csv',index=False)
comparisons=[]
for cols,part in metrics.groupby(['start','model','subset']):
    scores=part.set_index('scenario')
    for v,b in [('forecast_shift','antecedent'),('concurrent_shift','antecedent'),('concurrent_shift','forecast_shift')]:
        delta=scores.loc[v,['ap','auc','brier']]-scores.loc[b,['ap','auc','brier']]
        comparisons.append(dict(zip(['start','model','subset'],cols),variant=v,baseline=b,**{'delta_'+k:x for k,x in delta.items()}))
pd.DataFrame(comparisons).to_csv(out/'paired_differences.csv',index=False)
print(metrics.query("subset=='onset'").to_string(index=False))
print('ALL');print(metrics.query("subset=='all'").to_string(index=False))
obs=csv('.','phase8_climate_anomalies_2025.csv')
met=state.merge(obs[keys+['temp_anom','precip_anom']],on=keys,validate='one_to_one')
assert len(met)==112
weather=[]
for a,b in [('temp_c','temp'),('precip_mm','precip')]:
    x=met[a+'_anom']; y=met[b+'_anom']; mse=((x-y)**2).mean(); ref=(y*y).mean()
    weather.append(dict(variable=b,n=len(met),r=x.corr(y),rmse=np.sqrt(mse),clim_rmse=np.sqrt(ref),mse_skill=1-mse/ref))
pd.DataFrame(weather).to_csv(out/'weather_skill.csv',index=False);print(weather)
(out/'input_checksums.json').write_text(json.dumps({str(f.relative_to(root)):digest(f) for f in files},indent=2))
