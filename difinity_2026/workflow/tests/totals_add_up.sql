-- The result adds up: total sales in the mart equal total sales of the transactions.
select m.total as mart_total, s.total as sales_total
from (select sum(sales) as total from {{ ref('sales_by_city') }}) m,
     (select sum(amount) as total from {{ ref('stg_sales') }}) s
where abs(m.total - s.total) > 0.001
