-- Per-store pre-period and flight-period average daily sales, labelled by group.
-- This is the panel the Python estimator (or the Vertex model) consumes.
--
--   exposed  = served impressions during the flight  (campaign_exposure)
--   control  = matched stores that did not            (raw.campaign_control)

with campaigns as (
    select campaign_id, pre_start, pre_end, flight_start, flight_end
    from {{ source('raw', 'campaigns') }}
),

daily as (
    select store_key, sales_date, daily_sales
    from {{ ref('store_daily_sales') }}
),

groups as (
    select campaign_id, store_key, 'exposed' as group_name
    from {{ ref('campaign_exposure') }}
    union all
    select campaign_id, store_key, 'control' as group_name
    from {{ source('raw', 'campaign_control') }}
),

windowed as (
    select
        g.campaign_id,
        g.group_name,
        g.store_key as store_id,
        avg(if(d.sales_date between c.pre_start and c.pre_end, d.daily_sales, null))
            as pre_avg_daily_sales,
        avg(if(d.sales_date between c.flight_start and c.flight_end, d.daily_sales, null))
            as flight_avg_daily_sales
    from groups g
    join campaigns c using (campaign_id)
    join daily d
        on d.store_key = g.store_id
       and d.sales_date between c.pre_start and c.flight_end
    group by 1, 2, 3
)

select *
from windowed
where pre_avg_daily_sales is not null
  and flight_avg_daily_sales is not null
