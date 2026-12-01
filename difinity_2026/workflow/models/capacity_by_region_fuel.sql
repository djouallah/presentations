-- Registered generation capacity (MW) by region and fuel.
select
    region,
    fuel,
    count(*)          as units,
    sum(capacity_mw)  as capacity_mw
from {{ ref('stg_units') }}
group by region, fuel
