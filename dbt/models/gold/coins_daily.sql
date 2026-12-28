select
    coin_id,
    to_date(last_updated) as price_date,
    avg(current_price) as avg_price,
    min(current_price) as min_price,
    max(current_price) as max_price,
    count(*) as snapshots
from {{ ref('coins_markets') }}
group by coin_id, to_date(last_updated)