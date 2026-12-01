-- Amount is never negative.
select * from {{ ref('stg_sales') }} where amount < 0
