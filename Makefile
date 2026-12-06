PYTHON ?= python3

.PHONY: setup pipeline dashboard

setup:
	$(PYTHON) -m pip install -r requirements.txt

pipeline:
	$(PYTHON) load_data.py

dashboard:
	$(PYTHON) -m flask --app backend:APP run --host=0.0.0.0 --port=8000