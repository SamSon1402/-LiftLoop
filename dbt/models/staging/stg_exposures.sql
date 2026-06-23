-- Device-level impressions served during a campaign flight (ESL / e-paper / DOOH).

select
    campaign_id,
    store_key,
    device_id,
    impression_ts,
    date(impression_ts) as impression_date
from {{ source('raw', 'device_impressions') }}
