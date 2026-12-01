-- Capacity is never negative.
select * from {{ ref('stg_units') }} where capacity_mw < 0
