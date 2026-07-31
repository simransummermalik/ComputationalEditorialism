# Judgment Geometry

**Controlled visual interventions for measuring how aesthetic judgment changes
under artifact, evaluator, context, and criterion shift.**

Judgment Geometry is an executable research pilot. It treats an aesthetic label
as a conditional human response, not as a timeless property embedded in an
image. The system renders matched editorial layouts, changes exactly one
declared parameter, collects repeated pairwise choices, and is designed to test whether a
model reproduces the *direction and structure* of those judgment changes under
held-out conditions.

This is not an image generator, a universal beauty scorer, or a claim that taste
has been solved. It is a measurement and benchmarking system for a narrower
question:

> If the same artifact is changed in a controlled way, can we predict how a
> particular person—under a particular question and presentation context—will
> respond to that change?

> **Current status:** the renderer, trial compiler, browser study, local response
> server, normalization pipeline, synthetic benchmark, audits, and research
> documentation are implemented. The checked-in human-study design remains
> `analysis_ready: false`. No human findings are claimed, and recruitment must
> not begin without the required ethics determination, power analysis, and
> perceptibility pilot.

## New research layer: Does taste admit a potential?

The existing intervention benchmark asks how judgment changes along individual
style directions. The added geometry layer asks a harder question:

> Can one scalar score reproduce a person's judgments around a closed loop of
> controlled style changes?

For two compatible renderer transformations \(T_i\) and \(T_j\), construct the
complete four-state face

\[
x,\qquad T_ix,\qquad T_jx,\qquad T_iT_jx=T_jT_ix.
\]

For evaluator \(e\), criterion \(q\), and fixed context \(c\), attach oriented
choice log-odds to each edge:

\[
\omega_{e,q,c}(v,w)=\operatorname{logit}P_e(w\succ v\mid q,c).
\]

If those judgments come from one endpoint score \(U\), every face must cancel:

\[
\begin{aligned}
F_{ij}(x)
=\;&\omega(x,T_ix)
+\omega(T_ix,T_iT_jx)\\
&-\omega(T_jx,T_iT_jx)
-\omega(x,T_jx)
=0.
\end{aligned}
\]

A reliable nonzero \(F\) is a local **integrability defect**: no one-number
Bradley–Terry ranking can represent all four choices on that style face. The
public translation is **Can taste actually be scored?**

This is an additive research layer. It does not replace the renderer, browser
study, response pipeline, shift benchmark, or single-edge intervention
profiles. Those components become the infrastructure for a later face-complete
human experiment. The checked-in human manifest still contains isolated
comparisons and therefore cannot yet support a circulation claim.

The detailed math, statistical design, plain-language translation, falsifiers,
and experiment specification are in
[docs/mathematical-framework.md](docs/mathematical-framework.md). The scoped
literature boundary is in
[docs/novelty-boundary.md](docs/novelty-boundary.md).

Run the dependency-free integrable-versus-non-integrable demonstration:

    make curvature-demo

The command writes results/curvature_demo.json. The report contains the
validated square, both oriented edge fields, every face circulation, the
least-squares scalar-potential projection, residual energies, and executable
checks that distinguish the two cases.

## Contents

- [New research layer](#new-research-layer-does-taste-admit-a-potential)
- [The CS idea](#the-cs-idea)
- [What is new—and what is not](#what-is-newand-what-is-not)
- [Implemented system at a glance](#implemented-system-at-a-glance)
- [Intervention space](#intervention-space)
- [Experimental design](#experimental-design)
- [System architecture](#system-architecture)
- [Quick start](#quick-start)
- [Custom runs](#custom-runs)
- [Computational benchmark](#computational-benchmark)
- [Browser study](#browser-study)
- [Response server and data integrity](#response-server-and-data-integrity)
- [Response normalization](#response-normalization)
- [Reproducibility and verification](#reproducibility-and-verification)
- [Repository map](#repository-map)
- [Research workflow](#research-workflow)
- [Limitations](#limitations)
- [Extending the benchmark](#extending-the-benchmark)
- [Citation](#citation)
- [License](#license)

## The CS idea

Most computational-aesthetics systems learn a mapping of the form

\[
f(x) \rightarrow \text{aesthetic score}.
\]

That formulation collapses the evaluator, the question, and the viewing context
into one target. Judgment Geometry changes the computational object. It asks for
the response to a registered intervention:

\[
f(x, e, q, c, k) \rightarrow
\text{change in judgment under intervention } k,
\]

where:

- \(x\) is a fixed base artifact;
- \(e\) is an evaluator;
- \(q\) is the criterion being asked, such as `beautiful` or `timeless`;
- \(c\) is the presentation context;
- \(k\) is a controlled layout or context intervention.

Let a deterministic renderer produce an artifact

\[
x = R(b, \boldsymbol\theta, \boldsymbol\gamma_c),
\]

where \(b\) fixes the content and template, \(\boldsymbol\theta\) contains layout
parameters, and \(\boldsymbol\gamma_c\) contains presentation-context parameters.
For parameter direction \(v_k\), the trial compiler constructs a symmetric pair:

\[
x^-_{b,k}=R(b,\boldsymbol\theta-\delta v_k,\boldsymbol\gamma_c),
\qquad
x^+_{b,k}=R(b,\boldsymbol\theta+\delta v_k,\boldsymbol\gamma_c).
\]

Only one registered parameter differs. Near the boundary of the normalized
parameter range, the compiler reduces both sides equally instead of clipping one
side and breaking symmetry.

For evaluator \(e\), criterion \(q\), and context \(c\), define the finite
response effect

\[
\Delta_{e,k,q,c}
=
\mathbb E_b\left[
2P_e\!\left(Y=\operatorname{high}(x^-_{b,k},x^+_{b,k})\mid q,c\right)-1
\right].
\]

The vector

\[
\mathbf r_{e,q,c}
=
(\Delta_{e,1,q,c},\ldots,\Delta_{e,K,q,c})
\]

is an **intervention-response profile**. “Geometry” refers to measurable
relations among these vectors: direction, angle, agreement, reliability, and
change under distribution shift. It does not assume that beauty is globally
differentiable, objectively cardinal, or universal.

The strongest computational question in the project is therefore:

> Can two models with similar held-out choice accuracy have different alignment
> with human responses to the same controlled edits?

That separates ordinary prediction from mechanism-sensitive evaluation.

## What is new—and what is not

For the added geometry layer, the provisional contribution is a controlled
visual-style complex whose square cells come from renderer-verified style
transformations; repeated evaluator- and criterion-specific edge estimates;
uncertainty-aware tests of \(F=d\omega=0\); and human–model 2-form alignment on
held-out content and style faces.

The individual ingredients are prior work. Pairwise ranking as an edge flow,
Hodge decomposition, annotator-specific cyclic preference, context-dependent
choice, factorial visual experiments, personalized aesthetics, and cubical
state complexes are not inventions of this project. The contribution must be
the experimental assembly, estimator, and evaluation target. See the
[novelty boundary](docs/novelty-boundary.md) for direct collisions and wording
rules.

The original single-edge pilot has its own narrower benchmark contribution:

The proposed benchmark contribution—if every element is retained in a completed
human study—is the conjunction of:

1. item-matched, parameter-controlled visual and context interventions;
2. repeated within-person pairwise judgments;
3. an operational comparison of design-trained and novice evaluators;
4. separate held-out tests for artifact, intervention, evaluator, context, and
   criterion shift;
5. evaluation of both choice prediction and intervention-response alignment.

The project does **not** claim to have invented computational aesthetics,
preference learning, Bradley–Terry models, personalized scoring, expert–novice
comparison, context effects, causal representation learning, or out-of-
distribution evaluation. It also does not claim that nobody has studied luxury
computationally.

The defensible contribution is a particular operationalization and benchmark
design. The scoped prior-work review, closest collisions, permitted wording, and
claim-removal rules are documented in
[docs/novelty-boundary.md](docs/novelty-boundary.md).

### Implementation status

| Component | Current status |
|---|---|
| Style-complex schemas and square compiler | Implemented synthetic core |
| Face circulation and judgment 2-form comparison | Implemented synthetic core |
| Dependency-free scalar-potential projection | Implemented synthetic core |
| Face-complete human trial manifest | Not implemented; current manifest contains isolated edges |
| Hierarchical human circulation estimator | Specified, not implemented |
| Typed schemas and single-parameter trial compiler | Implemented |
| Shared browser rendering contract | Implemented; control-signature audited |
| Local forced-choice interface | Implemented research prototype |
| Loopback response server | Implemented for supervised local testing |
| Human-response normalization | Implemented; descriptive only |
| Synthetic simulator and computational baselines | Implemented |
| Confirmatory human mixed-effects analysis | Specified, not implemented |
| Human recruitment, dataset, or empirical results | None; not authorized |

## Implemented system at a glance

| Component | Current reference configuration |
|---|---:|
| Primary artifact domain | Parametric editorial layouts |
| Layout templates | `split`, `full_bleed`, `column`, `asymmetric` |
| Layout parameters | 8 |
| Presentation-context parameters | 4 |
| Judgment criteria | 3 |
| Named contexts | 3 |
| Participant assignment arms | 6 |
| Logical comparisons per arm | 108 |
| Mirrored records per logical comparison | 2 |
| Records per arm | 216 |
| Browser presentations per complete arm | 218, including 2 interface checks |
| Total checked-in trial records | 1,296 |
| Logical comparisons across all arms | 648 |
| Minimum distinct anchors per cell across arms | 4 |
| Null render signatures found by the current audit | 0 |
| Synthetic evaluator profiles | 14 |
| Synthetic observations | 4,032 |
| Benchmark split conditions | 7 |
| Data schema | `1.0` |
| Browser application | `1.2.0` |
| Human-study readiness flag | `false` |

The reference manifest is generated with seed `20260731`. Its raw SHA-256 is:

```text
00afecb007310bce332880f395bf9b097dddbd5954bfb45e508cf96addad9ccf
```

The manifest hash is part of the response contract. The local server rejects a
batch produced against any other raw manifest.

## Intervention space

Every parameter is normalized to `[0, 1]`. The default requested half-magnitude
is `0.12`, producing a low/high pair centered on the anchor when the boundary
permits it.

| Family | Variable | Browser-visible channel |
|---|---|---|
| Structural | `margin` | Outer editorial padding |
| Structural | `alignment` | Text alignment, copy shift, and asymmetric insets |
| Structural | `type_scale` | Headline size |
| Structural | `whitespace` | Block gap, line height, and vertical alignment |
| Structural | `density` | Image scale |
| Structural | `hierarchy` | Headline size and weight |
| Structural | `image_text_ratio` | Grid image share or poster image boundary |
| Surface | `contrast` | Foreground/background ink mixture |
| Context | `masthead_prestige` | Masthead identity, size, weight, and tracking |
| Context | `provenance_prestige` | Provenance label, mark, and rule weight |
| Context | `price_signal` | Displayed price cue |
| Context | `presentation_polish` | Paper tone and keyline weight |

The names of the four context controls are operational labels. For example, a
parameter named `masthead_prestige` is not evidence that the rendered masthead
actually causes prestige perception. That requires a separate human
manipulation check.

The three current criterion prompts are:

- `beautiful`;
- `luxurious`;
- `timeless`.

The three current presentation contexts are `neutral`, `editorial`, and
`luxury`. Criteria and contexts are not interchangeable: a present-day
“timeless” response is not longitudinal evidence, and perceived luxury is not a
measure of price, material quality, class, or moral worth.

## Experimental design

### Single-parameter trial invariant

Each `PairwiseTrial` is validated at construction and again when read from disk.
The validator requires:

- identical content, template, and domain on the left and right;
- identical nonintervened layout parameters;
- identical nonintervened context parameters;
- an intervention midpoint equal to the anchor;
- a magnitude equal to half of the low/high span;
- display orientation consistent with `positive_on_left`;
- numeric values that are finite and inside `[0, 1]`;
- strict booleans and integers rather than silently coerced values.

This makes a trial compiler error fail loudly instead of contaminating a later
analysis.

### Current factorial coverage

One assignment arm covers every registered cell once:

\[
3\text{ criteria}
\times 3\text{ contexts}
\times 12\text{ interventions}
=108\text{ logical comparisons}.
\]

Every logical comparison receives a second presentation with high and low sides
reversed. Therefore:

\[
108\times 2=216\text{ records per arm},
\qquad
216\times 6=1{,}296\text{ records total}.
\]

The balance compiler also checks that:

- every arm contains every criterion × context × variable cell;
- each repeat group has the expected size;
- repeated presentations reverse their side orientation;
- left/right assignment is balanced;
- cells are represented by multiple anchors across arms;
- `assignment_arm` is not confused with `evaluator_id`.

The checked-in report is [results/trial_balance.json](results/trial_balance.json).
It intentionally says `analysis_ready: false`: factorial coverage cannot answer
whether 216 decisions are tolerable, how many participants are needed, or
whether the manipulation is perceptually valid.

### Assignment and ordering

The browser creates a random session pseudonym. A stable hash of that pseudonym
selects one of the six assignment arms and generates a deterministic schedule
for that session. The schedule:

- shuffles original comparisons with a seeded generator;
- moves mirrored repeats later in the session;
- inserts two interface-attention checks near one-third and two-thirds of the
  schedule;
- preserves the original/repeat relationship independent of display side;
- records response order and latency.

The UI manifest uses `trial.assignment_arm` for experimental assignment and
leaves `trial.evaluator_id` as `unassigned`. During authorized normalization,
the analyzer uses the random session pseudonym as the human evaluator ID while
retaining the assignment arm as a separate factor.

## System architecture

```text
seed + registered configuration
             |
             v
deterministic layout generator
             |
             v
typed intervention compiler -----> balance report
             |
             v
schema-validated JSONL manifest
       |                         |
       |                         +--> synthetic evaluator simulator
       |                                      |
       v                                      v
shared browser render contract          leakage-safe splits
       |                                      |
       v                                      v
pairwise study UI                       preference baselines
       |                                      |
       v                                      v
strict local response server            prediction + geometry metrics
       |                                      |
       v                                      v
private raw JSON --> normalizer       reproducible benchmark report
       |
       v
private CSV + quality report + run manifest
```

The renderer audit imports the same pure `visualControls` function used by the
browser. It does not maintain a second approximate renderer mapping. That makes
the audit capable of detecting a declared intervention that produces identical
effective controls for a particular template.

## Quick start

### Requirements

- Python 3.11 or newer;
- Node.js 18 or newer;
- GNU Make for the convenience targets.

There are no third-party runtime dependencies. The Python benchmark, server,
and analyzer use the standard library. Node is used for browser-code validation,
schedule regression tests, and the render-contract audit.

### Verify and run everything

```bash
make test
make generate
make audit
make demo
```

Then start the blocking local server:

```bash
make serve
```

Then open <http://127.0.0.1:8000/web/>.

`make serve` starts a localhost development server and stores accepted response
batches under `data/responses/`. Stop it with `Ctrl-C`.

`data/trials.json` is UTF-8 JSON Lines—one record per line—despite its `.json`
suffix. Use the local server for a valid study run. Opening `web/index.html`
directly can activate embedded demonstration trials when the frozen manifest
cannot be fetched; the local server run should report 216 assigned comparisons.

### What each command does

| Command | Action | Main outputs |
|---|---|---|
| `make test` | Runs Python unit tests, JavaScript syntax checks, and browser state/schedule regressions | Terminal report |
| `make generate` | Regenerates the six-arm manifest, enforces complete coverage, and audits every render signature | `data/trials.json`, `results/trial_balance.json`, `results/stimulus_audit.json` |
| `make audit` | Rechecks browser JavaScript, state routing, schedule behavior, and all manifest render signatures | `results/stimulus_audit.json` |
| `make demo` | Runs the deterministic synthetic benchmark | `results/synthetic_benchmark.json`, `results/synthetic_benchmark_run_manifest.json` |
| `make serve` | Starts the supervised local study server | `data/responses/*.json` after submission |
| `make analyze` | Normalizes accepted response files and creates a descriptive quality report | `results/responses.csv`, `results/response_quality.json`, `results/analysis_run_manifest.json` |

Run `make analyze` only after at least one accepted response exists in
`data/responses/`.

The generation target accepts Make variables:

| Variable | Default | Meaning |
|---|---:|---|
| `SEED` | `20260731` | Deterministic generator and benchmark seed |
| `ARMS` | `6` | Human-study assignment arms |
| `COMPARISONS_PER_ARM` | `108` | Logical comparisons compiled for each arm |
| `REPETITIONS` | `2` | Total presentations of each logical comparison |

For example, `make generate ARMS=8 SEED=17` writes a new manifest and replaces
the generated balance/audit reports. Any manifest change produces a new hash;
existing browser sessions then become recovery-only and cannot be submitted
against the new server manifest.

## Custom runs

### Generate another manifest

```bash
python3 scripts/generate_trials.py \
  --seed 20260731 \
  --layouts 24 \
  --assignment-arms 6 \
  --comparisons-per-arm 108 \
  --repetitions 2 \
  --magnitude 0.12 \
  --output data/trials.json \
  --balance-report results/trial_balance.json \
  --require-complete-cell-coverage
```

`--require-complete-cell-coverage` makes generation fail unless every arm has
the complete registered design and every logical comparison has the requested
mirrored repeats.

### Run a synthetic benchmark and preserve observations

```bash
python3 scripts/run_synthetic_benchmark.py \
  --seed 20260731 \
  --layouts 30 \
  --evaluators 14 \
  --comparisons-per-evaluator 144 \
  --repetitions 2 \
  --expert-fraction 0.35 \
  --holdout-fraction 0.25 \
  --observations results/synthetic_observations.jsonl \
  --report results/synthetic_benchmark.json \
  --run-manifest results/synthetic_benchmark_run_manifest.json
```

The saved observations include latent response probabilities and must always be
labeled synthetic. Human observations do not contain that ground truth.

### Analyze a separate response directory

```bash
python3 scripts/analyze_responses.py \
  --responses /path/to/private/responses \
  --trials data/trials.json \
  --csv /path/to/private/normalized.csv \
  --summary /path/to/private/quality.json \
  --run-manifest /path/to/private/run_manifest.json
```

The analyzer is descriptive. It verifies and normalizes raw records; it does not
silently run the preregistered confirmatory mixed-effects analysis.

## Computational benchmark

### Synthetic evaluator model

The synthetic pipeline exists to test software and known-ground-truth recovery
before human collection. It samples evaluator profiles with:

- criterion-specific layout ideals and weights;
- criterion-specific context weights;
- layout × context susceptibility;
- cohort structure;
- evaluator-specific response noise;
- response-time and confidence behavior;
- repeated presentations of the same logical comparison.

The reference run contains 14 profiles: 5 synthetic `expert` profiles and 9
synthetic `novice` profiles. Those labels describe simulator strata only. The
synthetic result is not evidence about real experts or novices.

### Feature representation

For a single rendered side, `FeatureEncoder` creates 53 base features:

- 8 centered linear layout terms;
- 8 squared layout terms;
- 4 centered context terms;
- 32 layout × context products;
- 1 whitespace × density interaction.

The full representation contains one shared block plus one block for each of the
three known criteria, for 212 features in the reference configuration. A pair is
represented by the left-minus-right feature difference.

### Baseline models

The pooled Bradley–Terry baseline estimates

\[
P(Y=\text{left})
=
\sigma\!\left(
\mathbf w^\top
[\phi(x_L,q,c)-\phi(x_R,q,c)]
\right).
\]

It is fitted with dependency-free gradient descent and L2 regularization.

The evaluator-conditioned baseline first fits the pooled model, then estimates
evaluator-specific weights with shrinkage toward the pooled solution. For a new
evaluator with no training responses, it falls back to the pooled model. The
evaluator-shift benchmark also evaluates adaptation with `k = 0, 1, 4, 16`
support choices while keeping the query set fixed and disjoint.

These are transparent baselines, not state-of-the-art vision encoders. The
benchmark is designed so a future CNN, vision transformer, VLM, Bayesian model,
or cognitive model can be evaluated on the same trial records and shift splits.

### Split conditions

Repeated presentations and other linked records remain grouped. The code asserts
that named holdout factors do not leak into training.

| Split | Held-out unit | Reference train/test counts |
|---|---|---:|
| `iid` | Random logical-comparison groups | 3,024 / 1,008 |
| `artifact` | Base `anchor_id` | 3,072 / 960 |
| `intervention` | Entire intervention variable | 3,024 / 1,008 |
| `evaluator` | Entire evaluator identity | 2,880 / 1,152 |
| `context` | Entire context label | 2,784 / 1,248 |
| `criterion` | Entire criterion label | 2,592 / 1,440 |
| `compound` | Intersection of unseen evaluator and unseen artifact | 2,376 / 264 |

The exact held-out labels and indices are written into the benchmark report.
Rows containing only one of the two held-out compound factors are deliberately
unused for the compound condition.

### Metrics

Every model is evaluated on more than accuracy:

| Metric family | Reported quantities | Question answered |
|---|---|---|
| Pairwise prediction | Accuracy, log loss, Brier score, expected calibration error | Does the model predict choices and uncertainty? |
| Intervention effect | MAE, RMSE, correlation, sign accuracy | Does the model respond correctly to individual edits? |
| Directional alignment | Mean cosine and angular error | Does the multi-intervention response vector point in the same direction? |
| Reliability | Side-normalized repeat agreement | Is the target response itself stable enough to model? |
| Few-shot adaptation | Pairwise metrics at 0, 1, 4, and 16 support choices | How quickly can the model adapt to an unseen evaluator? |

The synthetic benchmark can compare predictions to latent probabilities. With
human data, effects must instead be estimated from observed choices with the
uncertainty, clustering, reliability limits, and multiplicity rules specified in
[docs/analysis-plan.md](docs/analysis-plan.md).

## Browser study

The participant-facing application is plain HTML, CSS, and JavaScript. It
contains:

- adult eligibility and draft consent screens;
- coarse paid-practice and formal-training bands;
- criterion instructions;
- forced pairwise choice by button or keyboard;
- progress, pause, withdrawal, and break controls;
- two interface-attention checks stored separately from aesthetic responses;
- response latency and sequence capture;
- side-normalized repeat relationships;
- pseudonymous JSON and inspection-only CSV export;
- server submission with an explicit receipt;
- local recovery for incomplete, completed, or version-mismatched sessions.

Session recovery uses separate current and recovery storage keys. A record is
resumed only when its schema, application version, and manifest hash match the
current environment. A mismatched record is preserved for export instead of
being erased or accidentally submitted under a new protocol.

The content seed depends on `content_id`, not on display side or repetition, so
the two variants and their repeat show the same synthetic editorial material.

The JSON export is the canonical local backup because it retains consent,
quality, manifest, session, and study metadata. CSV is explicitly labeled
inspection-only.

The browser-local export may also contain coarse device, vision, and viewport
bands used for supervised usability checks. Those fields are not persisted by
the current server; its strict allowlist strips them before writing the research
batch.

## Response server and data integrity

`scripts/study_server.py` is intentionally small and local. It serves only the
browser application and exact trial manifest and accepts pseudonymous batches at
`POST /api/responses`.

Accepted batches must satisfy all of the following:

- exact schema version `1.0`;
- a nonidentifying session ID using 8–128 safe characters;
- confirmed adult eligibility;
- consent version and timestamp;
- both registered coarse experience bands;
- the exact SHA-256 of the server’s raw trial manifest;
- unique trial IDs that all exist in that manifest;
- responses belonging to exactly one assignment arm;
- allowlisted choices and bounded numeric fields;
- registered, unique interface-check IDs.

The server:

- derives cohort from the coarse source bands instead of trusting the client;
- derives assignment arm from the server manifest;
- scores interface-attention answers against its own answer key;
- strips unapproved top-level and response fields;
- never intentionally stores email, name, free text, or IP address;
- writes response JSON atomically with file mode `0600`;
- keeps the response directory outside the public path allowlist;
- records a hash of the renderer/application bundle with the response;
- sends `no-store`, content-security, frame, referrer, and permissions headers;
- rejects encoded traversal attempts and access to `.git`, `results`, or raw
  response paths.

This reduces accidental leakage during supervised development. It does not make
the server suitable for public deployment, establish regulatory compliance, or
replace institution-approved authentication, encryption, monitoring, retention,
and incident-response controls.

Concretely, the prototype does not provide TLS, investigator authentication,
rate limiting, production access control, managed backups, centralized
monitoring, or institution-approved deployment infrastructure.

## Response normalization

`scripts/analyze_responses.py` joins accepted response records back to the
authoritative manifest and produces a side-normalized analysis table.

The analyzer rejects:

- missing or unsupported schemas;
- manifest-hash mismatches;
- missing adult/consent linkage;
- invalid or inconsistent experience strata;
- unknown or duplicated trial IDs;
- responses mixed across assignment arms;
- malformed latency, sequence, choice, or quality-check fields.

It derives `preference_high` so the outcome has the same meaning after mirrored
left/right presentation. It also computes descriptive response counts, latency,
repeat consistency, and server-keyed attention performance.

All normalized outputs are atomically written with file mode `0600`. The run
manifest records hashes of every raw input, the trial manifest, the normalized
CSV, the quality report, and the analysis source tree. If duplicate files use
the same session pseudonym, the lexicographically first file is kept and the
skip count is reported.

See [docs/data-dictionary.md](docs/data-dictionary.md) for field-level schemas,
release tiers, and validation rules.

## Reproducibility and verification

The current repository passes:

- 41 Python unit tests;
- browser application and audit-script syntax checks;
- pure state-routing and schedule regression tests;
- all 1,296 template-aware render-signature checks;
- byte-identical regeneration of the frozen trial manifest;
- byte-identical repeat runs of the synthetic benchmark within an environment;
- leakage assertions for every implemented split;
- live local acceptance and rejection checks for the response server;
- private-mode checks for raw and derived research files;
- `git diff --check`.

The render audit reports 108 records for each of the 12 variables and zero
identical effective-control signatures. Passing it means the active renderer
receives a changed visible control. It does **not** prove that humans notice the
change or that the intervention changes only the intended perceptual construct.

GitHub Actions runs the suite on Python 3.11 and 3.13 with Node 22. CI also
regenerates the full manifest and compares it byte-for-byte, executes the
synthetic benchmark twice, validates all trial records through the typed schema,
and audits every browser stimulus.

The benchmark report is repeatable under the same source, configuration, and
runtime. Run-manifest files include creation timestamps, so those provenance
envelopes are not expected to be byte-identical across separate executions.

## Repository map

```text
.
├── data/
│   └── trials.json                         frozen JSONL trial manifest
├── docs/
│   ├── analysis-plan.md                    statistical and benchmark analysis
│   ├── data-dictionary.md                  canonical schemas and release tiers
│   ├── ethics-and-irb.md                   review and prelaunch requirements
│   ├── mathematical-framework.md           style 1-forms and integrability test
│   ├── novelty-boundary.md                 scoped literature and claim limits
│   ├── preregistration.md                  confirmatory hypotheses and rules
│   └── protocol.md                         complete experimental protocol
├── results/
│   ├── stimulus_audit.json                 renderer-contract audit
│   ├── synthetic_benchmark.json            seven-split benchmark report
│   ├── synthetic_benchmark_run_manifest.json
│   └── trial_balance.json                   factorial coverage report
├── scripts/
│   ├── analyze_responses.py                strict response normalizer
│   ├── audit_web_stimuli.js                template-aware render audit
│   ├── generate_trials.py                  manifest compiler
│   ├── run_curvature_demo.py               exact-versus-cyclic field demo
│   ├── run_synthetic_benchmark.py          reproducible benchmark entry point
│   ├── study_server.py                     supervised local response server
│   └── test_web_logic.js                   browser-state regression suite
├── src/judgment_geometry/
│   ├── benchmark.py                        benchmark orchestration
│   ├── complex.py                          style cells, circulation, potential fit
│   ├── interventions.py                    symmetric trial construction
│   ├── io.py                               atomic JSON/JSONL I/O
│   ├── layouts.py                          deterministic layout/context creation
│   ├── metrics.py                          prediction and geometry metrics
│   ├── models.py                           Bradley–Terry baselines
│   ├── schemas.py                          strict immutable data structures
│   ├── simulation.py                       synthetic evaluator process
│   └── splits.py                           leakage-safe shift splits
├── tests/                                  dependency-free Python test suite
└── web/
    ├── app.js                              participant application
    ├── index.html                          study screens and copy
    ├── render_contract.js                  canonical visual-control mapping
    ├── study_logic.js                      pure state and schedule logic
    └── styles.css                          responsive editorial renderer
```

Local human-response files and derived response outputs are ignored by Git.

## Research workflow

The intended progression is:

1. **Software verification:** generate manifests, run audits, exercise the
   synthetic benchmark, and test storage/recovery.
2. **Supervised usability work:** verify comprehension, accessibility, browser
   behavior, and approximate completion time without using these records for
   confirmatory claims.
3. **Perceptibility and specificity pilot:** determine whether every declared
   edit is visible and sufficiently isolated on supported devices.
4. **Simulation-based power analysis:** estimate the participant count required
   for the frozen effects and model.
5. **Ethics and preregistration freeze:** obtain the applicable determination,
   freeze consent, exclusions, hypotheses, manifest, renderer, seed, and code
   archive.
6. **Confirmatory collection:** use approved hosting and monitor the registered
   stop conditions.
7. **Locked analysis:** preserve raw files, produce a scripted exclusion ledger,
   and report every registered shift separately.

The full protocol is [docs/protocol.md](docs/protocol.md). Confirmatory decision
rules are in [docs/preregistration.md](docs/preregistration.md), and the launch
checklist is in [docs/ethics-and-irb.md](docs/ethics-and-irb.md).

## Limitations

- The current renderer covers editorial layouts, not all visual culture.
- The current reference design uses one default intervention magnitude.
- Parameters are engineering controls, not automatically validated psychological
  constructs.
- Pairwise choices identify local direction more naturally than a universal
  cardinal utility scale.
- A software render-signature audit cannot establish perceptibility or
  manipulation specificity.
- There is no completed browser/device matrix or pixel-level visual-regression
  suite.
- Synthetic recovery demonstrates pipeline behavior, not human validity.
- Design-trained and novice are operational recruitment strata, not intrinsic
  categories of people.
- Context sensitivity is not automatically bias or irrationality.
- Criterion shift changes the question itself and is not ordinary covariate
  shift.
- The current server is local research infrastructure, not production hosting.
- The current analyzer is descriptive; inferential human analysis remains
  preregistered work.
- The current baselines consume renderer parameters, not pixels; no image
  encoder, VLM, or production preference model is implemented.

## Extending the benchmark

The architecture is intended to support other domains—fashion silhouettes,
typography, product interfaces, museum labels, packaging, architecture, or data
visualization—provided that the extension preserves the measurement contract.

For a new intervention:

1. add a normalized parameter to the typed schema;
2. classify its intervention family;
3. map it to an explicit renderer channel;
4. add template-aware audit coverage;
5. specify what must remain fixed;
6. add simulator/model features if computational baselines should use it;
7. add schema, generation, split, and render tests;
8. validate human perceptibility and specificity before interpretation.

For a new artifact domain, preserve stable content and anchor identities so all
variants of the same base object remain in one artifact split. A random image
split is not evidence of artifact transfer when related variants leak across the
boundary.

For a new model, use the exact frozen train/test indices and emit probabilities
for the same pairwise trials. Report choice metrics and intervention alignment
together; do not substitute one aggregate aesthetic score.

## Citation

Repository citation metadata is provided in [CITATION.cff](CITATION.cff):

```text
Summer Malik. Judgment Geometry: Controlled Visual Interventions Under
Evaluator Shift. Version 0.1.0, 2026.
```

## License

Code is released under the [MIT License](LICENSE). Stimulus photography is not
bundled. Any future image, font, text, or brand assets must have documented
provenance and compatible research-use rights.
