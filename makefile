PYTHON = python3
CONFIG = map.txt

install:
	$(PYTHON) -m pip install flake8 mypy

run:
	$(PYTHON) main.py (CONFIG)

debug:
	$(PYTHON) -m pdb main.py $(CONFIG)

clean:
	rm -rf __pycache__ .mypy_cache .pytest_cache mazegen/__pycache__
	rm -rf build dist *.egg-info $(VENV)

lint:
lint:
	flake8 .
	$(PYTHON) -m mypy . --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs
lint-strict:
	flake8 .
	mypy . --strict

.PHONY: install run package debug clean lint lint-strict