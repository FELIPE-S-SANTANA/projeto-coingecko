select coin_id, last_updated, count(*) as n
from {{ ref('coins_markets') }}
group by coin_id, last_updated
having count(*) > 1