-- One row per city, category and month in the result.
select city, category, month, count(*) as n
from {{ ref('sales_by_city') }}
group by city, category, month
having count(*) > 1
