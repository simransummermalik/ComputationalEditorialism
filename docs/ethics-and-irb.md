# Ethics and IRB readiness

Version: 0.1  
Status: preparation checklist; **not an IRB determination, approval, or exemption**

The repository may be used with synthetic evaluators and supervised software
testing. Do not recruit or record research participants until the responsible
institution has made the required human-research determination.

For a U.S. institution, investigators should consult their own IRB rather than
self-declare exemption. The current [HHS decision
charts](https://www.hhs.gov/ohrp/regulations-and-policy/decision-charts-2018/index.html)
are aids, not substitutes for applying the governing regulation and institutional
policy. The [Common Rule
overview](https://www.hhs.gov/ohrp/regulations-and-policy/regulations/common-rule/index.html)
and [45 CFR 46
materials](https://www.hhs.gov/ohrp/regulations-and-policy/regulations/45-cfr-46/index.html)
are the authoritative federal starting points where applicable.

## 1. Study summary for review

Adults repeatedly choose between two procedurally rendered editorial layouts.
Pairs differ on declared visual-layout or presentation-context parameters. The
study varies the judgment prompt—implemented candidates are `beautiful`,
`luxurious`, and `timeless`—and compares response patterns across levels of
design experience.

Recorded research data may include:

- pairwise choice;
- response latency;
- optional confidence and intervention-notice fields only if they are later
  added to the approved instrument; the current browser UI does not collect
  either field;
- coarse design-training/experience bands;
- coarse device/browser information;
- random participant and session pseudonyms.

The study does not require medical data, biometrics, precise location, contact
lists, social-media data, names, dates of birth, or employer/school records.

## 2. Ethics determination required

Submit to the institution:

- full protocol and preregistration draft;
- recruitment materials and compensation plan;
- eligibility screen;
- consent form and debrief;
- every criterion prompt and practice item;
- complete stimulus/intervention inventory;
- data-flow and security diagram;
- hosting and third-party service list;
- data-retention and sharing plan;
- accessibility statement;
- investigator training documentation;
- conflict-of-interest disclosure;
- plan for protocol deviations and adverse events.

The institution decides whether the activity is non-human-subjects research,
exempt, expedited, or requires another review path. The research team must not
make that determination from the apparent low risk of the interface.

Any post-approval change to recruitment, consent, collected fields, stimuli,
hosting, or analysis that requires prior review must be submitted before use,
except where immediate action is needed to remove an apparent hazard. See the
[OHRP investigator-responsibility
guidance](https://www.hhs.gov/ohrp/regulations-and-policy/guidance/faq/investigator-responsibilities/index.html)
and local policy.

## 3. Risk assessment

The likely risks are not physical, but they are not zero.

| Risk | Mechanism | Mitigation |
|---|---|---|
| Visual/cognitive fatigue | Repeated comparisons and screen use | Pilot duration; block trials; optional breaks; stop/withdraw always available; cap session length. |
| Evaluation discomfort | Participants may interpret "expert/novice" or disagreement as judgment of ability | Neutral language; describe operational strata; no participant scores; debrief that there are no correct aesthetic answers. |
| Status/cultural discomfort | Luxury, prestige, and publication cues may imply class or cultural hierarchy | Use fictional/nondeceptive cues; disclose general framing manipulation; avoid stereotypes; community/stimulus review. |
| Privacy loss | Repeated choices can form a distinctive response profile | Random IDs; data minimization; separate contact/payment data; access control; controlled release. |
| Re-identification | Small expert communities and high-dimensional response profiles | Do not release exact employment histories; coarsen experience; assess uniqueness; use controlled access where needed. |
| Undue influence | Instructor/student, employer/employee, or high compensation relationships | Recruit outside direct authority relationships where possible; no access by supervisors/instructors; proportionate compensation; no penalty for withdrawal. |
| Technical exposure | Prototype server accepts response files and may produce server logs | Local-only development; approved hosting; TLS; strict schema validation; log minimization; security review before remote deployment. |
| Accessibility exclusion | Visual pairwise task and desktop-only layout may exclude some people | State functional requirements honestly; test keyboard use and zoom; avoid unnecessary exclusions; document resulting scope limits. |

The IRB, not this document, determines risk category.

## 4. Consent requirements

Use the institution-approved consent process before any experimental trial.
[OHRP's informed-consent
guidance](https://www.hhs.gov/ohrp/regulations-and-policy/guidance/faq/informed-consent/index.html)
describes consent as an ongoing communication process, not merely a checkbox.

The consent material must state in understandable language:

- that this is research;
- purpose and procedures;
- expected duration based on usability evidence;
- experimental nature of the visual/context manipulations;
- foreseeable fatigue, discomfort, and confidentiality risks;
- that there may be no direct personal benefit;
- what data are collected and not collected;
- whether responses may be shared, under what access level, and for how long;
- whether computational models will be evaluated or trained on the responses;
- compensation and what happens if the participant stops early;
- voluntary participation and freedom to skip/withdraw without penalty;
- withdrawal/deletion deadline and what cannot be withdrawn after
  de-identification or aggregate publication;
- study, IRB, and participant-rights contact channels;
- version/date of the approved consent.

Electronic consent must require an affirmative action and record the approved
version and time. The current web copy is draft software text until approved.
Do not use dark patterns, prechecked consent, or a start button that implies
consent without the institution's approval.

## 5. Recruitment and compensation

Recruit adults only for this pilot unless a new protocol addresses additional
protections for minors.

Recruitment copy must not:

- promise that the project will diagnose taste or expertise;
- imply that participation can improve grades, employment, or professional
  access;
- call the model capable of judging objective beauty;
- conceal the involvement of repeated aesthetic judgments;
- overstate personal or societal benefit.

If students or employees are recruited, a person with grading/supervisory power
must not know who participated or see individual responses. Offer a genuinely
equivalent alternative to course credit where required.

Compensation:

- is based on a usability-derived time estimate;
- is stated before consent;
- is not contingent on agreeing with the majority or being internally consistent;
- follows institutional rules for partial completion/withdrawal;
- uses a separate payment system and linkage file.

Recruitment source, target population, geographic scope, payment amount, and
partial-payment rule remain TBD for IRB submission.

## 6. Participant classification

The labels `design_trained` and `novice` are operational analysis strata.
Participant-facing copy should prefer "participants with/without specified
design training" over language that ranks people.

Collect the minimum data needed to apply the threshold:

- coarse years-of-paid-practice band;
- coarse years-of-formal-training band;
- optional broad practice area.

Do not collect employer, school, portfolio URL, job title, exact graduation year,
or professional reputation unless separately justified and approved.

No output tells an individual:

- whether they have good taste;
- how expert they are;
- how their choices compare with a demographic group;
- what their choices imply about income, class, culture, personality, or
  protected identity.

## 7. Stimulus ethics and provenance

The renderer should use procedural shapes/text and photography that is original,
licensed, public domain, or otherwise cleared for the study and intended release.
Maintain an asset ledger with creator, source, license, allowed uses, alterations,
and file hash.

Avoid in the pilot unless specifically reviewed:

- real luxury logos or mastheads that introduce trademark/deception issues;
- celebrity faces;
- sensitive news, political persuasion, health claims, or body comparison;
- stereotyped associations between prestige and race, gender, nationality, or
  disability;
- generated replicas of living artists' or publications' distinctive work;
- unreadable placeholder text that makes one condition obviously defective.

Use fictional publication and provenance cues where possible. If deception is
scientifically necessary, submit the exact deception and debrief plan for review;
the prototype otherwise assumes no deception.

## 8. Accessibility and functional requirements

The task is visual, but only scientifically necessary functional requirements
should constrain participation.

Before deployment:

- test complete keyboard operation;
- expose visible focus and clear selected state;
- support browser zoom without clipping the intended comparison;
- verify readable instruction contrast and type size;
- avoid time limits;
- permit breaks and skip;
- test supported desktop/laptop viewports;
- document that screen readers cannot substitute for the primary visual judgment
  rather than falsely claiming full modality accessibility;
- provide a contact path for accommodation questions.

Do not automatically exclude participants with color-vision differences. If a
color intervention is analyzed, either measure the relevant functional condition
with consent and treat it transparently, or limit the interpretation. Never infer
a diagnosis from choices.

## 9. Data flow and security

### Allowed flow

1. The client loads a frozen trial manifest.
2. It generates random safe-character participant/session IDs.
3. It records approved response fields.
4. It submits over an approved encrypted connection.
5. The server validates a strict allowlist schema and writes atomically.
6. Authorized staff move raw data to institution-approved encrypted storage.
7. A scripted pipeline produces access-controlled pseudonymous analysis tables
   or genuinely de-identified aggregates under an approved release rule.

### Prototype boundary

The included server binds to loopback by default and writes under
`data/responses/`, which is ignored by version control. It:

- does not provide TLS;
- does not authenticate investigators;
- validates schema `1.0`, adult/consent linkage, exact manifest identity,
  registered trial membership, single-arm membership, and strict field
  allowlists;
- strips additional client-supplied keys and derives cohort, assignment arm,
  interface-check scores, and renderer provenance server-side;
- overrides the default request log so the emitted line does not contain the
  client-address field;
- writes accepted response files atomically with mode `0600`;
- is not designed for untrusted internet traffic.

Therefore it may be used for local software testing but not public recruitment.
Remote deployment requires institutional hosting, HTTPS, strict field
whitelisting, access control, secrets management, rate/abuse controls, backups,
monitoring, and an incident-response plan.

### Separation and access

Use three stores:

1. **research responses:** random IDs and trial responses;
2. **contact/payment:** direct identifiers in an approved operational system;
3. **linkage:** minimal mapping, separately encrypted, access limited, and
   destroyed on the approved schedule.

Access follows least privilege. Every person with raw access is named by role in
the IRB/data-management plan. Do not email raw files, place them in personal cloud
storage, or commit them to Git.

IP address, full user-agent string, cookies, advertising identifiers, device
fingerprints, referrer URL, and precise location are not research variables and
should not be retained.

## 10. Retention, withdrawal, and sharing

The IRB submission must fill:

| Item | Approved value |
|---|---|
| Raw response retention | **TBD** |
| Linkage-file retention | **TBD** |
| Consent record retention | **TBD** |
| Withdrawal/deletion cutoff | **TBD** |
| Public release fields | **TBD** |
| Controlled-access procedure | **TBD** |
| Responsible data steward | **TBD** |

Participants must be told that deletion may become impossible after the linkage
is destroyed or results are aggregated.

Public release should default to:

- source code and synthetic benchmark data;
- trial manifests and procedural parameters;
- aggregate human results;
- licensed stimuli that permit redistribution.

Trial-level human response profiles receive a re-identification assessment and
are released only if consent and the ethics determination permit. Small expert
subgroups may require controlled access or aggregate-only release. A
de-identification label does not itself make high-dimensional profiles safe.

If the study is NIH-funded or otherwise eligible, consult institutional officials
about [Certificates of
Confidentiality](https://www.grants.nih.gov/policy-and-compliance/policy-topics/human-subjects/coc);
do not claim a Certificate unless it actually applies.

## 11. Fairness and interpretive limits

The sampling frame will not represent humanity. Recruitment language,
professional training access, cultural familiarity with editorial design,
device/display quality, and English-language prompts all affect who can
participate and what the result means.

Required reporting:

- recruitment channels and eligibility;
- participant counts by operational training stratum;
- coarse geography/language only if approved and analytically justified;
- missingness and technical failure by condition;
- device and viewport scope;
- uncertainty for small groups;
- explicit statement that the sample does not define universal taste.

Disagreement must remain visible in analysis. Majority vote is not ground truth,
and minority response profiles must not be labeled erroneous.

## 12. Downstream-use restrictions

The intended use is research on human judgment measurement and model robustness.
The dataset and models are not validated for:

- hiring, admissions, grading, or professional certification;
- ranking a person's taste or cultural sophistication;
- inferring income, class, race, ethnicity, nationality, gender, disability,
  personality, or political beliefs;
- personalized persuasion or status-based price discrimination;
- replacing designers, critics, juries, curators, or accessibility review;
- declaring artifacts objectively beautiful, luxurious, or timeless;
- generating psychological profiles for surveillance.

Publish these restrictions in the data statement and model card. They do not make
misuse impossible, so release level must also reflect realistic misuse risk.

## 13. Incident and adverse-event plan

Before collection, assign:

- principal investigator;
- data steward;
- technical incident contact;
- IRB reporting contact;
- response-time targets.

Pause collection and preserve logs if:

- consent fails;
- direct identifiers enter response data;
- a manifest/renderer mismatch occurs;
- unauthorized access or disclosure is suspected;
- participants encounter unreviewed disturbing content;
- compensation or withdrawal controls fail.

Notify the institution according to its policy. Do not silently patch the live
study and continue. Record affected sessions, containment, notification,
correction, and the prospective analysis decision.

## 14. Pre-launch sign-off

Human collection remains blocked until every item is checked:

- [ ] institutional human-research determination received;
- [ ] investigator training complete;
- [ ] approved consent, recruitment, debrief, and compensation text installed;
- [ ] only adults recruited under this protocol;
- [ ] stimulus rights/provenance ledger complete;
- [ ] intervention perceptibility and specificity preflight complete;
- [ ] accessibility and supported-device test complete;
- [ ] sample-size simulation and preregistration frozen;
- [ ] manifest/code/font hashes archived;
- [ ] secure institutional hosting reviewed;
- [ ] strict input schema and log minimization implemented;
- [ ] payment/contact data separated;
- [ ] retention, withdrawal, and release terms filled;
- [ ] backup, breach, and incident plan tested;
- [ ] investigator dry run completed with synthetic/usability-only records;
- [ ] public-facing claims reviewed against
  [novelty-boundary.md](novelty-boundary.md).
