# Preregistration template

Version: 0.1  
Status: incomplete template; must be frozen and timestamped before confirmatory
recruitment  
Proposed paper title: *Estimating Intervention-Response Profiles in Human
Aesthetic Judgment*

Fields explicitly marked **TBD** are unresolved. This document must not be
represented as a completed preregistration while any confirmatory field remains
TBD.

## Study objective

The study tests whether repeated, controlled changes to editorial layouts reveal
reliable and criterion-dependent patterns of human aesthetic judgment, and
whether those patterns differ between design-trained and novice participants.

It also evaluates whether computational models that predict pairwise choices on
seen data preserve their performance and human intervention alignment under
artifact, evaluator, context, criterion, and compound shift.

## Confirmatory hypotheses

### H1: design-training difference

The vector of intervention effects differs between the prespecified
design-trained and novice strata.

Primary null:

\[
H_{0,1}: \boldsymbol\beta_{\text{training}\times\text{intervention}}=\mathbf 0.
\]

This is an omnibus test. No individual intervention is designated "the expert
preference" unless its contrast survives the multiplicity procedure.

**Falsifier:** the preregistered omnibus comparison does not reject the null at the
specified alpha, and the joint confidence region excludes effects larger than the
prespecified smallest effect size of interest. A merely nonsignificant result at
low precision is inconclusive, not proof that groups are identical.

### H2: within-person profile reliability

An evaluator's intervention-response profile is more similar across
nonoverlapping repeated subsets than profiles formed by pairing that evaluator
with a randomly selected different evaluator.

Primary statistic: within-person profile similarity minus the mean similarity
under participant-label permutation.

**Falsifier:** the lower confidence bound is not above zero, or reliability is too
low to support individual-level interpretation under the threshold registered
before confirmatory recruitment.

### H3: criterion-conditional response

At least one prespecified intervention family has a different response effect
across the registered criteria.

\[
H_{0,3}: \boldsymbol\beta_{\text{criterion}\times\text{intervention}}=\mathbf 0.
\]

**Falsifier:** the omnibus interaction is unsupported and equivalence bounds rule
out the registered smallest meaningful interaction.

### H4: context is not a universal nuisance

The effect of at least one registered intervention differs by presentation
context, and that context interaction depends on criterion.

This hypothesis prevents context from being automatically labeled contamination:
context may legitimately affect `luxurious`, `beautiful`, and `timeless`
judgments differently.

**Falsifier:** context and context-by-criterion terms add no held-out predictive
value and their equivalence intervals fall within the registered negligible
range.

### H5: predictive accuracy is insufficient for mechanism alignment

Across preregistered computational baselines, held-out pairwise accuracy and
human intervention-alignment score are not perfectly rank-equivalent.

The claim is supported only if at least one model pair has statistically
indistinguishable or practically equivalent choice accuracy but meaningfully
different intervention alignment under the registered thresholds.

**Falsifier:** model rankings and conclusions are unchanged when intervention
alignment is removed, or accuracy fully accounts for alignment within uncertainty.

## Exploratory questions

The following are exploratory unless promoted before preregistration is frozen:

- whether coarse design-experience bands predict response effects;
- whether response latency mediates or moderates repeat consistency;
- whether profiles cluster into recurring patterns;
- whether few-shot adaptation to a new evaluator outperforms a pooled model;
- whether order/fatigue effects differ by participant stratum;
- whether tie use contains information beyond binary preference;
- any intervention-specific result not listed in the final contrast table.

Exploratory findings will be labeled as such and will not be used to retroactively
rewrite the hypotheses.

## Eligibility and recruitment

Inclusion criteria:

- age 18 or older;
- informed consent;
- ability to view and operate the supported study interface;
- completion on a supported desktop or laptop viewport;
- sufficient English comprehension for the criterion prompts, unless a validated
  translated protocol is deployed.

Design-training stratum:

- at least one year of paid visual, editorial, graphic, communication, interface,
  or closely related design practice; **or**
- at least two completed years of formal training in such a field.

Novice stratum:

- meets neither threshold.

Ambiguous/intermediate participants:

- retained in descriptive and continuous-experience analyses;
- excluded only from the preregistered binary H1 contrast.

Recruitment source, compensation rate, geography, and quota procedure: **TBD
before registration**.

## Sample size and power

Confirmatory enrollment target: **TBD**.

No numerical power claim is made yet. Before confirmatory recruitment:

1. run a separate usability/pilot sample that will not enter confirmatory tests;
2. estimate completion time, render-failure rate, repeat reliability, cell
   coverage, and plausible random-effect variance;
3. choose the smallest effect size of interest on the log-odds or probability
   scale based on substantive relevance, not the observed pilot \(p\)-value;
4. simulate the exact crossed participant/base-layout/trial design under the
   planned mixed model;
5. select enrollment that reaches the registered target power for H1 while
   allowing for the prespecified unusable-session rate;
6. archive the simulation code, seeds, parameter grid, decision rule, and output;
7. fill in the following table and freeze this document.

| Required field | Value |
|---|---|
| Primary estimand | Joint training-by-intervention interaction |
| Smallest effect size of interest | **TBD** |
| Target power | **TBD** |
| Type-I error rule | **TBD** |
| Variance assumptions and source | **TBD** |
| Assignment arms | 6 |
| Logical comparisons per assigned arm | 108 |
| Mirrored records per logical comparison | 2 |
| Records per assigned arm | 216 |
| Total records across the six-arm manifest | 1,296 |
| Anticipated unusable-session allowance | **TBD** |
| Required analyzable participants per stratum | **TBD** |
| Recruitment ceiling | **TBD** |
| Simulation archive/hash | **TBD** |

Recruitment stops at the frozen ceiling or when the frozen analyzable target has
been met, according to the registered rule. Outcomes are not inspected to decide
whether to continue recruitment.

The current manifest covers all 108 criterion × context × variable cells in
every arm and has a cross-arm minimum of four distinct anchors per cell. The
generated balance report nevertheless states `analysis_ready: false`. Neither
complete coverage nor 1,296 compiled records supplies the missing participant
count, variance assumptions, duration evidence, or power calculation.

## Materials and randomization

The exact registered materials are identified by:

- code commit/source hash: **TBD**;
- manifest filename and SHA-256: **TBD**;
- generator seed: **TBD**;
- renderer/font asset hashes: **TBD**;
- supported browser and viewport range: **TBD**;
- balance-report hash: **TBD**.

The currently generated candidate manifest has six assignment arms. Within
each arm, 108 logical comparisons cover the 108 registered cells and each
comparison has a side-mirrored repeat, producing 216 records per arm. A human
participant receives one arm. In this UI manifest, `trial.assignment_arm`
denotes that design assignment and `trial.evaluator_id` is `unassigned`. The
analyzer sets the joined human observation's evaluator ID to the random session
pseudonym and preserves assignment arm separately.

Randomization requirements:

- seeded trial-order randomization per session;
- approximately balanced left/right assignment within intervention, criterion,
  and context;
- separation of repeated trials by a registered minimum position gap;
- base-layout grouping across artifact splits;
- no reuse of participant IDs across evaluator train/test partitions.

The implementation's canonical A/B labels, not screen position, determine the
analysis response.

Collection uses pseudonymous, not anonymous or de-identified, records. The local
server must reject any batch unless it uses schema `1.0`, confirms
`eligibility_adult: true`, supplies consent version/time, and supplies the exact
SHA-256 of the raw manifest bytes. Choices are allowlisted strings only.
Interface checks use a separate server-scored `quality_checks` array. The
participant app may locally export coarse experience, device, vision, and
viewport-band metadata. The server persists the two registered experience
bands, rederives cohort rather than trusting the client label, and strips
device, vision, viewport, and other unapproved metadata. It also persists the
session pseudonym, allowlisted responses/checks, consent linkage, manifest hash,
manifest-derived assignment arm, and receipt metadata.

## Exclusion rules

All rules are applied without access to group-level hypothesis results. Every
excluded row and session receives a machine-readable reason code. Raw records are
never deleted.

### Session-level exclusions

Exclude a session from confirmatory analysis if:

- consent is absent or the participant requests withdrawal before the
  registered withdrawal cutoff;
- participant is ineligible;
- the session used the wrong manifest or renderer hash;
- fewer than **TBD%** of assigned nonpractice trials have a valid response;
- the browser/viewport fails a preregistered render requirement;
- the same person is confirmed to have submitted multiple sessions; retain the
  first complete eligible session unless a technical incident log specifies
  otherwise;
- a documented software or network error invalidates assignment or response
  mapping;
- automated/bot behavior is established by the registered multivariate rule:
  **TBD after usability pilot**.

### Trial-level exclusions

Exclude a trial if:

- either stimulus failed to render;
- response mapping cannot be recovered;
- the tab was hidden for a preregistered proportion of the response interval, if
  that telemetry is implemented and consented;
- response latency is below the interface-specific physiological/usability floor
  established before registration;
- the participant selected skip.

Tie is a valid outcome and is not a missing response. The binary model's handling
of ties is specified in [analysis-plan.md](analysis-plan.md).

### Rules that are explicitly forbidden

Do not exclude a participant because:

- their aesthetic preferences disagree with the majority;
- they disagree on a repeated trial;
- their data weaken a hypothesis;
- their response profile is unusual but technically valid;
- they report a disability or color-vision difference;
- their response times are merely slower than average.

Repeated-choice consistency is an outcome, not an attention-check score.

## Outcomes and contrasts

Primary observed outcome:

- canonical pairwise choice.

Primary confirmatory contrast:

- joint design-training-by-intervention interaction in the registered mixed
  logistic model.

Secondary confirmatory contrasts:

- within-person profile reliability;
- criterion-by-intervention interaction;
- context-by-criterion-by-intervention interaction.

Computational evaluation:

- held-out pairwise log loss and accuracy;
- Brier score and calibration error;
- human/model intervention-effect correlation;
- profile angular error where profile norm passes the registered stability floor;
- few-shot adaptation curves at the frozen \(k\) values: **TBD**.

The final registration must contain a contrast table listing every
intervention-family comparison and its sign convention.

## Statistical procedure

The primary model is a crossed-effects logistic model with participant and base
layout random effects and participant-specific intervention slopes where
estimable. Fixed effects include intervention, training stratum, criterion,
context, trial position, display side, and the registered interactions.

The primary test is a likelihood-ratio test or a parametric-bootstrap test of the
joint training-by-intervention terms; the exact estimator and inference method are
**TBD after model-recovery simulations**. The choice must be frozen before
confirmatory data are examined.

Individual follow-up contrasts use Holm family-wise correction within each
preregistered hypothesis family. Effect estimates and interval estimates are
reported regardless of significance. Bayesian sensitivity analyses, if run, are
clearly labeled and do not replace the registered decision rule.

See [analysis-plan.md](analysis-plan.md) for equations, leakage controls, model
diagnostics, tie handling, and missing-data treatment.

## Decision rules and interpretation

- Rejecting H1 means the measured response-effect vector differs across the
  operational training strata. It does not mean one group has better taste.
- Failure to reject H1 is not evidence of equality unless the registered
  equivalence analysis is sufficiently precise.
- Support for H2 permits individual-profile analysis only at the measured
  reliability level.
- Support for H3 or H4 means the judgment target is conditional; it does not show
  irrationality or bias by itself.
- Model/human alignment means agreement on measured intervention responses under
  this stimulus generator. It does not show that a model experiences, understands,
  or possesses taste.

## Deviations

After registration, any change is logged with:

- timestamp;
- reason;
- whether it was made before or after viewing outcomes;
- affected sessions/trials;
- original and revised analysis;
- designation as confirmatory or exploratory.

The original preregistration remains accessible.
