from fastapi import FastAPI, HTTPException
import httpx
import boto3
import json
import uuid
from datetime import datetime

app = FastAPI(title="FPL Data Ingestion API")

s3 = boto3.client("s3", region_name="eu-west-1")
BUCKET_NAME = "fpl-raw-data-bucket"

FPL_BASE_URL = "https://fantasy.premierleague.com/api"

def upload_to_s3(data: dict, source: str):
    """Upload raw JSON data to S3"""
    key = f"raw/{source}/{datetime.utcnow().date()}/{uuid.uuid4()}.json"
    s3.put_object(
        Bucket=BUCKET_NAME,
        Key=key,
        Body=json.dumps(data, default=str),
        ContentType="application/json"
    )
    return key

@app.get("/health")
async def health():
    return {"status": "healthy", "timestamp": datetime.utcnow()}

@app.post("/ingest/bootstrap")
async def ingest_bootstrap():
    """
    Ingest general FPL data including:
    - All players and their season stats
    - All teams
    - All gameweeks
    """
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{FPL_BASE_URL}/bootstrap-static/",
                timeout=30.0
            )
            response.raise_for_status()
            data = response.json()

        # Upload full response
        key = upload_to_s3(data, "bootstrap")

        return {
            "status": "success",
            "key": key,
            "players_count": len(data.get("elements", [])),
            "teams_count": len(data.get("teams", [])),
            "gameweeks_count": len(data.get("events", []))
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/ingest/fixtures")
async def ingest_fixtures():
    """
    Ingest all FPL fixtures including:
    - Past results
    - Upcoming fixtures
    - Fixture difficulty ratings
    """
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{FPL_BASE_URL}/fixtures/",
                timeout=30.0
            )
            response.raise_for_status()
            data = response.json()

        key = upload_to_s3({"fixtures": data}, "fixtures")

        return {
            "status": "success",
            "key": key,
            "fixtures_count": len(data)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/ingest/player/{player_id}")
async def ingest_player(player_id: int):
    """
    Ingest detailed stats for a specific player including:
    - Gameweek by gameweek history
    - xG, xA, minutes, goals, assists
    - Fixture history
    """
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{FPL_BASE_URL}/element-summary/{player_id}/",
                timeout=30.0
            )
            response.raise_for_status()
            data = response.json()

        key = upload_to_s3(
            {"player_id": player_id, "data": data},
            f"players/{player_id}"
        )

        return {
            "status": "success",
            "key": key,
            "player_id": player_id,
            "gameweeks_count": len(data.get("history", []))
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/ingest/gameweek/{gw}")
async def ingest_gameweek(gw: int):
    """
    Ingest live gameweek data including:
    - Real time points
    - Bonus points
    - Player performance in current gameweek
    """
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{FPL_BASE_URL}/event/{gw}/live/",
                timeout=30.0
            )
            response.raise_for_status()
            data = response.json()

        key = upload_to_s3(
            {"gameweek": gw, "data": data},
            f"gameweeks/gw{gw}"
        )

        return {
            "status": "success",
            "key": key,
            "gameweek": gw,
            "players_count": len(data.get("elements", []))
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/ingest/all")
async def ingest_all():
    """
    Ingest all FPL data in one call:
    - Bootstrap (players, teams, gameweeks)
    - Fixtures
    """
    results = {}

    bootstrap = await ingest_bootstrap()
    results["bootstrap"] = bootstrap

    fixtures = await ingest_fixtures()
    results["fixtures"] = fixtures

    return {
        "status": "success",
        "results": results,
        "timestamp": datetime.utcnow()
    }
