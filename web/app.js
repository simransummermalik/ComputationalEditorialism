(() => {
  "use strict";

  const SCHEMA_VERSION = "1.0";
  const APP_VERSION = "1.2.0";
  const CONSENT_VERSION = "2026-07-31";
  const STUDY_ID = "judgment-geometry-editorial-v1";
  const STORAGE_KEY = "judgment-geometry-session-v2";
  const RECOVERY_KEY = "judgment-geometry-recovery-v2";
  const TRIAL_URLS = ["../data/trials.json", "./data/trials.json"];

  const FALLBACK_TRIALS = [
    demoTrial("demo-001", "layout:quiet", "split", "coherent", "margin", .24, .65, true, 1001),
    demoTrial("demo-002", "layout:signal", "full_bleed", "beautiful", "contrast", .28, .78, false, 1002),
    demoTrial("demo-003", "layout:space", "column", "restrained", "whitespace", .22, .72, true, 1003),
    demoTrial("demo-004", "layout:scale", "asymmetric", "coherent", "type_scale", .30, .76, false, 1004),
    demoTrial("demo-005", "layout:image", "split", "beautiful", "image_text_ratio", .26, .74, true, 1005),
    demoTrial("demo-006", "layout:order", "column", "legible", "hierarchy", .20, .70, false, 1006),
    demoTrial("demo-007", "layout:pace", "asymmetric", "restrained", "density", .25, .77, true, 1007),
    demoTrial("demo-008", "layout:align", "split", "coherent", "alignment", .18, .82, false, 1008)
  ];

  const PROMPTS = {
    beautiful: "Which composition feels more beautiful?",
    beauty: "Which composition feels more beautiful?",
    coherent: "Which composition feels more coherent?",
    coherence: "Which composition feels more coherent?",
    restrained: "Which composition feels more restrained?",
    restraint: "Which composition feels more restrained?",
    legible: "Which composition is more legible?",
    luxury: "Which composition feels more luxurious?",
    luxurious: "Which composition feels more luxurious?",
    timeless: "Which composition feels more timeless?",
    expensive: "Which composition feels more expensive?"
  };

  const COPY = [
    ["The Shape of Quiet", "A study in proportion, material, and measured space.", "Form"],
    ["Objects in Relation", "How structure changes the way an image is read.", "Archive"],
    ["A Different Measure", "Notes on scale, sequence, and visual attention.", "Review"],
    ["Systems of Looking", "An inquiry into order across image and type.", "Research"],
    ["Material Evidence", "Surface, rhythm, and the logic of composition.", "Index"],
    ["The New Structure", "Reading the space between information and form.", "Study"]
  ];
  const PALETTES = [
    ["#d9c9b8", "#6f493b", "#1c1a18", "#d65633"],
    ["#c5d0cc", "#315052", "#171c1d", "#da5c3a"],
    ["#dad6c7", "#65614f", "#161713", "#a2392e"],
    ["#c5c0cd", "#4e435b", "#19151d", "#d38c32"],
    ["#c7d3dc", "#36536a", "#141a1e", "#bf3d31"]
  ];

  const $ = (selector, root = document) => root.querySelector(selector);
  const $$ = (selector, root = document) => [...root.querySelectorAll(selector)];
  const nowIso = () => new Date().toISOString();
  const clamp = (value, low = 0, high = 1) => Math.min(high, Math.max(low, Number(value) || 0));
  const safeText = value => String(value ?? "").slice(0, 160);
  const visualControls = globalThis.JudgmentGeometryRenderer?.visualControls;
  const studyLogic = globalThis.JudgmentGeometryStudyLogic;
  if (typeof visualControls !== "function") {
    throw new Error("renderer contract failed to load");
  }
  if (
    typeof studyLogic?.savedRecordDisposition !== "function"
    || typeof studyLogic?.resumeTarget !== "function"
  ) {
    throw new Error("study state logic failed to load");
  }

  let trials = [];
  let schedule = [];
  let trialStartedAt = 0;
  let acceptingChoice = false;
  let visibilityChanges = 0;
  let lastVisibility = document.visibilityState;
  let loadedManifestSha256 = null;
  let state = freshState();

  function freshState() {
    const id = typeof crypto?.randomUUID === "function"
      ? crypto.randomUUID().replaceAll("-", "_")
      : `session_${Date.now()}_${Math.random().toString(36).slice(2, 10)}`;
    return {
      schema_version: SCHEMA_VERSION,
      app_version: APP_VERSION,
      consent_version: CONSENT_VERSION,
      study_id: STUDY_ID,
      session_id: id,
      status: "new",
      created_at: nowIso(),
      started_at: null,
      completed_at: null,
      trial_source: null,
      manifest_sha256: null,
      assignment_arm: null,
      cursor: 0,
      consent: null,
      metadata: null,
      responses: [],
      quality_checks: [],
      session_quality: { visibility_changes: 0, pause_count: 0 }
    };
  }

  function save() {
    try { localStorage.setItem(STORAGE_KEY, JSON.stringify(state)); } catch (_) {}
  }

  function loadSaved() {
    try {
      const candidate = JSON.parse(localStorage.getItem(STORAGE_KEY));
      if (candidate && typeof candidate === "object" && candidate.session_id) return candidate;
    } catch (_) {}
    return null;
  }

  function loadRecovery() {
    try {
      const candidate = JSON.parse(localStorage.getItem(RECOVERY_KEY));
      if (candidate && typeof candidate === "object" && candidate.session_id) return candidate;
    } catch (_) {}
    return null;
  }

  function showScreen(id) {
    $$(".screen").forEach(screen => screen.classList.toggle("active", screen.id === id));
    window.scrollTo({ top: 0, behavior: "instant" });
    const target = $(`#${id} h1`);
    if (target) target.setAttribute("tabindex", "-1"), target.focus({ preventScroll: true });
  }

  function hashString(value) {
    let hash = 2166136261;
    for (const char of String(value)) {
      hash ^= char.charCodeAt(0);
      hash = Math.imul(hash, 16777619);
    }
    return hash >>> 0;
  }

  function digest(value) {
    return hashString(JSON.stringify(value)).toString(16).padStart(8, "0");
  }

  async function manifestDigest(text, items) {
    const material = text || JSON.stringify(items);
    try {
      const bytes = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(material));
      return [...new Uint8Array(bytes)].map(value => value.toString(16).padStart(2, "0")).join("");
    } catch (_) {
      return `fnv1a-${digest(material)}`;
    }
  }

  function demoTrial(id, anchor, template, criterion, variable, low, high, positiveLeft, seed) {
    const base = {
      layout_id: anchor,
      content_id: anchor.replace("layout", "content"),
      template,
      domain: "editorial",
      margin: .48, alignment: .34, type_scale: .56, whitespace: .52,
      density: .46, hierarchy: .60, image_text_ratio: .55, contrast: .68
    };
    const left = { ...base, layout_id: `${anchor}@${variable}=${positiveLeft ? "high" : "low"}`, [variable]: positiveLeft ? high : low };
    const right = { ...base, layout_id: `${anchor}@${variable}=${positiveLeft ? "low" : "high"}`, [variable]: positiveLeft ? low : high };
    const context = {
      context_id: "context:editorial", publication: "editorial",
      masthead_prestige: .52, provenance_prestige: .56, price_signal: .48, presentation_polish: .62
    };
    return {
      trial_id: id, anchor_id: anchor, left_layout: left, right_layout: right,
      left_context: { ...context }, right_context: { ...context },
      intervention: {
        intervention_id: `${id}:${variable}`, family: variable === "contrast" ? "surface" : "structural",
        variable, magnitude: high - low, anchor_value: (high + low) / 2,
        low_value: low, high_value: high, positive_on_left: positiveLeft
      },
      evaluator_id: "participant", criterion, session: 0, repetition: 0, seed
    };
  }

  function parseTrialText(text) {
    let records;
    try {
      const parsed = JSON.parse(text);
      records = Array.isArray(parsed) ? parsed : Array.isArray(parsed?.trials) ? parsed.trials : [parsed];
    } catch (_) {
      records = text.split(/\r?\n/).map(line => line.trim()).filter(Boolean).map(line => JSON.parse(line));
    }
    return records
      .map(record => record?.trial ?? record)
      .filter(record => record && typeof record === "object")
      .map(normalizeTrial)
      .filter(Boolean);
  }

  function first(object, names, fallback = undefined) {
    for (const name of names) if (object && object[name] !== undefined) return object[name];
    return fallback;
  }

  function normalizeTrial(raw, index) {
    const left = first(raw, ["left_layout", "leftLayout", "left", "left_spec"], raw?.stimuli?.left);
    const right = first(raw, ["right_layout", "rightLayout", "right", "right_spec"], raw?.stimuli?.right);
    if (!left || !right) return null;
    const intervention = typeof raw.intervention === "object"
      ? raw.intervention
      : { variable: raw.intervention ?? raw.dimension ?? "unknown", family: "unknown" };
    const id = safeText(first(raw, ["trial_id", "trialId", "id"], `trial-${index + 1}`));
    return {
      ...raw,
      trial_id: id,
      anchor_id: safeText(first(raw, ["anchor_id", "anchorId"], left.content_id ?? left.layout_id ?? id)),
      left_layout: normalizeLayout(left, `${id}:left`),
      right_layout: normalizeLayout(right, `${id}:right`),
      left_context: normalizeContext(first(raw, ["left_context", "leftContext"], raw.context)),
      right_context: normalizeContext(first(raw, ["right_context", "rightContext"], raw.context)),
      intervention: {
        ...intervention,
        variable: safeText(first(intervention, ["variable", "dimension", "name"], "unknown")),
        family: safeText(first(intervention, ["family", "type"], "unknown")),
        positive_on_left: first(intervention, ["positive_on_left", "positiveOnLeft"], null)
      },
      criterion: safeText(first(raw, ["criterion", "question", "prompt"], "beautiful")).toLowerCase(),
      session: Number(raw.session ?? 0),
      repetition: Number(raw.repetition ?? 0),
      seed: Number(raw.seed ?? hashString(id)),
      repeat_of: raw.repeat_of ?? raw.repeatOf ?? null,
      attention_check: raw.attention_check ?? raw.attentionCheck ?? false
    };
  }

  function normalizeLayout(value, fallbackId) {
    const params = value.parameters ?? value.params ?? value;
    return {
      ...value,
      layout_id: safeText(value.layout_id ?? value.layoutId ?? value.id ?? fallbackId),
      content_id: safeText(value.content_id ?? value.contentId ?? value.layout_id ?? fallbackId),
      template: safeText(value.template ?? "split"),
      domain: safeText(value.domain ?? "editorial"),
      margin: clamp(params.margin ?? .5),
      alignment: clamp(params.alignment ?? .34),
      type_scale: clamp(params.type_scale ?? params.typeScale ?? .52),
      whitespace: clamp(params.whitespace ?? .5),
      density: clamp(params.density ?? .5),
      hierarchy: clamp(params.hierarchy ?? .58),
      image_text_ratio: clamp(params.image_text_ratio ?? params.imageTextRatio ?? .55),
      contrast: clamp(params.contrast ?? .7)
    };
  }

  function normalizeContext(value = {}) {
    return {
      ...value,
      context_id: safeText(value?.context_id ?? value?.contextId ?? "context:neutral"),
      publication: safeText(value?.publication ?? "neutral"),
      masthead_prestige: clamp(value?.masthead_prestige ?? value?.mastheadPrestige ?? .4),
      provenance_prestige: clamp(value?.provenance_prestige ?? value?.provenancePrestige ?? .4),
      price_signal: clamp(value?.price_signal ?? value?.priceSignal ?? .4),
      presentation_polish: clamp(value?.presentation_polish ?? value?.presentationPolish ?? .5)
    };
  }

  async function loadTrials() {
    const savedBeforeLoad = loadSaved();
    let loaded = null;
    let manifestText = "";
    let source = "embedded demo";
    for (const url of TRIAL_URLS) {
      try {
        const response = await fetch(url, { cache: "no-store" });
        if (!response.ok) continue;
        const text = await response.text();
        const parsed = parseTrialText(text);
        if (parsed.length) { loaded = parsed; manifestText = text; source = url; break; }
      } catch (_) {}
    }
    trials = loaded ?? FALLBACK_TRIALS.map(normalizeTrial);
    state.trial_source = source;
    state.manifest_sha256 = await manifestDigest(manifestText, trials);
    loadedManifestSha256 = state.manifest_sha256;
    prepareSchedule();
    const armTrials = trials.filter(
      trial => safeText(trial.assignment_arm || trial.evaluator_id || "participant") === state.assignment_arm
    );
    $("#dataset-notice").textContent = loaded
      ? `${armTrials.length} comparisons assigned from arm ${state.assignment_arm}.`
      : `Study data were unavailable; ${armTrials.length} demonstration comparisons loaded. Responses will be marked as demo data.`;
    $("#begin-button").disabled = false;
    $("#progress-total").textContent = schedule.length;
    const disposition = studyLogic.savedRecordDisposition(savedBeforeLoad, {
      schemaVersion: SCHEMA_VERSION,
      appVersion: APP_VERSION,
      manifestSha256: loadedManifestSha256
    });
    if (disposition === "resume") {
      $("#resume-button").classList.remove("hidden");
      if (savedBeforeLoad.status === "complete") {
        $("#resume-button").textContent = "Recover completed session";
      }
    } else if (disposition === "fresh") {
      // A fresh auto-save is not a resumable study and must never bypass consent.
    } else if (disposition === "recover") {
      if (savedBeforeLoad) {
        localStorage.setItem(RECOVERY_KEY, JSON.stringify(savedBeforeLoad));
        localStorage.removeItem(STORAGE_KEY);
      }
      save();
    } else {
      save();
    }
    if (loadRecovery()) $("#recovery-button").classList.remove("hidden");
  }

  function assignedTrials(items) {
    const arms = [...new Set(items.map(
      trial => safeText(trial.assignment_arm || trial.evaluator_id || "participant")
    ))].sort();
    if (!arms.length) return [];
    if (!arms.includes(state.assignment_arm)) {
      state.assignment_arm = arms[hashString(`${state.session_id}|assignment`) % arms.length];
    }
    let assigned = items.filter(
      trial => safeText(trial.assignment_arm || trial.evaluator_id || "participant") === state.assignment_arm
    );
    if (new URLSearchParams(location.search).get("debug") === "1") {
      assigned = assigned.slice(0, 8);
    }
    return assigned;
  }

  function prepareSchedule() {
    schedule = studyLogic.buildSchedule(assignedTrials(trials), state.session_id);
    $("#progress-total").textContent = schedule.length;
  }

  function criterionPrompt(criterion) {
    const clean = safeText(criterion).trim();
    if (clean.includes("?")) return clean[0].toUpperCase() + clean.slice(1);
    return PROMPTS[clean] ?? `Which composition better expresses ${clean}?`;
  }

  function renderCurrent() {
    if (state.cursor >= schedule.length) return finish();
    const item = schedule[state.cursor];
    $("#progress-current").textContent = state.cursor + 1;
    $("#progress-total").textContent = schedule.length;
    const percent = Math.round((state.cursor / schedule.length) * 100);
    $("#progress-bar").style.width = `${percent}%`;
    $(".progress-track").setAttribute("aria-valuenow", percent);
    $$(".stimulus-choice").forEach(button => button.disabled = false);
    acceptingChoice = false;
    visibilityChanges = 0;

    if (item.kind === "attention") {
      $("#criterion-label").textContent = "Instruction check";
      $("#trial-question").textContent = item.question;
      renderAttention($("#left-stimulus"), "OPTION A");
      renderAttention($("#right-stimulus"), "OPTION B");
    } else {
      const trial = item.trial;
      $("#criterion-label").textContent = `${trial.criterion} · forced choice`;
      $("#trial-question").textContent = criterionPrompt(trial.criterion);
      renderLayout($("#left-stimulus"), trial.left_layout, trial.left_context);
      renderLayout($("#right-stimulus"), trial.right_layout, trial.right_context);
    }
    requestAnimationFrame(() => {
      trialStartedAt = performance.now();
      acceptingChoice = true;
      $("#live-region").textContent = `Comparison ${state.cursor + 1} of ${schedule.length} ready.`;
    });
  }

  function renderAttention(target, label) {
    target.replaceChildren();
    const card = document.createElement("span");
    card.className = "attention-card";
    card.textContent = label;
    target.append(card);
  }

  function renderLayout(target, spec, context) {
    target.replaceChildren();
    const ed = document.createElement("article");
    const template = spec.template.toLowerCase();
    ed.className = "editorial";
    if (template.includes("full") || template.includes("bleed") || template.includes("poster")) ed.classList.add("poster");
    else if (template.includes("column")) ed.classList.add("stack");
    else if (template.includes("asym")) ed.classList.add("image-right");
    const contentSeed = hashString(spec.content_id);
    const copy = COPY[contentSeed % COPY.length];
    const palette = PALETTES[contentSeed % PALETTES.length];
    const controls = visualControls(spec, context);
    const ink = mixHex(palette[2], palette[0], controls.inkMixAmount);
    const paper = mixHex("#dfd9cc", "#fbf8f0", controls.paperMixAmount);

    ed.style.setProperty("--ed-paper", paper);
    ed.style.setProperty("--ed-ink", ink);
    ed.style.setProperty("--ed-accent", palette[3]);
    ed.style.setProperty("--ed-margin", `${controls.marginCqw}cqw`);
    ed.style.setProperty("--ed-gap", `${controls.gapCqw}cqw`);
    ed.style.setProperty("--ed-title", `${controls.titleCqw}cqw`);
    ed.style.setProperty("--ed-title-weight", `${controls.titleWeight}`);
    ed.style.setProperty("--image-share", `${controls.imageSharePercent}%`);
    ed.style.setProperty("--poster-image-bottom", `${controls.posterImageBottomCqw}cqw`);
    ed.style.setProperty("--image-scale", `${controls.imageScale}`);
    ed.style.setProperty("--vertical-align", controls.verticalAlign);
    ed.style.setProperty("--copy-shift", `${controls.copyShiftCqw}cqw`);
    ed.style.setProperty("--copy-inset-start", `${controls.copyInsetStartCqw}cqw`);
    ed.style.setProperty("--copy-inset-end", `${controls.copyInsetEndCqw}cqw`);
    ed.style.setProperty("--masthead-size", `${controls.mastheadSizeCqw}cqw`);
    ed.style.setProperty("--masthead-weight", `${controls.mastheadWeight}`);
    ed.style.setProperty("--masthead-tracking", `${controls.mastheadTrackingEm}em`);
    ed.style.setProperty("--provenance-width", `${controls.provenanceMarkPercent}%`);
    ed.style.setProperty("--rail-rule", `${controls.provenanceRuleCqw}cqw`);
    ed.style.setProperty("--polish-keyline", `${controls.polishKeylineCqw}cqw`);
    ed.style.textAlign = controls.textAlign;

    const rail = el("div", "ed-rail");
    const provenance = el("span", "ed-provenance", controls.provenanceLabel);
    provenance.append(el("span", "ed-provenance-mark"));
    rail.append(provenance);
    rail.append(el("span", "", controls.priceLabel));
    const masthead = el("div", "ed-masthead", controls.publication);
    const body = el("div", "ed-body");
    const art = el("div", "ed-art");
    art.append(artSvg(contentSeed, palette, spec.density));
    const copyBlock = el("div", "ed-copy");
    const kicker = el("div", "ed-kicker", copy[2]);
    const headline = el("h2", "ed-headline", copy[0]);
    const deck = el("p", "ed-deck", copy[1]);
    deck.style.lineHeight = String(controls.deckLineHeight);
    const rule = el("span", "ed-rule");
    const folio = el("span", "ed-folio", context.provenance_prestige > .66 ? "Studio archive · verified edition" : "Composition study");
    copyBlock.append(kicker, headline, deck, rule, folio);
    body.append(art, copyBlock);
    ed.append(rail, masthead, body);
    target.append(ed);
  }

  function el(tag, className = "", text = "") {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (text) node.textContent = text;
    return node;
  }

  function artSvg(seed, palette, density) {
    const rnd = mulberry32(seed);
    const x = 25 + rnd() * 38;
    const y = 18 + rnd() * 40;
    const r = 18 + rnd() * 26;
    const ns = "http://www.w3.org/2000/svg";
    const svg = document.createElementNS(ns, "svg");
    svg.setAttribute("viewBox", "0 0 100 125");
    svg.setAttribute("preserveAspectRatio", "xMidYMid slice");
    svg.setAttribute("aria-hidden", "true");
    const shape = (name, attributes) => {
      const node = document.createElementNS(ns, name);
      Object.entries(attributes).forEach(([key, value]) => node.setAttribute(key, String(value)));
      svg.append(node);
    };
    shape("rect", { width: 100, height: 125, fill: palette[0] });
    shape("rect", { x: x.toFixed(1), y: 0, width: (32 + rnd() * 35).toFixed(1), height: 125, fill: palette[1], opacity: .74 });
    shape("circle", { cx: (100 - x / 2).toFixed(1), cy: y.toFixed(1), r: r.toFixed(1), fill: palette[2], opacity: .88 });
    shape("path", { d: `M0 125 L0 ${(52 + rnd() * 25).toFixed(1)} L${(42 + rnd() * 38).toFixed(1)} 125 Z`, fill: palette[3], opacity: .92 });
    if (density > .55) {
      shape("path", { d: `M0 ${70 + rnd() * 18} L100 ${42 + rnd() * 22}`, stroke: palette[3], "stroke-width": 2 });
    }
    return svg;
  }

  function mulberry32(seed) {
    return function () {
      let t = seed += 0x6D2B79F5;
      t = Math.imul(t ^ t >>> 15, t | 1);
      t ^= t + Math.imul(t ^ t >>> 7, t | 61);
      return ((t ^ t >>> 14) >>> 0) / 4294967296;
    };
  }

  function mixHex(a, b, amount) {
    const parse = hex => [1, 3, 5].map(i => parseInt(hex.slice(i, i + 2), 16));
    const aa = parse(a), bb = parse(b);
    return `#${aa.map((n, i) => Math.round(n + (bb[i] - n) * amount).toString(16).padStart(2, "0")).join("")}`;
  }

  function choose(side, inputMethod) {
    if (!acceptingChoice || !["left", "right"].includes(side)) return;
    acceptingChoice = false;
    $$(".stimulus-choice").forEach(button => button.disabled = true);
    const item = schedule[state.cursor];
    const responseMs = Math.max(0, Math.round(performance.now() - trialStartedAt));
    const base = {
      sequence: state.cursor,
      choice: side,
      response_ms: responseMs,
      input_method: inputMethod,
      visibility_changes: visibilityChanges
    };

    if (item.kind === "attention") {
      state.quality_checks.push({
        ...base,
        check_id: item.id,
        expected_choice: item.expected,
        passed: side === item.expected
      });
    } else {
      const trial = item.trial;
      const positiveLeft = trial.intervention?.positive_on_left;
      const preferredHigh = typeof positiveLeft === "boolean"
        ? (side === "left" ? positiveLeft : !positiveLeft)
        : null;
      state.responses.push({
        ...base,
        trial_id: trial.trial_id,
        choice_left: side === "left",
        criterion: trial.criterion,
        intervention_variable: trial.intervention?.variable ?? null,
        intervention_family: trial.intervention?.family ?? null,
        positive_on_left: positiveLeft,
        preferred_level: preferredHigh === null ? null : preferredHigh ? "high" : "low",
        repeat_of: trial.repeat_of,
        repetition: trial.repetition,
        left_layout_id: trial.left_layout.layout_id,
        right_layout_id: trial.right_layout.layout_id,
        left_context_id: trial.left_context.context_id,
        right_context_id: trial.right_context.context_id
      });
    }
    state.cursor += 1;
    save();
    window.setTimeout(renderCurrent, 150);
  }

  function cohortFor(metadata) {
    if (metadata?.paid_experience === "one_plus" || metadata?.formal_experience === "two_plus") return "design_trained";
    const belowPaidThreshold = ["none", "under_one"].includes(metadata?.paid_experience);
    const belowFormalThreshold = ["none", "under_two"].includes(metadata?.formal_experience);
    if (belowPaidThreshold && belowFormalThreshold) return "novice";
    return "unspecified";
  }

  function exportPayload() {
    return {
      schema_version: state.schema_version ?? SCHEMA_VERSION,
      consent_version: state.consent_version ?? state.consent?.version ?? CONSENT_VERSION,
      consented_at: state.consent?.consented_at,
      eligibility_adult: state.consent?.adult === true,
      paid_experience: state.metadata?.paid_experience,
      formal_experience: state.metadata?.formal_experience,
      study_version: state.app_version ?? "unknown-legacy",
      study_id: state.study_id ?? STUDY_ID,
      session_id: state.session_id,
      cohort: cohortFor(state.metadata),
      started_at: state.started_at,
      completed_at: state.completed_at,
      manifest_sha256: state.manifest_sha256,
      trial_source: state.trial_source,
      consent: state.consent,
      metadata: state.metadata,
      responses: state.responses,
      quality_checks: state.quality_checks,
      session_quality: state.session_quality,
      assignment_arm: state.assignment_arm
    };
  }

  async function finish() {
    state.status = "complete";
    state.completed_at = nowIso();
    save();
    showScreen("screen-complete");
    $("#progress-bar").style.width = "100%";
    renderCompletionReceipt();
    await submitResponses();
  }

  function renderCompletionReceipt() {
    const times = state.responses.map(r => r.response_ms).sort((a, b) => a - b);
    const median = times.length ? times[Math.floor(times.length / 2)] : 0;
    $("#receipt").replaceChildren(
      receiptItem("Session", state.session_id.slice(0, 12)),
      receiptItem("Comparisons", state.responses.length),
      receiptItem("Median response", `${(median / 1000).toFixed(1)} s`)
    );
  }

  function receiptItem(label, value) {
    const node = document.createElement("div");
    node.append(el("span", "", label), el("span", "value", value));
    return node;
  }

  async function submitResponses() {
    const status = $("#delivery-status");
    status.textContent = "Sending the pseudonymous response record to the local study server…";
    const serverPayload = {
      schema_version: state.schema_version ?? SCHEMA_VERSION,
      study_version: state.app_version ?? "unknown-legacy",
      session_id: state.session_id,
      cohort: cohortFor(state.metadata),
      started_at: state.started_at,
      completed_at: state.completed_at,
      manifest_sha256: state.manifest_sha256,
      eligibility_adult: state.consent?.adult === true,
      consent_version: state.consent_version ?? state.consent?.version,
      consented_at: state.consent?.consented_at,
      paid_experience: state.metadata?.paid_experience,
      formal_experience: state.metadata?.formal_experience,
      quality_checks: state.quality_checks.map(({ check_id, choice, response_ms, sequence }) => ({
        check_id, choice, response_ms, sequence
      })),
      responses: state.responses.map(({ trial_id, choice, response_ms, sequence }) => ({ trial_id, choice, response_ms, sequence }))
    };
    try {
      const response = await fetch("/api/responses", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(serverPayload)
      });
      const result = await response.json().catch(() => ({}));
      if (!response.ok) throw new Error(result.error || `server returned ${response.status}`);
      state.server_receipt = safeText(result.receipt);
      save();
      status.textContent = `Received by the study server. Receipt: ${state.server_receipt}. Downloading the JSON research record as a local backup is still recommended.`;
    } catch (_) {
      status.textContent = "No study server confirmed receipt. Download the JSON research record and provide that file to the research team. The CSV is inspection-only and is not a complete consent or quality record.";
    }
  }

  function downloadJson() {
    downloadBlob(
      `${STUDY_ID}_${state.session_id}.json`,
      JSON.stringify(exportPayload(), null, 2),
      "application/json"
    );
  }

  function csvCell(value) {
    let text = value === null || value === undefined ? "" : typeof value === "object" ? JSON.stringify(value) : String(value);
    if (/^[\s]*[=+\-@]/.test(text)) text = `'${text}`;
    return `"${text.replaceAll('"', '""')}"`;
  }

  function downloadCsv() {
    const columns = [
      "schema_version", "study_version", "study_id", "session_id", "cohort", "assignment_arm",
      "sequence", "trial_id", "criterion", "choice", "response_ms", "input_method",
      "intervention_variable", "intervention_family", "positive_on_left", "preferred_level",
      "repeat_of", "repetition", "left_layout_id", "right_layout_id",
      "left_context_id", "right_context_id", "visibility_changes"
    ];
    const rows = state.responses.map(response => ({
      schema_version: state.schema_version ?? SCHEMA_VERSION,
      study_version: state.app_version ?? "unknown-legacy",
      study_id: state.study_id ?? STUDY_ID,
      session_id: state.session_id,
      cohort: cohortFor(state.metadata),
      assignment_arm: state.assignment_arm,
      ...response
    }));
    const csv = [columns.join(","), ...rows.map(row => columns.map(key => csvCell(row[key])).join(","))].join("\r\n");
    downloadBlob(`${STUDY_ID}_${state.session_id}.csv`, csv, "text/csv;charset=utf-8");
  }

  function downloadBlob(filename, contents, type) {
    const url = URL.createObjectURL(new Blob([contents], { type }));
    const link = document.createElement("a");
    link.href = url;
    link.download = filename;
    document.body.append(link);
    link.click();
    link.remove();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  }

  function wireEvents() {
    $("#consent-form").addEventListener("submit", event => {
      event.preventDefault();
      state.consent = { version: CONSENT_VERSION, adult: true, agreed: true, consented_at: nowIso() };
      state.status = "metadata";
      save();
      showScreen("screen-metadata");
    });
    $("#metadata-form").addEventListener("submit", event => {
      event.preventDefault();
      state.metadata = {
        paid_experience: $("#paid-experience").value,
        formal_experience: $("#formal-experience").value,
        device: $("#device").value,
        vision: $("#vision").value,
        viewport_band: innerWidth < 1200 ? "compact" : innerWidth < 1600 ? "standard" : "wide"
      };
      state.status = "instructions";
      save();
      showScreen("screen-instructions");
    });
    $("#begin-button").addEventListener("click", () => {
      state.status = "in_progress";
      state.started_at ??= nowIso();
      save();
      showScreen("screen-trial");
      renderCurrent();
    });
    $$(".stimulus-choice").forEach(button => button.addEventListener("click", () => choose(button.dataset.side, "pointer")));
    document.addEventListener("keydown", event => {
      if (!$("#screen-trial").classList.contains("active") || event.repeat) return;
      if (event.key === "1" || event.key === "ArrowLeft") {
        event.preventDefault(); choose("left", "keyboard");
      } else if (event.key === "2" || event.key === "ArrowRight") {
        event.preventDefault(); choose("right", "keyboard");
      }
    });
    document.addEventListener("visibilitychange", () => {
      if (lastVisibility !== document.visibilityState) {
        lastVisibility = document.visibilityState;
        if ($("#screen-trial").classList.contains("active")) visibilityChanges += 1;
        state.session_quality ??= { visibility_changes: 0, pause_count: 0 };
        state.session_quality.visibility_changes += 1;
        save();
      }
    });
    $("#download-json").addEventListener("click", downloadJson);
    $("#download-csv").addEventListener("click", downloadCsv);
    $("#pause-button").addEventListener("click", () => {
      acceptingChoice = false;
      state.session_quality ??= { visibility_changes: 0, pause_count: 0 };
      state.session_quality.pause_count += 1;
      save();
      $("#pause-dialog").showModal();
    });
    const resumePausedTrial = () => {
      if ($("#pause-dialog").open) $("#pause-dialog").close();
      trialStartedAt = performance.now();
      acceptingChoice = true;
      save();
    };
    $("#resume-trial").addEventListener("click", resumePausedTrial);
    $("#pause-dialog").addEventListener("cancel", event => {
      event.preventDefault();
      resumePausedTrial();
    });
    $("#withdraw-button").addEventListener("click", () => {
      const trialSource = state.trial_source;
      localStorage.removeItem(STORAGE_KEY);
      $("#pause-dialog").close();
      state = freshState();
      state.trial_source = trialSource;
      state.manifest_sha256 = loadedManifestSha256;
      $("#participant-code").value = `JG_${hashString(state.session_id).toString(36).toUpperCase()}`;
      $("#session-short").textContent = state.session_id.slice(0, 12);
      $("#consent-form").reset();
      $("#metadata-form").reset();
      prepareSchedule();
      showScreen("screen-consent");
    });
    $("#clear-session").addEventListener("click", () => {
      localStorage.removeItem(STORAGE_KEY);
      localStorage.removeItem(RECOVERY_KEY);
      $("#clear-session").disabled = true;
      $("#clear-session").textContent = "Local session cleared";
    });
    $("#resume-button").addEventListener("click", () => {
      const saved = loadSaved();
      if (!saved) return;
      const disposition = studyLogic.savedRecordDisposition(saved, {
        schemaVersion: SCHEMA_VERSION,
        appVersion: APP_VERSION,
        manifestSha256: loadedManifestSha256
      });
      if (disposition === "recover") {
        $("#resume-button").textContent = "Saved session requires recovery";
        $("#resume-button").disabled = true;
        return;
      }
      state = saved;
      $("#session-short").textContent = state.session_id.slice(0, 12);
      $("#participant-code").value = `JG_${hashString(state.session_id).toString(36).toUpperCase()}`;
      const target = studyLogic.resumeTarget(state.status);
      if (target === "complete") {
        showScreen("screen-complete");
        renderCompletionReceipt();
        if (state.server_receipt) {
          $("#delivery-status").textContent = `Previously received by the study server. Receipt: ${safeText(state.server_receipt)}.`;
        } else {
          submitResponses();
        }
        return;
      }
      prepareSchedule();
      if (state.metadata) {
        $("#paid-experience").value = state.metadata.paid_experience ?? "";
        $("#formal-experience").value = state.metadata.formal_experience ?? "";
        $("#device").value = state.metadata.device ?? "";
        $("#vision").value = state.metadata.vision ?? "";
      }
      if (target === "metadata") showScreen("screen-metadata");
      else if (target === "instructions") showScreen("screen-instructions");
      else if (target === "trial") {
        showScreen("screen-trial");
        renderCurrent();
      } else if (target === "consent") {
        showScreen("screen-consent");
      } else {
        localStorage.setItem(RECOVERY_KEY, JSON.stringify(state));
        localStorage.removeItem(STORAGE_KEY);
        $("#resume-button").classList.add("hidden");
        $("#recovery-button").classList.remove("hidden");
        showScreen("screen-consent");
      }
    });
    $("#recovery-button").addEventListener("click", () => {
      const saved = loadRecovery();
      if (!saved) return;
      state = saved;
      $("#complete-title").textContent = "Saved session recovery";
      $("#completion-copy").textContent = "This record uses a different trial manifest or app version and cannot resume. Download its JSON research record before clearing it.";
      showScreen("screen-complete");
      renderCompletionReceipt();
      $("#delivery-status").textContent = "Recovery mode: this incomplete or version-mismatched record will not be submitted automatically.";
    });
  }

  async function init() {
    wireEvents();
    $("#session-short").textContent = state.session_id.slice(0, 12);
    $("#participant-code").value = `JG_${hashString(state.session_id).toString(36).toUpperCase()}`;
    await loadTrials();
  }

  init();
})();
