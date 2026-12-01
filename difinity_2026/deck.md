# Decks, in order

1. **Fabric is a lakehouse**: storage is not the engine, a token is all you need (animation, done: `dbt-for-powerbi/lakehouse-animation.html`).
2. **Attach the catalog**: DuckDB attaches OneLake and lists every table, from a laptop or Fabric (live demo, done: `demo.ipynb`).
3. **Ingestion**: the one place where writing code is fine: Sail runs plain PySpark, CSV files to an Iceberg table (live demo, done: `ingestion.ipynb`).
4. **SQL + dbt, my workflow**: don't write code to transform data, with AI the challenge is limiting yourself (`overkill/`: 209 lines of Python vs 5 of SQL). Then the workflow, run for real in `workflow/`: a coffee chain's till export (6 NZ stores) -> spec (what I have, what I want, the rules) -> tests first -> SQL models -> DuckDB via duckrun writes to the demo lakehouse -> 13/13 green; drop the click-and-collect rule and only the business-rule test fails.
5. **Pick your engine**: plenty of capacity and don't want to be bothered: Fabric Spark or the Warehouse, it's supported. Small capacity: DuckDB today. Polars: give it a couple of months. Sail: pay attention (todo).
6. **AI writes it, GitHub + OIDC ships it**: you describe the rule, the tests catch the mistakes (todo).
7. **Your job is the tests**: the tests are the business rules written down (todo).
8. **It's 2026, stop writing code**: life is too short, just learn SQL; ends on the actual Fabric cost, AU$14.74 (todo: `fabric_cost.png`).
