-- The result adds up: total capacity in the mart equals total capacity of the units.
select m.total as mart_total, u.total as units_total
from (select sum(capacity_mw) as total from {{ ref('capacity_by_region_fuel') }}) m,
     (select sum(capacity_mw) as total from {{ ref('stg_units') }}) u
where abs(m.total - u.total) > 0.001
