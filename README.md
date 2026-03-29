# ⚽ FPL Captain Picker — End-to-End Data Pipeline

A production-style data engineering project that ingests Fantasy Premier League data, transforms it through a modern data stack, and serves captain recommendations via an interactive dashboard.

---

## Live Dashboard

🔗 [View the FPL Captain Picker on Streamlit](https://your-app-url.streamlit.app)

---

## Architecture

```
FPL API → FastAPI (EC2) → S3 → Snowpipe → Snowflake → dbt → Streamlit
                                                          ↑
                                                    Terraform (IaC)
```

| Layer | Technology | Purpose |
|---|---|---|
| Ingestion API | FastAPI + Docker | Pulls data from FPL API, uploads to S3 |
| Storage | AWS S3 | Raw data landing zone |
| Auto-ingestion | Snowpipe | Event-driven load from S3 to Snowflake |
| Data Warehouse | Snowflake | Stores raw and transformed data |
| Transformation | dbt Core | Unpacks JSON, builds analytical models |
| Orchestration | GitHub Actions | Scheduled dbt runs |
| Dashboard | Streamlit | Interactive captain picker UI |
| Infrastructure | Terraform | Provisions all AWS resources as code |

---

## Project Structure

```
fpl-stats-app/
├── terraform/              # AWS infrastructure as code
│   ├── main.tf             # EC2, S3, IAM, security groups
│   ├── variables.tf        # Input variables
│   ├── outputs.tf          # EC2 IP, S3 bucket name
│   └── backend.tf          # Remote state in S3
├── fastapi/                # Data ingestion service
│   ├── main.py             # API endpoints
│   ├── Dockerfile          # Container definition
│   └── requirements.txt
├── fpl_dbt/                # dbt transformation project
│   └── models/
│       ├── staging/        # Raw JSON unpacking
│       │   ├── stg_players.sql
│       │   ├── stg_fixtures.sql
│       │   └── sources.yml
│       ├── intermediate/   # Business logic
│       │   └── int_players_enriched.sql
│       └── marts/          # Final analytical tables
│           └── mart_captain_picks.sql
├── streamlit/              # Dashboard application
│   ├── app.py
│   └── requirements.txt
└── .github/
    └── workflows/          # CI/CD pipelines
```

---

## Data Pipeline

### 1. Ingestion (FastAPI)
A FastAPI application running on AWS EC2 pulls data from the official FPL API:

- `POST /ingest/bootstrap` — all players, teams, gameweeks
- `POST /ingest/fixtures` — all season fixtures
- `POST /ingest/players/history` — gameweek-by-gameweek player stats
- `POST /ingest/gameweek/{gw}` — live gameweek data
- `POST /ingest/all` — full ingestion in one call

Raw JSON is uploaded to S3 with the structure:
```
fpl-raw-data-bucket/
└── raw/
    ├── bootstrap/{date}/{uuid}.json
    ├── fixtures/{date}/{uuid}.json
    └── player_history/{player_id}/{date}/{uuid}.json
```

### 2. Auto-ingestion (Snowpipe)
S3 event notifications trigger Snowpipe automatically when new files land. Data flows into Snowflake within seconds of upload — no manual intervention required.

### 3. Transformation (dbt)
Three-layer dbt model structure:

**Staging** — unpacks raw VARIANT JSON into typed columns using Snowflake's semi-structured data support (LATERAL FLATTEN, colon notation)

**Intermediate** — joins players with teams and positions, calculates per-90 metrics (xGI/90, xG/90, xA/90)

**Marts** — builds the final `mart_captain_picks` table with a weighted captain score formula combining:
- Form (last 5 gameweeks)
- xGI per 90 minutes
- ICT index
- Points per game
- Fixture difficulty rating
- Home/away advantage
- Ownership percentage
- Position bonus (Forwards and Midfielders weighted higher)

### 4. Dashboard (Streamlit)
Interactive dashboard with:
- Top captain recommendation with key metrics
- Filterable captain picks table (by position and price)
- Captain score bar chart (top 10)
- Form vs xGI per 90 scatter plot

---

## Infrastructure (Terraform)

All AWS resources are provisioned via Terraform:

- **EC2 t2.micro** — FastAPI server (free tier)
- **S3 bucket** — raw data landing zone with versioning
- **IAM role** — EC2 to S3 access (least privilege)
- **IAM role** — Snowflake to S3 access for Snowpipe
- **Security group** — port 8000 (FastAPI) and 22 (SSH)
- **Elastic IP** — fixed public IP for EC2
- **S3 backend** — remote Terraform state storage

To deploy infrastructure:
```bash
cd terraform
terraform init
terraform plan
terraform apply
```

---

## Local Development

### Prerequisites
- AWS CLI configured
- Terraform installed
- Python 3.11+
- Snowflake account
- dbt-snowflake installed

### Setup
```bash
# Clone the repo
git clone https://github.com/yourusername/fpl-stats-app.git
cd fpl-stats-app

# Install dbt
pip install dbt-snowflake

# Configure dbt profile
vim ~/.dbt/profiles.yml

# Run dbt models
cd fpl_dbt
dbt run

# Run Streamlit locally
cd ../streamlit
pip install -r requirements.txt
streamlit run app.py
```

### Streamlit secrets (local)
Create `streamlit/.streamlit/secrets.toml`:
```toml
[snowflake]
account = "your-account"
user = "your-username"
password = "your-password"
```

---

## FPL API

Data sourced from the official Fantasy Premier League API — free, no authentication required:

| Endpoint | Data |
|---|---|
| `/bootstrap-static/` | Players, teams, gameweeks |
| `/fixtures/` | All season fixtures |
| `/element-summary/{id}/` | Player gameweek history |
| `/event/{gw}/live/` | Live gameweek points |

---

## Captain Score Formula

```
Captain Score =
  (form × 4) +
  (xGI per 90 × 8) +
  (ICT index × 0.3) +
  (points per game × 3) +
  ((6 - fixture difficulty) × 1.5) +
  (home bonus: +2) +
  (ownership % × 0.1) +
  (Forward bonus: +6) +
  (Midfielder bonus: +4)
```

> **Note:** This is a weighted heuristic formula. A machine learning model (XGBoost) is planned as a second phase to predict expected points using historical gameweek data.

---

## Roadmap

- [x] FastAPI ingestion service
- [x] AWS infrastructure via Terraform
- [x] Snowpipe auto-ingestion
- [x] dbt transformation models
- [x] Streamlit dashboard
- [ ] Player gameweek history ingestion
- [ ] XGBoost model for points prediction
- [ ] ML captain picks alongside formula picks
- [ ] GitHub Actions scheduled ingestion
- [ ] dbt tests and data quality checks

---

## Tech Stack

`Python` `FastAPI` `Docker` `AWS EC2` `AWS S3` `AWS IAM` `Snowflake` `Snowpipe` `dbt` `Streamlit` `Terraform` `GitHub Actions` `Plotly`

---

## Author

**Nneka Oguh**
[GitHub](https://github.com/StephaNek) · [LinkedIn](https://linkedin.com/in/your-profile)

---

*Data sourced from the official FPL API. This project is for educational and portfolio purposes.*
