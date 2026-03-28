WITH source AS (
    SELECT
        raw_data,
        loaded_at,
        ROW_NUMBER() OVER (ORDER BY loaded_at DESC) AS rn
    FROM {{ source('raw', 'raw_fixtures') }}
),

latest AS (
    SELECT raw_data
    FROM source
    WHERE rn = 1
),

fixtures AS (
    SELECT
        value AS fixture_data
    FROM latest,
    LATERAL FLATTEN(input => raw_data:fixtures)
)

SELECT
    fixture_data:id::INTEGER                        AS fixture_id,
    fixture_data:event::INTEGER                     AS gameweek,
    fixture_data:team_h::INTEGER                    AS home_team_id,
    fixture_data:team_a::INTEGER                    AS away_team_id,
    fixture_data:team_h_score::INTEGER              AS home_score,
    fixture_data:team_a_score::INTEGER              AS away_score,
    fixture_data:team_h_difficulty::INTEGER         AS home_difficulty,
    fixture_data:team_a_difficulty::INTEGER         AS away_difficulty,
    fixture_data:kickoff_time::TIMESTAMP            AS kickoff_time,
    fixture_data:finished::BOOLEAN                  AS finished,
    fixture_data:started::BOOLEAN                   AS started
FROM fixtures
