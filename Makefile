.PHONY: generate demo test serve analyze

PYTHON ?= python3
TRIALS ?= 160
SEED ?= 20260731

generate:
	$(PYTHON) scripts/generate_trials.py --seed $(SEED) --evaluators 1 --trials $(TRIALS) --output data/trials.json

demo:
	$(PYTHON) scripts/run_synthetic_benchmark.py --seed $(SEED) --output results/synthetic_benchmark.json

test:
	$(PYTHON) -m unittest discover -s tests -v

serve:
	$(PYTHON) scripts/study_server.py --port 8000

analyze:
	$(PYTHON) scripts/analyze_responses.py
