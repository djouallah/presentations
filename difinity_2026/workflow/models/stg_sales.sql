-- One row per sale. Spec rules 1 to 5.
select
    transaction_id,
    cast(date as date)                         as sale_date,
    store_id,
    upper(left(trim(city), 1)) || lower(substr(trim(city), 2)) as city,
    category,
    type,
    cast(quantity as integer)                  as quantity,
    try_cast(amount as decimal(10, 2))         as amount
from {{ source('tills', 'sales') }}
where type = 'Sale'
  and store_id <> '-'
