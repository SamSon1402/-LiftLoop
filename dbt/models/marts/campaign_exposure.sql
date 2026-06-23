-- A store is 'exposed' for a campaign if it served any impression during the flight.

select distinct
    campaign_id,
    store_key
from {{ ref('stg_exposures') }}
