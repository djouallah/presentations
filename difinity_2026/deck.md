# Decks, in order

1. **Fabric is a lakehouse**: storage is not the engine, a token is all you need (animation, done: `dbt-for-powerbi/lakehouse-animation.html`).
2. **Attach the catalog**: DuckDB attaches OneLake and lists every table, from a laptop or Fabric (live demo, done: `demo.ipynb`).
3. **Ingestion**: the one place where writing code is fine: Sail runs plain PySpark, CSV files to an Iceberg table (live demo, done: `ingestion.ipynb`).
4. **SQL + dbt, my workflow**: don't write code to transform data, with AI the challenge is limiting yourself (`overkill/`: 209 lines of Python vs 5 of SQL). Then the workflow, run for real in `workflow/`: a coffee chain's till export (6 NZ stores) -> spec (what I have, what I want, the rules) -> tests first -> SQL models -> dbt on Polars writes Delta to the demo lakehouse -> 12/12 green (laptop and Fabric); drop the click-and-collect rule and only the business-rule test fails. Deployed with the Fabric CLI (`deploy.ps1`: project files, `fab deploy` of the notebook + `run_stores` pipeline with a 30 min timeout, daily schedule at 06:00 UTC).
5. **Pick your engine**: plenty of capacity and don't want to be bothered: Fabric Spark or the Warehouse, it's supported. Small capacity: DuckDB today. Polars: give it a couple of months. Sail: pay attention (todo: a plain, safe slide, no meme).
6. **When you're a team: GitHub, pull requests, OIDC**: solo, the spec already says git + deploy with the Fabric CLI; as a group you add GitHub, a PR runs the tests, merge deploys with OIDC, no secrets (todo).
7. **Your job is the tests**: the tests are the business rules written down (todo).
8. **It's 2026, stop writing code**: life is too short, just learn SQL; ends on the actual Fabric cost, AU$14.74 (todo: `fabric_cost.png`).
