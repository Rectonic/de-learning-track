# Sandbox — L06-07

```bash
python -m venv .venv-dagster && source .venv-dagster/bin/activate
pip install dagster dagster-webserver pandas pyarrow

mkdir dagster_project && cd dagster_project
cp ../templates/retail_assets.py .
cat > workspace.yaml <<EOF
load_from:
  - python_file: retail_assets.py
EOF

dagster dev   # http://localhost:3000
```

В UI:
1. Assets → видишь граф `bronze_orders → silver_orders → fct_orders_daily`.
2. Klik `fct_orders_daily` → Materialize → Dagster материализует upstream → fct.
3. "Materializations" tab → история и metadata (`row_count` из `add_output_metadata`).

## Acceptance

- [ ] Dagster UI открывается, assets видны.
- [ ] Materialization выполняется без ошибок.
- [ ] В metadata видишь row_count (90 paid, 10 refunded).
- [ ] Можешь объяснить, как Dagster вывел зависимости (по именам аргументов).
