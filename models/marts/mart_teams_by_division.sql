-- mart_teams_by_division.sql
-- One row per league + division with team count.
-- Used for division breakdown charts in the Angular dashboard.
 
with base as (
    select * from {{ ref('stg_stadiums') }}
)
 
select
    league,
    division,
    count(*)                                            as team_count,
    listagg(team_name, ', ') within group (order by team_name)
                                                        as teams
 
from base
group by league, division
order by league, team_count desc