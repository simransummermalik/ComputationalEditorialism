# Judgment Geometry

An executable research pilot for studying how aesthetic judgments change under
controlled interventions—and whether those response patterns transfer across
artifacts, evaluators, contexts, and criteria.

This project does **not** generate art and does not assign objects a universal
"beauty score." It renders editorial layouts from explicit parameters, changes
one or more declared factors, collects repeated pairwise judgments, and
evaluates models on the pattern of judgment changes.

## What is implemented

- A deterministic editorial-layout renderer with structural, perceptual, and
  contextual interventions.
- A participant-facing forced-choice study with consent, progress, keyboard
  controls, reliability trials, and pseudonymous export.
- Intervention-defined benchmark splits for unseen artifacts, evaluators,
  contexts, and compound shifts.
- Pooled and evaluator-conditioned Bradley–Terry baselines.
- Metrics for pairwise prediction, calibration, intervention response, and
  directional alignment.
- A synthetic evaluator benchmark so the full pipeline can be verified before
  collecting human-subject data.
- A dependency-free local pilot server that stores response payloads atomically.
- A preregistration draft, data dictionary, analysis plan, ethics checklist,
  and explicit novelty boundary.

## Quick start

Requirements: Python 3.11 or newer and Node.js 18 or newer. The project has no
third-party runtime packages; Node is used only for browser-code syntax checks
and the renderer-contract audit.

```bash
make test
make generate
make audit
make demo
make serve
```

Then open <http://127.0.0.1:8000/web/>.

Generated trials are written to `data/trials.json`. Synthetic benchmark output
is written to `results/synthetic_benchmark.json`. Pilot responses submitted to
the local server are stored under `data/responses/`, which is intentionally
ignored by Git.

The checked-in manifest contains six participant-assignment arms. Each arm has
108 logical comparisons—one for every registered
criterion × context × intervention-variable cell—and one side-mirrored repeat
of each comparison, for 216 records per arm and 1,296 records in total. A
participant is assigned one `trial.assignment_arm`. The UI manifest leaves
`trial.evaluator_id` as `unassigned`; human observations set it to the random
session pseudonym during the authorized response join.

The generated balance report verifies complete cell coverage and a current
cross-arm minimum of four distinct anchors per cell. It deliberately reports
`analysis_ready: false`: coverage is a software invariant, not evidence of
statistical power, acceptable duration, or readiness for human collection.
The generated stimulus audit evaluates the same pure rendering contract used by
the browser and rejects any pair whose effective visible-control signature is
identical, including template-specific channels. This catches null renderer
mappings; it does not replace human perceptibility or manipulation-specificity
pilots.

## Research object

Let a renderer produce an artifact \(x = R_d(z,\theta)\), where \(d\) is the
domain, \(z\) is fixed content, and \(\theta\) contains controllable design
parameters. A symmetric pairwise intervention compares

\[
R_d(z,\theta+\delta v)
\quad\text{with}\quad
R_d(z,\theta-\delta v).
\]

Under a local random-utility model, the choices identify the direction—not a
universal cardinal magnitude—of an evaluator's preference response around
\(\theta\). Repeating this over interventions produces an empirical response
signature. The benchmark asks whether that signature remains predictive for a
new artifact, evaluator, context, criterion, or domain.

## Repository map

```text
data/                         generated trial manifests and local responses
docs/                         protocol, preregistration, ethics, and analysis
results/                      generated benchmark reports
scripts/                      trial generation, benchmark, and pilot server
src/judgment_geometry/        core renderer, models, splits, and metrics
tests/                        dependency-free automated tests
web/                          participant-facing study
```

## Human-subjects boundary

The synthetic benchmark and local interface are software artifacts, not an
approved human-subject study. Before recruiting participants:

1. obtain the applicable IRB or ethics determination;
2. replace the draft consent language with approved language;
3. conduct a pilot-based power analysis;
4. establish secure, institution-approved hosting and data retention;
5. preregister outcomes, exclusions, and the intervention taxonomy.

The included local server is for supervised pilot development. It accepts only
schema `1.0` pseudonymous batches with adult eligibility, consent version/time,
and the exact SHA-256 of the raw manifest; it scores the registered interface
checks server-side and strips unapproved fields. It is not hardened or approved
for public deployment.

## Defensible novelty claim

Existing work separately studies cross-domain aesthetic preference,
personalized scoring, expert–novice differences, contextual framing, and model
bias. This project tests their intersection: item-matched controlled
interventions, repeated within-person expert and novice judgments, direct model
comparison, and prospective prediction under explicitly held-out shifts.

The claim is about the operationalization and benchmark—not the invention of
aesthetics, preference learning, invariance, or out-of-distribution learning.

## License

Code is released under the [MIT License](LICENSE). Stimulus photography is not
bundled; any future image assets must carry compatible licenses and documented
provenance.
