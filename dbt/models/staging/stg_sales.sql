-- Loyalty baskets, the sales signal we measure lift against.

select
    store_key,
    basket_id,
    sales_date,
    amount_eur
from {{ source('raw', 'loyalty_baskets') }}
where amount_eur > 0
