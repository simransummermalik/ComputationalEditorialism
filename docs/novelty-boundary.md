# Novelty boundary

Literature check updated: 2026-07-31  
Status: scoped working review, not a systematic review  
Rule: repeat and document the search immediately before a paper or public
"first" claim

## The permissible claim

After a scoped search through 2026-07-31, we did not identify a prior benchmark
that combines all of the following in one editorial-layout study:

1. item-matched, parameter-controlled visual and context interventions;
2. repeated within-person pairwise judgments;
3. an operational comparison of design-trained and novice evaluators;
4. separate held-out tests for artifact, evaluator, context, and criterion shift;
5. evaluation of both choice prediction and human/model intervention-response
   alignment.

The cautious paper wording is:

> To our knowledge, this is the first controlled editorial-layout benchmark
> designed to jointly measure artifact, evaluator, context, and criterion shift
> with item-matched interventions and repeated within-person judgments, and to
> evaluate models on both predictive accuracy and intervention-response
> alignment.

This sentence is allowed only if the completed dataset and evaluation retain all
five elements and a submission-date search finds no collision. If one element is
removed, the claim must be narrowed. If a prior work is found, remove "first" and
state the concrete methodological difference.

The current repository is an executable **pilot**, not evidence that the proposed
human findings are true. The novelty claim concerns an operationalization and
benchmark design, not a scientific result that has already been established.

## What is not new

Do not claim invention of:

- computational aesthetics or empirical aesthetics;
- mathematical study of beauty;
- image aesthetic assessment;
- pairwise preference learning or Bradley–Terry models;
- personalized aesthetic scoring;
- cross-domain taste transfer;
- expert-versus-novice aesthetic differences;
- context, prestige, price, or halo effects on judgment;
- annotator disagreement or perspectivist machine learning;
- invariance, interventions, causal representation learning, or distribution
  shift;
- human-feedback reward modeling or few-shot preference adaptation;
- multidimensional designer annotation;
- the terms taste, luxury, timelessness, evaluator, geometry, or response profile.

"Nobody in CS studies luxury" is false. "A model has taste" is an
anthropomorphic inference not supported by response prediction.

## Closest prior work

### Aesthetic assessment and open-world transfer

[Open World Image Aesthetic Assessment
(OA-Bench)](https://openaccess.thecvf.com/content/CVPR2026F/html/Liao_Open_World_Image_Aesthetic_Assessment_CVPRF_2026_paper.html)
introduces open-world image aesthetic assessment across seen and unseen themes.
It directly occupies any broad claim that aesthetic OOD generalization is new.
The present pilot differs by using controlled item-matched interventions,
retaining evaluator identity, and decomposing evaluator/context/criterion shift.

[XPASS-Vis](https://arxiv.org/abs/2606.15629) introduces a personalized
cross-domain aesthetic dataset spanning art, fashion, and landscapes, with
repeated ratings from the same annotators and domain-adaptation baselines. It
occupies claims about the novelty of personalized cross-domain aesthetic
transfer. The pilot's narrower difference is intervention control and explicit
response-alignment evaluation, not cross-domain personalization itself. As of
the review date, XPASS-Vis is an arXiv preprint and says data/code will be
released upon acceptance.

[Visual Aesthetic Benchmark
(VAB)](https://arxiv.org/abs/2605.12684) uses matched-subject comparative
selection, expert labels, and extensive model evaluation. It occupies claims
that expert comparative aesthetics or direct model-versus-expert benchmarking
are new. The pilot retains individual repeated response structure and measures
changes under declared renderer interventions rather than only comparative
selection among existing images. As of the review date, the cited version is an
arXiv preprint.

[TASTE](https://arxiv.org/abs/2605.20731) provides professional-designer rankings
of generated graphic designs over multiple criteria and evaluates preference
models. It occupies claims that multidimensional designer-annotated graphic
preference datasets are new. The pilot differs in procedural control,
within-person repetition, explicit context manipulation, and held-out
evaluator/criterion tests. As of the review date, the cited version is an arXiv
preprint.

### Computational taste, luxury, and interpretable design features

[Deconstructing
Taste](https://arxiv.org/abs/2601.17134) proposes a human-centered framework
linking evaluations such as perceived luxury to interpretable domain-specific
and computer-vision features. It directly rules out claims that computationally
modeling perceived luxury or linking it to design features is untouched. The
pilot's difference is matched interventions plus shift decomposition and
response-profile evaluation. As of the review date, the cited version is an
arXiv preprint.

[Cross domain consistency of aesthetic preference-driven social
behavior](https://pubmed.ncbi.nlm.nih.gov/42256508/) models whether interpersonal
preference similarity transfers across art, faces, and scenes. It occupies broad
claims about the first unified cross-domain taste model.

### Learning, expertise, and context

[The role of art knowledge training on aesthetic judgements and executive
functions](https://pmc.ncbi.nlm.nih.gov/articles/PMC11858790/) reports
preregistered experiments in which art-knowledge training changed judgments and
transfer depended on stylistic similarity. It rules out claims that training,
expertise acquisition, or near-transfer of aesthetic judgment are new.

[The model effect: How the facial attractiveness of a model shapes clothing
evaluation](https://pubmed.ncbi.nlm.nih.gov/42449554/) experimentally shows that
the attractiveness of a wearer can affect evaluations of clothing, including
when participants are asked to judge the clothing. It is direct evidence that
presentation/context can act as a powerful cue in fashion judgment. The pilot
must not relabel all context sensitivity as irrational shortcut behavior.

[Modeling Rating Order Effects Under Item Response Theory Models for
Rater-Mediated
Assessments](https://journals.sagepub.com/doi/10.1177/01466216231174566)
models within-session rater-severity drift. It occupies claims that dynamic
evaluator standards or order/fatigue effects are newly discovered. The pilot
records trial order as a nuisance/sensitivity variable.

### Disagreement and criterion-dependent labels

[The Perspectivist Paradigm
Shift](https://aclanthology.org/2024.naacl-long.126/) argues that annotator
disagreement can be informative rather than noise and examines the assumptions
and challenges of perspectivist labeling. It occupies any claim that preserving
individual labels is itself novel.

[A Unified Evaluation Framework for Multi-Annotator Tendency
Learning](https://arxiv.org/abs/2508.10393) evaluates whether models capture
annotator-specific tendencies and behavioral similarity structure. It is
particularly close to intervention-response alignment and must be cited in any
methodological comparison. The pilot differs by grounding the response structure
in controlled visual interventions and shift-specific transfer, rather than
claiming the general idea of annotator-tendency evaluation. As of the review
date, the cited version is an arXiv preprint.

[Judging facts, judging
norms](https://pmc.ncbi.nlm.nih.gov/articles/PMC10171805/) demonstrates that label
distributions and resulting models can change when the elicited question changes
from descriptive to normative. It motivates, but predates, the pilot's explicit
criterion shift. Therefore "models usually assume prompts do not matter" is too
broad; the defensible claim is that criterion shift is measured in this
controlled aesthetic benchmark.

### Preference distributions and adaptation

[Aligning Crowd Feedback via Distributional Preference Reward
Modeling](https://arxiv.org/abs/2402.09764) represents heterogeneous preferences
as a distribution and includes Bayesian updating for shifted/new preferences.
[In-Context Reward Adaptation for Robust Preference
Modeling](https://arxiv.org/abs/2605.30323) targets adaptation to unseen
preference domains from a small demonstration set and uses response time as an
auxiliary signal. These works occupy broad claims that modeling preference
heterogeneity, distribution shift, or few-shot adaptation is novel. Both cited
versions are arXiv preprints at the review date.

### General robustness and representation foundations

[Shortcut learning in deep neural
networks](https://www.nature.com/articles/s42256-020-00257-z) frames systems that
perform well on ordinary benchmarks but fail under challenging transfer
conditions, including parallels between biological and artificial learners. The
pilot applies controlled-intervention evaluation to a specific human-judgment
domain; it does not invent shortcut analysis.

[Causal Representation Learning from Multiple
Distributions](https://proceedings.mlr.press/v235/zhang24br.html) studies latent
causal recovery under heterogeneous distributions. This is broader theoretical
grounding, not evidence that the pilot identifies a causal representation. The
pilot may use causal language only for successfully randomized, validated
single-factor interventions and their local response effects.

## The actual contribution boundary

The contribution is the conjunction, not any component:

| Existing component | Present here | Added conjunction |
|---|---:|---|
| Pairwise aesthetic judgment | yes | Same base content under parameterized edits |
| Individual evaluator labels | yes | Repeated profile per evaluator |
| Expert/design-trained labels | yes | Direct comparison to operational novice stratum |
| Multiple criteria | yes | Explicit criterion-held-out transfer |
| Context effects | yes | Context-controlled and context-held-out tests |
| OOD evaluation | yes | Separately named shift axes and compound shifts |
| Model evaluation | yes | Choice metrics plus intervention-effect alignment |

The research object is:

\[
\mathbf r_{e,q,c}
=
\left(
\Delta_{e,1,q,c},\ldots,\Delta_{e,K,q,c}
\right),
\]

the vector of finite response effects under registered interventions. Its
measurement is meaningful only within the renderer, stimuli, criterion wording,
sample, and reliability bounds.

The strongest potentially new empirical question is:

> Can two models with equivalent held-out pairwise accuracy respond differently
> from humans to the same controlled edits, especially when the evaluator,
> context, or criterion is held out?

That question is testable. It is more defensible than asking whether a model
"genuinely possesses taste."

## Terminology discipline

### Evaluator shift

In this project, **evaluator shift** means training and test observations come
from disjoint evaluator identities or populations:

\[
P_{\mathrm{train}}(E) \ne P_{\mathrm{test}}(E).
\]

The phrase is a local operational label, not a claim that the project coined a
field. Adjacent literature uses annotator disagreement, individual tendency,
rater effects, preference heterogeneity, personalization, and perspectivist ML.

### Criterion shift

Criterion shift changes the elicited target question, such as `beautiful` to
`timeless`. It is not ordinary covariate shift because \(P(Y\mid X)\) can
legitimately change. Transfer performance must not be interpreted as recovering a
single hidden universal target.

### Timelessness

In the pilot, `timeless` is a present-day response to a prompt. It is **not**
evidence of temporal stability. A claim about actual temporal drift requires
longitudinal measurement or independently sampled historical cohorts with
validated stimulus and context controls.

### Preference geometry

"Geometry" is justified only as the measured relation among response-effect
vectors—directions, distances, angles, and stable/unstable transformation axes.
It does not imply that global human taste is Euclidean, smooth, complete,
transitive, or low dimensional.

### Invariance

A near-zero preference response is called empirical invariance only when:

- the intervention was perceptible;
- the trial had adequate reliability and precision;
- the equivalence interval lies inside a registered negligible-effect region;
- the conclusion is restricted to the sampled domain/criterion/context.

Nonsignificance alone is not invariance.

## Claims matrix

| Claim | Status | Required evidence |
|---|---|---|
| The software generates deterministic controlled trials | Engineering claim | Automated tests and manifest audit |
| Human response profiles are reliable | Unestablished hypothesis | Planned repeats and reliability threshold |
| Design training changes response geometry | Unestablished hypothesis | Powered preregistered group interaction |
| Context changes aesthetic criteria differently | Unestablished hypothesis | Randomized validated context-by-criterion interaction |
| Accuracy can hide mechanism mismatch | Unestablished hypothesis | Equivalent-accuracy models with different alignment |
| Profiles transfer to unseen artifacts/evaluators | Unestablished hypothesis | Leakage-free held-out performance |
| The benchmark combination is first | Provisional literature claim | Updated documented search plus all five implemented elements |
| Beauty is mathematically solved | Prohibited | Not identifiable from this design |
| Experts have objectively better taste | Prohibited | Normative conclusion not defined |
| A model possesses taste | Prohibited | Behavioral prediction cannot establish experience or possession |

## Search record and update procedure

The working search covered combinations of:

- image/computational aesthetic assessment;
- personalized and cross-domain aesthetic preference;
- graphic/editorial layout preference;
- expert/designer pairwise judgment;
- annotator/evaluator/rater shift and disagreement;
- intervention/invariance/transformation response;
- context, luxury, prestige, criterion, and prompt shift;
- few-shot preference and reward adaptation.

Sources included CVF proceedings, ACM/ACL/PMLR proceedings, PubMed/PMC, journal
sites, and arXiv for very recent preprints. This was a targeted novelty audit, not
a PRISMA-style systematic review and not a patent search.

Before submission:

1. rerun the exact queries with date and database recorded;
2. run forward/backward citation searches from every closest work;
3. search the paper title, proposed terminology, and exact contribution phrase;
4. check newly published benchmark papers and datasets;
5. ask at least one researcher outside the project to challenge the boundary;
6. update the table and archive the search log;
7. narrow or delete "first" if the evidence no longer supports it.

Originality should rest on the artifact and experiment, not on a brand name.

