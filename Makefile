.PHONY: env clean clean_data dbt_run pipeline test dbt_test

#-------------Reusable Varriance-------------------

VENV:= venv
ACTIVATE:=. $(VENV)/Scripts/activate

DBT_DIR:= dbt_consumer_complaints_ii
SEEDS:= $(DBT_DIR)/seeds/clean_consumer_complaints.csv

# ---------------- FAST HELP-----------
help:
	@echo "Available commands:"
	@echo " make env         -> "Create envoriment"
	@echo " make clean_data  -> Run clean"
	@echo " make dbt_run     -> Run (deps,seed, run)"
	@echo " make test        -> Run test.py"
	@echo " make pipeline    -> All: env + clean + dbt_run + test"
	@echo " make dbt_test    -> Run dbt_test"

# ------------- Create env & install deps -----
env:
	@test -d $(VENV) || python venv $(VENV)
	@$(ACTIVATE) && python -m pip install -U pip
	@$(ACTIVATE) && python -m pip install -r requirements.txt

#--------------- CLEAN-----------------

clean:
	- rm -rf $(DBT_DIR)/target .pytest_cache .mypy_cache __pycache__ logs/*.log

# ------------- Load data ----------------------

$(DBT_DIR)/seeds:
	mkdir -p $(DBT_DIR)/seeds

clean_data: | $(DBT_DIR)/seeds
	@$(ACTIVATE) && python scr/clean.py \
		--in data_raw/Consumer_Complaints.xlsx \
		--out $(SEEDS) 

# ------------- Run dbt & test ----------------------
dbt_run:
	@$(ACTIVATE) && cd $(DBT_DIR) && dbt deps
	@$(ACTIVATE) && cd $(DBT_DIR) && dbt seed
	@$(ACTIVATE) && cd $(DBT_DIR) && dbt run

dbt_test:
	@$(ACTIVATE) && cd $(DBT_DIR) && dbt test


test:
	@$(ACTIVATE) && python -m pytest scr/test_clean.py -q

# ------------ Create Docs & SEED

dbt_docs:
	@$(ACTIVATE) && cd $(DBT_DIR) && dbt docs generate
	@$(ACTIVATE) && cd $(DBT_DIR) && dbt docs serve

dbt_seed: $(SEEDS)
	@$(ACTIVATE) && cd $(DBT_DIR) && dbt seed

# ------------- Pipeline complete  -----------------
# 
pipeline: clean env clean_data test dbt_run dbt_test
	@echo "Pipeline complete, To generate docs and serve: make dbt_docs"



