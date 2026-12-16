# The stricter weight budget did not improve the primary diagnostic

The first run completed all 400 conditional state-quarter predictions and 9,400 QP solves without an execution failure or amendment. This is a Python implementation of the inspected source formulas, not native execution of the original R package.

The added negative-mass cap of 0.10 activates in 258 cases. It reduces mean L1 sensitivity from 1.9007 to 1.1388. Some reduction is guaranteed by construction and was known before execution. At the registered donor perturbation budget of 0.005 log units, that reduction does not compensate for the lost fit in the aggregate metric.

| Method | Clean RMSE | Worst bounded-perturbation RMSE |
|---|---:|---:|
| ASCM source-formula reference | 0.016200 | 0.024976 |
| Capped segment | 0.032281 | 0.035969 |
| Simplex SCM | 0.035490 | 0.038562 |
| Direct ridge, same lambda | 0.062121 | 0.066734 |
| Donor mean | 0.192862 | 0.196910 |

The primary candidate-minus-ASCM difference is +0.010993 log units; lower is better. The paired state-cluster bootstrap 95% interval is [−0.000771, +0.021563], including zero. Casewise, the cap wins on 148 cases, ties on 142 and loses on 110. Larger losses outweigh smaller wins in RMSE. No improvement is claimed, and no alternative cap or perturbation budget was selected after seeing the results.

The data are actual released economic indicators for 50 states. Each state is held out at eight quarters from 2010 Q1 through 2011 Q4, using histories starting in 2005 Q1. Contemporary donor outcomes enter the conditional prediction. Observed outcomes are not untreated counterfactual ground truth; this does not re-estimate the Kansas tax-cut effect. Population is interpolated in the source. Starting in 2005 avoids the earlier GDP interpolation regime.

The pinned source's lambda-grid convention and final-holdout omission were retained and disclosed before scoring. The numerical simplex correction and solver iteration setting differ from returning the R package's raw solver weights; they are explicit in the protocol. No native R equivalence is claimed.

Independent validation checked every QP primal/dual optimality certificate, all CV grids and selected lambdas, dual-form ridge weights, cap maximality, exact shock witnesses and bootstrap arithmetic. Maximum QP stationarity residual was 1.49e-8; feasibility residual was 2.00e-8. Maximum donor-space versus time-space ridge weight difference was 1.66e-11. Frozen scientific inputs and first outputs are preserved.

The application makes the trade-off inspectable: a reviewer can compare weights, fit and held-out errors, apply a constructive bounded shock, and export a source-bound note. Exploratory budgets do not change the registered result. The sensitivity envelope is not a confidence interval or a causal guarantee.
