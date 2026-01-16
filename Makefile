.PHONY: setup ingest audit build funnel diagnostics model dashboard screenshots portfolio-html

setup:
	python3 -m pip install -r requirements.txt

ingest:
	python3 -m src.data_ingest

audit:
	python3 -m src.data_quality

build:
	python3 -m src.build_dataset

funnel:
	python3 -m src.run_funnel

diagnostics:
	python3 -m src.run_diagnostics

model:
	python3 -m src.run_model

dashboard:
	python3 reports/dashboard_ready/export_bi_datasets.py
	@echo "Run: streamlit run dashboard/app.py"
	sleep 2
	@echo "To generate screenshots, use: make screenshots"

screenshots:
	@echo "(Optional) Use your OS screenshot tool to capture dashboard views and save to outputs/figures/dashboard_*.png"

portfolio-html:
	python3 scripts/build_portfolio_html.py