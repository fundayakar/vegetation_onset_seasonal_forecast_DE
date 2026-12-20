# 2025 retrospective temporal holdout for vegetation anomaly onset
Internal protocol, 7 December 2026. Written after development on 2020–2024 and before examining any 2025 observations or scores in this experiment.

## Question and endpoint

Does replacing three-month-old temperature and precipitation with target-month seasonal forecasts improve the ranking of new vegetation anomalies in April–October 2025? The primary endpoint is the paired difference in onset average precision (AP), seasonal forecast minus antecedent. The target is current NDVI z < −1. Onset-eligible rows have previous calendar-month NDVI z ≥ −1. Use scikit-learn average_precision_score, without interpolation. Report all four differences separately (RF and XGBoost, each trained from 2017 and 2018 through 2024). Report directions, magnitudes, denominator, positives and event prevalence. No model selection or tuning on 2025. Describe gains in all four as same-direction evidence for this year, mixed signs as model/window-dependent. A single held-out season cannot establish cross-year consistency or equivalence.

## Models and comparisons

Twelve fitted models use the verified common-support development panel, seed 42 and the Phase 6 factory. The manifest records training rows, ordered features, versions and hashes. The antecedent scenario uses lag 1–3 NDVI, temperature, precipitation and soil moisture. The seasonal scenario substitutes target-month seasonal forecasts for lag-3 temperature and precipitation. The retrospective concurrent scenario substitutes realized temperature and precipitation for those same two lags. Each model also has month terms and land-cover class. All scenarios use class-specific NDVI histories and state-level climate.

Secondary: onset ROC-AUC and Brier score, all-row AP, ROC-AUC and Brier, and realized-weather versus antecedent and seasonal scenarios. Report realized-weather results as retrospective comparators. A score comparison uses identical rows. Record counts and reasons for exclusions by month/state/class; show total eligible and evaluable onset rows. If there are no positives or negatives, flag the corresponding ranking metrics as unevaluable. Do not infer year-to-year confidence bounds by resampling individual rows.

## Build the holdout

- Target panel: 16 states × 3 fixed land-cover classes × 7 target months, up to 336 distinct rows. Construct 1–3 calendar-month lags before restricting to April–October. January–October 2025 suffices for the required monthly NDVI and observed climate; the existing GEE climate exporter produces the full calendar year.
- Observed predictors: use the verified grouped cell-pair export, January 2001 common-valid ERA5-Land mask, fixed state/grid weights, and 2001–2016 state/calendar-month reference means and sample SDs. Check cell identity and fixed and valid area against the development crosswalk for each month. Flag a support mismatch before scoring; document missing coverage and its effect on the matched sample.
- NDVI: reproduce the development MODIS aggregation, quality mask, fixed classes, class/state support and 2001–2016 state × class × calendar-month reference. Preserve row IDs. Keep the predictors needed for each month separate from that month's outcome. Calculate all target probabilities with the frozen fits before inspecting scores.
- Seasonal inputs: March–September initializations for April–October targets at the same lead as development (forecastMonth=2). Verify the actual provider, system, native grid, initialization and valid dates, units and ensemble statistic in the source metadata. Use the matching hindcast climatology and grid weights, and aggregate in state space before standardizing. If the system or grid changed, document and resolve input comparability before outcome inspection.
- Record file IDs/checksums, software versions and all departures from this protocol. Treat evaluation as retrospective. An operational interpretation would require historical release dates for lagged MODIS and ERA5-Land. Archive labels and predictions by year/month/state/class and report all four primary results.

## Files

manifest.json identifies every fitted pipeline and the development panel. The .joblib files are the fitted pipelines (scikit-learn 1.8.0, XGBoost CPU 3.1.3). fit_frozen.py reproduces them from model_ready_common_support.csv with the bundled original factory. The three observed/forecast scenario names match the Phase 8 development experiment.
