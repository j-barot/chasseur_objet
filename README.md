# Chasseur d'objet - Minimal Platform (Proof of Concept)

This is a minimal, self-contained Flask application implementing a "chasseur d'objet" (product hunter) platform where hunters share outbound links that record visits and allow vendors to report sales via a webhook. The platform records visits and sales and computes commissions per hunter.

## Features
- Create hunters (trackers) and get simple dashboards
- `/out/<hunter_id>?target=...` endpoint to record visit and redirect to vendor
- `/sale_callback` webhook for vendors to report sales and amounts (records commission)
- Admin stats page to see visits, sales and commissions

## How it works
1. A hunter creates and shares a special outbound link:
   `https://your-site/out/123?target=https://vendor.com/product/456`
   When a visitor clicks, the platform records the visit and redirects the visitor to `https://vendor.com/product/456?hunter_id=123`.
2. If the vendor implements a callback (server-to-server webhook) to `/sale_callback`, the platform records the sale and calculates commission.

## Quick start (local)
1. Create a Python venv and install requirements:
```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```
2. Run the app:
```bash
export FLASK_APP=app.py
flask run --host=0.0.0.0 --port=5000
```
Or simply:
```bash
python app.py
```
3. Open http://localhost:5000

## API Endpoints
- `GET /` : list hunters and create a new one
- `POST /create_hunter` : create a hunter (form)
- `GET /out/<hunter_id>?target=...` : records visit and redirects to target
- `POST /sale_callback` : vendor webhook to register sale. Params: `hunter_id`, `order_id`, `amount`, `currency` (optional)
- `GET /hunter/<id>` : hunter dashboard (recent visits and sales)
- `GET /admin/stats` : admin aggregated stats

## Notes & Next steps
- This is a minimal PoC. In production you need authentication, CSRF protection, input validation, rate limiting, HTTPS, and vendor verification.
- To automatically attribute sales from vendors without a webhook, you could integrate affiliate redirectors or inject tracking params and parse return URLs if vendor supports it.
- Consider adding payout schedules, KYC for hunters, dispute resolution, and terms of service.

Created for you on 2025-10-05.

## Docker quickstart (local)

Build the Docker image and run with docker-compose (local test):
```bash
# from the project root (where docker-compose.yml is)
docker compose build
docker compose up -d
# open http://localhost:5000
```
The app persists data in `./data/chasseur.db` inside the project folder (mounted).
To stop and remove containers:
```bash
docker compose down
```

Notes:
- The Docker setup uses gunicorn (2 workers) for simple production-like environment.
- For local testing this is sufficient. For production, consider using an RDBMS (Postgres) and a proper reverse proxy (nginx) with HTTPS.
