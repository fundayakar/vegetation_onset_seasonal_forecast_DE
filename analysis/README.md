# Vegetation anomaly onset in Germany

This directory contains the model-level analysis for the revised manuscript. See the repository root README for the full reproducibility workflow.

## Model and score reproduction

1. Extract this bundle. From the bundle root, install the Python packages in `requirements.txt` using Python 3.12. The frozen 2025 evaluation also requires the system netCDF library.
2. Run `python run_onset_training.py --output-dir reproduced_all_training` to reproduce the rolling baseline and the forecast substitution, drop-only and additive comparisons. The original baseline and substitution probabilities are checked against the archived predictions.
3. Run `python run_onset_training.py --onset-only-training --output-dir reproduced_onset_training` to reproduce the sensitivity analysis restricted to onset-eligible training observations. Test onset scores use the same rows as in step 2.
4. From `original_rolling/`, run `python run_experiment.py model_ready_common_support.csv` for the original analysis, including the observed-weather and single-variable comparisons.
5. From `../holdout/`, run `python final2025/evaluate.py`. This applies the frozen models. The holdout directory contains the original protocol, checksums, fitted models and intermediate data. Its paired-difference file uses the raw comparison-minus-baseline sign for Brier. The manuscript and the rolling sensitivity outputs use baseline-minus-comparison for Brier.
6. Run `python summarise_diagnostics.py results/predictions.csv diagnostics/holdout_frozen_predictions.csv archived/model_ready_common_support.csv reproduced_diagnostics` for the class-specific summaries and holdout diagnostics.

## Supplementary tables

| Table | Contents |
|---|---|
| S1 | Original annual rolling-origin metrics, denominators and prevalence |
| S2 | Primary substitution differences and sensitivity to resampling or omitting a test year |
| S3 | Paired differences for the additional predictor configurations in both training samples |
| S4 | Annual-mean paired onset AP differences by land-cover class |
| S5 | Counts and prevalence by year and land-cover class |
| S6 | Counts and prevalence by target month and land-cover class in 2025 |
| S7 | Mean probabilities, absolute scores and training-prevalence Brier skill in 2025 |

The `results/` and `onset_results/` directories contain the annual and average scores, paired comparisons and row-level predictions. Within each evaluation, positive paired differences favour the comparison configuration. Year-resampling percentiles describe the sensitivity of the averages to the five observed seasons.

## Source products and preprocessing

- MODIS MOD13A3 and MCD12Q1 Version 6.1 were accessed through Google Earth Engine. ERA5-Land monthly aggregates and FAO GAUL 2015 boundaries were also accessed through Earth Engine.
- The ECMWF seasonal forecast and hindcast data came from C3S Seasonal forecast monthly statistics on single levels, DOI 10.24381/cds.68dd14c3.
- The common-support directory at `../preprocessing/common_support/` includes the processed state-level series, preprocessing code, historical GEE exports and forecast and hindcast NetCDF inputs.
