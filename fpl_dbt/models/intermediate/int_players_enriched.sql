WITH players AS (
    SELECT * FROM {{ ref('stg_players') }}
),

teams AS (
    SELECT
        value AS team_data
    FROM (
        SELECT
            raw_data,
            ROW_NUMBER() OVER (ORDER BY loaded_at DESC) AS rn
        FROM {{ source('raw', 'raw_bootstrap') }}
    ) latest,
    LATERAL FLATTEN(input => raw_data:teams)
    WHERE rn = 1
),

teams_clean AS (
    SELECT
        team_data:id::INTEGER       AS team_id,
        team_data:name::STRING      AS team_name,
        team_data:short_name::STRING AS team_short_name
    FROM teams
),

positions AS (
    SELECT 1 AS position_id, 'Goalkeeper' AS position_name UNION ALL
    SELECT 2, 'Defender' UNION ALL
    SELECT 3, 'Midfielder' UNION ALL
    SELECT 4, 'Forward'
)

SELECT
    p.player_id,
    p.team_id,
    p.display_name,
    p.first_name,
    p.second_name,
    t.team_name,
    t.team_short_name,
    pos.position_name,
    p.price,
    p.total_points,
    p.form,
    p.points_per_game,
    p.ownership_pct,
    p.goals_scored,
    p.assists,
    p.clean_sheets,
    p.xg,
    p.xa,
    p.xgi,
    p.minutes,
    p.bonus,
    p.influence,
    p.creativity,
    p.threat,
    p.ict_index,
    p.status,
    p.chance_of_playing,
    p.xgi_per90,
    p.xg_per90,
    p.xa_per90
FROM players p
LEFT JOIN teams_clean t ON p.team_id = t.team_id
LEFT JOIN positions pos ON p.position_id = pos.position_id
