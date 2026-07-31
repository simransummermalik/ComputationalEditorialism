.PHONY: generate audit demo curvature-demo test serve analyze

PYTHON ?= python3
NODE ?= node
ARMS ?= 6
COMPARISONS_PER_ARM ?= 108
REPETITIONS ?= 2
SEED ?= 20260731

generate:
	$(PYTHON) scripts/generate_trials.py --seed $(SEED) --assignment-arms $(ARMS) --comparisons-per-arm $(COMPARISONS_PER_ARM) --repetitions $(REPETITIONS) --output data/trials.json --balance-report results/trial_balance.json --require-complete-cell-coverage
	$(NODE) scripts/audit_web_stimuli.js --trials data/trials.json --output results/stimulus_audit.json

audit:
	$(NODE) --check web/render_contract.js
	$(NODE) --check web/study_logic.js
	$(NODE) --check web/app.js
	$(NODE) --check scripts/audit_web_stimuli.js
	$(NODE) --check scripts/test_web_logic.js
	$(NODE) scripts/test_web_logic.js
	$(NODE) scripts/audit_web_stimuli.js --trials data/trials.json --output results/stimulus_audit.json

demo:
	$(PYTHON) scripts/run_synthetic_benchmark.py --seed $(SEED) --output results/synthetic_benchmark.json --run-manifest results/synthetic_benchmark_run_manifest.json

curvature-demo:
	$(PYTHON) scripts/run_curvature_demo.py --seed $(SEED) --output results/curvature_demo.json

test:
	$(PYTHON) -m unittest discover -s tests -v
	$(NODE) --check web/render_contract.js
	$(NODE) --check web/study_logic.js
	$(NODE) --check web/app.js
	$(NODE) --check scripts/audit_web_stimuli.js
	$(NODE) --check scripts/test_web_logic.js
	$(NODE) scripts/test_web_logic.js

serve:
	$(PYTHON) scripts/study_server.py --port 8000

analyze:
	$(PYTHON) scripts/analyze_responses.py
