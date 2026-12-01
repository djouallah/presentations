# Spec: sales by city

## What I have
A CSV in OneLake: `workshop/demo.Lakehouse/Files/stores/sales.csv`, the till export of a coffee chain with six stores in New Zealand.
One row per transaction: id, date, store, city, category, type, quantity, amount (NZ$).

## What I want
A table for a Power BI report: **sales (NZ$) and transactions by city, category and month**.
Written to the `demo` lakehouse, schema `mart`.

## Business rules
1. A transaction is identified by its `transaction_id`.
2. Sales only. Keep `Sale` rows and drop `Fulfilment` rows. A click-and-collect order is logged once by the till
   (`Sale`) and once by the warehouse (`Fulfilment`), so counting both would count it twice.
3. Till test transactions have no store (`store_id` is `-`): leave them out.
4. City names are tidied: `Auckland`, `auckland ` and `AUCKLAND` are the same city.
5. `amount` of `-` means unknown: keep the transaction, amount null, never zero.

## How it's built and shipped
- Everything lives in git, from the first commit: the spec, the SQL, the tests.
- dbt runs the SQL on Polars and writes Delta tables to the `demo` lakehouse.
- Deployed to Fabric with the Fabric CLI, one script (`deploy.ps1`): copy the project to the lakehouse Files,
  `fab deploy` the notebook and the pipeline, run it.
- The pipeline runs daily, with a timeout.

## How I'll know it's right (the tests, written before any model)
- every transaction appears once (id unique, never null)
- no `Fulfilment` rows in the sales
- every sale has a store, and the city is one of the six store cities
- amount is never negative
- one row per city, category and month in the result
- the result adds up: total sales in the mart equal total sales of the transactions
