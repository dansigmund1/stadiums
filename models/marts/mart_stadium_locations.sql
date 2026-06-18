-- mart_stadium_locations.sql
-- All teams with geographic coordinates plus league/division context.
-- Used by the Angular map component and matplotlib geo charts.
 
with base as (
    select * from {{ ref('stg_stadiums') }}
)
 
select
    team_name,
    league,
    division,
    latitude,
    longitude
 
from base
order by league, team_name