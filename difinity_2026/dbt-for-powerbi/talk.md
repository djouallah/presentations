# Story: stop writing code, orchestrate SQL statements (40 min, DIFINITY, Power BI audience)

Submitted abstract: "Getting Started with Python Notebooks in Microsoft Fabric" (../abstract.text). Same talk: the answer to
"how do I use Python notebooks?" is "ingest with Python, then stop writing code and orchestrate SQL".

## The pitch
**Stop writing code. Nobody will understand it in a couple of months. Orchestrate SQL statements instead.**
Code rots: the author forgets it, the next person can't read it. SQL statements are short, readable, and outlive the engine.

## What the audience must leave with
1. Fabric is a lakehouse: **you can read and write from anywhere**.
2. All you need on your laptop is **a token** (`az login`), and one SECRET line is the code that uses it. Nothing more.
3. Python is awesome for **ingestion**. Beyond that, **stop writing code**.
4. The logic lives in **SQL**; **dbt only orchestrates** it, run from a **Python notebook** (cheap, about 1 CU/s).
5. The **engine is a choice**: Spark, Warehouse, Polars, DuckDB, Sail.
6. **AI writes the code**; it lives in **GitHub**, deployed with **OIDC**.
7. **Your job: understand the tests.**

No biography. One live demo (the notebook), animations for the rest. Cut anything that doesn't serve one of these.

## The opening: sets the stage (about 10 min)
Everything later in the talk stands on one idea from here: **storage is not the engine**, and **a token is all you need** to reach it.

**1. Animation: "Fabric is a lakehouse"** (`lakehouse-animation.html`, full screen in a browser; Space or click = next, Left = back, R = restart).
No title slide in it; it starts on the lakehouse. Five clicks:
1. **OneLake** rises as the base: one copy of the data, open files (Delta / Iceberg). The tiles carry the real table names of the demo lakehouse.
2. **Compute arrives on top.** Spark; a framed group **DuckDB, Polars, Sail** ("single node · pip install in a Python notebook");
   the **SQL endpoint** and **Power BI** marked *read only* (dashed, data flows one way, up from OneLake).
3. **Data flows**: read and write beams for the engines, read-only beams for SQL endpoint and Power BI. "Every engine works on the same files."
4. **Your laptop**, outside Azure, with a **token**, runs the same three engines (DuckDB, Polars, Sail) against the same OneLake.
   "Your laptop runs the same engines. All it needs is a token."
5. **"Storage is not the engine."**

What to say: the data sits once; engines come and go; some only read; the small engines in a Python notebook are the same ones you can run
on your laptop. Don't explain lakehouse internals.

**2. The catch, said plainly (1 min):** from a laptop it is slow and you pay egress, because the data leaves Azure. The laptop is for
**development only**, never for production pipelines; production runs next to the data, in a Fabric notebook. Same code, different place.

**3. Real demo** (`../demo.ipynb`, run live; saved outputs are the fallback). Same notebook in Fabric and on a laptop, DuckDB only:
1. Fabric-only install cell (upgrade DuckDB, restart Python; does nothing elsewhere).
2. `warehouse = "power/nem.Lakehouse"`: friendly names work, the `.Lakehouse` suffix is required.
3. The token: in Fabric `notebookutils.credentials.getToken("storage")` and the storage secret is already there; on a laptop
   `AzureCliCredential` (your `az login`) plus one `CREATE SECRET`.
4. `ATTACH` the OneLake Iceberg catalog (the iceberg extension autoloads), then `SHOW ALL TABLES`: 25 real tables in `landing` and `mart`.
5. `SELECT * FROM onelake.mart.dim_region`: real data back.
Polars is left out for now: its SQL attaches the catalog (`register_catalog`) but cannot list the tables
(tracked in https://github.com/djouallah/lakehouse_benchmark/issues/3; retest on Polars main).
Before the talk: run the notebook once in Fabric (only the laptop path has been run).

## Separate, last deck (not this session)
Its own deck, shown last: "It is 2026. Stop writing code. Life is too short to write code, just learn SQL." Backed by the presenter's actual cost:
`../fabric_cost.png` (Azure cost analysis, Microsoft Fabric, 14-30 Nov 2026: AU$14.74 in total). The title of the opening animation no longer carries the
"stop writing code" line; it belongs to that deck.

## The close (script)
> AI will write better code than anyone in this room.
> Luckily, AI doesn't understand your business. It doesn't know how to get access to the data. It doesn't know your
> organisation. And most importantly, it doesn't know what your users actually want. Good luck with that.
> So we still have a job. Our job, as Power BI developers, has always been to understand.
> You don't need to be a mechanic to drive a car. From code you need very little: install VS Code, play with Python,
> very basic, just enough for authentication, and write a spec.
> Don't trust AI, and you'll be fine.
> Nothing personal: in finance, the person who approves an invoice is never the person who pays it.
> Same with AI: the one that writes the code is not the one that signs it off.

## Arc (≈40 min)

1-2. **The opening (about 10 min)**: animation, the catch, the live notebook demo. See "The opening" above.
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
   and price". Tests are the business rules written down. Review the tests in the PR, not the SQL. Close on
   "AI writes the code. Your job is to understand." and a final slide with the points above.

Total 40 min; trim section 4 and the benchmark slide to leave Q&A.

## Decisions
- Event: DIFINITY (difinity.co.nz), New Zealand, Power BI / Fabric audience.
- One live demo (`../demo.ipynb`); animations are HTML pages, not PowerPoint.
- Fabric dbt adapters are officially supported; state it plainly.
- The spaghetti example is the presenter's own aemo_fabric repo, shown as the bad example. No other project names on slides.
- The token and attach code is `../demo.ipynb`, as the presenter edited it.

## Next step
Material first (story, demo, animations, screenshots). The deck is built from that material later, only when asked.
