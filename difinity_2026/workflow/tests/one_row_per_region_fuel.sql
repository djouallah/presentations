-- One row per region and fuel in the result.
select region, fuel, count(*) as n
from {{ ref('capacity_by_region_fuel') }}
group by region, fuel
having count(*) > 1
