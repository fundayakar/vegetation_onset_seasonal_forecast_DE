[README.md](https://github.com/user-attachments/files/36617639/README.md)
# Seasonal climate forecasts and vegetation anomaly onset in Germany

Reproducibility repository for **Do seasonal climate forecasts improve prediction of vegetation anomaly onset in Germany?** by Funda Yakar.

This repository examines the added predictive information from ECMWF seasonal forecasts of temperature and precipitation relative to antecedent NDVI and hydroclimate. It contains processed source exports, the model-ready panel, Python analysis code, frozen 2025 models and predictions, supplementary tables and publication figures. The experiment is retrospective; complete preceding-month satellite and reanalysis observations were not necessarily available on the seasonal forecast initialisation date.

## Design

- Fixed monthly climatologies and land-cover strata: 2001–2016.
- Development years: 2017–2024, with rolling-origin tests in 2020–2024.
- Independent temporal holdout: April–October 2025, evaluated with the 12 frozen models.
- Units: 16 German federal states × 3 land-cover classes × 7 target months (336 rows per year).
- Onset evaluation: previous-month NDVI z ≥ −1 and target-month NDVI z < −1.
- Primary comparison: replace the three-month lags of temperature and precipitation with target-month seasonal forecasts. The observed-weather benchmark is retrospective.

## Repository contents

| Path | Purpose |
| --- | --- |
| `analysis/archived/` | Original model-ready panel, reference predictions and shared model implementation |
| `analysis/original_rolling/` | Original five predictor configurations, complete rolling metrics, predictions and code |
| `analysis/results/`, `analysis/onset_results/` | Additive, drop-only and onset-only training sensitivity experiments |
| `analysis/diagnostics/` | Land-cover and frozen-holdout summaries |
| `analysis/supplement/` | Supplementary Tables S1–S7 |
| `preprocessing/common_support/` | Development common-support processing, input GEE exports, four historical NetCDFs, and archived intermediate data |
| `preprocessing/vegetation/` | Monthly NDVI extraction tables, reference statistics and 2025 common-area climate export |
| `preprocessing/gee/` | Archived Earth Engine extraction and common-support scripts |
| `holdout/` | Frozen 2025 fits, protocol, checksums, 2025 and historical grid inputs; evaluation code and results |
| `figures/` | Figure 1, Figure 2, Figure 3 and Figure S1 in PNG (600 dpi), PDF and SVG, plus regenerating code |

Earlier archived scripts and intermediate data are retained to document provenance. Their exploratory experiments are not reported as independent confirmation of the present analysis. See [DATA_SOURCES.md](DATA_SOURCES.md) for input provenance and source terms.

## Environment

Python 3.12, with the versions in `requirements.txt`. The CPU XGBoost wheel imports as `xgboost`. Development preprocessing and the 2025 holdout evaluator use the shared system netCDF library (e.g. libnetcdf on Linux). For other operating systems the ctypes loader may need the installed library location.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

## Reproduce the reported model-level analyses

Run the following from the repository root (commands in parentheses run within the specified directory). Original archived predictions are supplied for comparison.

```bash
(cd analysis && python run_onset_training.py --output-dir reproduced_all_training)
(cd analysis && python run_onset_training.py --onset-only-training --output-dir reproduced_onset_training)
(cd analysis/original_rolling && python run_experiment.py model_ready_common_support.csv)
(cd holdout && python final2025/evaluate.py)
(cd analysis && python summarise_diagnostics.py results/predictions.csv diagnostics/holdout_frozen_predictions.csv archived/model_ready_common_support.csv reproduced_diagnostics)
python figures/make_figures.py
python verify_repository.py
```

The original rolling and frozen-holdout scripts write evaluation outputs beside their archived scripts. Work on a copy if byte-for-byte archival preservation is required. Never refit or tune using the 2025 outcomes. The additional predictor/training-sample sensitivity analyses are evaluated only in 2020–2024.

Verification on Python 3.12 reproduced the archived common-support panel, frozen-holdout scores, and all-observation training probabilities. Onset-only refits reproduced probabilities within 2.23e-16. In the onset-only training sensitivity experiment, a few secondary all-sample AP mean differences changed by at most 1.24e-6 because near-tied RF probabilities were ordered slightly differently under floating-point computation. The onset AP/Brier conclusions were unchanged. Archived outputs remain the reporting source.

The comparison convention in the manuscript, supplementary sensitivity tables and Figures 2/S1 is **positive = better**: comparison-minus-antecedent for AP and ROC-AUC; antecedent-minus-comparison for Brier. The original `holdout/final2025/paired_differences.csv` deliberately preserves its comparison-minus-baseline sign for all scores.

## Reproduce the common-support development data

```bash
(cd preprocessing/common_support && python build_phase8.py)
python verify_repository.py
```

The builder writes a reconstructed panel and weather skill scores into `preprocessing/common_support/results/`. It uses the original historical GEE exports and CDS NetCDF files included here, along with the archived Phase 6 vegetation input table. The verifier compares the rebuilt model panel against the archived version if it exists. The preceding monthly satellite extraction and 2025 state-level exports are also supplied. Full raster extraction requires access to Earth Engine and the source products; the archived scripts default to pilot ranges or seal 2025 where applicable. They are preserved rather than silently editing the original protocol.

## Interpretation

The primary measure is average precision among observations eligible for onset. The five rolling test years have equal weight. The 2025 result is separate. All figures and diagnostics use the archived predictions; none perform model fitting or selection. The raincloud in Figure 3 describes predicted probability changes and the mean predicted probability relative to event frequency. It is not a complete evaluation of conditional calibration.

## Citation and data terms

Please cite the associated manuscript and acknowledge the original data providers. `CITATION.cff` describes the research software package without an invented publication DOI. No general redistribution license has been assigned to third-party data. See [DATA_SOURCES.md](DATA_SOURCES.md) before redistributing or making a public mirror.
