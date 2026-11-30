# Qaryati - Palestinian Villages Knowledge Platform


## Overview

Qaryati is an API-centric backend for structured, source-backed information about Palestinian villages: identity and names, geography, historical population records, history and heritage, agriculture and facilities. Data quality is part of the domain: every population value cites a source, conflicting values are kept and flagged, and every change is audited.

**Stack:** FastAPI, SQLAlchemy 2.0, Alembic, PostgreSQL 16, Docker.  
**Architecture:** layered (API, services, repositories, models); see [docs/architecture.md](docs/architecture.md).  
**Out of scope:** user interface, municipal service management.



## Run

```bash
cp .env.example .env
# Set JWT_SECRET_KEY in .env (32+ characters). Generate one with:
docker run --rm python:3.12-slim python -c "import secrets;print(secrets.token_hex(32))"
docker compose up --build
```

- Swagger: http://localhost:8000/docs
- Health: http://localhost:8000/api/v1/health

## Seed data

```
# Demo data: 8 real villages with illustrative (not official) population values
docker compose exec api python -m app.scripts.seed_demo_data

# Bulk synthetic data for performance tests (k6)
docker compose exec api python -m app.scripts.seed_performance_data
```

Each script has a `--clean` option that removes only its own rows (`demo-village-%` and `seed-village-%`). Both scripts insert with direct SQL, so they do not write audit-log entries.

## Test

```bash
pip install -r requirements.txt
pytest
```

## Database migrations

```bash
docker compose exec api alembic upgrade head      # apply
docker compose exec api alembic downgrade -1      # rollback one step
docker compose exec api alembic revision --autogenerate -m "message"
```

## Authentication

1. Put a strong secret in `.env` (`JWT_SECRET_KEY`, 32+ chars):

   ```bash
   docker run --rm python:3.12-slim python -c "import secrets;print(secrets.token_hex(32))"
   ```

2. Apply migrations:

   ```bash
   docker compose exec api alembic upgrade head
   ```

3. Create the first admin:

   ```bash
   docker compose exec api python -m app.scripts.create_admin --email you@example.com --name "Your Name"
   ```

4. In Swagger (`/docs`): `POST /api/v1/auth/login`, then **Authorize** with the access token.

Roles: `admin`, `editor`, `verifier`, `viewer` (public registration creates `viewer`).

## Permissions

| Action | viewer | verifier | editor | admin |
|---|---|---|---|---|
| Read villages / governorates / stats | yes | yes | yes | yes |
| Create / update villages | | | yes | yes |
| Delete villages | | | | yes |
| Create governorates | | | | yes |
| Read audit log | | | | yes |

## Villages API

`GET /api/v1/villages?q=&governorate_id=&sort=name_ar|name_en|created_at|id&order=asc|desc&page=1&page_size=20`

## Sources & population

| Action | viewer | verifier | editor | admin |
|---|---|---|---|---|
| Read sources / population history | yes | yes | yes | yes |
| Create / update sources | | | yes | yes |
| Add / edit population records | | | yes | yes |
| Change verification status | | yes | | yes |
| Delete population records | | | | yes |

`GET /api/v1/villages/{id}/population?verification_status=&from_year=&to_year=`

## External API: geocoding (Nominatim / OpenStreetMap)

- `GET /api/v1/villages/{id}/location-suggestions` - suggested coordinates for a village (editor/admin)
- `GET /api/v1/geocoding/search?q=Nablus&limit=5` - free-text place search (editor/admin)

Suggestions are never written automatically; apply one with `PATCH /api/v1/villages/{id}`.

Provider settings (all optional): `GEOCODING_BASE_URL`, `GEOCODING_USER_AGENT`, `GEOCODING_TIMEOUT_SECONDS`, `GEOCODING_MAX_RETRIES`.

Design: [docs/adr/006-external-geocoding-integration.md](docs/adr/006-external-geocoding-integration.md).

## Names, relations and geography

| Action | viewer | verifier | editor | admin |
|---|---|---|---|---|
| Read names / nearby places | yes | yes | yes | yes |
| Add / edit names, add nearby places | | | yes | yes |
| Delete names / nearby places | | | | yes |

- `GET|POST /api/v1/villages/{id}/names`, `PATCH|DELETE .../names/{name_id}`
- `GET|POST /api/v1/villages/{id}/nearby`, `DELETE .../nearby/{relation_id}`
- `elevation_m` and `area_km2` are regular optional fields of `POST|PATCH /api/v1/villages`.

## History, landmarks, heritage, economy, facilities

Under `/api/v1/villages/{id}/`: `events` (timeline, `?from_year=&to_year=`), `landmarks` (`?category=`), `heritage` (`?category=`), `economy` (`?category=`), `facilities` (`?facility_type=`).

Each supports `GET`, `POST`, `PATCH /{item_id}` and `DELETE /{item_id}`; every item can cite a `source_id`.

| Action | viewer | verifier | editor | admin |
|---|---|---|---|---|
| Read | yes | yes | yes | yes |
| Create / update | | | yes | yes |
| Delete | | | | yes |

## Testing

```bash
pip install -r requirements.txt
pytest -m unit          # fast, no DB, no network
pytest -m integration   # HTTP API + in-memory SQLite
pytest --cov=app        # everything + coverage gate (>= 90%)
```

Strategy and trade-offs: [docs/testing-strategy.md](docs/testing-strategy.md) (ADR-009).

Developer conventions: [docs/developer-guide.md](docs/developer-guide.md).


## Documentation

| Topic | Where |
|---|---|
| Project wiki (overview, architecture, ERD, API design, security, performance, ADRs) | [Wiki](https://github.com/basmalahd/Qaryati_Project/wiki) |
| System overview and architecture | [docs/architecture.md](docs/architecture.md) |
| Database schema (ERD) | [docs/erd.md](docs/erd.md) |
| API conventions, auth flow, error model, roles | [docs/api.md](docs/api.md) |
| OpenAPI spec / Postman collection | [docs/api/openapi.json](docs/api/openapi.json), [docs/api/qaryati.postman_collection.json](docs/api/qaryati.postman_collection.json) |
| Engineering decisions register | [docs/engineering-decisions.md](docs/engineering-decisions.md) |
| Architecture Decision Records | [docs/adr/](docs/adr/) |
| Testing strategy | [docs/testing-strategy.md](docs/testing-strategy.md) |
| Performance testing and optimization (k6, before/after results) | [docs/performance.md](docs/performance.md) |
| Security and deployment (configuration, production setup) | [docs/security-and-deployment.md](docs/security-and-deployment.md) |
| Production-like validation report | [docs/production-validation-report.md](docs/production-validation-report.md) |
| Developer conventions / workflow | [docs/developer-guide.md](docs/developer-guide.md), [CONTRIBUTING.md](CONTRIBUTING.md) |
