# Novelty boundary: controlled visual-aesthetics integrability

**Status:** working literature boundary, last audited 2026-07-31.

This document defines what the project may claim, what it must cite, and what evidence is required before submission. It is a claim-control memo, not proof that no earlier work exists. Absolute priority cannot be established from a literature search; the defensible contribution is a specific empirical conjunction.

## Project in one sentence

The project is a controlled visual-aesthetics benchmark in which certified commuting style interventions define a registered cell complex, repeated pairwise judgments define evaluator-, criterion-, and context-specific edge log-odds, and human and model behavior are compared through the square coboundaries of those edge fields under held-out shifts.

The contribution is an **empirical integrability benchmark**. It is not a new Hodge theorem, a general theory of beauty, or a relabeling of ordinary factorial interaction.

## 1. Formal object

### 1.1 Intervention-state complex

For a base artifact \(b\), let \(T_1,\ldots,T_k\) be controlled, jointly realizable transformations. A vertex is a rendered intervention state. An oriented edge \(v\to w\) exists when one registered transformation takes \(v\) to \(w\).

A square cell may be filled only when the two edit orders are certified to reach the same terminal state:

\[
T_iT_jx = T_jT_ix.
\]

“The same” must be operationalized before data collection. Exact deterministic pipelines should use render hashes or pixel equality. Pipelines with unavoidable nondeterminism need a preregistered equivalence test, tolerance, and perceptual audit. If the two paths produce meaningfully different renders, there is no filled square; there are two paths in a directed reconfiguration graph.

Let \(K_b\) denote the resulting registered complex for base artifact \(b\). If every combination of \(k\) binary transformations is realized and all valid faces are present, \(K_b\) is a complete \(k\)-cube. Otherwise it must be called a **partial cubical complex**, **cell complex**, or **intervention graph**, as appropriate. Missing edges and faces must be reported.

### 1.2 Judgment edge field

Let a judgment stratum be

\[
s=(e,q,c),
\]

where \(e\) is evaluator, \(q\) is criterion, and \(c\) is context or presentation protocol. These labels index separate observations of the same intervention complex. They are not geometric cube axes.

For an oriented edge \(v\to w\), define

\[
\omega_s(v,w)=\operatorname{logit}P_s(w\succ v),
\qquad
\omega_s(w,v)=-\omega_s(v,w).
\]

This antisymmetry assumes a binary forced-choice outcome, so that reversing the pair complements the probability. Ties, abstentions, or graded responses require either a declared conditioning rule or a different outcome model; they cannot be silently folded into the same logit.

The probability must refer to the same evaluator, criterion, context, and protocol throughout a loop. Mixing strata around a square does not estimate a geometric circulation; it creates a different estimand.

### 1.3 Square circulation

For a certified commuting square with vertices \(x,T_ix,T_jx,T_iT_jx\), define

\[
\begin{aligned}
F_s(x;i,j)
={}&\omega_s(x,T_ix)
+\omega_s(T_ix,T_iT_jx)\\
&-\omega_s(T_jx,T_iT_jx)
-\omega_s(x,T_jx).
\end{aligned}
\]

Equivalently,

\[
F_s=d_1\omega_s,
\]

so \(F_s\) is a 2-cochain: the oriented square circulation, discrete curl, or coboundary of the edge field. Reversing the square orientation reverses its sign; reported conventions must therefore be fixed globally.

If a scalar utility \(U_s\) explains the edge field,

\[
\omega_s(v,w)=U_s(w)-U_s(v),
\]

then every square circulation is zero because \(d_1d_0U_s=0\). On a connected complete cube, zero circulation on every square is also sufficient for an exact scalar potential because \(H^1(K_b)=0\).

Nonzero \(F_s\) is therefore evidence against that scalar-potential representation at the measured scale, conditional on estimation error, model specification, and the validity of the registered transformations. It is not by itself evidence of irrationality.

## 2. Mathematical boundaries

### 2.1 Square circulation is not factorial interaction

Let \(U\) be any scalar utility on cube vertices, including a utility with arbitrarily strong nonlinear or factorial interactions. Its edge field is still \(dU\), and every loop telescopes:

\[
d(dU)=0.
\]

The ordinary two-factor interaction in vertex utility is instead the mixed difference

\[
\Delta_i\Delta_jU(x)
=U(T_iT_jx)-U(T_ix)-U(T_jx)+U(x).
\]

This quantity can be nonzero while the circulation of the utility-gradient edge field remains exactly zero. Therefore:

- \(F_s\) tests **integrability of pairwise edge log-odds into one scalar potential**.
- \(\Delta_i\Delta_jU\) measures **interaction in a scalar vertex-utility model**.
- They are different estimands and must not be described as interchangeable.

If the project studies both, each must have a separate definition, hypothesis, estimator, and result.

### 2.2 Static cycle inconsistency is not experienced path dependence

Four separately presented pairwise comparisons around a square can reveal cycle inconsistency or failure of a scalar-potential model. They do not show that a person's judgment depends on the history by which the final render was reached.

A psychological path-dependence claim requires a sequential design that compares histories such as \(i\to j\) and \(j\to i\), ends on an identical terminal render, and controls order, carryover, memory, fatigue, and presentation effects. Unless that experiment is run, use:

- **square circulation**;
- **cycle inconsistency**;
- **non-integrability**; or
- **failure of scalar-potential representation**.

Do not use “experienced holonomy,” “memory effect,” or “history dependence” for static edge comparisons.

### 2.3 A complete cube has no harmonic first component

A filled cube is contractible. Its complete 2-skeleton is sufficient to make first cohomology trivial:

\[
H^1(K_b)=0.
\]

Consequently, the harmonic 1-component in a Hodge decomposition of a complete intervention cube is identically zero. The edge field decomposes into exact and coexact components; there is no nontrivial “global harmonic taste topology” to discover on that object.

If missing faces create holes, a harmonic term may appear, but it can primarily encode sampling topology. It becomes scientifically interpretable only when:

1. the missingness is documented and not an accidental data-collection artifact;
2. the topology follows a justified intervention or gluing rule;
3. the result is robust to completion and sensitivity analyses; and
4. the paper separates topology of the measurement design from topology attributed to preferences.

### 2.4 “Holonomy” requires transport

In geometry and synchronization theory, holonomy describes composed transport or a group-valued connection around a loop. An additive scalar loop sum is safely called a square circulation, discrete curl, or coboundary.

“Abelian curvature” may be used only after the paper explicitly defines the scalar 1-cochain and its coboundary and makes clear that no Riemannian curvature is being estimated. “Holonomy” should be reserved for a model with an actual transport law, connection, and loop composition.

## 3. Measurement and inference requirements

The mathematical object is only as credible as its data-generating process.

### 3.1 Identifiability and repetition

- One binary response from one evaluator on one edge does not identify an evaluator-specific logit probability.
- Estimate within-evaluator edge probabilities from repeated trials, or use a declared hierarchical model with partial pooling and propagate its uncertainty.
- Preserve evaluator-level records. Aggregation can create a Condorcet cycle even when each evaluator is internally transitive.
- Regularize complete separation when empirical probabilities are 0 or 1; never report infinite plug-in logits as stable measurements.
- Balance or randomize left/right orientation, first/second presentation, and transformation direction.

### 3.2 Uncertainty

- Propagate edge uncertainty into every \(F_s\), using a posterior, bootstrap, or another preregistered method.
- Report intervals or posterior mass around zero, not just signed point estimates.
- Correct or hierarchically model the multiplicity induced by many squares, evaluators, criteria, contexts, and artifacts.
- Separate confirmatory squares and metrics from exploratory ones.
- Include repeated-edge reliability, identical-render nulls, attention checks, and order-reversal controls.

### 3.3 Transformation validity

- Store transformation parameters, seeds, software versions, output hashes, and the declared equivalence test.
- Audit every claimed square for commutation. A visually similar terminal state is not automatically an identical state.
- Verify that a transformation changes its intended factor without introducing systematic artifacts that independently drive preference.
- If transformations are not jointly realizable, do not impute the missing vertex and do not fill the face.
- If all \(2^k\) states are not present, describe the observed object as partial and report its incidence structure.

### 3.4 Alternative explanations

Nonzero circulation can arise from:

- finite-sample noise or poorly calibrated probability estimates;
- evaluator heterogeneity hidden by aggregation;
- criterion switching or ambiguous prompts;
- context, side, sequence, fatigue, or carryover effects;
- edit artifacts or perceptual non-equivalence;
- transformation noncommutation;
- a misspecified link function; or
- genuine failure of a single scalar-potential representation.

The last explanation is not licensed until the design and analyses address the others. “Intransitive” describes a relation or estimated probability structure; it is not a diagnosis of a person.

## 4. Exact defensible contribution

### 4.1 Safe contribution statement

Use this by default:

> We introduce a controlled visual-aesthetics integrability benchmark in which jointly realizable commuting style interventions define registered square cells; repeated evaluator-, criterion-, and context-specific pairwise judgments are estimated as antisymmetric edge log-odds; and models are evaluated by alignment with human square coboundaries under held-out artifact, evaluator, criterion, and context shifts.

This states what is built without asserting universal priority.

### 4.2 Conditional priority statement

This sentence may be used only after the submission-date search in Section 8 is complete and the released benchmark actually implements every clause:

> To our knowledge, this is the first controlled visual-aesthetics benchmark to combine an intervention-state cell complex, within-evaluator/criterion/context edge-logit estimation, and held-out human–model alignment of the resulting square-circulation 2-cochains.

The narrow conjunction is:

1. a **registered complex of certified commuting visual style interventions**;
2. **within-stratum hierarchical estimation** of antisymmetric pairwise edge log-odds;
3. an explicit **square non-integrability test** through \(F=d\omega\); and
4. **held-out human–model alignment** of \(F\) across declared artifact, evaluator, criterion, or context shifts.

The current audit found adjacent work for every individual ingredient, but no primary source implementing this exact four-part conjunction as of 2026-07-31. That is a search result, not proof that the idea has never been conceived. A collision found later removes or narrows the priority sentence; it does not invalidate the benchmark.

### 4.3 What would count as a collision

A work is a direct priority collision if it uses controlled, jointly realizable visual interventions to construct registered 2-cells; estimates repeated human pairwise edge probabilities within evaluator/criterion/context strata; computes the corresponding square coboundaries; and evaluates model agreement on held-out strata or artifacts.

Work sharing one to three ingredients is required prior art and must be cited, but does not by itself erase the empirical conjunction. Work using equivalent language—loop sums, curl, exterior derivative, cycle residual, integrability, path independence, or Hodge decomposition—counts even if it never says “curvature.”

## 5. Literature boundary

### 5.1 Ranking, pairwise preference, and aesthetics

| Prior work | What it already establishes | Claim it blocks | Remaining distinction for this project |
|---|---|---|---|
| Jiang, Lim, Yao, and Ye, [*Statistical Ranking and Combinatorial Hodge Theory*](https://doi.org/10.1007/s10107-010-0419-x) ([arXiv](https://arxiv.org/abs/0811.1067)), 2011 | Represents pairwise rankings as antisymmetric edge flows and decomposes them into gradient, local cyclic, and harmonic components. | First use of cochains, Hodge decomposition, curl, or cycles for pairwise ranking. | Register the comparison graph from controlled visual interventions and benchmark human–model square fields. |
| Xu, Xiong, Cao, and Yao, [*Parsimonious Mixed-Effects HodgeRank for Crowdsourced Preference Aggregation*](https://doi.org/10.1145/2964284.2964298) ([arXiv](https://arxiv.org/abs/1607.03401)), ACM MM 2016 | Models a common preference plus annotator-specific deviations and position bias; discusses personalized and multi-criteria ranking. | First evaluator-specific, mixed-effects, personalized, or multi-criteria Hodge preference model. | Use evaluator/criterion/context stratification inside a controlled transformation benchmark and evaluate square-circulation transfer. |
| Xu et al., [*HodgeRank with Information Maximization for Crowdsourced Pairwise Ranking Aggregation*](https://arxiv.org/abs/1711.05957), AAAI 2018 | Treats multiple voters' edge preferences and active comparison selection in a HodgeRank framework. | First multi-voter edge-field or active-sampling treatment. | The intervention-state complex and held-out human–model 2-cochain target remain distinct. |
| Xu et al., [*Evaluating Visual Properties via Robust HodgeRank*](https://arxiv.org/abs/1408.3467), 2014 preprint | Applies robust HodgeRank and cyclic-ranking analysis to crowdsourced visual-property judgments. | First application of Hodge ranking or cyclic inconsistency to visual judgments. | Controlled commuting style transformations and square-level integrability benchmarking. |
| Strang, Abbott, and Thomas, [*The Network HHD: Quantifying Cyclic Competition in Trait-Performance Models of Tournaments*](https://doi.org/10.1137/20M1321012), *SIAM Review*, 2022 | Uses edge log-odds, shows cycle sums characterize path independence and Bradley–Terry scalar ratings, and applies a Helmholtz–Hodge decomposition. | First use of logit edge flow, loop integrability, or Hodge residuals for paired probabilities. | An empirical visual-intervention benchmark with registered cells and model-alignment tests. |
| Okahara, Nakagawa, and Sugasawa, [*The Bayesian Intransitive Bradley-Terry Model via Combinatorial Hodge Theory*](https://arxiv.org/abs/2601.07158), 2026 preprint | Gives a Bayesian gradient-plus-curl Bradley–Terry extension with uncertainty and shrinkage. | First uncertainty-aware or Bayesian Hodge treatment of intransitive paired comparisons. | Domain, controlled complex, and held-out human–model target. |
| Bower and Balzano, [*Preference Modeling with Context-Dependent Salient Features*](https://proceedings.mlr.press/v119/bower20a.html), ICML 2020 | Explains pair-dependent salience and systematic intransitivity from item features. | First model of context-dependent salience or feature-driven intransitive pairwise choice. | Fixed intervention cells allow a different test: empirical integrability of edge log-odds across certified visual squares. |
| Bhatia et al., [*Preference Learning Along Multiple Criteria: A Game-Theoretic Perspective*](https://proceedings.neurips.cc/paper/2020/hash/52f4691a4de70b3c441bca6c546979d9-Abstract.html), NeurIPS 2020 | Studies pairwise learning with multiple criteria and strategic aggregation. | First multi-criteria pairwise preference framework. | Criteria remain strata for the intervention-complex benchmark, not a new preference formalism. |
| [TASTE](https://arxiv.org/abs/2605.20731), 2026 preprint | Collects professional-designer rankings of generated graphic designs across criteria and analyzes agreement, majority probabilities, Condorcet cycles, and model performance. | First designer dataset, first design-cycle analysis, or first model benchmark for multi-criterion design preference. | Registered commuting edits, within-stratum edge fields, and held-out square-coboundary alignment. |
| Kim, Yoo, and Kim, [*Learning Personalized Photographic Style from Pairwise User Preferences*](https://openaccess.thecvf.com/content/CVPR2026/html/Kim_Learning_Personalized_Photographic_Style_from_Pairwise_User_Preferences_CVPR_2026_paper.html), CVPR 2026 | Learns personalized photographic style from large-scale user pairwise comparisons, including same-scene style variants. | First personalized visual style learning from pairwise judgments. | The outcome is integrability and circulation on a certified intervention complex, not only preference prediction. |
| Zhou et al., [*Joint Regression and Learning from Pairwise Rankings for Personalized Image Aesthetic Assessment*](https://doi.org/10.1007/s41095-021-0207-y), 2021 | Combines pairwise ranking with personalized image-aesthetic assessment. | First pairwise personalized aesthetic-assessment model. | Controlled transformation topology and square-level human–model evaluation. |
| Yang et al., [*Personalized Image Aesthetics Assessment with Rich Attributes*](https://openaccess.thecvf.com/content/CVPR2022/papers/Yang_Personalized_Image_Aesthetics_Assessment_With_Rich_Attributes_CVPR_2022_paper.pdf), CVPR 2022 | Provides personalized aesthetic annotations with rich image and user attributes. | First richly attributed personalized aesthetics dataset. | Repeated edge probabilities on registered intervention cells. |

### 5.2 Complexes, interventions, and geometric language

| Prior work | What it already establishes | Claim it blocks | Remaining distinction for this project |
|---|---|---|---|
| Desbrun et al., [*Discrete Exterior Calculus*](https://arxiv.org/abs/math/0508341), 2005 | Develops discrete differential forms and exterior operators on discrete spaces. | New mathematics of discrete forms, coboundaries, or “\(d\omega\).” | Use established mathematics as measurement infrastructure. |
| Roddenberry, Schaub, and Hajij, [*Signal Processing on Cell Complexes*](https://doi.org/10.1109/ICASSP43922.2022.9747233), ICASSP 2022 | Develops cochain signal processing and Hodge Laplacians on cell complexes. | First cell-complex Hodge analysis of edge signals. | A visual-aesthetic empirical object and benchmark protocol. |
| Hoppe and Schaub, [*Representing Edge Flows on Graphs via Sparse Cell Complexes*](https://arxiv.org/abs/2309.01632), 2023 preprint | Shows how chosen cells affect gradient, curl, and harmonic representations of graph edge flows. | First sparse-cell extension of edge-flow Hodge decomposition. | Cells are registered by intervention commutation rather than selected only for signal representation. |
| Ghrist and Peterson, [*The Geometry and Topology of Reconfiguration*](https://doi.org/10.1016/j.aam.2005.08.009), 2007 | Uses cubical state complexes whose higher cells encode independent, commuting local moves. | First use of cubes to represent compatible or commuting transformations. | Apply this state-complex logic to controlled visual style interventions and human preferences. |
| Gao, Brodzki, and Mukherjee, [*The Geometry of Synchronization Problems and Learning Group Actions*](https://doi.org/10.1007/s00454-019-00100-2), 2021 (online 2019) | Formalizes graph edge potentials, flat bundles, holonomy, synchronizability, and twisted Hodge theory. | First connection, flatness, or holonomy language for graph-valued observations. | The default project needs only additive scalar circulation; richer connection language requires a new formal object. |
| Sylcott, Michalek, and Cagan, [*Exploring the Role of Interaction Effects in Visual Conjoint Analysis*](https://doi.org/10.1115/1.4031054), 2015 | Uses parameterized visual product shapes and factorial choice designs to study aesthetic attribute interactions. | First controlled factorial visual-choice study or first analysis of aesthetic interactions. | Test scalar-potential integrability on registered square edge fields, which is mathematically different from factorial utility interaction. |
| Street, Bunch, and Moore, [*Optimal Designs for \(2^k\) Paired Comparison Experiments*](https://doi.org/10.1081/STA-100106068), 2001 | Develops paired-comparison designs over binary factorial attributes for main and higher-order effects. | First hypercube/factorial paired-comparison design. | Treat valid square cells as an integrability object and benchmark learned models against human circulation. |
| [*Weyl-Taste Utility*](https://doi.org/10.2139/ssrn.6067888), 2026 SSRN working paper | Publicly frames marginal utility as a potentially non-exact 1-form and discusses curvature, path dependence, and taste dynamics. | First conceptual use of differential-form or curvature language for taste/path-dependent utility. | A controlled, visual, registered, repeated-measures benchmark; do not imply priority over this conceptual framing. |

The sources above establish that none of these components is new in isolation: pairwise edge flows, Hodge decomposition, local cycles, evaluator effects, multi-criteria preference, context-dependent salience, visual aesthetics, factorial visual choice, cubical state complexes, cell-complex signal processing, or curvature-like language for non-exact utility.

## 6. Terminology rules

| Term | Permitted use | Boundary |
|---|---|---|
| **Intervention-state complex** | Default name for the registered vertices, edges, and valid cells. | State the incidence and registration rules; do not imply smoothness. |
| **Cubical complex / cube** | Use when binary transformations are jointly realizable and every filled face commutes. | Use “partial” when states or faces are missing. |
| **Square circulation / discrete curl / coboundary** | Preferred names for \(F=d\omega\). | Define orientation and stratum before use. |
| **Non-integrability** | Failure of the estimated edge field to fit one scalar potential on the declared complex. | Report uncertainty and alternative explanations. |
| **Abelian curvature** | Optional shorthand after the scalar cochain and coboundary are formally defined. | Never present it as new differential geometry or Riemannian curvature. |
| **Holonomy** | Only for an explicit connection or transport law composed around a loop. | Do not use it for a bare additive loop sum. |
| **Interaction** | Use for a separately defined factorial mixed difference or statistical interaction. | Do not call square circulation an attribute interaction. |
| **Path dependence** | Use only for a sequential exposure/history experiment. | Static cycles establish non-integrability, not experienced history dependence. |
| **Harmonic component** | Use after specifying the complex and its boundary operators. | It is zero on a complete filled cube; holes from missing data are not automatically substantive. |
| **Preference manifold** | Use only if a manifold, charts or local neighborhoods, dimension, and topology are actually established. | A finite cube or cell complex is not a manifold by branding. |
| **Evaluator / criterion / context axis** | Avoid. Call these strata, indices, tasks, or experimental conditions. | A loop must hold them fixed unless transitions between them are themselves defined transformations with valid cells. |
| **Taste / beauty** | Use as names for operationalized human judgments under a prompt. | Do not imply a universal essence, objective beauty score, or machine experience. |

## 7. Prohibited claims

Do not state or imply any of the following:

1. “The first computational aesthetics system” or “the first mathematical study of beauty.”
2. “The first pairwise preference,” “first personalized style,” or “first controlled visual manipulation” study.
3. “The first HodgeRank,” visual Hodge, intransitive ranking, or cycle-based preference method.
4. “The first evaluator-specific, context-specific, or criterion-specific preference model.”
5. “The first cubical complex for independent or commuting moves.”
6. “The first cell-complex Hodge theory,” discrete curl, curvature, connection, or holonomy construction.
7. “\(d\omega\) measures ordinary nonlinearity, synergy, or factorial feature interaction.”
8. “Nonzero circulation proves irrationality, unstable taste, memory, or psychological path dependence.”
9. “We discover harmonic taste topology” on a complete filled cube.
10. “Evaluator, criterion, and context are dimensions of the cube” unless the experiment formally constructs and validates transformations between those states.
11. “Preference manifold” without an actual manifold construction and supporting evidence.
12. “The edits commute” without a deterministic or preregistered empirical certification.
13. “AI possesses taste,” “AI experiences beauty,” or any equivalent claim about consciousness.
14. “Beauty has been measured,” “solved,” or reduced to one universal scalar.
15. “Nobody has thought of this,” “never done before,” or any other absolute-priority statement.

Do not turn a scoped benchmark contribution into a metaphysical claim. The project measures structured judgments under explicit interventions, people, prompts, and contexts.

## 8. Submission-grade novelty search

Run this procedure at preregistration freeze, initial submission, camera-ready, and public launch.

### 8.1 Freeze the candidate claim

Record the exact priority sentence and break it into searchable facets:

1. controlled or causal visual transformations;
2. commuting edits, state complexes, cubes, or cells;
3. pairwise probabilities or Bradley–Terry edge logits;
4. cycles, curl, coboundary, integrability, path independence, or Hodge decomposition;
5. evaluator-, criterion-, or context-specific estimation; and
6. human–model comparison under held-out shift.

Search both the full conjunction and every three- and four-facet subset. Terminology differences are expected.

### 8.2 Search venues and indexes

At minimum search:

- Google Scholar, Semantic Scholar, Crossref, and OpenAlex;
- ACM Digital Library and IEEE Xplore;
- CVF Open Access, PMLR, NeurIPS proceedings, and OpenReview;
- SpringerLink, SIAM, and major statistics/econometrics indexes;
- PubMed and PsycINFO for psychophysics, preference, and aesthetics work;
- arXiv and SSRN for recent public preprints and working papers; and
- patents only if a commercial “first” or invention claim is contemplated.

Prefer the publisher, proceedings, DOI, or author manuscript over a search-result page. Record publication status: peer-reviewed article, conference paper, preprint, working paper, thesis, patent, dataset, or code release.

### 8.3 Required query families

Run, adapt, and log at least these query families:

```text
"HodgeRank" (aesthetics OR visual OR image OR style)
("pairwise preference" OR "Bradley-Terry") (aesthetic OR style OR design)
    (cycle OR curl OR Hodge OR intransitive OR integrability)
("cubical complex" OR "cell complex" OR hypercube OR "state complex")
    (preference OR ranking OR aesthetics)
("discrete curvature" OR circulation OR holonomy OR "1-form" OR cochain)
    (taste OR aesthetic OR preference OR utility)
("controlled transformation" OR intervention OR factorial OR conjoint)
    (aesthetic OR style) (pairwise OR preference)
("context-dependent salient features" OR criterion-specific OR multi-criteria)
    "pairwise preference"
("commuting transformations" OR "commuting edits")
    (image OR visual OR style OR design) preference
("cycle consistency" OR "path independence")
    ("image aesthetics" OR "visual preference" OR taste)
```

Also search the exact safe contribution sentence and the conditional priority sentence, then repeat with synonyms substituted for every noun phrase.

### 8.4 Citation and artifact chasing

Perform backward and forward citation searches from:

- Statistical Ranking and Combinatorial Hodge Theory;
- Mixed-Effects HodgeRank;
- Robust HodgeRank for visual properties;
- the Network HHD;
- context-dependent salient-feature preference modeling;
- TASTE and recent personalized aesthetic/style datasets;
- visual conjoint and factorial paired-comparison design;
- cell-complex signal processing and cubical reconfiguration; and
- synchronization/holonomy and non-exact utility work.

For each close work, inspect its paper, supplement, dataset card, code, and later versions. Search author pages and citing papers for renamed follow-ups. Deduplicate preprint and published versions by DOI and title history.

### 8.5 Search log and screening record

Maintain a version-controlled log with:

```text
date | database | exact query | filters | result count | stopping rule
candidate | version/DOI | publication status | facets present | decision
exclusion reason | reviewer | notes | effect on claim
```

Use a declared saturation rule rather than silently stopping at convenient results. Retain titles and abstracts for plausible collisions and state why each was included or excluded. A second reviewer should independently inspect direct-collision candidates and resolve disagreements before the claim is approved.

### 8.6 Decision rule

- If one prior work contains the complete conjunction, remove the priority claim and present the project as a replication, extension, or benchmark improvement.
- If a work contains most of the conjunction, cite it prominently and rewrite the distinction around the missing implemented element.
- If a mathematical ingredient is prior but the empirical assembly is not, claim an application or benchmark contribution—not new mathematics.
- If the closest collision is a preprint or working paper, cite it and state its status; public priority still blocks an absolute first claim.
- If the search is incomplete, use only the safe contribution statement.

The search record, not confidence or branding, governs the final wording.

## 9. Release checklist

Before the paper or README uses the conditional claim, verify:

- [ ] every displayed square has a documented commutation/equivalence audit;
- [ ] the complex is released with vertices, oriented edges, faces, and missingness;
- [ ] evaluator, criterion, context, and presentation protocol stay fixed within each circulation estimate;
- [ ] repeated trials or a justified hierarchical estimator identify edge probabilities;
- [ ] edge and circulation uncertainty are propagated and reported;
- [ ] aggregate and within-evaluator cycles are distinguished;
- [ ] factorial interaction and square circulation are analyzed separately;
- [ ] no psychological path-dependence claim is made without a sequential experiment;
- [ ] no harmonic claim is made for a complete cube;
- [ ] held-out artifact/evaluator/criterion/context splits and metrics are preregistered or clearly labeled exploratory;
- [ ] all collision literature in Section 5 is cited in the manuscript;
- [ ] the Section 8 search is rerun and archived at the current date; and
- [ ] any new collision has narrowed or removed the priority sentence.

The strongest credible framing is precise: established mathematics, a new controlled empirical assembly, explicit uncertainty, and a falsifiable model-comparison target.
