# Common-support vegetation anomaly experiment

The input is model_ready_common_support.csv from phase8_common_support_2001_2024.zip. Put the CSV beside run_experiment.py and run `python run_experiment.py model_ready_common_support.csv`. The archive includes the original Phase 6 model factory. Versions used were Python 3.12, scikit-learn 1.8.0, XGBoost CPU 3.1.3, NumPy 2.3.5 and pandas 2.2.3. Model seed was 42. As a compatibility check, replay of the archived Phase 6 antecedent fit for test year 2020 and training start 2017 recovered the archived probabilities for both models to floating-point precision.

## Design

The input contains 2,688 observations for April–October 2017–2024, across 16 states and three land-cover classes. Both the observed climate and seasonal forecasts use fixed, common state areas. Monthly vegetation anomalies and their histories retain their original state and land-cover definitions. Events are months with NDVI z below −1. Onset metrics use rows with preceding calendar-month NDVI z at or above −1. This retrospective subgroup includes 1,231 of the 1,680 distinct test rows and contains 209 events.

Each test year from 2020 to 2024 is predicted using earlier years only. The two expanding training windows start in 2017 and 2018. Models are refit for each scenario, model, start year and test year. Month encodings, land-cover class, lagged NDVI and lagged soil moisture enter all scenarios.

| Variant | Temperature and precipitation inputs |
| --- | --- |
| antecedent | Lags 1, 2 and 3 for both variables |
| forecast_shift | Lags 1 and 2 for both plus target-month seasonal forecasts |
| concurrent_shift | Lags 1 and 2 for both plus target-month observed weather |
| forecast_temp_shift | Replace only lag-3 temperature with the seasonal temperature forecast |
| forecast_precip_shift | Replace only lag-3 precipitation with the seasonal precipitation forecast |

The three primary scenarios use the same feature count and evaluation rows. The two single-variable scenarios repeat the Phase 6 substitution design. A difference measures the predictive effect of that substitution, including the loss of the replaced lag. Data availability at historical issuance times has not been established. Target-month observed weather is a retrospective information benchmark.

## Outputs

- predictions.csv contains held-out event probabilities and row identifiers for each fit.
- annual.csv and five_year_means.csv provide average precision, ROC-AUC and Brier score for all rows and for the onset subset. Macro metrics weight the five test years equally. Annual counts and event totals are in annual.csv.
- paired_years.csv and paired_summary.csv report within-year differences. Positive differences favor the named variant; for Brier this equals the comparison score minus the variant score. The paired summary enumerates all 3,125 ordered year-resamples and gives the range after dropping one test year at a time. The bootstrap percentiles describe sensitivity to the five observed years. They do not provide calibrated uncertainty for future years.
- phase6_replay_check.csv records the software compatibility check on the original input. The scientific experiment itself uses common-support data throughout.

## Findings

Across all test rows, replacing the third temperature and precipitation lags with seasonal forecasts increased five-year macro AP by 0.0044 to 0.0227 across the four model/window combinations. For anomaly onsets, the corresponding changes ranged from −0.0251 to +0.0072. All four had positive onset AP differences in 2024 (16 events among 316 eligible observations) and negative differences in 2023. Omitting 2024 gave negative mean onset AP differences in all four. The temperature-only substitution raised macro onset AP only for RF with training from 2018. Using observed target-month weather increased macro onset AP in all four comparisons. These results describe the five development test years.
