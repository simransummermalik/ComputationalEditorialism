<a id="garment-geometry-hero"></a>

<p align="center">
  <img
    src="docs/assets/00-garment-geometry.png"
    width="760"
    alt="Black-and-white gown annotated with approximate 2-D image measurements of stripe rhythm, bow direction, loop dimensions, and train flare; these are not tailoring dimensions"
  />
</p>

<p align="center"><sub>THE IDEA IN ONE IMAGE · A stripe has rhythm. A bow has direction. A train has flare.</sub></p>

# Judgment Geometry

<p align="center">
  <strong>WHAT IF TASTE IS NOT A SCORE, BUT A SHAPE?</strong>
</p>

<p align="center">
  <em>A research project about what one-number rankings leave out.</em>
</p>

<a id="can-taste-be-reduced-to-a-number"></a>

## The idea in 60 seconds

Look at the dress again. Your eye does not see one number. It sees the beat of
the stripes, the reach of the bow, the widening of the train, and the way all
three work together.

In the source photograph, the visible stripes repeat about every 50 pixels, the
bow reaches roughly $17\%$ of the image width, and the train's visible envelope
is about $2.7$ times wider at the hem than near the waist. These are measurements
of the garment's 2-D projection in this picture—not the wearer, physical
tailoring dimensions, or aesthetic preference. They set up the project's
central question:

> **What if visual judgments do not fit one score? Their directions and
> strengths may contain a pattern that a ranking leaves out.**

Many visual-ranking systems do something useful and simple: they place designs
on a leaderboard from best to worst. Judgment Geometry asks what that
leaderboard cannot show.

**A leaderboard keeps the order. A map keeps the direction and strength of the
comparisons. This project builds the map.**

The current prototype tests editorial layouts. The dress shows how the same
method could extend to fashion.

### How the experiment works

| Step | In plain language |
|---|---|
| **1 · Hold the content still** | Keep the same subject, words, image, and context. |
| **2 · Make two isolated style changes** | Change one visual decision at a time—for example, margin and whitespace. |
| **3 · Create four related versions** | Show neither change, each change alone, and both changes together. |
| **4 · Ask simple side-by-side questions** | In the planned human study, people make repeated, randomized choices between two versions for one criterion. |
| **5 · Close the loop** | Estimate the comparison strengths and test whether they balance around the four versions. |

If the loop balances within uncertainty, one score may be enough for those four
designs. If a repeatable imbalance remains beyond uncertainty, one score cannot
fully represent those comparisons.

That measured leftover is the heart of the project. Mathematicians call it
**circulation**. Here, it is a test of what a ranking erases.

<p align="center">
  <img
    src="docs/assets/01-score-vs-field.svg"
    width="100%"
    alt="A one-number leaderboard contrasted with a map that preserves the directions between design judgments"
  />
</p>

<p align="center"><sub>FIGURE 01 · A leaderboard keeps one order. A judgment map keeps the directions between designs.</sub></p>

### A small translation guide

| Plain language | Formal term used below |
|---|---|
| One-number ranking | Scalar score or utility $U$ |
| One carefully isolated visual change | Controlled style transformation |
| Repeated choices between two versions | Estimated pairwise judgment |
| Four related versions connected in a circuit | Closed style loop |
| The loop's measured remainder | Face circulation or discrete curl, $d\omega$ |

> **Research status · software built, human result not claimed**
>
> The renderer, browser-study prototype, response pipeline, loop mathematics, and
> synthetic demonstrations are implemented. The opening dress is a worked
> fashion example; the current experimental renderer uses editorial layouts.
> The checked-in human manifest contains isolated comparisons, not the complete
> four-edge loops required for a human circulation estimate. Human recruitment
> still requires ethics review, perceptibility testing, power analysis,
> simulations showing that the method can recover known patterns, and a study
> plan containing every comparison needed to close each loop.
> **No human finding is claimed.**

<p align="center">
  <strong>
    <a href="#fashion-math">TRACE THE DRESS</a>
    &nbsp;&nbsp;·&nbsp;&nbsp;
    <a href="#run-the-mathematical-proof-in-30-seconds">RUN THE LOOP</a>
    &nbsp;&nbsp;·&nbsp;&nbsp;
    <a href="docs/mathematical-framework.md">READ THE MATH</a>
  </strong>
</p>

## Act I · The score makes a promise

Imagine one editorial cover.

The photograph stays. The headline stays. The words stay. Only the formal
decisions move: more margin, less density, wider whitespace, stronger hierarchy.

A conventional aesthetic model looks at the resulting covers and gives each one
a number. The numbers look neutral. They are not. They make a powerful promise:
every local comparison among those covers can be explained by the same hidden
order.

The first act builds a space where that promise can be tested.

### 01 · Begin with one design

Fix the words, imagery, template, and content identity. Let only registered
style controls move:

$$
x=R(b,\boldsymbol\theta,c),
\qquad
\boldsymbol\theta
=
(\theta_{\text{margin}},
\theta_{\text{density}},
\theta_{\text{type}},
\ldots).
$$

Here:

- $b$ is the fixed content package;
- $\boldsymbol\theta$ is the vector of controllable style coordinates;
- $c$ is the fixed presentation context;
- $R$ is the deterministic renderer.

The point is not to generate another image. The point is to create a measured
neighborhood around the same artifact.

> **Translation**
>
> Hold the idea still. Move the style.

---

### 02 · Make two style moves

Choose two compatible transformations:

$$
T_i=\text{change margin},
\qquad
T_j=\text{change whitespace}.
$$

Apply each move alone and together:

$$
x,\qquad T_ix,\qquad T_jx,\qquad T_iT_jx.
$$

The two edit orders must reach the same registered terminal state:

$$
T_iT_jx=T_jT_ix.
$$

That equality creates a real square in the experimental object—not a metaphor,
not a mood board, and not four unrelated images.

<p align="center">
  <img
    src="docs/assets/02-style-loop.svg"
    width="100%"
    alt="Four controlled editorial layouts arranged as an oriented style-transformation square"
  />
</p>

<p align="center"><sub>FIGURE 02 · Two certified style moves generate four states and one closed experimental face.</sub></p>

| Corner | Renderer state | Plain-language reading |
|---|---|---|
| $x$ | Neither transformation | The starting design |
| $T_ix$ | Style move $i$ only | Change one formal decision |
| $T_jx$ | Style move $j$ only | Change the other decision |
| $T_iT_jx$ | Both moves | Combine them without changing content |

The four states are vertices. A one-variable comparison is an edge. Their
closed boundary is a **style face**.

---

## Act II · The loop tests the promise

Four versions are not yet geometry. The geometry begins when the versions are
connected by controlled comparisons.

One person sees the edges at different moments in the study. The interface never
announces a loop. It simply asks the same precise question each time. Only later
does the analysis restore the orientation and discover whether the four answers
close.

### 03 · Put human judgment on the edges

For evaluator $e$, criterion $q$, and fixed context $c$, define the
oriented judgment on an edge $v\rightarrow w$:

$$
\boxed{
\omega_{e,q,c}(v,w)
=
\operatorname{logit}
P_e(w\succ v\mid q,c)
}
$$

Reversing an edge reverses its sign:

$$
\omega(w,v)=-\omega(v,w).
$$

This object is a discrete 1-form, or 1-cochain. The phrase sounds abstract; the
measurement is concrete.

| Formal language | What is actually stored |
|---|---|
| Vertex | One renderer-complete version of the same content |
| Oriented edge | One registered low-to-high style comparison |
| $\omega(v,w)$ | How strongly the head defeats the tail on the log-odds scale |
| Stratum $s=(e,q,c)$ | One person, one question, one context |

One click is not an individual probability. The human experiment therefore
needs repeats, side randomization, hierarchical estimation, and uncertainty
propagation before $\omega$ can be treated as measured.

> **Translation**
>
> A style edit is not labeled “good” or “bad.” It receives a direction and a
> strength for a specific person answering a specific question.

---

### 04 · Walk around the loop

Orient the face

$$
x\rightarrow T_ix\rightarrow T_iT_jx\rightarrow T_jx\rightarrow x.
$$

Now sum the four measured edge effects with their boundary signs:

$$
\boxed{
\begin{aligned}
F_{ij,e,q,c}(x)
=\;&
\omega(x,T_ix)
+\omega(T_ix,T_iT_jx)\\
&-\omega(T_jx,T_iT_jx)
-\omega(x,T_jx).
\end{aligned}
}
$$

This is the face circulation, discrete curl, or judgment 2-form:

$$
F=d\omega.
$$

If one scalar utility explains every edge,

$$
\omega(v,w)=U(w)-U(v),
$$

then the loop telescopes:

$$
\begin{aligned}
\oint_{\partial f}\omega
=\;&
[U(T_ix)-U(x)]\\
&+[U(T_iT_jx)-U(T_ix)]\\
&-[U(T_iT_jx)-U(T_jx)]\\
&-[U(T_jx)-U(x)]\\
=\;&0.
\end{aligned}
$$

The experiment therefore has two interpretable outcomes:

| Result | Mathematical reading | Human translation |
|---|---|---|
| $F\approx0$ within uncertainty | The field is locally integrable | One score can explain this style neighborhood |
| $F\neq0$ reliably | No endpoint-only scalar potential fits all four edges | The ranking throws away a structured loop |

#### The result reviewers will try to confuse

A scalar utility can be nonlinear and contain a large mixed interaction:

$$
U(\theta_i,\theta_j)
=
\alpha\theta_i+\beta\theta_j
+\gamma\theta_i\theta_j
+\eta\theta_i^2\theta_j.
$$

Its mixed finite difference may be nonzero:

$$
\Delta_i\Delta_jU\neq0,
$$

while its gradient still satisfies:

$$
d(dU)=0.
$$

So ordinary factorial interaction is **not** circulation. Judgment Geometry
tests scalar representability itself, not whether two design variables merely
interact.

It also does not claim psychological path dependence. That would require
sequentially exposing people to different edit histories. Static edge choices
measure circulation, not memory.

---

## Act III · A geometry appears

If every measured loop closes, the hidden score survives.

If a loop refuses to close beyond its uncertainty, the failure has a location:
this evaluator, this question, this content anchor, and this pair of style
directions. Instead of calling the person inconsistent, the experiment asks
which mathematical representation failed.

### 05 · Make “geometry” literal

Let $B_1$ be the vertex–edge incidence matrix and $B_2$ the edge–face
incidence matrix. A valid cell complex satisfies:

$$
\boxed{B_1B_2=0}
\qquad
\text{—the boundary of a boundary is empty.}
$$

The discrete operators are:

$$
d_0U=B_1^\top U,
\qquad
d_1\omega=B_2^\top\omega.
$$

Therefore:

$$
d_1d_0U
=
B_2^\top B_1^\top U
=0.
$$

For a noisy empirical edge field, fit the best scalar explanation:

$$
U^*
=
\arg\min_{\mathbf1^\top U=0}
\sum_{a\in E}
w_a
\left[
\widehat\omega_a-(B_1^\top U)_a
\right]^2.
$$

Then:

$$
\widehat\omega
=
\underbrace{B_1^\top U^*}_{\text{scoreable}}
+
\underbrace{r}_{\text{what the score cannot represent}}.
$$

A compact integrability diagnostic is:

$$
\rho_{\mathrm{potential}}
=
1-
\frac{\lVert r\rVert_W^2}
{\lVert\widehat\omega\rVert_W^2}.
$$

This projection is implemented without third-party dependencies.

---

### 06 · Expand one loop into a judgment 2-form matrix

With $d$ registered style directions, every direction pair contributes one
oriented face value. Arrange the $\binom d2$ values into a skew-symmetric
matrix:

$$
\boxed{
\mathbf F(x)_{ij}=F_{ij}(x),
\qquad
\mathbf F(x)_{ji}=-F_{ij}(x),
\qquad
\mathbf F(x)_{ii}=0
}
$$

<p align="center">
  <img
    src="docs/assets/03-curvature-matrix.svg"
    width="100%"
    alt="A skew-symmetric square-circulation matrix comparing pairs of visual style directions"
  />
</p>

<p align="center"><sub>FIGURE 03 · Pairwise style circulation becomes an antisymmetric local 2-form.</sub></p>

The matrix asks:

- Which pairs of style decisions make one-number ranking fail?
- Is the defect concentrated in typography, composition, contrast, or their
  crossings?
- Does the same signed structure recur across different content?
- Do different registered judgment questions produce different 2-forms?
- Does a computational model preserve the human matrix or flatten it?

Its Frobenius norm

$$
\lVert\mathbf F(x)\rVert_F
$$

summarizes local non-integrability, but the full matrix is the real object.
Collapsing the matrix immediately into one number would repeat the original
mistake.

A future transfer model can enforce antisymmetry with an exterior
factorization:

$$
\mathbf F_s(x)
\approx
\sum_{\ell=1}^{r}
a_{\ell,s}(x)\wedge b_{\ell,s}(x),
$$

$$
(a\wedge b)_{ij}
=
a_i b_j-a_j b_i.
$$

Translated: many observed loops may be mixtures of a few recurring
two-dimensional tensions in style space.

---

## Act IV · The machine faces the same test

The final act changes the question asked of a computational model.

Predicting the preferred cover is no longer enough. The model must preserve the
same local failures of scoreability that appear in human judgment. A smooth
ranking can be accurate edge by edge while deleting the structure connecting
those edges.

### 07 · Ask whether a machine has the right geometry

Two models can reach the same pairwise accuracy and still encode different
judgment structures.

<p align="center">
  <img
    src="docs/assets/04-experiment-pipeline.svg"
    width="100%"
    alt="Research pipeline from controlled renders through human choices and judgment fields to human-model geometry comparison"
  />
</p>

<p align="center"><sub>FIGURE 04 · The benchmark follows controlled renders all the way to held-out human–model geometry.</sub></p>

For the same held-out faces, compare the human and model 2-forms:

$$
\operatorname{align}_{2}
=
\operatorname{corr}
\left(
\widehat{\mathbf F}^{\,\mathrm H},
\widehat{\mathbf F}^{\,\mathrm M}
\right).
$$

The benchmark reports both levels:

| Prediction level | Metric | Failure it reveals |
|---|---|---|
| Individual edges | Log loss, Brier score, calibration, accuracy | The model predicts the wrong winner |
| Closed faces | Circulation error, sign agreement, 2-form alignment | The model predicts winners but erases the human structure |

The central computational failure case is:

$$
\boxed{
\text{high choice accuracy}
\quad+\quad
\text{low 2-form alignment}
\quad=\quad
\text{right answers, wrong geometry}
}
$$

---

### 08 · The experiment must defeat easier explanations

Nonzero empirical circulation is not automatically a discovery. It can be
manufactured by noise, aggregation, bad prompts, side bias, or invalid
transformations.

| Threat | Required defense |
|---|---|
| One binary click cannot identify a personal logit | Repeated edges and hierarchical shrinkage |
| Pooled choices can create a Condorcet cycle | Estimate within evaluator before population aggregation |
| Zero/one proportions create infinite logits | Regularized binomial estimation |
| Display order can create direction | Mirrored sides and randomized schedules |
| The two edits may not commute | Renderer-state and render-equivalence audit |
| A style move may be imperceptible | Separate perceptibility preflight |
| Many faces create false discoveries | Registered hierarchy or multiplicity correction |
| Noise alone produces nonzero $F$ | Parametric scalar-null simulation |

The scalar null is allowed to win. If reliable circulation is absent, the
correct conclusion is that the tested style neighborhood is well represented by
a score.

---

## Epilogue · The result is not a slogan

The project does not need to announce that taste is objective, irrational,
universal, or impossible to model.

It can end in three scientifically useful places:

| Ending | Evidence | Meaning |
|---|---|---|
| **The score survives** | Reliable faces satisfy $F\approx0$ | Scalar ranking is adequate in the tested neighborhood |
| **The score breaks locally** | Specific faces replicate with $F\neq0$ | Scalar representability fails for named style-direction pairs |
| **The model gets the geometry wrong** | Edge accuracy is high but 2-form alignment is low | Prediction hid a representational mismatch |

The breakthrough is not the word “curvature.” It is an experiment capable of
distinguishing these endings.

---

## What is implemented now

| Layer | Status | What it proves |
|---|---|---|
| Validated style vertices, edges, and faces | **Implemented** | Claimed squares have closed, correctly oriented boundaries |
| Renderer-controlled square compiler | **Implemented** | Two declared style coordinates generate all four corners |
| Face circulation $F=d\omega$ | **Implemented** | Exact signed loop sums are computable |
| Weighted scalar-potential projection | **Implemented** | Scoreable and residual edge energy can be separated |
| Human–model 2-form alignment | **Implemented** | Two face fields can be compared beyond accuracy |
| Integrable/non-integrable executable proof | **Implemented** | Mixed utility interaction is separated from circulation |
| Existing browser and response infrastructure | **Implemented pilot** | Isolated controlled edges can be rendered and collected |
| Face-complete browser manifest | **Not yet implemented** | Current human UI cannot claim a measured 2-form |
| Hierarchical human circulation estimator | **Specified, not implemented** | Human uncertainty claims remain future work |
| Human dataset or scientific result | **None** | This repository makes no empirical claim about people |

This geometry layer is additive. It does not replace the existing renderer,
browser study, response pipeline, evaluator-shift benchmark, or intervention
profiles. It gives those components a sharper next experiment.

---

## Run the mathematical proof in 30 seconds

    make curvature-demo

The generated report compares two fields on the same controlled square.

### Case A · nonlinear but integrable

$$
U(x,y)=1.25x-0.75y+2.40xy+0.80x^2y.
$$

The executable reference run returns:

| Quantity | Value |
|---|---:|
| Scalar-utility mixed difference | $0.1857818071$ |
| Face circulation | $0.0$ |
| Potential residual energy | $0.0$ |

The interaction is real. The circulation is still zero because the field comes
from a scalar.

### Case B · deliberately non-integrable

Perturb one oriented edge logit by $0.5$. The reference run returns:

| Quantity | Value |
|---|---:|
| Face circulation | $0.5$ |
| Potential residual energy | $0.0625$ |
| Potential residual fraction | $0.0533483986$ |

No scalar assignment to the four vertices can reproduce every perturbed edge.

The full JSON report includes the complex, every edge, face orientation,
potentials, residuals, energy checks, and deterministic configuration.

---

## The claim boundary

The project does **not** claim to have invented pairwise preference, Hodge
decomposition, annotator-specific ranking, discrete exterior calculus,
preference cycles, cubical state complexes, controlled aesthetic experiments,
or personalized style modeling.

The proposed contribution is the experimental conjunction:

> A controlled visual-style complex whose faces are produced by named,
> renderer-verified transformations; within-evaluator and criterion-specific
> judgment fields estimated from repeated choices; uncertainty-aware local
> tests of scalar representability; and held-out human–model alignment of the
> resulting judgment 2-form.

The complete collision table, prohibited claims, search procedure, and
submission wording live in
[docs/novelty-boundary.md](docs/novelty-boundary.md).

The full derivation, statistical estimand, efficient face design, translation
table, and falsifiers live in
[docs/mathematical-framework.md](docs/mathematical-framework.md).

---

## Technical reference

- **Experiment:** [original pilot](#the-original-pilot-intervention-response-geometry) · [configuration](#implemented-system-at-a-glance) · [interventions](#intervention-space) · [design](#experimental-design)
- **Run:** [quick start](#quick-start) · [architecture](#system-architecture) · [custom runs](#custom-runs)
- **Evaluate:** [benchmark](#current-single-edge-computational-benchmark) · [browser](#browser-study) · [data](#response-server-and-data-integrity) · [verification](#reproducibility-and-verification)
- **Research:** [claim boundary](#the-claim-boundary) · [workflow](#research-workflow) · [limitations](#limitations) · [extension](#extending-the-benchmark) · [citation](#citation)

## The original pilot: intervention-response geometry

> **IMPLEMENTED · SINGLE-EDGE INFRASTRUCTURE**

Most computational-aesthetics systems learn a mapping of the form

$$
f(x) \rightarrow \text{aesthetic score}.
$$

That formulation collapses the evaluator, the question, and the viewing context
into one target. Judgment Geometry changes the computational object. It asks for
the response to a registered intervention:

$$
f(x, e, q, c, k) \rightarrow
\text{change in judgment under intervention } k,
$$

where:

- $x$ is a fixed base artifact;
- $e$ is an evaluator;
- $q$ is the criterion being asked, such as `beautiful` or `timeless`;
- $c$ is the presentation context;
- $k$ is a controlled layout or context intervention.

<p align="center">
  <img
    src="docs/assets/05-strata-vs-coordinates.svg"
    width="100%"
    alt="Style transformations form the square while evaluator, criterion, and context select separate judgment fields over the same complex"
  />
</p>

<p align="center"><sub>FIGURE 05 · Coordinates move the artifact. Evaluator, criterion, and context select which judgment field is measured over the same complex.</sub></p>

> **Coordinates move artifacts. Strata select a field.** There are no arrows
> between evaluators or criteria because the experiment does not define them as
> geometric transformations.

Let a deterministic renderer produce an artifact

$$
x = R(b, \boldsymbol\theta, \boldsymbol\gamma_c),
$$

where $b$ fixes the content and template, $\boldsymbol\theta$ contains layout
parameters, and $\boldsymbol\gamma_c$ contains presentation-context parameters.
For parameter direction $v_k$, the trial compiler constructs a symmetric pair:

$$
x^-_{b,k}=R(b,\boldsymbol\theta-\delta v_k,\boldsymbol\gamma_c),
\qquad
x^+_{b,k}=R(b,\boldsymbol\theta+\delta v_k,\boldsymbol\gamma_c).
$$

Only one registered parameter differs. Near the boundary of the normalized
parameter range, the compiler reduces both sides equally instead of clipping one
side and breaking symmetry.

For evaluator $e$, criterion $q$, and context $c$, define the finite
response effect

$$
\Delta_{e,k,q,c}
=
\mathbb E_b\left[
2P_e\!\left(Y=\operatorname{high}(x^-_{b,k},x^+_{b,k})\mid q,c\right)-1
\right].
$$

The vector

$$
\mathbf r_{e,q,c}
=
(\Delta_{e,1,q,c},\ldots,\Delta_{e,K,q,c})
$$

is an **intervention-response profile**. “Geometry” refers to measurable
relations among these vectors: direction, angle, agreement, reliability, and
change under distribution shift. It does not assume that beauty is globally
differentiable, objectively cardinal, or universal.

The strongest computational question in the project is therefore:

> Can two models with similar held-out choice accuracy have different alignment
> with human responses to the same controlled edits?

That separates ordinary prediction from mechanism-sensitive evaluation.

This remains the implemented single-edge layer. The closed-face layer above
adds a literal cell complex and tests whether these local responses integrate
into a scalar potential.

### Original single-edge contribution boundary

<details>
<summary><strong>Open the narrower contribution and claim limits of the original pilot</strong></summary>

The original single-edge pilot has its own benchmark contribution:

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

</details>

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

<p align="center">
  <img
    src="docs/assets/06-intervention-atlas.svg"
    width="100%"
    alt="An atlas of eight layout style coordinates and four separately indexed context cues"
  />
</p>

<p align="center"><sub>FIGURE 06 · Eight layout directions can form style faces. Four context cues remain separate field indices unless a new experiment explicitly registers them as transformations.</sub></p>

> **Renderer-visible does not mean perceptually validated.** The software audit
> confirms that an active control changed. Human perceptibility and construct
> specificity still require separate validation.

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

For the closed-face geometry experiment, the eight layout parameters are
candidate **style directions**. Evaluator, criterion, and fixed presentation
context index the judgment field measured on those faces:

$$
\underbrace{(\theta_i,\theta_j)}_{\text{style-face coordinates}}
\qquad\text{versus}\qquad
\underbrace{(e,q,c)}_{\text{field stratum}}.
$$

The original pilot can also manipulate context cues as isolated interventions.
They do not become style-cube axes merely because they are numeric. Any future
cross-context face requires its own registered transformation and interpretation.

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

### Current single-edge factorial coverage

One assignment arm covers every registered cell once:

$$
3\text{ criteria}
\times 3\text{ contexts}
\times 12\text{ interventions}
=108\text{ logical comparisons}.
$$

Every logical comparison receives a second presentation with high and low sides
reversed. Therefore:

$$
108\times 2=216\text{ records per arm},
\qquad
216\times 6=1{,}296\text{ records total}.
$$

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

```mermaid
flowchart LR
    R["registered renders"] --> E["isolated controlled edges"]
    E --> P["current shift benchmark"]
    R --> F["certified four-edge faces"]
    F --> W["judgment 1-form · ω"]
    W --> D["face circulation · dω"]
    D --> H["human 2-form"]
    M["model edge probabilities"] --> Q["model 2-form"]
    H --> A["held-out 2-form alignment"]
    Q --> A
```

The existing data path underneath the geometry layer remains:

<details>
<summary><strong>Open the complete implemented data path</strong></summary>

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

</details>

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
make curvature-demo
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
| `make curvature-demo` | Demonstrates exact versus non-integrable edge fields on a validated style square | `results/curvature_demo.json` |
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

<details>
<summary><strong>Open alternate manifest, benchmark, and analysis commands</strong></summary>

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
the complete registered single-edge design and every logical comparison has the
requested mirrored repeats. Here “complete” means criterion × context × variable
coverage; it does not mean that the manifest contains closed style faces.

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

</details>

## Current single-edge computational benchmark

> **SYNTHETIC · NO HUMAN INFERENCE**

<p align="center">
  <img
    src="docs/assets/07-result-grammar.svg"
    width="100%"
    alt="Three synthetic result panels comparing an integrable nonlinear field, a non-integrable perturbation, and an accurate model with the wrong judgment 2-form"
  />
</p>

<p align="center"><sub>FIGURE 07 · Nonlinearity can close, a perturbed edge can create a defect, and high edge accuracy can still produce the wrong 2-form.</sub></p>

> **Current benchmark:** isolated-edge prediction and intervention profiles.  
> **Next benchmark:** face-complete circulation and held-out 2-form transfer.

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

$$
P(Y=\text{left})
=
\sigma\!\left(
\mathbf w^\top
[\phi(x_L,q,c)-\phi(x_R,q,c)]
\right).
$$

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

### Closed-face benchmark contract

The geometry layer adds result objects that cannot be recovered from the
single-edge metric table alone:

| Unit | Object | Required evaluation |
|---|---|---|
| Potential projection | $U^*$ and residual $r$ | Gradient/residual energy, calibration, null recovery |
| Face | $F=d\omega$ | Uncertainty interval, circulation error, reliable-face sign agreement |
| Field | $\mathbf F^{\mathrm H}$ versus $\mathbf F^{\mathrm M}$ | 2-form cosine/correlation, scale error, reliability ceiling |
| Transfer | Held-out content or direction pair | Face-complete generalization without linked-edge leakage |

> **Pooling can manufacture geometry.** Population logits can circulate even
> when every individual has a scalar utility. The inferential order must be
> evaluator-level estimation first, population distribution second.

These human metrics are a registered target, not an implemented human result.

## Browser study

> **LOCAL PROTOTYPE · PAIRWISE · NOT FACE-COMPLETE**

<p align="center">
  <img
    src="docs/assets/08-study-interface.svg"
    width="100%"
    alt="Browser-study sequence from consent through a matched pairwise choice and delayed mirrored repeat to a normalized oriented edge record"
  />
</p>

<p align="center"><sub>FIGURE 08 · Participants see pairs, not loops. Registered orientation and separated mirrored repeats reconstruct the edge record.</sub></p>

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

<details>
<summary><strong>Open the server validation, privacy, and deployment boundary</strong></summary>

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

</details>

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

- 51 Python unit tests;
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

<details>
<summary><strong>Open the complete repository tree</strong></summary>

```text
.
├── data/
│   └── trials.json                         frozen JSONL trial manifest
├── docs/
│   ├── assets/                              editorial README figures
│   │   ├── 00-garment-geometry.png
│   │   ├── 01-score-vs-field.svg
│   │   ├── 02-style-loop.svg
│   │   ├── 03-curvature-matrix.svg
│   │   ├── 04-experiment-pipeline.svg
│   │   ├── 05-strata-vs-coordinates.svg
│   │   ├── 06-intervention-atlas.svg
│   │   ├── 07-result-grammar.svg
│   │   └── 08-study-interface.svg
│   ├── analysis-plan.md                    statistical and benchmark analysis
│   ├── data-dictionary.md                  canonical schemas and release tiers
│   ├── ethics-and-irb.md                   review and prelaunch requirements
│   ├── mathematical-framework.md           style 1-forms and integrability test
│   ├── novelty-boundary.md                 scoped literature and claim limits
│   ├── preregistration.md                  confirmatory hypotheses and rules
│   └── protocol.md                         complete experimental protocol
├── results/
│   ├── curvature_demo.json                 exact-versus-cyclic proof report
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

</details>

Local human-response files and derived response outputs are ignored by Git.

## Research workflow

> **PRE-RECRUITMENT · NO HUMAN FINDINGS**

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

<a id="fashion-math"></a>

### Fashion example · register the stripes and bow

The [opening garment plate](#garment-geometry-hero) is a worked registration
example. Before asking whether one version is preferred to another, it separates
two visible systems that could become controlled interventions: the alternating
stripe field and the solid-black bow/train.

| Visible detail | Plain-language reading |
|---|---|
| **Stripes** | About $10$--$13$ white bands are visible, repeating roughly every $50$ source-image pixels. |
| **Bow** | The image-right loop reaches about $17\%$ of the frame width at an angle near $23^\circ$. |
| **Train** | Its visible envelope is about $2.7$ times wider at the hem than near the waist. |
| **Color balance** | Classified garment pixels are approximately $5:1$ black to white. |

> **Measurement boundary**
>
> Raw-pixel estimates use the underlying source frame ($W\approx816$ px,
> $H\approx1160$ px); the opening hero is an annotated derivative exported at
> $1054\times1492$ px. These are image-space estimates, not dressmaking
> measurements. A single photograph has no known scale, depth, lens calibration,
> or unobstructed flat pattern. Folds, pose, perspective, shadows, and occlusion
> prevent a defensible conversion to inches, centimeters, circumference, or
> fabric yardage. This plate is a registration example, not experimental
> evidence or an aesthetic score.

Use top-left image coordinates and normalize them before comparing another
render:

$$
(u,v)=\left(\frac{x}{W},\frac{y}{H}\right),
\qquad
u,v\in[0,1].
$$

The visible garment occupies an approximate image-space envelope from
$(0.36W,0.30H)$ to $(0.72W,0.95H)$. That box is only a locator; it is not a
segmentation mask and its area is not the fabric area.

#### The stripes are a sampled field

Let $\gamma_k(s)=(x_k(s),y_k(s))$ trace the centerline of visible white stripe
$k$, and let $\mathbf n_k(s)$ be its local normal. The apparent spacing between
adjacent stripes is measured normal to the bands:

$$
p_k(s)
=
\left|
\bigl(\gamma_{k+1}(s)-\gamma_k(s)\bigr)
\cdot\mathbf n_k(s)
\right|.
$$

Across the unobstructed portions of the gown, roughly $10$--$13$ white courses
can be followed. The range is intentional: the bow, train, arms, and folds hide
some courses, so the photograph does not reveal the garment's total physical
stripe count. The visible samples give

$$
\boxed{
\widetilde p
=
\operatorname{median}_{k,s}p_k(s)
\approx 50\text{ px}
\approx0.043H
}
$$

with local values of roughly $40$--$60$ px. The change in apparent pitch down
the skirt is evidence of projection and drape, not necessarily a change in the
printed repeat.

If $t_{w,k}(s)$ is the apparent thickness of white course $k$ at sample $s$, its
white duty cycle is

$$
\boxed{
D_w
=
\operatorname{median}_{k,s}\frac{t_{w,k}(s)}{p_k(s)}
\approx0.36\text{--}0.40
}
$$

so the striped textile reads as approximately $36$--$40\%$ white and
$60$--$64\%$ black before the solid-black bow and train are included. The local
stripe tangent

$$
\theta_k(s)=\operatorname{atan2}\!\left(y'_k(s),x'_k(s)\right)
$$

also makes the drape measurable: the upper bands remain close to horizontal,
while lower bands bend around folds. One global stripe angle would erase that
structure.

#### The bow is an anchored vector; the train is a flare

Treat the gathered bow center as anchor $q$ and the image-right loop tip as
$r$. Their projected displacement is approximately

$$
\mathbf b=r-q\approx(130,55)\text{ px},
$$

which gives

$$
\boxed{
\lVert\mathbf b\rVert_2
=
\sqrt{130^2+55^2}
\approx141\text{ px}
\approx0.17W,
\qquad
\angle\mathbf b
\approx\tan^{-1}\!\left(\frac{55}{130}\right)
\approx23^\circ
}
$$

below the image horizontal. The annotated image-right loop box is about
$0.16W\times0.09H$. These measurements describe projected asymmetry around the
waist anchor; they do not identify the wearer's anatomical left or right.

Approximate the long black train by a tapered envelope with top width
$w_t\approx70$ px, hem width $w_h\approx190$ px, and projected height
$h\approx650$ px. Its visible flare is

$$
\boxed{
F_{\text{train}}
=
\frac{w_h}{w_t}
\approx\frac{190}{70}
\approx2.7
}
$$

and the corresponding trapezoid proxy is

$$
A_{\text{proxy}}
=
\frac{w_t+w_h}{2}h
\approx8.5\times10^4\text{ px}^2.
$$

That area includes gaps created by the curved silhouette, so it is a geometric
envelope rather than a pixel segmentation of the fabric.

Finally, for a garment mask $M$ and disjoint accepted black/white pixel sets
$B$ and $Q$, where $B\cap Q=\varnothing$, define the shares among classified
pixels:

$$
P_{\text{black}}
=
\frac{|M\cap B|}{|M\cap B|+|M\cap Q|},
\qquad
P_{\text{white}}=1-P_{\text{black}}.
$$

A conservative visual estimate among the classified pixels of the whole visible
garment is
$P_{\text{black}}\approx0.82$--$0.87$, summarized in the annotation as roughly
$5:1$ black to white. This estimate is threshold-sensitive because satin
highlights, crystals, deep folds, and shadows create ambiguous gray pixels.

The registered quantities now suggest explicit fashion interventions: stripe
pitch, stripe duty cycle, band curvature, bow-loop reach, right-loop scale, and
train flare. A valid style face would change two of them independently while
holding the garment identity, pose, material, view, and all other registered
controls fixed.

### Extension contract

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
bundled. The opening hero is an AI-annotated derivative of a user-supplied
photograph, is not an experimental stimulus, and is excluded from the code
license; reuse requires separate rights clearance. Any future image, font, text,
or brand assets must have documented provenance and compatible research-use
rights.
