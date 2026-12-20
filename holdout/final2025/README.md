# Germany vegetation anomaly onset, 2025 temporal holdout

Evaluation completed 8 December 2026 (Türkiye). The frozen protocol dated 7 December and the twelve fitted development models are included in holdout_2025/. No model was refitted, tuned or selected using the holdout.

## Inputs and coverage

The submitted ECMWF System 51 ensemble-mean file contains seven initializations (1 March through 1 September 2025), forecastMonth 2. Target months April–October were derived from initialization plus one calendar month, as in development. The forecast grid and units matched the 2023–2024 input. The temperature field is in K. Monthly precipitation totals were obtained from the mean rate in m/s using target-month lengths. The 16 state averages were computed using the original System 51 fixed cell-area weights. Standardization uses the 2001–2016 System 51 hindcast state/calendar-month means and sample SDs. An independent replay of the historical state aggregation reproduced 224 archived state-months within 1e-9 in both physical units. The observed climate and NDVI feature files come from the earlier common-support preparation.

Coverage was 7 months × 16 states × 3 land-cover classes, zero exclusions across all three scenarios. The 336 matched rows contained 42 negative NDVI anomalies (12.50%). Of the 290 rows with previous-month NDVI z ≥ −1, 26 had current NDVI z < −1 (8.97%). The other 46 rows were outside the prespecified onset subgroup. The checksum of each frozen fit was verified, and probabilities from the eight previously available fits agreed with the interim export within 1e-12. All 4,032 probabilities for the 12 fits were written before scoring. No protocol deviations.

## Results

For the primary onset endpoint, seasonal forecast minus antecedent AP was +0.0174 (RF, training from 2017), +0.0470 (XGBoost, 2017), +0.0240 (RF, 2018), and −0.0087 (XGBoost, 2018). This meets the protocol's mixed-direction interpretation. Onset ROC-AUC increased in all four comparisons. Onset Brier score increased in all four, indicating higher mean squared probability error. Realized target-month weather gave lower onset AP than antecedent inputs in all four cases in 2025; the five-year development macro results had the opposite direction. For all 336 rows, AP rose in two of four seasonal comparisons. One held-out year gives no estimate of between-year consistency or real-time performance.

## Reproduction and files

From the extracted package root, run `python final2025/evaluate.py`. The script uses Python 3.12, NumPy, pandas, joblib, scikit-learn 1.8.0, XGBoost CPU 3.1.3 and system libnetcdf. The included intermediate inputs are sufficient to reproduce the evaluation. Work from the earlier Phase 8 packages to reproduce their upstream derivation.

- final2025/metrics.csv gives the primary and secondary scores, prevalence, event counts and denominators in both subgroups. Higher AP and ROC-AUC and lower Brier score are better.
- final2025/paired_differences.csv gives direct score differences (variant minus baseline), including Brier. Positive Brier differences indicate greater error.
- final2025/locked_probabilities.csv and final2025/predictions_with_outcomes.csv give predictions and row IDs before and after joining outcomes.
- final2025/seasonal_forecast_by_state.csv and final2025/weather_skill.csv give state-level forecasts, their hindcast climatologies, and a descriptive weather comparison on 112 state-months.
- final2025/input_checksums.json and holdout_2025/manifest.json identify the inputs and frozen fits.
