# Decks, in order

1. **Fabric is a lakehouse**: storage is not the engine, a token is all you need (animation, done: `dbt-for-powerbi/lakehouse-animation.html`).
2. **Attach the catalog**: DuckDB attaches OneLake and lists every table, from a laptop or Fabric (live demo, done: `demo.ipynb`).
3. **Ingestion**: the one place where writing code is fine: Sail runs plain PySpark, CSV files to an Iceberg table (live demo, done: `ingestion.ipynb`).
4. **SQL + dbt**: the logic is SQL, dbt only orchestrates, run from a cheap Python notebook (todo).
5. **Pick your engine**: same SQL on Spark, DuckDB, Polars or Sail (todo).
6. **AI writes it, GitHub + OIDC ships it**: you describe the rule, the tests catch the mistakes (todo).
7. **Your job is the tests**: the tests are the business rules written down (todo).
8. **It's 2026, stop writing code**: life is too short, just learn SQL; ends on the actual Fabric cost, AU$14.74 (todo: `fabric_cost.png`).
