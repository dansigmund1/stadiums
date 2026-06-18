-- mart_teams_by_league.sql
-- One row per league with team count and list.
-- Materialized as a table — queried directly by the FastAPI backend.
 
with base as (
    select * from {{ ref('stg_stadiums') }}
)
 
select
    league,
    count(*)                                            as team_count,
    listagg(team_name, ', ') within group (order by team_name)
                                                        as teams
 
from base
group by league
order by team_count desc