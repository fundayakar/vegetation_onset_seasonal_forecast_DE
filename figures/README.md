# Publication figures

Regenerate all files with `python figures/make_figures.py` from the repository root. Each figure has a 600 dpi PNG and vector PDF/SVG variant.

- **Figure 1:** Data and fixed reference, matched predictor configurations, schematic onset and timing, and chronological split design. Panel C is illustrative, not a data trace.
- **Figure 2:** Annual paired average precision and Brier differences, equally weighted 2020–2024 mean, and separate 2025 holdout. Counts are onset events divided by eligible observations. Positive differences favour forecast substitution. Panel A uses forecast minus antecedent AP and panel B antecedent minus forecast Brier.
- **Figure 3:** Paired forecast-minus-antecedent probability changes for the 264 non-onset and 26 onset observations of the 2025 holdout, per model and training-window combination. Half-violins show distributions, jittered points show observations, horizontal segments are interquartile ranges, and short marks are medians. Panel B shows mean forecast probabilities and observed onset prevalence. This is descriptive and does not assess conditional calibration.
- **Figure S1:** Annual onset counts and prevalence by land-cover class, and paired annual-mean onset AP differences in 2020–2024.

Figures are generated using the archived scores and the frozen holdout predictions. No figure-generating code fits or selects a model.
