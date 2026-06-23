-- Daily sales per store: the panel both groups are measured on.

select
    store_key,
    sales_date,
    sum(amount_eur) as daily_sales
from {{ ref('stg_sales') }}
group by store_key, sales_date
