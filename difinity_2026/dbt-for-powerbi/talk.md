# Story: stop writing code, orchestrate SQL statements (40 min, DIFINITY, Power BI audience)

Submitted abstract: "Getting Started with Python Notebooks in Microsoft Fabric" (../abstract.text). Same talk: the answer to
"how do I use Python notebooks?" is "ingest with Python, then stop writing code and orchestrate SQL".

## The pitch
**Stop writing code. Nobody will understand it in a couple of months. Orchestrate SQL statements instead.**
Code rots: the author forgets it, the next person can't read it. SQL statements are short, readable, and outlive the engine.

## Framing: act like an architect, not a developer
Open and close with: "Start acting like architects, not developers." You don't write or read the code. You understand the big
picture: where the data lives, where the logic lives, which engine runs it, what the tests promise. Developer questions
("how do I write this join?") are AI's job; architect questions are yours.

## What the audience must leave with
1. Fabric is a lakehouse: **you can read and write from anywhere**.
2. All you need on your laptop is **a token** (`az login`), and one SECRET line is the code that uses it. Nothing more.
3. Python is awesome for **ingestion**. Beyond that, **stop writing code**.
4. The logic lives in **SQL**; **dbt only orchestrates** it, run from a **Python notebook** (cheap, about 1 CU/s).
5. The **engine is a choice**: Spark, Warehouse, Polars, DuckDB, Sail.
6. **AI writes the code**; it lives in **GitHub**, deployed with **OIDC**.
7. **Your job: understand the tests.**

No biography, no live demo (animated slides). Cut anything that doesn't serve one of these.

## New opening (supersedes the deck order below)
1. Session title, then the **lakehouse animation** (`lakehouse-animation.html`, full screen in the browser; Space = next step): OneLake as the base,
   compute docking onto it and being swapped, then a laptop outside Azure joining with a token. Ends on "Storage is not the engine."
2. **Real demo notebook** (`../demo.ipynb`): attach the OneLake Iceberg catalog and show all tables with DuckDB and with Polars, on a real lakehouse
   (run and saved with outputs). The old `stop-writing-code.pptx` was rejected and is not used for this part.

## Separate, last deck (not this session)
Its own deck, shown last: "It is 2026. Stop writing code. Life is too short to write code, just learn SQL." Backed by the presenter's actual cost:
`../fabric_cost.png` (Azure cost analysis, Microsoft Fabric, 14-30 Nov 2026: AU$14.74 in total). The title of the opening animation no longer carries the
"stop writing code" line; it belongs to that deck.

## Arc (≈40 min)

1. **Fabric is a lakehouse (5 min)** — open with the architect line. Data sits once as open files in OneLake; you can read and
   write it from anywhere, any engine, any tool. Storage is not the engine. Don't go into lakehouse internals.
   Animation: one table, many tools reading and writing it.
2. **Get a token on your laptop (5 min)** — the most important code in the talk, and it is these two cells and nothing more:
   Cell 1, one cell, as the presenter wrote it (only does anything in Fabric):
   ```python
   try:
       #hack till environement are available
       import notebookutils
       !pip install duckdb --upgrade
       notebookutils.session.restartPython()
   except ImportError:
       pass
   ```
   Cell 2:
   ```python
   import duckdb
   con = duckdb.connect()
   try:
       import notebookutils  # only in Fabric
   except ImportError:
       con.sql("CREATE OR REPLACE SECRET onelake (TYPE azure, PROVIDER credential_chain)")
   ```
   The `try` is only a "am I in Fabric?" check, nothing else. In Fabric you do nothing: the token is already there. Anywhere else
   (laptop, GitHub) one SECRET line with `credential_chain` picks up the identity you already have from `az login` (or OIDC in CI).
   No password, no key, no mounting. Animation: laptop / Fabric / GitHub → one identity → OneLake.
   **The catch (1 min):** unfortunately, running from your laptop is slow, and you pay egress fees because the data leaves Azure.
   So use the laptop for **development only**, never for production pipelines. Production runs next to the data, in a Fabric
   notebook. Same code, different place.
   **Then the catalog (deck slides 8-10):** cell 3 gets the token (Fabric: `notebookutils.credentials.getToken("storage")`; elsewhere
   `AzureCliCredential`). Then attach the OneLake Iceberg catalog and show the tables with **DuckDB** (`ATTACH ... TYPE ICEBERG`,
   `SHOW ALL TABLES`) and with **Polars** (pyiceberg `load_catalog`, `list_tables`, `pl.scan_iceberg`). Same catalog, same token, two engines.
   Not yet run end to end: test both cells before the talk.
3. **Example: data ingestion (6 min)** — Python is awesome. A few lines pull data from the web (files, APIs) and land it in
   OneLake. This is the one legitimate place to write code. Show a small, clean example that works.
4. **Then: stop writing code (5 min)** — start with ONE slide, ONE sentence, no code: "Don't write code." Then the proof: the turn. What happens when you keep going in Python/PySpark: my own pipeline
   (aemo_fabric) shown on screen, copy-pasted functions, magic numbers, hundreds of typed-out columns, `try/except: pass`,
   rules nobody can explain, no tests. "I wrote this. Even I can't maintain it." Python for ingestion; after that,
   just orchestrate SQL statements.
5. **SQL + dbt, only orchestration (6 min)** — a table = one SELECT in a file, readable by a business person. dbt just runs the
   files in order, then the tests. No logic in dbt, none in the notebook: the notebook is a launcher (cheap, about 1 CU/s).
   Animation: notebook → dbt → SQL files → tables → tests.
6. **Pick your engine (4 min)** — same SQL, change one setting: Spark and Warehouse (official Fabric adapters), or open source
   Polars, DuckDB, Sail. Choose on size, cost, support. Optional: one benchmark slide from python-engine/.
7. **AI writes it, GitHub + OIDC ships it (5 min)** — you describe the business rule, AI writes the SQL. Fast, confident,
   sometimes wrong (AI changed the model, then edited the test to match: green build, wrong numbers). Code in GitHub; Actions
   authenticates to Fabric with OIDC, no secrets. Animation: PR → CI runs tests → green → merge → deployed.
8. **Your job: understand the tests (4 min)** — unique key, not null, row counts, freshness, "the newest interval has both power
   and price". Tests are the business rules written down. Review the tests in the PR, not the SQL. Close on the architect line
   and a final slide with the points above.

Total 40 min; trim section 4 and the benchmark slide to leave Q&A.

## Decisions
- Event: DIFINITY (difinity.co.nz), New Zealand, Power BI / Fabric audience.
- No live demo; click animations (animate.ps1 approach from analytics-as-code).
- Fabric dbt adapters are officially supported; state it plainly.
- The spaghetti example is the presenter's own aemo_fabric repo, shown as the bad example. No other project names on slides.
- Token code is the snippet in section 2, exactly as the presenter wrote it (plus `con = duckdb.connect()`).

## Next step
Story sign-off, then build-deck.js, reusing images from the other decks.
