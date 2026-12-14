PYTHON = python3
DIR    = $(shell dirname $(realpath $(firstword $(MAKEFILE_LIST))))

.PHONY: test test-v install dry-run monitor

test:
	cd $(DIR) && $(PYTHON) -m pytest tests/ -q

test-v:
	cd $(DIR) && $(PYTHON) -m pytest tests/ -v

install:
	$(PYTHON) -m pip install -r $(DIR)/requirements.txt

dry-run:
	cd $(DIR) && $(PYTHON) square_daily.py --dry-run

monitor-dry:
	cd $(DIR) && timeout 180 $(PYTHON) square_monitor.py --dry-run
