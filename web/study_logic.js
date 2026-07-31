(function (root, factory) {
  "use strict";
  const api = factory();
  if (typeof module === "object" && module.exports) module.exports = api;
  else root.JudgmentGeometryStudyLogic = api;
})(typeof globalThis !== "undefined" ? globalThis : this, function () {
  "use strict";

  const RESUMABLE = new Set(["metadata", "instructions", "in_progress", "complete"]);

  function savedRecordDisposition(candidate, environment) {
    if (!candidate || typeof candidate !== "object" || !candidate.session_id) {
      return "none";
    }
    if (candidate.schema_version !== environment.schemaVersion) return "recover";
    if (candidate.manifest_sha256 !== environment.manifestSha256) return "recover";
    if (candidate.status === "complete") return "resume";
    if (candidate.app_version !== environment.appVersion) return "recover";
    if (candidate.status === "new") return "fresh";
    if (RESUMABLE.has(candidate.status)) return "resume";
    return "recover";
  }

  function resumeTarget(status) {
    if (status === "new") return "consent";
    if (status === "metadata") return "metadata";
    if (status === "instructions") return "instructions";
    if (status === "in_progress") return "trial";
    if (status === "complete") return "complete";
    return "recover";
  }

  function hashString(value) {
    let hash = 2166136261;
    for (const char of String(value)) {
      hash ^= char.charCodeAt(0);
      hash = Math.imul(hash, 16777619);
    }
    return hash >>> 0;
  }

  function mulberry32(seed) {
    return function () {
      let t = seed += 0x6D2B79F5;
      t = Math.imul(t ^ t >>> 15, t | 1);
      t ^= t + Math.imul(t ^ t >>> 7, t | 61);
      return ((t ^ t >>> 14) >>> 0) / 4294967296;
    };
  }

  function seededShuffle(values, seed) {
    const output = [...values];
    const random = mulberry32(seed);
    for (let index = output.length - 1; index > 0; index -= 1) {
      const swap = Math.floor(random() * (index + 1));
      [output[index], output[swap]] = [output[swap], output[index]];
    }
    return output;
  }

  function logicalKey(trial) {
    const intervention = trial.intervention ?? {};
    return [
      trial.assignment_arm,
      trial.evaluator_id,
      trial.anchor_id,
      trial.left_context?.publication,
      trial.criterion,
      intervention.variable,
      intervention.low_value ?? "",
      intervention.high_value ?? ""
    ].join("|");
  }

  function annotateRepeats(items) {
    const firstSeen = new Map();
    return items.map(trial => {
      const key = logicalKey(trial);
      const prior = firstSeen.get(key);
      if (!prior) firstSeen.set(key, trial.trial_id);
      return {
        ...trial,
        repeat_of: trial.repeat_of
          ?? (Number(trial.repetition) > 0 ? prior ?? null : null),
        logical_key: key
      };
    });
  }

  function attentionCheck(id, expected) {
    return {
      kind: "attention",
      id,
      expected,
      question: `Attention check: choose the composition labeled OPTION ${expected === "left" ? "A" : "B"}.`
    };
  }

  function buildSchedule(items, sessionId) {
    const annotated = annotateRepeats(items);
    const originals = seededShuffle(
      annotated.filter(
        trial => !trial.repeat_of && Number(trial.repetition) === 0
      ),
      hashString(`${sessionId}|originals`)
    );
    const repeats = annotated.filter(
      trial => trial.repeat_of || Number(trial.repetition) > 0
    );
    const repeatsByKey = new Map(
      repeats.map(trial => [trial.logical_key, trial])
    );
    const rotation = Math.max(1, Math.floor(originals.length / 2));
    const repeatOrder = originals
      .slice(rotation)
      .concat(originals.slice(0, rotation))
      .map(trial => repeatsByKey.get(trial.logical_key))
      .filter(Boolean);
    const placedRepeatIds = new Set(
      repeatOrder.map(trial => trial.trial_id)
    );
    repeatOrder.push(
      ...seededShuffle(
        repeats.filter(trial => !placedRepeatIds.has(trial.trial_id)),
        hashString(`${sessionId}|unmatched-repeats`)
      )
    );
    const originalIds = new Set(originals.map(trial => trial.trial_id));
    const remaining = annotated.filter(
      trial => Number(trial.repetition) === 0
        && !originalIds.has(trial.trial_id)
    );
    const ordered = originals.concat(
      seededShuffle(remaining, hashString(`${sessionId}|remaining`)),
      repeatOrder
    );
    const schedule = ordered.map(trial => ({ kind: "trial", trial }));
    const firstCheckAt = Math.max(1, Math.floor(schedule.length * 0.33));
    const secondCheckAt = Math.max(
      firstCheckAt + 2,
      Math.floor(schedule.length * 0.72)
    );
    schedule.splice(firstCheckAt, 0, attentionCheck("attention-01", "right"));
    schedule.splice(
      Math.min(secondCheckAt, schedule.length),
      0,
      attentionCheck("attention-02", "left")
    );
    return schedule;
  }

  return { buildSchedule, resumeTarget, savedRecordDisposition };
});
