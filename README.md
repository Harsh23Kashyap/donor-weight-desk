# Donor Weight Desk

A source-based prediction and sensitivity diagnostic inspired by Eli Ben-Michael, Avi Feller and Jesse Rothstein's *The Augmented Synthetic Control Method* (JASA 2021; arXiv1811.04170v3).

Live site: https://harsh23kashyap.github.io/donor-weight-desk/

The added negative-weight cap did not improve the primary aggregate diagnostic. With an assumed per-donor bound of 0.005 log units, worst-error RMSE increased from 0.024976 to 0.035969. The bootstrap interval for the difference includes zero. See FINDINGS.md for all controls and limitations. The result uses 400 held-out observations from the released 50-state economic panel, not invented outcomes.

This is an explicit Python implementation of the paper/source formulas, not execution of the native R package, a full paper reproduction, a new estimator family or a causal policy-effect estimate. Signed-weight clipping along a segment and L1 perturbation bounds are established ideas. The empirical trade-off is the subject of this diagnostic.

## Reproduce the study

Use Python 3.11 and the pinned versions in requirements.txt. Create your own virtual environment. No GPU or paid service is needed.

```
python3.11 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python study/acquire_sources.py
```

The acquisition script fetches the versioned paper and pinned MIT source archive. It checks every original frozen input. The authors' package supplies the economic panel; its source notice is retained. The PDF is acquired for reading and is not redistributed in this repository.

Keep the original saved first-results directory. For a fresh execution, use a separate checkout and rename its first-results directory before running:

```
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 .venv/bin/python study/collect.py
.venv/bin/python study/analyze.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 .venv/bin/python study/validate.py
```

The collector refuses an existing output directory. It retains failed/partial runs rather than replacing them. The validator does not import the collector: it checks QP KKT conditions, reconstructs ridge adjustments in donor space rather than time space, recomputes the CV grid and selection, and checks cap maximality and attainable shock bounds. The bootstrap arithmetic is recomputed separately from the original analysis. Saved execution: 400 cases, 9,400 QPs, no scientific-run amendment.

## Check and serve the public site

```
python3 scripts/check_saved.py
node --check site/app.js
python3 scripts/build_site.py
python3 -m http.server 4748 --directory _site
```

Public CI checks saved evidence and runtime projections; it does not claim to rerun the scientific study. The runtime allowlist contains only HTML, CSS, JavaScript and derived economic-data bundles. It excludes QA receipts, the source PDF and local environment files.

The application exposes signed weights, fit histories, held-out predictions, an exploratory shock budget and local review export. Notes stay in the browser. Its worst-case witness assumes bounded donor errors; it is not an observed shock, confidence interval, policy recommendation or individual decision tool.

Independent study by Harsh Kashyap. Necessary source attribution is retained in THIRD_PARTY_NOTICES.md. No institutional or author endorsement.
