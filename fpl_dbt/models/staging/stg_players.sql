WITH source AS (
    SELECT
        raw_data,
        loaded_at,
        ROW_NUMBER() OVER (ORDER BY loaded_at DESC) AS rn
    FROM {{ source('raw', 'raw_bootstrap') }}
),

latest AS (
    SELECT raw_data
    FROM source
    WHERE rn = 1
),

players AS (
    SELECT
        value AS player_data
    FROM latest,
    LATERAL FLATTEN(input => raw_data:elements)
)

SELECT
    player_data:id::INTEGER                     AS player_id,
    player_data:first_name::STRING              AS first_name,
    player_data:second_name::STRING             AS second_name,
    player_data:web_name::STRING                AS display_name,
    player_data:team::INTEGER                   AS team_id,
    player_data:element_type::INTEGER           AS position_id,
    player_data:now_cost::FLOAT / 10            AS price,
    player_data:total_points::INTEGER           AS total_points,
    player_data:form::FLOAT                     AS form,
    player_data:points_per_game::FLOAT          AS points_per_game,
    player_data:selected_by_percent::FLOAT      AS ownership_pct,
    player_data:goals_scored::INTEGER           AS goals_scored,
    player_data:assists::INTEGER                AS assists,
    player_data:clean_sheets::INTEGER           AS clean_sheets,
    player_data:expected_goals::FLOAT           AS xg,
    player_data:expected_assists::FLOAT         AS xa,
    player_data:expected_goal_involvements::FLOAT AS xgi,
    player_data:minutes::INTEGER                AS minutes,
    player_data:bonus::INTEGER                  AS bonus,
    player_data:influence::FLOAT                AS influence,
    player_data:creativity::FLOAT               AS creativity,
    player_data:threat::FLOAT                   AS threat,
    player_data:ict_index::FLOAT                AS ict_index,
    player_data:status::STRING                  AS status,
    player_data:chance_of_playing_next_round::INTEGER AS chance_of_playing,
    -- Per 90 stats
    CASE WHEN player_data:minutes::INTEGER > 0
        THEN ROUND((player_data:expected_goal_involvements::FLOAT / player_data:minutes::INTEGER) * 90, 2)
        ELSE 0 END                              AS xgi_per90,

    CASE WHEN player_data:minutes::INTEGER > 0
        THEN ROUND((player_data:expected_goals::FLOAT / player_data:minutes::INTEGER) * 90, 2)
        ELSE 0 END                              AS xg_per90,

    CASE WHEN player_data:minutes::INTEGER > 0
        THEN ROUND((player_data:expected_assists::FLOAT / player_data:minutes::INTEGER) * 90, 2)
        ELSE 0 END                              AS xa_per90
    FROM players

