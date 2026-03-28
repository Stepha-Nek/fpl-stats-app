WITH players AS (

    SELECT * FROM {{ ref('int_players_enriched') }}
),

fixtures AS (
    SELECT * FROM {{ ref('stg_fixtures') }}
),

next_gw AS (
    SELECT MIN(gameweek) AS gw
    FROM fixtures
    WHERE finished = FALSE
),

home_fixtures AS (
    SELECT
        f.home_team_id AS team_id,
        f.gameweek,
        f.home_difficulty AS fixture_difficulty,
        'Home' AS home_away
    FROM fixtures f
    INNER JOIN next_gw n ON f.gameweek = n.gw
    WHERE f.finished = FALSE
),

away_fixtures AS (
    SELECT
        f.away_team_id AS team_id,
        f.gameweek,
        f.away_difficulty AS fixture_difficulty,
        'Away' AS home_away
    FROM fixtures f
    INNER JOIN next_gw n ON f.gameweek = n.gw
    WHERE f.finished = FALSE
),

all_fixtures AS (
    SELECT * FROM home_fixtures
    UNION ALL
    SELECT * FROM away_fixtures
)

SELECT
    p.player_id,
    p.display_name,
    p.team_name,
    p.team_short_name,
    p.position_name,
    p.price,
    p.total_points,
    p.form,
    p.points_per_game,
    p.ownership_pct,
    p.goals_scored,
    p.assists,
    p.xg,
    p.xa,
    p.xgi,
    p.xgi_per90,
    p.xg_per90,
    p.xa_per90,
    p.bonus,
    p.ict_index,
    p.status,
    p.chance_of_playing,
    f.gameweek AS next_gameweek,
    f.fixture_difficulty,
    f.home_away,
    ROUND(
    (p.form * 4) +
    (p.xgi_per90 * 8) +
    (p.ict_index * 0.3) +
    (p.points_per_game * 3) +
    ((6 - f.fixture_difficulty) * 1.5) +
    (CASE WHEN f.home_away = 'Home' THEN 2 ELSE 0 END) +
    (p.ownership_pct * 0.1) +
    (CASE WHEN p.position_name = 'Forward' THEN 6 ELSE 0 END) +
    (CASE WHEN p.position_name = 'Midfielder' THEN 4 ELSE 0 END),
2) AS captain_score
FROM players p
INNER JOIN all_fixtures f ON p.team_id = f.team_id
WHERE p.status = 'a'
    AND p.minutes > 0
    AND (p.chance_of_playing IS NULL OR p.chance_of_playing >= 75)
    AND p.position_name != 'Goalkeeper'
ORDER BY captain_score DESC
