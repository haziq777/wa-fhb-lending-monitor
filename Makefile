PY=.venv/bin/python
all: clean kpis test
clean:
	$(PY) etl/clean_abs.py
kpis:
	$(PY) etl/build_kpis.py
test:
	$(PY) -m pytest -q tests
app:
	.venv/bin/streamlit run app/dashboard.py

.PHONY: all clean kpis test app static
static:
	$(PY) etl/export_static.py
