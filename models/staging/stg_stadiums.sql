-- stg_stadiums.sql
-- Cleans and standardizes the raw stadiums source.
-- Materialized as a view on top of RAW.RAW_STADIUMS.
 
with source as (
    select * from {{ source('raw', 'raw_stadiums') }}
),
 
cleaned as (
    select
        -- identifiers
        trim(TEAM)                          as team_name,
 
        -- league / division
        trim(upper(LEAGUE))                 as league,
        trim(DIVISION)                      as division,
 
        -- geography
        LAT                                 as latitude,
        LONG                                as longitude,
 
        -- metadata
        _LOADED_AT                          as loaded_at
 
    from source
    where
        TEAM     is not null
        and LAT  is not null
        and LONG is not null
)
 
select * from cleaned