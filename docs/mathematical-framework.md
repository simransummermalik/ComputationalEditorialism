# Mathematical framework

## Does taste admit a potential?

**Status:** formal research specification and executable synthetic testbed. No
human result is claimed.

The project asks one precise question:

> Can a person's style judgments be represented by assigning every artifact a
> single number, or do the judgments contain reliable local cycles that no
> scalar score can reproduce?

The public version is **Can taste actually be scored?** The mathematical version
is **Is the measured judgment field integrable?**

This is narrower than explaining beauty and stronger than predicting which of
two images wins. A model can predict many pairwise choices correctly while
representing the wrong cycle structure. Judgment Geometry is designed to expose
that difference.

## 1. The experimental object

Let a deterministic renderer map content \(b\), style controls
\(\boldsymbol\theta\in[0,1]^d\), and a fixed presentation context \(c\)
to an artifact:

\[
x=R(b,\boldsymbol\theta,c).
\]

For a registered style direction \(i\), let \(T_i\) change exactly that
renderer control by a declared amount. For two jointly realizable directions
\(i\) and \(j\), the trial compiler constructs four render states:

\[
x,\qquad T_i x,\qquad T_jx,\qquad T_iT_jx.
\]

The renderer must verify that the two edit orders have the same declared final
state:

\[
T_iT_jx=T_jT_ix.
\]

These four vertices and four oriented boundary edges form a **style face**. A
collection of compatible vertices, edges, and faces is a cubical cell complex.
Calling it a complex requires the complete boundary of every claimed face. A
collection of disconnected low/high pairs is only an intervention graph.

Commutation here is an engineering statement about renderer state. It is not a
claim that human perception is order-independent.

## 2. Judgment as an oriented edge field

Fix a stratum

\[
s=(e,q,c),
\]

where \(e\) is an evaluator, \(q\) is the judgment criterion, and \(c\) is the
presentation context. Evaluator, criterion, and context index fields on the same
artifact complex; they are not automatically geometric axes.

For an oriented comparison from vertex \(v\) to vertex \(w\), define

\[
\omega_s(v,w)
=
\operatorname{logit}P_s(w\succ v),
\qquad
\omega_s(w,v)=-\omega_s(v,w).
\]

The object \(\omega_s\) is a discrete 1-cochain, or more plainly an
**oriented judgment field**. Its sign records direction and its magnitude
records choice strength on the log-odds scale.

One binary response does not identify an individual edge logit. Estimation
therefore requires planned repeats, hierarchical partial pooling, or both.
Raw proportions of zero or one must not be converted to infinite logits.

## 3. The scalar-score null hypothesis

The usual aesthetic-scoring assumption says that a scalar potential
\(U_s:V\rightarrow\mathbb R\) exists such that

\[
\omega_s(v,w)=U_s(w)-U_s(v).
\]

Under this hypothesis, all comparison log-odds come from endpoint scores. The
zero of \(U_s\) is arbitrary: adding one constant to every vertex changes
nothing observable.

Orient a style face as

\[
x\rightarrow T_ix\rightarrow T_iT_jx
\rightarrow T_jx\rightarrow x.
\]

Its circulation is

\[
\begin{aligned}
F_{ij,s}(x)
=\;&\omega_s(x,T_ix)
+\omega_s(T_ix,T_iT_jx)\\
&-\omega_s(T_jx,T_iT_jx)
-\omega_s(x,T_jx).
\end{aligned}
\]

Every scalar potential telescopes around the boundary, so

\[
\omega_s=dU_s\quad\Longrightarrow\quad F_{ij,s}(x)=0.
\]

A reliable nonzero \(F\) is therefore a **local integrability defect**: on that
controlled face, no endpoint-only scalar Bradley–Terry utility can reproduce all
four edge probabilities simultaneously.

The first public translation is simple:

> If every design really has one hidden taste score, walking around a closed
> loop of style changes must bring the judgment effect back to zero.

## 4. Incidence-matrix form

Let \(B_1\in\mathbb R^{|V|\times|E|}\) be the vertex–edge incidence matrix. Each
edge column contains (-1) at its tail and (+1) at its head. Let
\(B_2\in\mathbb R^{|E|\times|F|}\) be the edge–face incidence matrix,
whose signs encode each oriented face boundary. A valid complex satisfies

\[
B_1B_2=0:
\]

the boundary of a boundary is empty.

The discrete gradient and face circulation are

\[
d_0U=B_1^\top U,
\qquad
d_1\omega=B_2^\top\omega.
\]

Consequently,

\[
d_1d_0U=B_2^\top B_1^\top U=0.
\]

The vector \(F=d_1\omega\) is the **judgment 2-form**. Each coordinate localizes
the failure of scalar representability to one named pair of style directions at
one anchor.

## 5. Projection onto the best scalar explanation

Even noisy measurements will not circulate to exactly zero. Fit the best
weighted scalar potential under a fixed gauge:

\[
U_s^*
=
\arg\min_{\mathbf 1^\top U=0}
\sum_{a\in E}w_a
\left(\widehat\omega_{s,a}-(B_1^\top U)_a\right)^2.
\]

Then decompose the estimated field into

\[
\widehat\omega_s
=
\underbrace{B_1^\top U_s^*}_{\text{scoreable component}}
+
\underbrace{r_s}_{\text{non-integrable residual}}.
\]

Useful descriptive quantities include

\[
\rho_{\mathrm{potential}}
=
1-
\frac{\lVert r_s\rVert_W^2}
{\lVert\widehat\omega_s\rVert_W^2}
\]

and the face vector

\[
\widehat F_s=B_2^\top\widehat\omega_s.
\]

The full combinatorial Hodge decomposition can further separate gradient,
coexact, and harmonic components. That mathematics is established prior work,
not this project's invention. On a completely filled rectangular cube complex,
the first cohomology is trivial and there is no substantive harmonic
1-component. On a partially observed complex, an apparent harmonic component
may be a hole created by sampling. The primary study therefore focuses on
registered face circulation, not claims about a mystical topology of taste.

### From one face to a local curvature matrix

With \(d\) registered style directions at the same anchor, arrange the
\(\binom d2\) oriented face values into a skew-symmetric matrix:

\[
\mathbf F_s(x)_{ij}=F_{ij,s}(x),
\qquad
\mathbf F_s(x)_{ji}=-F_{ij,s}(x),
\qquad
\mathbf F_s(x)_{ii}=0.
\]

This is the coordinate representation of the local judgment 2-form. It enables
questions that a list of cycles cannot answer:

- Which pairs of style directions carry the strongest integrability defects?
- Is circulation diffuse across style space or concentrated in a few planes?
- Does the same local 2-form recur across content anchors?
- Do two criteria rotate judgment in different style planes?
- Does a model preserve the human matrix while matching individual edges?

The Frobenius norm

\[
\lVert\mathbf F_s(x)\rVert_F
\]

is a local scalar summary of non-integrability, but the full matrix remains the
primary object. Collapsing it too early would repeat the mistake of replacing a
judgment field with one aesthetic score.

A structured transfer model can use an exterior low-rank factorization:

\[
\mathbf F_s(x)
\approx
\sum_{\ell=1}^{r}
a_{\ell,s}(x)\wedge b_{\ell,s}(x),
\]

where

\[
(a\wedge b)_{ij}=a_i b_j-a_j b_i.
\]

The wedge form enforces antisymmetry by construction. In plain language, it asks
whether a person's many observed loops are mixtures of a few recurring
two-dimensional style tensions. This is a proposed modeling direction, not an
implemented human result and not a claim that exterior algebra itself is new.

### Face-complete without an exponential cube

The experiment does not need all \(2^d\) vertices of a full \(d\)-cube. Around a
base render \(x\), keep:

- one base vertex;
- \(d\) single-transform vertices \(T_i x\);
- \(\binom d2\) double-transform vertices \(T_iT_jx\).

This radius-two complex has

\[
1+d+\binom d2
\]

vertices and

\[
d+2\binom d2=d^2
\]

unique oriented edges before repeats, while completing every base-incident
style face. For \(d=6\), that is 22 vertices, 36 unique edges, and 15 measured
faces rather than 64 vertices in a full cube. Shared edges induce statistical
dependence and must remain shared in estimation and data splitting.

## 6. What nonzero circulation means—and does not mean

A reliable nonzero face value means:

- the four edge probabilities are incompatible with one scalar endpoint score
  for the specified evaluator, criterion, and context;
- the failure is localized to a known pair of controlled style directions;
- a model that forces a scalar ranking will erase that part of the response
  structure.

It does **not** by itself mean:

- that the evaluator is irrational;
- that beauty is objective or mathematically solved;
- that the two renderer variables have an ordinary statistical interaction;
- that the person psychologically experienced a sequence or path;
- that judgment lives on a smooth Riemannian manifold;
- that the result generalizes outside the tested content, criteria, and context.

The interaction distinction is crucial. A scalar utility can contain an
arbitrarily strong \(i\times j\) interaction and still telescope exactly around
every closed face. Circulation tests scalar representability, not generic
non-additivity.

Likewise, **path dependence** requires an experiment that changes edit order or
sequential exposure. Presenting four independent pairwise choices only
estimates a closed circulation. It does not establish memory or psychological
transport.

## 7. Why pooling can fabricate a cycle

Suppose every evaluator has an internally consistent scalar utility, but their
rankings differ. Pooling their binary choices and then taking logits can create
a population-level cycle through preference aggregation and nonlinear mixing.
That pooled cycle is not evidence that any individual is non-integrable.

The analysis order is therefore:

1. estimate evaluator-level fields with hierarchical shrinkage;
2. estimate the distribution of evaluator-level face values;
3. separately quantify aggregation-induced circulation;
4. compare cohorts only after within-person reliability is established.

Evaluator identity is part of the mathematical unit, not disposable annotation
metadata.

## 8. Statistical estimand and test

For repeated response \(r\) on oriented edge \(a=(v,w)\), let

\[
Y_{s,a,r}\sim\operatorname{Bernoulli}(\sigma(\omega_{s,a})),
\]

where \(Y=1\) means the head vertex was selected and \(\sigma\) is the
logistic function. Display side is randomized and then normalized back to the
registered edge orientation.

Two models define the primary comparison:

**Constrained scalar model**

\[
H_0:\quad\omega_s=B_1^\top U_s.
\]

**Edge-field model**

\[
H_1:\quad\omega_s=B_1^\top U_s+r_s,
\]

with structured shrinkage on \(r_s\) or directly on
\(F_s=B_2^\top\omega_s\).

The confirmatory analysis must freeze one uncertainty procedure before data
collection. Defensible options include a hierarchical Bayesian posterior for
each \(F\), or a parametric-bootstrap comparison of the constrained and
unconstrained binomial models. Face-level claims require multiplicity control
and a preregistered minimum effect size, not only a nonzero point estimate.

Noise calibration is mandatory:

1. fit the scalar null;
2. simulate repeated datasets with the exact trial graph and response counts;
3. re-estimate every face circulation;
4. compare observed values with the null distribution;
5. verify recovery on synthetic fields with known nonzero circulation.

## 9. Minimum viable human experiment

The existing single-intervention pilot is infrastructure, not the decisive
experiment. The decisive design must sample complete faces.

### Style directions

Start with renderer controls whose effects are visually registered and can be
combined without changing content:

- whitespace;
- density;
- typographic scale;
- hierarchy;
- image–text ratio;
- contrast.

Six directions define 15 unordered direction pairs. A first powered study may
sample a balanced subset rather than pretending to cover all pairs.

### One experimental face

For anchor \(x\) and directions \(i,j\):

1. render all four vertices;
2. hash the renderer state and verify the shared combined endpoint;
3. create all four oriented boundary comparisons;
4. mirror screen side independently;
5. separate a face's four edges in trial order;
6. repeat edges in a later block;
7. keep criterion and presentation context fixed within the face;
8. add optional diagonals only as diagnostics, not as substitutes for edges.

The same face design repeats across content anchors. That makes it possible to
ask whether a direction-pair circulation transfers beyond one magazine layout.

### Registered splits

- **Content transfer:** hold out every render derived from selected content
  packages.
- **Face transfer:** hold out selected pairs of style directions.
- **Evaluator transfer:** hold out people, then allow a prespecified number of
  support judgments for adaptation.
- **Criterion transfer:** hold out one question only if the criterion scales are
  explicitly modeled rather than silently equated.
- **Context transfer:** test the same artifact complex under a separately
  validated framing manipulation.

All four edges of a face and every repeat stay in the same split.

## 10. The model benchmark

Pairwise accuracy is necessary but not sufficient. Evaluate each model on:

1. held-out log loss and Brier score;
2. edge calibration;
3. scalar-potential residual energy;
4. face-circulation error;
5. sign agreement on reliable faces;
6. human–model 2-form alignment;
7. transfer of 2-form structure to held-out content and direction pairs.

For human face vector \(F^{\mathrm H}\) and model face vector
\(F^{\mathrm M}\), report a reliability-aware alignment such as

\[
\operatorname{corr}
\left(
\widehat F^{\mathrm H},
\widehat F^{\mathrm M}
\right),
\]

along with calibration and uncertainty. A model may have high edge accuracy but
near-zero 2-form alignment because it has learned a smooth scalar ranking that
removes the human cycle structure. That is the benchmark's central failure
case: **right answers, wrong geometry**.

## 11. Translation layer

| Formal term | What it means in the study | Public translation |
|---|---|---|
| Vertex | One rendered version of fixed content | One version of the same design |
| Edge | One controlled comparison | One style move |
| Style face | Four versions made by two compatible moves | A closed style loop |
| Judgment 1-form | Oriented choice log-odds on every edge | Which way taste moves, and how strongly |
| Scalar potential | One number per artifact explaining all edges | A universal score for that person and question |
| Circulation | Signed sum around a face | Whether the loop cancels |
| Judgment 2-form | Circulation indexed by controlled faces | Where one-number taste breaks |
| Integrability | Existence of a consistent scalar potential | Whether taste can be scored |
| Gauge | Arbitrary additive zero of the potential | The score's zero point does not matter |
| Potential residual | Edge structure the best score cannot fit | What the ranking throws away |
| 2-form alignment | Agreement between human and model face vectors | Whether the model gets the shape, not just the winner |

## 12. Falsifiers

The central idea becomes less useful if any of the following occurs:

- evaluator-level face circulation is indistinguishable from the registered
  scalar-noise null;
- nonzero faces do not replicate within evaluator;
- face signs fail to transfer across content anchors;
- render-state audits show that claimed directions do not commute;
- choices change only because one edge is imperceptible or one screen side is
  favored;
- the edge-field model does not improve held-out likelihood or geometry over a
  scalar model;
- human–model 2-form alignment is no more reliable than ordinary choice metrics.

A zero result is scientifically interpretable: within the tested region, style
judgment was well approximated by a scalar potential. The project is a test of
scoreability, not a commitment to finding cycles.

## 13. Contribution boundary

The following are established ideas and must be cited rather than claimed:

- pairwise ranking as an edge flow;
- Hodge decomposition into gradient and cyclic components;
- annotator-specific HodgeRank;
- Condorcet cycles and context-dependent preference;
- pairwise aesthetic assessment and personalization;
- cell-complex incidence operators;
- controlled interventions in empirical aesthetics.

The proposed contribution is their experimentally specific conjunction:

> A controlled visual-style complex whose faces are generated by named,
> renderer-verified transformations; evaluator–criterion–context-indexed edge
> fields estimated from repeated choices; uncertainty-aware local tests of
> scalar integrability; and human–model 2-form transfer on held-out faces and
> content.

This is a scoped, falsifiable claim. “Nobody has ever thought of this” is not a
research claim and cannot be established. See
[novelty-boundary.md](novelty-boundary.md) for the literature audit and wording
rules.

## 14. Paper framing

Technical title:

> **Testing Scalar Representability of Human Style Judgment on Controlled
> Transformation Complexes**

Public title:

> **Can Taste Be Reduced to a Number?**

One-sentence research description:

> I study when human judgments of style can be reduced to a score—and what
> computational models erase when they cannot.

The language can become editorial without weakening the research:

> Computer science knows how to rank images. This experiment measures what the
> ranking leaves out.

The visual is one closed square, followed by a matrix of style-direction pairs.
The evidence is a preregistered estimator, uncertainty interval, and held-out
test.
