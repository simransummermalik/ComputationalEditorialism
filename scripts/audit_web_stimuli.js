#!/usr/bin/env node
"use strict";

const fs = require("fs");
const path = require("path");
const { visualControls } = require("../web/render_contract.js");

function parseArgs(argv) {
  const result = { trials: "data/trials.json", output: null };
  for (let index = 0; index < argv.length; index += 1) {
    if (argv[index] === "--trials") result.trials = argv[++index];
    else if (argv[index] === "--output") result.output = argv[++index];
    else throw new Error(`unknown argument: ${argv[index]}`);
  }
  return result;
}

function loadTrials(filename) {
  const text = fs.readFileSync(filename, "utf8");
  return text.split(/\r?\n/).filter(Boolean).map((line, index) => {
    const record = JSON.parse(line);
    const trial = record.trial ?? record;
    if (!trial || typeof trial !== "object") {
      throw new Error(`record ${index + 1} has no trial`);
    }
    return trial;
  });
}

const REQUIRED_CHANNEL = {
  margin: "marginCqw",
  alignment: "copyShiftCqw",
  type_scale: "titleCqw",
  whitespace: "gapCqw",
  density: "imageScale",
  hierarchy: "titleWeight",
  image_text_ratio: "imageSharePercent",
  contrast: "inkMixAmount",
  masthead_prestige: "mastheadSizeCqw",
  provenance_prestige: "provenanceMarkPercent",
  price_signal: "priceLabel",
  presentation_polish: "paperMixAmount"
};

function main() {
  const args = parseArgs(process.argv.slice(2));
  const trials = loadTrials(args.trials);
  const failures = [];
  const recordsByVariable = {};
  const changedChannels = {};

  for (const trial of trials) {
    const variable = trial.intervention?.variable;
    const template = String(trial.left_layout?.template ?? "").toLowerCase();
    const poster = template.includes("full") || template.includes("bleed") || template.includes("poster");
    const required = variable === "image_text_ratio" && poster
      ? "posterImageBottomCqw"
      : REQUIRED_CHANNEL[variable];
    if (!required) {
      failures.push({ trial_id: trial.trial_id, error: `unregistered variable ${variable}` });
      continue;
    }
    if (trial.left_layout?.content_id !== trial.right_layout?.content_id) {
      failures.push({ trial_id: trial.trial_id, error: "left/right content_id mismatch" });
      continue;
    }
    const left = effectiveControls(trial.left_layout, trial.left_context);
    const right = effectiveControls(trial.right_layout, trial.right_context);
    const changed = Object.keys(left).filter(key => left[key] !== right[key]);
    recordsByVariable[variable] = (recordsByVariable[variable] ?? 0) + 1;
    changedChannels[variable] ??= new Set();
    changed.forEach(key => changedChannels[variable].add(key));
    if (!changed.length) {
      failures.push({ trial_id: trial.trial_id, variable, error: "identical visual signature" });
    } else if (!changed.includes(required)) {
      failures.push({
        trial_id: trial.trial_id,
        variable,
        error: `required visible channel ${required} did not change`,
        changed
      });
    }
  }

  const report = {
    schema_version: "1.0",
    audit: "judgment-geometry-web-render-signatures",
    manifest: path.resolve(args.trials),
    records: trials.length,
    records_by_variable: Object.fromEntries(Object.entries(recordsByVariable).sort()),
    changed_channels_by_variable: Object.fromEntries(
      Object.entries(changedChannels).sort().map(([key, values]) => [key, [...values].sort()])
    ),
    identical_signature_failures: failures.filter(item => item.error === "identical visual signature").length,
    failures,
    passed: failures.length === 0
  };
  const output = `${JSON.stringify(report, null, 2)}\n`;
  if (args.output) fs.writeFileSync(args.output, output, { encoding: "utf8", mode: 0o600 });
  process.stdout.write(output);
  if (failures.length) process.exitCode = 1;
}

function effectiveControls(spec, context) {
  const controls = visualControls(spec, context);
  const template = String(spec?.template ?? "").toLowerCase();
  const poster = template.includes("full") || template.includes("bleed") || template.includes("poster");
  if (poster) delete controls.imageSharePercent;
  else delete controls.posterImageBottomCqw;
  return controls;
}

main();
