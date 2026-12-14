# AssetFlow — Smart IT Asset & Subscription Management

An internal technology management application built for the PayAssured Full Stack Internship assignment. AssetFlow centralizes employee equipment, software subscriptions, recurring technology expenses, license utilization and upcoming renewals in one workspace.

![Technology dashboard](screenshots/01-dashboard.png)

## Features

- **Employees:** create and edit records, filter by department and status, search the directory, and view assigned equipment. Employee IDs and email addresses are unique.
- **IT assets:** register and edit inventory, search by name, asset ID or serial number, filter by category, status or employee, and sort by purchase price or date. Assign available equipment to active employees and return it to inventory.
- **Subscriptions:** register and edit software subscriptions, manage billing cycles, costs, licenses, status, renewal dates and auto-renewal preferences. Renew active subscriptions using calendar-based date arithmetic.
- **Financial analytics:** monthly and annual recurring expenses, license utilization, unused licenses and estimated monthly unused-license cost.
- **Dashboard:** 12 dynamically calculated metrics, spending by subscription category, asset distributions by category and status, upcoming renewals and warranty expirations.
- **Developer experience:** OpenAPI/Swagger, Alembic migrations, fictional seed data, automated API and financial tests, PostgreSQL concurrency test, Docker Compose for the database and reproducible dependency lock files.

## Technology stack

| Layer | Technologies |
|---|---|
| Frontend | Next.js App Router, React, TypeScript, Tailwind CSS, custom reusable UI components, TanStack Query, React Hook Form, Zod, Recharts, Lucide React |
| Backend | Python 3.12, FastAPI, Uvicorn, Pydantic, SQLAlchemy, Psycopg, python-dateutil |
| Database | PostgreSQL 17, Alembic |
| Quality & tooling | Pytest, HTTPX, pytest-cov, Ruff, Prettier, uv, npm, Docker Compose |

## Architecture

```mermaid
flowchart LR
    UI[Next.js frontend] -->|REST / JSON| API[FastAPI routers]
    API --> S[Service layer]
    S --> R[Repository layer]
    R --> ORM[SQLAlchemy session]
    ORM --> DB[(PostgreSQL)]
    API -.-> P[Pydantic schemas]
    S -.-> F[Financial and date utilities]
    M[Alembic migrations] --> DB
```

The application follows a modular monolithic architecture. Routers handle HTTP requests, schemas validate input and serialize output, services enforce business rules, and repositories perform database queries. Each API request receives its own database session. The frontend accesses the backend through a centralized API client and uses query caching and invalidation to keep displayed records current.

See [architecture and database design](docs/ARCHITECTURE.md) and [assignment checklist](docs/REQUIREMENTS.md).

## Project structure

```text
smart-it-management/
├── backend/
│   ├── app/
│   │   ├── core/           # Environment configuration
│   │   ├── db/             # SQLAlchemy engine and sessions
│   │   ├── models/         # Relational entities and enums
│   │   ├── schemas/        # Request and response validation
│   │   ├── repositories/   # Database operations and aggregations
│   │   ├── services/       # Business rules and transactions
│   │   ├── routers/        # REST endpoints
│   │   ├── utils/          # Money and calendar calculations
│   │   └── main.py         # Application and router registration
│   ├── alembic/            # Database migrations
│   ├── scripts/seed.py     # Fictional sample data
│   ├── tests/              # Unit, API and concurrency tests
│   ├── alembic.ini
│   ├── pyproject.toml
│   ├── requirements.txt     # Runtime dependencies (pip)
│   ├── requirements-dev.txt # Runtime and test dependencies (pip)
│   └── uv.lock
├── frontend/
│   ├── app/                # Eight application routes
│   ├── components/         # Forms, screens and shared UI
│   ├── lib/                # API client, formatting and types
│   ├── .env.example
│   ├── package.json
│   └── package-lock.json
├── docs/
├── screenshots/
├── docker-compose.yml      # PostgreSQL service
├── .env.example
├── .gitignore
└── README.md
```

## Local setup

### Prerequisites

- Git
- Python 3.12 with pip, or [uv](https://docs.astral.sh/uv/getting-started/installation/) (recommended)
- Node.js 22 or later and npm
- Docker Engine or Docker Desktop (with Docker Compose v2)
- Free ports: 3000 (frontend), 8000 (API), 5434 (local database)

### 1. Clone and configure

```bash
git clone https://github.com/Amit23ds/smart-it-management.git
cd smart-it-management
cp .env.example .env
```

Edit the root `.env`. Replace `your_password` in **both** `POSTGRES_PASSWORD` and `DATABASE_URL` with the same local password. If the password contains reserved URL characters, URL-encode it in `DATABASE_URL`. Keep `.env` private.

### 2. Start PostgreSQL and initialize the schema

From the repository root:

```bash
docker compose up -d
docker compose ps
```

Wait for PostgreSQL to report healthy. Compose creates the `smart_it_db` database and `smart_it_user` role on first initialization of a fresh database volume. The database listens on `127.0.0.1:5434` by default; no separate host PostgreSQL installation is necessary.

Choose **one** backend installation method below.

**Option A — uv (recommended):**

```bash
cd backend
uv sync --locked
uv run alembic upgrade head
uv run python -m scripts.seed
```

**Option B — pip (without uv):**

```bash
cd backend
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m alembic upgrade head
python -m scripts.seed
```

On Windows PowerShell, activate the environment with `.venv\Scripts\Activate.ps1`. Use the same installation method for the remaining backend commands.

Alembic creates the schema and constraints. The seed script supplies **5 employees, 10 assets and 8 subscriptions**, spanning different statuses, categories and billing cycles, including upcoming renewals and warranty expirations. Sample names and costs are fictional. The script skips matching existing seed records; it does not reset edited data. Dates are relative to the day the script runs.

### 3. Start the backend

From `backend/`:

```bash
# uv installation
uv run uvicorn app.main:app --reload
```

Or, with the pip virtual environment activated:

```bash
python -m uvicorn app.main:app --reload
```

- API: <http://localhost:8000>
- Swagger UI: <http://localhost:8000/docs>
- OpenAPI JSON: <http://localhost:8000/openapi.json>
- Database health: <http://localhost:8000/health/db>

### 4. Start the frontend

In another terminal, from the repository root:

```bash
cd frontend
cp .env.example .env.local
npm ci
npm run dev -- --port 3000
```

Open <http://localhost:3000>. No login is required for the local demo.

For a production-mode local frontend:

```bash
npm run typecheck
npm run build
npm run start -- --port 3000
```

Stop the development server before starting the production server. Rebuild when changing `NEXT_PUBLIC_API_URL` for production.

## Environment variables

| Variable | Location | Purpose / example |
|---|---|---|
| `APP_NAME` | Root `.env` | API display name |
| `APP_VERSION` | Root `.env` | API version |
| `DEBUG` | Root `.env` | `false` for normal use |
| `POSTGRES_DB` | Root `.env` | `smart_it_db` |
| `POSTGRES_USER` | Root `.env` | `smart_it_user` |
| `POSTGRES_PASSWORD` | Root `.env` | Local password, not committed |
| `POSTGRES_PORT` | Root `.env` | `5434` |
| `DATABASE_URL` | Root `.env` | `postgresql+psycopg://smart_it_user:your_password@localhost:5434/smart_it_db` |
| `CORS_ORIGINS` | Root `.env` | `["http://localhost:3000"]` |
| `NEXT_PUBLIC_API_URL` | `frontend/.env.local` | `http://localhost:8000` |
| `TEST_DATABASE_URL` | Shell for tests | Separate `smart_it_test_db` connection URL |

Only the example files are version controlled. No external paid APIs or API keys are needed. If you change the database port, update the connection URLs as well. If the frontend origin changes, update CORS and restart the API. Existing PostgreSQL volumes keep their initialized database credentials; changing `.env` alone does not rotate those credentials.

## REST API reference

All request bodies and responses are JSON. The numeric `id` used in paths is the database primary key, distinct from the user-facing `employee_id` or `asset_code`.

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/employees` | Create employee |
| GET | `/employees` | List and filter employees |
| GET | `/employees/{id}` | Retrieve employee |
| PATCH | `/employees/{id}` | Update employee |
| POST | `/assets` | Register asset |
| GET | `/assets` | Search, filter and sort assets |
| GET | `/assets/{id}` | Retrieve asset and assignment |
| PATCH | `/assets/{id}` | Update asset details/status |
| POST | `/assets/{id}/assign` | Assign asset to an active employee |
| POST | `/assets/{id}/unassign` | Return asset to inventory |
| POST | `/subscriptions` | Register subscription |
| GET | `/subscriptions` | Search, filter and sort subscriptions |
| GET | `/subscriptions/{id}` | Retrieve subscription and calculated costs |
| PATCH | `/subscriptions/{id}` | Update subscription |
| POST | `/subscriptions/{id}/renew` | Advance active subscription renewal date |
| GET | `/dashboard/summary` | All 12 summary metrics |
| GET | `/dashboard/expenses` | Expense, asset and utilization breakdowns |
| GET | `/dashboard/upcoming-renewals` | Upcoming renewals and warranty expirations |

Additional system endpoints: `GET /`, `GET /health`, `GET /health/db`.

### Query parameters

| Collection | Supported parameters |
|---|---|
| `/employees` | `department`, `employment_status`, `offset`, `limit` |
| `/assets` | `category`, `status`, `assigned_employee_id`, `search`, `sort_by`, `sort_order`, `offset`, `limit` |
| `/subscriptions` | `category`, `status`, `billing_cycle`, `search`, `sort_by`, `sort_order`, `offset`, `limit` |

List endpoints default to 100 records, with a maximum page size of 200. `sort_order` accepts `asc` and `desc`. Asset sort fields are `purchase_price`, `purchase_date`, `created_at`; subscription sort fields are `subscription_cost`, `next_renewal_date`, `created_at`.

### Example requests

```bash
curl 'http://localhost:8000/assets?category=Laptop&status=Available'
curl 'http://localhost:8000/subscriptions?status=Active&billing_cycle=Yearly'
curl http://localhost:8000/dashboard/summary
```

Create an employee:

```bash
curl -X POST http://localhost:8000/employees \
  -H 'Content-Type: application/json' \
  -d '{"employee_id":"EMP-DEMO","employee_name":"Demo Employee","email":"demo@example.com","department":"Engineering","employment_status":"Active"}'
```

Assign an available asset (replace the example IDs with actual numeric IDs):

```bash
curl -X POST http://localhost:8000/assets/3/assign \
  -H 'Content-Type: application/json' \
  -d '{"employee_id":1}'
```

Status codes: `201` for creation, `200` for successful reads/updates/actions, `404` for missing records, `409` for duplicates or conflicting business states, and `422` for validation errors. See Swagger UI for full schemas and interactive requests. Dates use `YYYY-MM-DD`; decimal monetary response fields are serialized as strings.

## Business logic

### Employee and asset integrity

- Employee IDs and email addresses are unique. Email addresses are normalized to lowercase by the API.
- Asset codes are unique, purchase prices must be positive, and warranty dates cannot precede purchase dates.
- Newly created assets default to Available. Only available assets can be assigned and only active employees can receive new assignments.
- Assignment sets the employee foreign key and status to Assigned; unassignment clears it and sets status to Available. An assigned asset must be returned before changing to another status. Existing assignments are retained if an employee is deactivated.
- PostgreSQL row locks (`SELECT FOR UPDATE`) serialize competing assignments. The service locks the asset and target employee before validating eligibility. A database check constraint also enforces consistency between assignment status and the nullable employee foreign key.

### Subscription renewal and licensing

- Costs and purchased license counts must be positive. Used licenses must be between zero and the purchased count. The renewal date cannot precede the start date.
- Renewal is allowed only for Active subscriptions. A renewal advances the stored renewal date by 1, 3, 6 or 12 calendar months, depending on the billing cycle. Month-end and leap-year dates are handled with `relativedelta`.
- Auto-renewal is informational. No actual payment is processed and no scheduled renewal task runs.

### Financial formulas (INR)

Let `C` be the subscription cost per billing cycle, `m` the number of months in that cycle, `T` total licenses and `U` used licenses.

| Metric | Formula |
|---|---|
| Monthly equivalent | `C / m` |
| Annual equivalent | `C * (12 / m)` |
| Unused licenses | `T - U` |
| License utilization (%) | `(U / T) * 100` |
| Estimated monthly unused-license cost | `(C / m) * (T - U) / T` |

Billing months: Monthly = 1, Quarterly = 3, Half-Yearly = 6, Yearly = 12. Utilization strictly below 50% is flagged as low. Monetary calculations use Python `Decimal` and PostgreSQL `NUMERIC`, with half-up rounding to two decimal places at the response boundary. Totals are aggregated before final rounding. Unused-license cost is a proportional allocation estimate, not guaranteed savings.

Dashboard recurring expenses, unused-license totals and renewal alerts include Active subscriptions only. Asset purchase value includes retired assets; warranty alerts exclude retired assets. Upcoming events use Asia/Kolkata dates, inclusive of today and today + 30 days. All dashboard values are calculated from database records, not fixed frontend values.

## Database design

Three domain tables: `employees`, `assets`, `subscriptions`. Each uses an integer primary key and timestamps. An employee may hold many assets; an asset may have zero or one assigned employee. Subscriptions are independent of employee and asset records. Unique constraints, foreign keys, check constraints, enum restrictions and indexes are defined by SQLAlchemy models and Alembic migrations. See the [ER diagram](docs/ARCHITECTURE.md).

## Tests and code quality

The test suite covers employee uniqueness, asset validation and assignments, concurrent allocation, subscription validation and calendar renewal, financial precision, dashboard aggregation and date boundaries.

Use a **separate, empty test database**, never the development database. With the default Compose configuration, run from the repository root (only create the test database once):

```bash
docker exec smart-it-postgres createdb -U smart_it_user smart_it_test_db
cd backend
export TEST_DATABASE_URL='postgresql+psycopg://smart_it_user:your_password@localhost:5434/smart_it_test_db'
DATABASE_URL="$TEST_DATABASE_URL" uv run alembic upgrade head
uv run python -m pytest -v --cov=app --cov-report=term-missing
uv run ruff check .
uv run alembic check
```

Replace `your_password` with the configured local password. If the test database already exists, skip `createdb`. Do not run the seed script against the test database. Integration fixtures roll back test transactions, and the concurrency test cleans up its committed records. To generate HTML coverage, run `uv run python -m pytest --cov=app --cov-report=html`.

For a pip-based installation, activate the backend virtual environment, install development dependencies using `python -m pip install -r requirements-dev.txt`, and use the same separate test database setup above. Instead of the `uv run` commands, run:

```bash
DATABASE_URL="$TEST_DATABASE_URL" python -m alembic upgrade head
python -m pytest -v --cov=app --cov-report=term-missing
python -m ruff check .
python -m alembic check
```

Frontend checks (from `frontend/`):

```bash
npm run typecheck
npm run build
```

## Screenshots

Captured from the running application with illustrative records. Values may differ from a fresh seed because records were edited during demonstration.

| View | Screenshot |
|---|---|
| Technology dashboard | [Dashboard](screenshots/01-dashboard.png) |
| Asset inventory | [Asset list](screenshots/02-assets-list.png) |
| Asset details | [Asset detail](screenshots/03-asset-detail.png) |
| Subscription directory | [Subscription list](screenshots/04-subscriptions-list.png) |
| Subscription details | [Subscription detail](screenshots/05-subscription-detail.png) |
| Employee directory | [Employees](screenshots/06-employees.png) |

![Asset inventory](screenshots/02-assets-list.png)

![Subscription details](screenshots/05-subscription-detail.png)

## Known limitations and scope

- Intended for local evaluation with fictional data; authentication, RBAC and production security controls are not implemented. Do not expose the API publicly with real organization data.
- No payment processing, automatic renewal jobs, email reminders, assignment/renewal audit history or live deployment.
- License utilization is recorded at subscription level, not tracked per employee or integrated with vendor APIs.
- A renewal action advances one cycle each time; repeated requests intentionally advance additional cycles. There is no idempotency key or renewal history.
- The frontend loads paginated collection results for display; very large inventories would benefit from server-driven table pagination. Dashboard endpoints are separate requests and are not a single atomic snapshot during concurrent edits.
- Docker Compose provisions PostgreSQL; the frontend and API run locally using npm and either uv or pip. A fully containerized application stack is not required for this demo.

## Author

Amit Kumar Yadav — Full Stack Internship Assignment, PayAssured.
