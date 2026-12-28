with bronze as (
    select batch_id, ingested_at, payload
    from {{ source('bronze', 'coins_markets') }}
),

moedas as (
    select
        batch_id,
        ingested_at,
        explode(from_json(payload, 'array<struct<id:string,symbol:string,name:string,current_price:double,market_cap:double,market_cap_rank:int,fully_diluted_valuation:double,total_volume:double,high_24h:double,low_24h:double,price_change_24h:double,price_change_percentage_24h:double,market_cap_change_24h:double,market_cap_change_percentage_24h:double,circulating_supply:double,total_supply:double,max_supply:double,ath:double,ath_change_percentage:double,ath_date:string,atl:double,atl_change_percentage:double,atl_date:string,last_updated:string>>')) as m
    from bronze
)

select
    batch_id,
    ingested_at,
    m.id as coin_id,
    m.symbol,
    m.name,
    m.current_price,
    m.market_cap,
    m.market_cap_rank,
    m.fully_diluted_valuation,
    m.total_volume,
    m.high_24h,
    m.low_24h,
    m.price_change_24h,
    m.price_change_percentage_24h,
    m.circulating_supply,
    m.total_supply,
    m.max_supply,
    m.ath,
    m.ath_change_percentage,
    to_timestamp(m.ath_date) as ath_date,
    m.atl,
    m.atl_change_percentage,
    to_timestamp(m.atl_date) as atl_date,
    to_timestamp(m.last_updated) as last_updated
from moedas
where to_timestamp(m.last_updated) >= ingested_at - INTERVAL 7 DAYS
qualify row_number() over (partition by m.id, m.last_updated order by ingested_at desc) = 1