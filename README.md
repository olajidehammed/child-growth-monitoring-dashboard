# Child Growth Monitoring Dashboard

A reproducible educational dashboard for longitudinal child anthropometry. It combines Python LMS calculations, reference provenance, synthetic visit generation, an interactive browser report and independent R validation. It is not WHO Anthro software, a clinical tool or a real cohort study.

## Run locally

Python 3.11+ (standard library only). From the repository root:

```sh
python generate_data.py
python build_demo.py
python -m unittest discover -s tests -v
```

Open `docs/index.html` in a browser, select a fictional child and indicator, and view the trajectory and visit table. GitHub Pages can serve the `main` branch `/docs` directory. The demo uses no network or backend. `docs/scores.csv` contains the fictional scored visits.

## Reference provenance and scope

The 42 selected numeric LMS reference rows in `data/reference_grid.csv` were transcribed from the WHO-maintained R package repository `WorldHealthOrganization/anthro`, master revision observed `b776d8a12b1c97369c748b561159fd2ec4f4db58`, files under `data-raw/growthstandards/`: `lenanthro.txt`, `weianthro.txt`, `wfhanthro.txt`. Source: WHO Multicentre Growth Reference Study Group (2006). These are selected reference values, not invented growth standards. The original WHO reference material remains subject to its own terms; the project's code license does not relicense it. No WHO endorsement is claimed.

- Sex: 1 = boys, 2 = girls (as in the source).
- HAZ/WAZ: exact age in days, only 760, 900, 1080, 1260, 1440, 1620, 1800 in this bundled reference grid.
- WHZ: exact standing height in cm, only 80, 85, 90, 95, 100, 105, 110.
- Weight: kg, positive finite value. Standing height only, children aged at least 731 days and below 60 months, non-oedematous only. Unsupported reference keys are rejected, not interpolated.

This is intentionally a narrow demonstration, not a complete reference library. Exact day and height keys are used to avoid age rounding and interpolation assumptions. For real or broader data use the official WHO tools and trained anthropometry procedures.

## Calculation

For measurement X, the LMS transformation is `z = ((X/M)^L - 1)/(L*S)`; when L is zero it is `log(X/M)/S`. For weight-based indicators outside ±3 SD, use the distance between the corresponding 2 and 3 SD measurement cutoffs to extend linearly. HAZ uses the ordinary LMS transformation (L=1 in the reference rows). Implausibility flags: HAZ outside [-6,6]; WAZ outside [-6,5]; WHZ outside [-5,5]. Flagged scores are excluded from the indicator-specific descriptive denominator and trajectory. Scores below -2 are the undernutrition threshold for the corresponding indicator; below -3 is the severe threshold. WHZ above +2/+3 is the overweight/obesity threshold. Classifications use unrounded values. These are anthropometric threshold labels only; no diagnosis, treatment advice or MUAC/oedema classification is attempted.

## Demonstration

24 fictional children with four visits each (96 visits), generated on the exact grid with a fixed seed. Height is deliberately coarse to match the available grid, not realistic measurement precision. The summary uses each child's latest visit, not all visits combined. All values and counts are illustrative; no weighting or inferential prevalence is calculated. Missing/unsupported inputs fail explicitly; this prototype does not implement partial-score processing.

## Validation

Unit tests verify hand calculations, median and inverse LMS checks, ±3 extension, reference fixture values, flags, threshold boundaries, reproducibility and report regeneration. `validation/compare_who.R` compares all 96 fictional visits with the WHO-maintained R package `anthro`, allowing a maximum absolute difference of 0.011 z-score units to accommodate output rounding; flag agreement is also checked. The CI workflow is configured to execute that independent comparison after upload. R was unavailable locally, so external software agreement has not yet been verified. Local tests do not independently validate the complete WHO reference data or suitability for clinical use. AI coding assistance was used; review the implementation and limitations before extending it.

## Sources

- WHO Child Growth Standards: https://www.who.int/tools/child-growth-standards
- WHO methods and development (2006): https://www.who.int/publications/i/item/924154693x
- WHO-maintained R package and source reference files: https://github.com/WorldHealthOrganization/anthro/tree/master/data-raw/growthstandards
- WHO software: https://www.who.int/tools/child-growth-standards/software
- R package manual: https://worldhealthorganization.r-universe.dev/anthro/doc/manual.html
