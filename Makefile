.PHONY: generate demo test serve analyze

PYTHON ?= python3
ARMS ?= 6
COMPARISONS_PER_ARM ?= 108
REPETITIONS ?= 2
SEED ?= 20260731

generate:
	$(PYTHON) scripts/generate_trials.py --seed $(SEED) --assignment-arms $(ARMS) --comparisons-per-arm $(COMPARISONS_PER_ARM) --repetitions $(REPETITIONS) --output data/trials.json --balance-report results/trial_balance.json --require-complete-cell-coverage

demo:
	$(PYTHON) scripts/run_synthetic_benchmark.py --seed $(SEED) --output results/synthetic_benchmark.json

test:
	$(PYTHON) -m unittest discover -s tests -v

serve:
	$(PYTHON) scripts/study_server.py --port 8000

analyze:
	$(PYTHON) scripts/analyze_responses.py
