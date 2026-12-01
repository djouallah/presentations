-- Sales (NZ$) and transactions by city, category and month.
select
    city,
    category,
    date_trunc('month', sale_date)  as month,
    count(*)                        as transactions,
    sum(amount)                     as sales
from {{ ref('stg_sales') }}
group by city, category, month
