# Analysis plan

Version: 0.1  
Status: pilot analysis specification; confirmatory inference method and power
fields must be frozen in the preregistration before recruitment

## 1. Analysis principles

1. Analyze choices at the trial level; do not average first and treat repeated
   judgments as independent.
2. Keep artifact, evaluator, context, and criterion shift separate.
3. Treat participant disagreement as modeled structure, not annotation error.
4. Test intervention responses, not a scalar claim about universal beauty.
5. Keep base layouts and all derived variants in one artifact split.
6. Report uncertainty and reliability ceilings with every individual-profile
   result.
7. Separate synthetic software verification, exploratory human pilot analysis,
   and preregistered confirmatory analysis.

## 2. Immutable inputs

Every analysis run records:

- raw response file hashes;
- trial-manifest hash;
- source commit or archive hash;
- analysis configuration;
- random seeds;
- exclusion rules and a row-level exclusion log;
- software versions;
- output-directory hash or artifact manifest.

Raw response files are read-only. All joins and derived variables are created by
script. A trial is joined to the manifest by `trial_id`; no stimulus property is
inferred from a filename.

The implemented descriptive pipeline writes SHA-256 hashes for every raw
response, the exact manifest bytes, the normalized CSV, the quality summary,
and the analysis source tree; it also records software versions, deterministic
configuration, and a separate run manifest. Confirmatory runs must additionally
freeze and populate the preregistered row-level exclusion log and approved
source commit/archive identifier.

## 3. Canonical response coding

The screen-space choice is stored as left/right. For analysis, undo side
randomization.

For trial \(t\), let \(h_t\) be the variant with the larger declared intervention
value and \(\ell_t\) the variant with the smaller value. Define

\[
Z_{e,t} =
\begin{cases}
1 & \text{if evaluator }e\text{ selected }h_t,\\
0 & \text{if evaluator }e\text{ selected }\ell_t.
\end{cases}
\]

This coding is descriptive, not normative. "Higher" means a larger renderer
parameter; it does not mean better.

Also retain:

- `choice_left`, the observed screen-side choice;
- `selected_layout_id`;
- `selected_intervention_value`;
- `high_on_left`, needed to estimate side bias;
- tie and skip as separate outcomes;
- response latency in milliseconds.

If both variants have the same value on the declared intervention, or the
manifest's intervention values conflict with the layout parameters, the trial is
invalid and is quarantined before outcome analysis.

### Ties

The confirmatory interface branch must be frozen before collection:

- if ties are disabled, the primary model is binary logistic;
- if ties are enabled, the primary model uses a prespecified Davidson
  Bradley–Terry tie extension or a prespecified three-category model.

For compatibility, binary benchmark metrics omit tie trials and report tie
coverage separately. Ties are never silently recoded as half a win or missing.
Skip is missing by participant choice and is summarized by experimental cell.

## 4. Descriptive checks before hypothesis tests

Produce, without group-level significance testing:

- participant flow and exclusions by reason;
- trial counts by participant, intervention, criterion, context, and split;
- left/right balance;
- tie and skip rates;
- latency distributions;
- render and submission failures;
- repeated-trial separation;
- base-layout and participant split leakage audit;
- empirical response rates by cell;
- repeat agreement with uncertainty;
- trial-order response and latency trends.

Do not inspect confirmatory group contrasts until the manifest and exclusion
audit pass.

## 5. Primary human-choice model

For binary trial \(t\) from evaluator \(e\) and base layout \(b\):

\[
\begin{aligned}
\operatorname{logit}P(Z_{e,t}=1)
=\;& \alpha
+ u_e + v_b
+ \lambda\,L_t
+ \omega\,R_t \\
&+ \theta_{k[t]}
+ \beta_{k[t]}D_e
+ \gamma_{k[t],q[t]}
+ \delta_{k[t],c[t]} \\
&+ \xi_{k[t],q[t],c[t]}
+ u_{e,k[t]},
\end{aligned}
\]

where:

- \(L_t=1\) if the high-value variant was displayed on the left;
- \(R_t\) is centered, scaled trial position;
- \(D_e\) is the preregistered design-training indicator;
- \(k[t]\), \(q[t]\), and \(c[t]\) are intervention, criterion, and context;
- \(u_e\) is a participant random intercept;
- \(v_b\) is a base-layout random intercept;
- \(u_{e,k}\) is a participant-specific intervention slope.

The parameterization or contrast matrix must make the following quantities
directly recoverable:

- group-specific intervention effects;
- training-by-intervention differences;
- criterion-by-intervention differences;
- context-by-intervention differences;
- context-by-criterion-by-intervention differences.

The full random-effects structure is attempted first. Before confirmatory data
collection, model-recovery simulations define a deterministic fallback order if
the full model is singular or fails to converge. A proposed fallback order is:

1. remove correlations among participant random slopes;
2. replace participant-specific intervention slopes with family-level slopes;
3. remove the base-layout random slope, if one was included;
4. retain participant and base-layout random intercepts in all cases.

The final order, optimizer, convergence tolerance, and inference method remain
TBD until those simulations are archived. They cannot be selected by which
version gives the preferred hypothesis result.

### Primary hypothesis test

H1 is the joint test:

\[
H_0:\beta_1=\cdots=\beta_K=0.
\]

The preregistration will choose one of:

- parametric-bootstrap likelihood-ratio inference; or
- a validated small-sample correction for the fitted generalized mixed model.

The ordinary asymptotic likelihood-ratio test is not used by default when the
number of evaluators is small.

Follow-up intervention contrasts are reported with Holm family-wise adjustment.
The omnibus test remains primary.

## 6. Intervention-response profiles

For evaluator \(e\), criterion \(q\), and context \(c\), define the profile:

\[
\mathbf r_{e,q,c} =
\left(
\operatorname{logit}\widehat P_e(Z=1\mid k=1,q,c),
\ldots,
\operatorname{logit}\widehat P_e(Z=1\mid k=K,q,c)
\right).
\]

Probabilities are estimated with hierarchical shrinkage rather than raw logits
of cells containing all wins or all losses. Profiles are reported only when the
evaluator meets the registered coverage floor across intervention families.

Profile magnitude and direction answer different questions:

- magnitude represents response strength under the fitted scale;
- direction represents the relative pattern across interventions.

Cosine or angular comparisons are undefined for near-zero profile norms. The
preregistration must set a norm/stability threshold using simulation, and results
below it are reported as unidentifiable rather than assigned angle zero.

### Reliability

Reliability analyses use only planned repeats or prespecified split halves:

1. exact repeat agreement and its participant-cluster bootstrap interval;
2. profile similarity between balanced nonoverlapping halves;
3. the within-person similarity advantage over a participant-label permutation
   null;
4. group-level reliability by training stratum, without treating a difference as
   superior taste.

Where marginal response imbalance makes raw agreement misleading, also report a
predeclared chance-adjusted or model-based measure. Repeated disagreement is not
an exclusion criterion.

## 7. Context and criterion effects

Context is not assumed to be noise. For example, prestige framing may be part of
the construct `luxurious` while affecting `beautiful` or `timeless` judgments
differently.

H3 uses the joint criterion-by-intervention terms. H4 uses the joint
context-by-criterion-by-intervention terms and a held-out predictive comparison:

\[
\Delta \mathrm{LL}
=
\mathrm{LL}_{\text{conditional model}}
-
\mathrm{LL}_{\text{context-invariant model}}.
\]

The comparison is evaluated on held-out base layouts. A significant interaction
without held-out gain is reported as unstable.

## 8. Order, latency, and nuisance checks

Trial position is included to estimate within-session drift. This is not a
longitudinal estimate of cultural or temporal taste change.

Prespecified checks:

- linear and, if registered, spline effect of scaled trial position;
- interaction of position with intervention family;
- high-on-left coefficient;
- viewport/browser effects on supported devices;
- response-latency sensitivity analysis;
- analysis with and without technically invalid trials, never with
  outcome-selected exclusions.

Do not call a response invariant if the separate perceptibility preflight shows
the intervention was not reliably detectable.

## 9. Computational baselines

The repository's dependency-free baselines verify the benchmark plumbing. They
do not replace the confirmatory mixed-effects analysis.

Planned baselines:

1. constant/majority predictor;
2. pooled Bradley–Terry or logistic ranker;
3. intervention-aware pooled model;
4. evaluator-conditioned low-rank or hierarchical model;
5. few-shot evaluator-adaptation model.

If visual encoders or vision-language models are later added, their exact model
identifier, weights hash, prompt, decoding parameters, preprocessing, and access
date are frozen. Model comparisons must use identical test rows.

## 10. Benchmark splits

All split assignment is deterministic from a documented seed.

### IID

Diagnostic only. Rows may be sampled within training-eligible groups, but
duplicates and repeats remain linked.

### Artifact shift

Group by `content_id` or, if that is not sufficiently strict, `anchor_id`.
All layouts derived from the same content/base anchor remain together. Train,
validation, and test proportions: **TBD before benchmark freeze**.

### Intervention shift

Hold out declared intervention variables or intervention magnitudes. A held-out
magnitude tests interpolation/extrapolation only if its relation to training
levels is declared.

### Evaluator shift

Hold out entire `evaluator_id` values. No judgments from a test evaluator enter
training, normalization, hyperparameter selection, or representation fitting.

### Context shift

Hold out an entire context label, not random trials from that context. The
implemented candidates are neutral, editorial, and luxury; the exact train/test
rotation is stored in the split manifest.

### Criterion shift

Hold out an entire criterion label. The implemented candidates are beautiful,
luxurious, and timeless. This is a difficult transfer setting because the target
question changes; it is not ordinary covariate shift.

### Compound shift

Test rows simultaneously satisfy two or more holdouts, such as unseen
participant plus unseen base layout plus held-out context. Report each compound
combination separately.

### Leakage assertions

Automated tests must fail if:

- an artifact group appears in both train and artifact-test;
- an evaluator appears in both train and evaluator-test;
- a held-out context or criterion appears in training for its named test;
- a repeat or mirrored side presentation crosses splits;
- preprocessing statistics use test rows;
- few-shot support examples overlap the adaptation query examples.

## 11. Metrics

### Choice prediction

- pairwise accuracy with evaluator-cluster bootstrap intervals;
- log loss, primary probabilistic metric;
- Brier score;
- calibration intercept and slope;
- expected calibration error using a frozen binning rule, reported as secondary.

If a test set is too small for the frozen calibration bins, ECE is reported as
not estimable rather than silently changing the bins.

### Intervention alignment

For each sufficiently populated cell \(j=(k,q,c)\), estimate a human canonical
effect \(\widehat\Delta^{H}_j\) and model effect
\(\widehat\Delta^{M}_j\).

Report:

- weighted mean absolute effect error;
- Pearson and rank correlation across cells;
- directional cosine and angular error for stable nonzero profiles;
- sign agreement with a confidence-aware rule;
- participant-cluster/bootstrap intervals.

Cells, not duplicated trials, are the unit for profile correlation. Weights and
minimum cell counts are frozen before test evaluation.

### Reliability ceiling

Estimate the reproducible human signal from repeated trials or independent
participant halves. Report model alignment beside, not divided by, the ceiling.
A correction for attenuation may be exploratory but is not allowed to turn an
unstable human target into a score above one.

### Few-shot evaluator adaptation

For each held-out evaluator:

1. sample \(k\) support choices using the frozen seed;
2. adapt only evaluator-specific parameters;
3. evaluate on disjoint query choices;
4. repeat over frozen support draws;
5. report mean and participant-cluster interval at every registered \(k\).

The \(k\) grid and adaptation stopping rule are TBD in the preregistration.
Area under the adaptation curve is secondary to the pointwise curve.

## 12. Multiplicity

Hypothesis families:

- H1: training-by-intervention follow-ups;
- H3: criterion-by-intervention follow-ups;
- H4: context-by-criterion-by-intervention follow-ups;
- H5: registered model-pair comparisons.

The omnibus test for each family is evaluated at the registered alpha. Follow-up
contrasts within a family use Holm correction. Exploratory analyses report
unadjusted intervals and are labeled exploratory; they do not contribute to
confirmatory claim counts.

## 13. Missing data

- No response is imputed.
- Skip is summarized and omitted from the choice likelihood unless a
  preregistered selection model is used.
- Tie follows the frozen tie model.
- Missing experience data prevent assignment to the binary H1 strata but do not
  remove otherwise valid choice data from analyses that do not require the
  stratum.
- Technical missingness is reported by intervention/context to detect differential
  render failure.

A sensitivity analysis bounds conclusions under differential skip rates if the
registered skip threshold is exceeded.

## 14. Model diagnostics and robustness

Required diagnostics:

- optimizer convergence and gradient checks;
- singular-fit assessment;
- simulation-based parameter recovery;
- posterior predictive checks for Bayesian sensitivity models;
- residual checks by participant, base layout, intervention, criterion, context,
  and trial position;
- influential participant/base-layout analysis reported without
  outcome-dependent deletion;
- calibration by shift type and participant stratum.

Robustness analyses:

- base-layout cluster bootstrap;
- participant cluster bootstrap;
- binary-only versus registered tie model, if applicable;
- continuous design experience instead of the binary stratum;
- exclusion-threshold boundary checks;
- profile analysis with several simulation-declared stability floors.

## 15. Power-analysis procedure

Power is estimated through simulation of the exact crossed design:

1. generate base layouts, participants, intervention cells, repeats, and
   missingness at planned counts;
2. draw random effects from a grid informed by an independent pilot;
3. inject the prespecified smallest effect size of interest for H1;
4. fit the exact registered primary model and fallback rule;
5. apply the exact omnibus test and alpha;
6. repeat with enough Monte Carlo draws to make simulation error acceptably small;
7. evaluate type-I error under the null and power under the effect-size grid;
8. choose and archive the smallest recruitment plan meeting both criteria.

The simulation report must include Monte Carlo uncertainty. Pilot point estimates
are not treated as known population parameters. No power value is claimed until
the script and report exist.

## 16. Reporting

The report includes:

- a participant/stimulus flow diagram;
- exact operational definitions;
- all preregistered outcomes, including null and contradictory results;
- estimates with intervals, not only \(p\)-values;
- raw and adjusted follow-up values;
- shift-specific benchmark tables;
- uncertainty and human reliability;
- negative controls and render/manipulation validation;
- deviations and exploratory analyses in separate sections;
- a model card/data statement covering intended use and misuse.

Forbidden conclusions include "experts have better taste," "beauty is
mathematical," "the model has taste," and "the intervention causes preference"
when the specificity check or randomization does not support that causal claim.
