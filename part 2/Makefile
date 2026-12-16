PYTHON ?= python3

.PHONY: setup test run
setup: test run

test:
	$(PYTHON) -m unittest discover -s tests -v

run:
	$(PYTHON) -m poc
