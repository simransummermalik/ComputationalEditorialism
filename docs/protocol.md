# Protocol: controlled editorial-layout interventions

Version: 0.1  
Status: pilot protocol; not an IRB approval or a preregistered confirmatory study  
Primary domain: editorial layouts  
Primary task: repeated within-person pairwise judgments  

## Research question

When a visual artifact changes in a controlled way, which changes alter a person's
judgment, which changes leave it stable, and how do those response patterns differ
across evaluators, presentation contexts, and judgment criteria?

The pilot treats a human label as a conditional response rather than a timeless
property of an image. For evaluator \(e\), artifact \(x\), context \(c\), criterion
\(q\), and session position \(r\), the target is

\[
P(Y \mid x, e, c, q, r).
\]

The pilot does **not** attempt to estimate objective beauty, prove universal design
laws, or infer a person's protected characteristics.

## What is implemented

The repository is a local research prototype that:

- generates deterministic, parameterized editorial-layout variants;
- compiles a seeded pairwise trial manifest;
- randomizes left/right presentation without changing the canonical comparison;
- records pseudonymous trial responses and response latency;
- includes repeated comparisons for within-person reliability;
- marks trial metadata needed to evaluate artifact, evaluator, context, and
  criterion shift;
- supports grouped train/validation/test splits and a synthetic end-to-end
  benchmark.

The current generated manifest contains six assignment arms. Each arm covers all
108 criterion × context × intervention-variable cells once and mirrors every
logical comparison with the high/low sides reversed: 108 logical comparisons,
216 records per arm, and 1,296 records overall. A participant is assigned one
arm. The current cross-arm minimum is four distinct anchors per cell.

The balance report sets `analysis_ready: false`. Complete cell coverage and
anchor replication are software checks, not claims that 216 judgments are
tolerable, that the design is powered, or that recruitment may begin. The
manifest, its seed, the assignment rule, and its raw-byte SHA-256 define the
actual protocol run.

The local response server is intended for supervised usability and synthetic
testing. It is not an internet-facing recruitment or production data-collection
service. It accepts only schema `1.0` batches with confirmed adult eligibility,
consent version/time, and the exact SHA-256 of the raw server manifest. Choices
must be permitted strings. Registered interface checks are scored separately on
the server, and fields outside strict allowlists are stripped.

## Experimental units and notation

Let:

- \(e\) denote a human participant, represented in joined observations by a
  random session pseudonym;
- \(b\) denote a base editorial layout;
- \(k\) denote an intervention family;
- \(d\) denote the signed intervention direction or level;
- \(c\) denote presentation context;
- \(q\) denote judgment criterion;
- \(s\) denote session;
- \(r\) denote trial position within a session.

The current UI manifest records the design factor in `trial.assignment_arm`
(`arm:000` through `arm:005`) and leaves `trial.evaluator_id` as `unassigned`.
The analyzer joins human responses by setting the observation's evaluator ID to
the random session pseudonym while retaining assignment arm as a separate
factor.

A rendered stimulus is

\[
x_{b,k,d,c} = R(b, k, d, c),
\]

where \(R\) is a deterministic renderer. A matched pair holds the base content
constant and varies one prespecified intervention at a time whenever the
intervention permits that isolation.

For a pair \(a,b\), the pairwise choice model is

\[
P(Y_{e,t}=b)
=
\sigma\left(
U_{e,q,c}(x_b)-U_{e,q,c}(x_a)
+ \rho_e\operatorname{side}(b)
+ \omega_e r
\right),
\]

where \(\rho_e\) represents a possible side preference and \(\omega_e\) represents
a possible within-session order effect. Neither term is interpreted as taste.

For intervention \(k\), define the evaluator's finite response effect as

\[
\Delta_{e,k,q,c}
=
\mathbb{E}_{b}\left[
2P_e\!\left(
Y=\operatorname{high}(x_{b,k,-},x_{b,k,+})\mid q,c
\right)-1
\right].
\]

The vector of effects across intervention families is the evaluator's
**intervention-response profile**. "Judgment geometry" refers to the relations
among these measured effects. It is not assumed to be a global differentiable
utility function.

## Constructs

The primary construct is criterion-conditional pairwise preference. Criteria must
be phrased as concrete questions and analyzed separately. In the implemented
pilot, the manifest is the source of truth for the criterion labels. The
implemented labels are:

- `beautiful`;
- `luxurious`;
- `timeless`.

Those constructs are related but not interchangeable. A preference response must
never be relabeled as an objective beauty score. Perceived luxury must never be
relabeled as price, product quality, socioeconomic status, or moral worth. A
present-day `timeless` judgment is not evidence of stability across historical
time.

## Interventions and guardrails

Interventions are declared in the generated manifest. They may address spatial
structure, typography, visual density, color/contrast, or presentation context.
Each family must have:

1. a stable machine-readable identifier;
2. a plain-language description;
3. the parameter changed and its levels;
4. the properties intended to remain constant;
5. a renderer test or visual check;
6. a classification as construct-relevant, candidate nuisance, or unresolved.

No transformation is called "meaning preserving" merely because the developer
intended it to be. Before confirmatory collection, an independent preflight must
verify:

- **render validity:** both variants load and remain legible;
- **content matching:** text and imagery are identical unless content is the
  declared intervention;
- **perceptibility:** participants can perceive the intended manipulation at a
  rate above a preregistered floor;
- **specificity:** the edit does not unintentionally change another measured
  property strongly enough to invalidate interpretation;
- **device robustness:** the intended difference survives supported viewport and
  browser conditions.

If perceptibility fails, a null preference effect cannot establish invariance. If
specificity fails, the trial may test a compound intervention but cannot identify
the isolated mechanism.

Only invertible, closed transformation sets should be described as groups.
Erasure, cropping, logo insertion, compression, or context addition are
interventions or transformation families, not mathematical groups.

## Participants

Confirmatory human collection is restricted to adults who provide informed
consent. Recruitment strata are:

- **design-trained:** at least one year of paid visual/editorial/communication
  design practice or at least two completed years of relevant formal training;
- **novice:** neither threshold is met.

Participants who fall between or ambiguously span those definitions remain in the
dataset with their coarse experience bands but are omitted from the
preregistered binary-group contrast. They may be included in ordinal
experience analyses.

Self-description is used only for stratification. "Expert" is shorthand for the
operational threshold, not a claim about a person's intrinsic ability. Recruitment
must avoid using protected identity as a proxy for expertise.

The enrollment target remains **TBD pending simulation-based power analysis**.
No confirmatory target is asserted in this document. See
[preregistration.md](preregistration.md) and
[analysis-plan.md](analysis-plan.md).

## Session procedure

1. Show the consent form and eligibility screen.
2. Assign a random session pseudonym; do not collect a name, email address, or
   recruitment-platform identifier in the response payload.
3. Collect only the prespecified coarse paid-experience, formal-training,
   device, vision, and viewport bands.
4. Show instructions for the current criterion with nonexperimental examples.
5. Require an interface-comprehension check. It checks task mechanics, not whether
   a subjective preference is "correct."
6. Present pairwise trials in blocks.
7. Randomize side assignment and trial order subject to manifest balancing.
8. Permit tie and skip where the interface supports them.
9. Offer a break between blocks and an always-visible withdrawal route.
10. Show a debrief and a study-contact path that is stored separately from
    response data.

The participant app may retain those coarse setup fields in a local export. The
local server persists the two allowlisted experience bands and derives cohort
from them; it also retains the session pseudonym, allowlisted responses,
server-scored quality checks, adult/consent linkage, manifest hash, derived
assignment arm, and receipt metadata. Device, vision, viewport, and other
unapproved fields are stripped. Data are pseudonymous, not anonymous.

Repeated trials must be separated in position and preserve the same criterion and
context unless a planned reliability analysis states otherwise. A disagreement on
a repeated trial is data about reliability, not evidence of participant failure.

The pilot must record trial position because judgment fatigue and rater-severity
drift can create order effects. Trial order is randomized across participants, and
the analysis includes an order sensitivity check.

## Design and counterbalancing

The trial compiler must satisfy these invariants:

- every pair has a canonical variant A and B independent of display side;
- left/right assignment is approximately balanced within intervention family,
  criterion, and context;
- a base layout and all its variants are assigned to the same artifact split;
- a repeated trial inherits the original trial's split;
- no test artifact is rendered from a base layout used for model fitting;
- evaluator-held-out tests contain human session pseudonyms absent from model
  fitting; assignment-arm IDs are not participant IDs;
- context-held-out and criterion-held-out tests use labels not shown during
  fitting for that test;
- compound-shift tests satisfy every component holdout simultaneously.

The generated manifest, not this prose, is authoritative about the exact number of
trials per cell. Before collection, an automated balance report must be reviewed
and archived. The current report verifies six complete 108-cell arms, 216
records per arm, 1,296 total records, and at least four anchors per cell across
arms, while explicitly marking the design `analysis_ready: false`.

The browser renderer consumes a shared pure control contract. The automated
stimulus audit must pass for every manifest record and every template: each
declared intervention must change at least one CSS/text channel that the active
template actually uses. Passing this software audit rules out identical
render-control signatures; it does not establish that humans notice the edit or
that no unintended perceptual property changed.

## Shift definitions

The following shifts must not be collapsed into a single "OOD" score:

| Shift | Training condition | Test condition | Leakage barrier |
|---|---|---|---|
| Artifact | Seen base layouts | Unseen base layouts | Group by base ID |
| Evaluator | Seen participants | Unseen participants | Group by participant ID |
| Context | Seen presentation context | Held-out context | Group by context label |
| Criterion | Seen question | Held-out question | Group by criterion label |
| Compound | Seen combinations | Two or more held-out axes | Satisfy all relevant barriers |

A random image-level split is not evidence of artifact transfer if variants from
the same base layout occur on both sides.

## Outcomes

Primary observed outcome:

- canonical pairwise choice after undoing left/right randomization.

Secondary observed outcomes:

- response latency;
- tie or skip rate;
- repeat consistency;
- optional confidence, only if the deployed interface records it.

Interface-comprehension and attention checks are stored in a separate
`quality_checks` array and scored against a server-held answer key. They are not
aesthetic outcomes and must not be mixed with repeated-choice consistency.

Derived outcomes:

- intervention-response effects by evaluator, criterion, and context;
- group-level effect differences;
- profile reliability;
- model-to-human intervention alignment;
- held-out pairwise accuracy, log loss, Brier score, and calibration;
- few-shot evaluator adaptation as a function of the number of seed judgments.

## Pilot versus confirmatory use

Synthetic data and investigator usability sessions may be used to test software.
They must be labeled synthetic or usability-only and must not enter confirmatory
analyses.

The human pilot may estimate feasibility, render failure, completion time, cell
variance, and reliability. If pilot responses are used to choose interventions,
exclusions, sample size, models, or hypotheses, those participants are excluded
from the later confirmatory dataset.

Confirmatory collection begins only after:

- an IRB or equivalent ethics determination;
- a frozen stimulus generator and manifest schema;
- a completed preflight;
- a simulation-based sample-size decision;
- a timestamped preregistration;
- an archived code commit, seed, environment description, and manifest hash.

## Stop and correction rules

Pause collection if:

- consent or withdrawal controls fail;
- responses are associated with direct identifiers;
- a renderer failure affects a planned experimental cell;
- side assignment or trial order is not being randomized as specified;
- the deployed manifest hash differs from the registered hash;
- a security issue exposes response files.

Corrected sessions use a new protocol version and manifest hash. Data collected
under the affected version remain quarantined, with the decision to exclude or
retain made without examining hypothesis-test results.

## Reproducibility record

Archive for every run:

- repository commit or source archive hash;
- Python and browser versions;
- generator arguments and random seed;
- trial manifest and SHA-256 hash;
- renderer version and font assets;
- balance report and preflight report;
- pseudonymous session IDs and raw response payloads;
- exclusion log with rule-level reasons;
- analysis environment lock file;
- untouched raw data plus scripted derived tables.

All deviations are appended to a dated deviation log. The preregistration is never
silently edited after confirmatory collection begins.
