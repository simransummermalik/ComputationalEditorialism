# Data dictionary

Version: 0.1  
Canonical exchange format: UTF-8 JSON Lines, one trial record per line  
Schema version: `1.0`

This dictionary covers the benchmark record and the local study server's batch
payload. The benchmark record is a canonical, joinable format. The current
balance report nevertheless marks the generated design `analysis_ready: false`;
schema validity and cell coverage do not establish statistical power or
collection readiness. A server batch is an ingestion format and must be joined
to the immutable trial manifest before use.

## Conventions

- Field names use `snake_case`.
- IDs are opaque strings. Analysis must not parse experimental conditions from an
  ID.
- All continuous renderer parameters are numeric values in \([0,1]\).
- Time durations are integer milliseconds.
- Wall-clock times use ISO 8601 UTC.
- Missing optional fields are omitted. JSON `null` is not interchangeable with
  zero, `false`, or an empty string.
- Raw files are immutable. Corrections create a derived file and an audit entry.
- Human identifiers are pseudonyms, not anonymity guarantees.

## Current generated manifest

The checked-in manifest contains six assignment arms. Each arm contains 108
logical comparisons and a side-mirrored repeat of every comparison:

| Unit | Count |
|---|---:|
| Assignment arms | 6 |
| Criterion × context × variable cells per arm | 108 |
| Logical comparisons per arm | 108 |
| Records per logical comparison | 2 |
| Records per arm | 216 |
| Total records | 1,296 |

Every arm covers all 108 registered cells. Across arms, the current minimum is
four distinct anchors for any one cell. These are manifest-coverage facts, not a
power analysis, timing result, or authorization to collect human data.

## Canonical trial record

```json
{
  "schema_version": "1.0",
  "trial": {
    "trial_id": "trial:000001",
    "anchor_id": "anchor:0012",
    "left_layout": {},
    "right_layout": {},
    "left_context": {},
    "right_context": {},
    "intervention": {},
    "assignment_arm": "arm:000",
    "evaluator_id": "unassigned",
    "criterion": "beautiful",
    "session": 1,
    "repetition": 0,
    "seed": 20260731
  },
  "observation": {
    "choice_left": true,
    "choice_probability": 0.81,
    "noticed": true,
    "confidence": 0.7,
    "response_ms": 2418
  }
}
```

`observation` is optional so the same record type can represent an assigned but
unanswered trial. The example shows the canonical Python `Observation` shape;
the current browser batch does not collect `noticed` or `confidence`.

### Top level

| Field | Type | Required | Definition |
|---|---|---:|---|
| `schema_version` | string | yes | Record-schema version, currently `1.0`. |
| `trial` | object | yes | Assignment, stimuli, and experimental condition. |
| `observation` | object | no | Human, synthetic, or model response. Provenance must identify which in the surrounding file/manifest. |

## `trial`

| Field | Type | Required | Constraint and meaning |
|---|---|---:|---|
| `trial_id` | string | yes | Unique assignment-instance ID. Mirrored or repeated displays require distinct trial IDs. |
| `anchor_id` | string | yes | Matched-pair/base-content unit. All derivatives of an anchor stay in one artifact split. |
| `left_layout` | layout object | yes | Fully specified left-hand rendered layout. |
| `right_layout` | layout object | yes | Fully specified right-hand rendered layout. |
| `left_context` | context object | yes | Presentation framing for the left layout. |
| `right_context` | context object | yes | Presentation framing for the right layout. |
| `intervention` | intervention object | yes | Declared comparison and canonical direction. |
| `assignment_arm` | string | yes | Participant-assignment arm (`arm:000` through `arm:005` in the current manifest). This is a design factor, not a person. |
| `evaluator_id` | string | yes | `unassigned` in the response-free UI manifest. The authorized human-response join replaces it with that observation's random session pseudonym. Synthetic observation manifests use an explicit synthetic-evaluator namespace. |
| `criterion` | enum string | yes | `beautiful`, `luxurious`, or `timeless` in the implemented pilot. |
| `session` | integer | yes | Nonnegative within-evaluator session index. The current one-session UI manifest uses `0` for both the initial presentation and its planned repeat; `repetition` distinguishes them. It is not a timestamp. |
| `repetition` | integer | yes | `0` for the first presentation; positive integer for planned repeats. |
| `seed` | integer | yes | Seed used for deterministic assignment/side randomization. |

For joined human observations, participant identity is represented only by the
random `session_id` pseudonym in the response batch; the analyzer assigns that
value to the joined observation's `evaluator_id` while preserving
`assignment_arm`. Neither identifier may contain a name, email address, student
ID, employee ID, phone number, IP address, or stable identifier copied from a
recruitment platform.

## Layout object

Every layout object contains its metadata and complete renderer parameter vector.

| Field | Type | Required | Constraint and meaning |
|---|---|---:|---|
| `layout_id` | string | yes | Unique rendered-layout specification ID. Identical specs should have identical IDs. |
| `content_id` | string | yes | Content package shared across layout variants. Used for strict artifact grouping. |
| `template` | string | yes | Renderer template ID/version. |
| `domain` | string | yes | Implemented value is `editorial`; future domains require new validation. |
| `margin` | number | yes | Normalized outer-margin parameter, \([0,1]\). |
| `alignment` | number | yes | Normalized alignment parameter, \([0,1]\); endpoints must be described in the stimulus registry. |
| `type_scale` | number | yes | Normalized typographic scale/contrast parameter, \([0,1]\). |
| `whitespace` | number | yes | Normalized intended whitespace parameter, \([0,1]\). Not a direct pixel-area measurement unless separately computed. |
| `density` | number | yes | Normalized intended visual-density parameter, \([0,1]\). |
| `hierarchy` | number | yes | Normalized typographic/spatial hierarchy parameter, \([0,1]\). |
| `image_text_ratio` | number | yes | Normalized image-to-text allocation parameter, \([0,1]\). |
| `contrast` | number | yes | Normalized visual contrast parameter, \([0,1]\). Not display-calibrated luminance contrast. |

Parameters are renderer controls, not psychological measurements. For example,
`whitespace = 0.8` means the renderer used a high setting; it does not establish
that a participant perceived 80% whitespace.

## Context object

| Field | Type | Required | Constraint and meaning |
|---|---|---:|---|
| `context_id` | string | yes | Context specification ID. |
| `publication` | string | yes | Fictional or licensed publication label. Do not infer prestige from this text during analysis. |
| `masthead_prestige` | number | yes | Normalized manipulated masthead-status signal, \([0,1]\). |
| `provenance_prestige` | number | yes | Normalized manipulated provenance/status signal, \([0,1]\). |
| `price_signal` | number | yes | Normalized manipulated price cue, \([0,1]\); not an actual price. |
| `presentation_polish` | number | yes | Normalized renderer polish/framing setting, \([0,1]\). |

The implemented context labels are:

- `neutral`;
- `editorial`;
- `luxury`.

The label may be stored in `context_id` or in a split/condition manifest,
depending on the generator version. Analyses must use the registered manifest
mapping rather than substring matching.

If left and right contexts differ, the declared intervention must classify the
trial as a context or compound intervention. A structural trial should ordinarily
hold context objects equal.

## Intervention object

| Field | Type | Required | Constraint and meaning |
|---|---|---:|---|
| `intervention_id` | string | yes | Stable opaque ID; the implementation uses an `iv:` prefix plus a deterministic hash of the logical comparison. Do not parse conditions from it. |
| `family` | enum string | yes | `structural`, `surface`, or `context`. |
| `variable` | string | yes | Exactly one registered layout/context parameter for an isolated intervention. |
| `magnitude` | number | yes | Implemented half-span from the anchor to each symmetric level; positive and at most 0.5. |
| `anchor_value` | number | yes | Parameter value at the comparison anchor. |
| `low_value` | number | yes | Lower symmetric intervention value, in \([0,1]\). |
| `high_value` | number | yes | Higher symmetric intervention value, in \([0,1]\) and strictly above `low_value`. |
| `positive_on_left` | boolean | yes | `true` when `high_value` is displayed on the left; otherwise the high value is on the right. |

For an isolated intervention:

- the stimulus value on each side must equal `high_value` or `low_value` according
  to `positive_on_left`;
- all nonintervened layout and context parameters must match;
- `magnitude = (high_value - low_value) / 2` in the implemented symmetric
  generator;
- `low_value < high_value` and the anchor lies between them.

Compound interventions need a schema extension listing every changed variable;
they must not be encoded deceptively as a one-variable intervention.

## `observation`

| Field | Type | Required | Constraint and meaning |
|---|---|---:|---|
| `choice_left` | boolean | yes if `observation` exists | `true` if left selected and `false` if right selected. The canonical `Observation` class is currently binary. |
| `choice_probability` | number | no | Predicted probability of choosing left, \([0,1]\). Primarily for synthetic/model observations; a deterministic human choice is not automatically a calibrated probability. |
| `noticed` | boolean | yes in canonical `Observation`; optional in a server response | Explicit notice/perceptibility response when an approved instrument collects one. The current browser UI does not. It is never inferred from preference. |
| `confidence` | number | yes in canonical `Observation`; optional in a server response | Explicit participant or model confidence normalized to \([0,1]\). The current browser UI does not collect it. |
| `response_ms` | integer | yes if `observation` exists | Client-measured time from stable trial display to response; strictly positive. |

Human, synthetic, and model observations must not be mixed without provenance.
Recommended file-level metadata:

| Field | Values |
|---|---|
| `observation_source` | `human`, `synthetic`, `model` |
| `source_version` | protocol/simulator/model version |
| `created_at` | ISO 8601 UTC |
| `manifest_sha256` | SHA-256 of the exact raw trial-manifest bytes |

## Local study-server batch payload

The local server accepts a batch:

```json
{
  "schema_version": "1.0",
  "session_id": "session_R4nd0mToken",
  "cohort": "novice",
  "paid_experience": "under_one",
  "formal_experience": "under_two",
  "eligibility_adult": true,
  "consent_version": "approved-consent-v1",
  "consented_at": "2026-07-31T12:00:00Z",
  "manifest_sha256": "64-lowercase-hex-characters",
  "responses": [
    {
      "trial_id": "trial:000001",
      "choice": "left",
      "response_ms": 2418,
      "sequence": 0
    }
  ],
  "quality_checks": [
    {
      "check_id": "attention-01",
      "choice": "right",
      "response_ms": 1100,
      "sequence": 36
    }
  ]
}
```

The POST is accepted only when:

- `schema_version` is exactly `"1.0"`;
- `eligibility_adult` is exactly `true`;
- `consent_version` and `consented_at` are present;
- `manifest_sha256` exactly matches the SHA-256 of the server's raw
  `data/trials.json` bytes;
- the session pseudonym, cohort, response fields, and quality-check fields pass
  their strict allowlists; and
- `paid_experience` and `formal_experience` use the registered coarse bands,
  from which the server rederives `cohort`; and
- every `choice` is a string from the permitted set.

The response envelope permits only `"left"`, `"right"`, `"tie"`, and `"skip"`.
Numeric, boolean, and null choice encodings are rejected. The current forced-choice
interface emits `"left"` or `"right"`.

Quality checks are distinct from aesthetic responses. The client submits only
the registered check ID, participant choice, and allowed timing/sequence fields.
The server owns the answer key and recomputes `expected_choice` and `passed`;
client-supplied scores are not trusted.

The strict normalizer strips unapproved top-level and nested keys rather than
preserving them. It retains only the two registered coarse experience bands
needed to audit and rederive cohort; it does not retain the app's device,
vision, viewport, or other local metadata. It stores the safe session pseudonym,
server-derived cohort, allowed responses, server-scored quality checks, adult
eligibility, consent version/time, manifest hash, allowed study
timestamps/version, assignment arm derived from the manifest, and receipt time.

The server adds or returns:

| Field | Type | Definition |
|---|---|---|
| `received_at` | ISO 8601 UTC string | Server receipt time; not participant response time. |
| `session_id` | string | Normalized safe-character session pseudonym, 8–128 characters. |
| `receipt` | string | Returned to the client after a successful atomic write; not a participant identifier. |
| `renderer_bundle_sha256` | string | Server-derived hash of the exact renderer contract, session logic, app, and stylesheet sources served for the pilot. |

The server's `tie` and `skip` values do not map to the current binary canonical
`Observation` class. They remain in the ingestion record until a frozen analysis
branch either uses a registered tie model, omits skip, or deploys a schema
extension. They must not be coerced to `choice_left`.

Therefore:

- client code must send only approved fields;
- response files must be access controlled;
- an internet-facing deployment requires strict schema whitelisting, transport
  security, authentication/abuse controls, and institutional review;
- IP addresses and HTTP logs are not part of the research dataset.

## Participant/session table

The participant app holds the following coarse metadata in its local export.
Only the two experience bands are accepted into the local server's persisted
response envelope; they are required to audit the server-derived cohort. The
device, vision, and viewport bands remain local-only.

| Field | Type | Required | Definition |
|---|---|---:|---|
| `session_id` | string | yes | Random per-session pseudonym. |
| `eligibility_adult` | boolean | yes for humans | Self-confirmed age 18+. Do not store date of birth. |
| `consent_version` | string | yes for humans | Approved consent-document version. |
| `consented_at` | ISO 8601 UTC | yes for humans | Consent time. |
| `paid_experience` | enum | yes for H1 | `none`, `under_one`, `one_plus`, or `prefer_not`; not an exact employer history. Persisted by the server. |
| `formal_experience` | enum | yes for H1 | `none`, `under_two`, `two_plus`, or `prefer_not`. Persisted by the server. |
| `cohort` | enum | derived | Server-derived `design_trained`, `novice`, or `unspecified`. |
| `device_class` | enum | yes | `desktop` or `laptop` for supported pilot. |
| `vision_category` | enum | yes | Coarse self-reported normal, corrected, color-vision-difference, or prefer-not-to-say category; never inferred from choices. |
| `viewport_band` | enum | yes | Prespecified coarse viewport range, not a full device fingerprint. |

Do not collect direct identifiers in this table. Payment/contact records live in
an institution-approved system with a short-lived linkage file held by authorized
staff, never in the repository. The server derives `cohort` from the two
allowlisted bands rather than trusting the client-supplied label, and strips the
remaining local metadata.

## Split manifest

Split membership is a derived sidecar, one row per evaluation assignment:

| Field | Type | Definition |
|---|---|---|
| `trial_id` | string | Joins to trial record. |
| `split_type` | enum | `iid`, `artifact`, `intervention`, `evaluator`, `context`, `criterion`, or `compound`. |
| `partition` | enum | `train`, `validation`, `test`, or `support`. |
| `split_seed` | integer | Deterministic split seed. |
| `held_out_axes` | array of strings | Empty for IID; explicit axes for shift tests. |
| `group_keys` | object | Actual grouping keys, such as `content_id`, `assignment_arm`, and—after an authorized human-data join—the participant `evaluator_id`/`session_id` pseudonym. |
| `split_version` | string | Version of splitting algorithm/configuration. |

The benchmark may serialize each split as a separate file rather than add these
fields to every canonical row. Either representation must be losslessly
reconstructable from the archived split manifest.

## Derived analysis table

The long-form analysis table contains one row per trial response. Required
derived fields:

| Field | Type | Derivation |
|---|---|---|
| `selected_layout_id` | string | Left/right layout ID selected. |
| `selected_intervention_value` | number | Left/right declared value selected. |
| `selected_high` | boolean | Selected value is greater than the paired value. |
| `high_on_left` | boolean | Copy of `intervention.positive_on_left`. |
| `trial_position` | integer | Presentation position within session, starting at 1. |
| `trial_position_scaled` | number | Frozen centering/scaling rule within session. |
| `is_repeat` | boolean | `repetition > 0`. |
| `repeat_root_trial_id` | string | Original comparison ID from repeat registry. |
| `valid_trial` | boolean | Passes renderer/schema checks. |
| `included_primary` | boolean | Passes frozen primary-analysis rules. |
| `exclusion_codes` | array of strings | Zero or more registered reason codes. |
| `training_stratum` | enum | Joined from participant table. |
| `context_label` | enum | Joined from registered context mapping. |

Derived tables never overwrite the raw observations.

## Exclusion ledger

Every exclusion decision is recorded:

| Field | Definition |
|---|---|
| `record_id` | Trial or session ID affected. |
| `level` | `trial` or `session`. |
| `rule_id` | Stable preregistered exclusion-rule code. |
| `decision` | `exclude`, `retain`, or `quarantine`. |
| `decided_by` | Script version or authorized reviewer pseudonym. |
| `decided_at` | UTC timestamp. |
| `outcome_blind` | Whether decision was made without confirmatory results. |
| `notes` | Minimal technical explanation; no personal information. |

## Provenance and validation rules

At minimum, validation fails on:

- duplicate `trial_id` within a session;
- unrecognized criterion/family enum;
- parameter outside \([0,1]\);
- intervention value inconsistent with the stimulus object;
- undeclared difference between matched stimuli;
- observation probability outside \([0,1]\);
- negative response time;
- artifact/evaluator leakage across a named held-out split;
- human response without consent-version linkage;
- an evaluator or session ID that resembles a direct identifier.

Each released dataset includes:

- schema and schema version;
- generator/renderer version;
- manifest and hashes;
- license/provenance registry for every content asset;
- exclusion ledger;
- data statement and intended-use limits;
- script that regenerates all derived tables from permitted raw data.

## Release tiers

1. **Public:** code, synthetic data, manifests without human identifiers, aggregate
   results, and appropriately licensed stimuli.
2. **Controlled research:** pseudonymous trial-level human responses when consent
   and IRB terms permit.
3. **Restricted operational:** consent records, contact/payment linkage, security
   logs. Never committed or publicly released.

Free-text responses are not part of the pilot schema because they increase
re-identification risk and are unnecessary for the registered hypotheses.
