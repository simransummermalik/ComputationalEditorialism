#!/usr/bin/env node
"use strict";

const assert = require("assert");
const fs = require("fs");
const path = require("path");
const {
  buildSchedule,
  resumeTarget,
  savedRecordDisposition
} = require("../web/study_logic.js");

const environment = {
  schemaVersion: "1.0",
  appVersion: "1.2.0",
  manifestSha256: "manifest-current"
};
const base = {
  schema_version: "1.0",
  app_version: "1.2.0",
  manifest_sha256: "manifest-current",
  session_id: "session_test_1234"
};

assert.equal(savedRecordDisposition(null, environment), "none");
assert.equal(savedRecordDisposition({ ...base, status: "new" }, environment), "fresh");
assert.equal(savedRecordDisposition({ ...base, status: "metadata" }, environment), "resume");
assert.equal(savedRecordDisposition({ ...base, status: "instructions" }, environment), "resume");
assert.equal(savedRecordDisposition({ ...base, status: "in_progress" }, environment), "resume");
assert.equal(
  savedRecordDisposition({ ...base, app_version: "1.1.0", status: "complete" }, environment),
  "resume"
);
assert.equal(
  savedRecordDisposition({ ...base, app_version: "1.1.0", status: "in_progress" }, environment),
  "recover"
);
assert.equal(
  savedRecordDisposition({ ...base, manifest_sha256: "old", status: "complete" }, environment),
  "recover"
);
assert.equal(
  savedRecordDisposition({ ...base, schema_version: "0.9", status: "complete" }, environment),
  "recover"
);
assert.equal(savedRecordDisposition({ ...base, status: "mystery" }, environment), "recover");

assert.equal(resumeTarget("new"), "consent");
assert.equal(resumeTarget("metadata"), "metadata");
assert.equal(resumeTarget("instructions"), "instructions");
assert.equal(resumeTarget("in_progress"), "trial");
assert.equal(resumeTarget("complete"), "complete");
assert.equal(resumeTarget("mystery"), "recover");

const manifest = fs.readFileSync(
  path.resolve(__dirname, "../data/trials.json"),
  "utf8"
).split(/\r?\n/).filter(Boolean).map(line => JSON.parse(line).trial);
const arm = manifest.filter(trial => trial.assignment_arm === "arm:000");
const schedule = buildSchedule(arm, "session_schedule_test");
const trialItems = schedule.filter(item => item.kind === "trial");
const checks = schedule.filter(item => item.kind === "attention");
assert.equal(arm.length, 216);
assert.equal(schedule.length, 218);
assert.equal(trialItems.length, 216);
assert.deepEqual(checks.map(item => item.id), ["attention-01", "attention-02"]);
assert.equal(new Set(trialItems.map(item => item.trial.trial_id)).size, 216);

const position = new Map(
  schedule
    .map((item, index) => [item.kind === "trial" ? item.trial.trial_id : null, index])
    .filter(([trialId]) => trialId)
);
let minimumRepeatGap = Infinity;
for (const item of trialItems) {
  if (!item.trial.repeat_of) continue;
  const gap = position.get(item.trial.trial_id) - position.get(item.trial.repeat_of);
  minimumRepeatGap = Math.min(minimumRepeatGap, gap);
  const original = trialItems.find(
    candidate => candidate.trial.trial_id === item.trial.repeat_of
  );
  assert.ok(original);
  assert.notEqual(
    original.trial.intervention.positive_on_left,
    item.trial.intervention.positive_on_left
  );
}
assert.ok(minimumRepeatGap >= 40, `minimum repeat gap was ${minimumRepeatGap}`);

const differentSchedule = buildSchedule(arm, "session_schedule_other");
assert.notDeepEqual(
  trialItems.slice(0, 20).map(item => item.trial.trial_id),
  differentSchedule.filter(item => item.kind === "trial").slice(0, 20)
    .map(item => item.trial.trial_id)
);

process.stdout.write("web session-state and schedule tests passed\n");
