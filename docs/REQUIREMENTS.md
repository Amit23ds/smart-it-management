# Assignment requirement checklist

Implementation inventory for the PayAssured Smart IT Asset & Subscription Management assignment. This checklist tracks source implementation, not an independently certified test result. Run the checks in the root README before submission.

| Requirement | Implementation evidence |
|---|---|
| Employee create, list, update and department filter | `/employees` routes and employee directory/forms |
| Unique employee ID and email; active-only new allocation | Employee constraints and asset service |
| Asset registration with required fields and default Available status | Asset model, schemas and `/assets/new` |
| Unique asset ID, positive price, valid warranty date | Pydantic and database constraints |
| Asset list, details, edit, notes and status | `/assets`, `/assets/[id]` |
| Assign/unassign and employee asset view | Asset action endpoints and employee/asset UI |
| Prevent unavailable/duplicate assignment | Row locks, status validation and FK consistency check |
| Asset search, category/status/employee filters, price/date sort | Asset repository and frontend filters |
| Subscription registration, list, detail and updates | Subscription routes, forms and pages |
| Positive cost/license count, valid usage and dates | Subscription schemas, service and database checks |
| All four billing cycles and three subscription statuses | Enumerations and renewal utility |
| Active-only calendar renewal and informational auto-renewal | Subscription service and UI |
| Monthly/annual expenses, utilization and unused-license cost | Decimal finance utilities and dashboard SQL |
| Low utilization below 50% | Computed field and frontend indicator |
| 12 dashboard summary metrics | `/dashboard/summary` and dashboard cards |
| At least two dashboard charts | Category spend, asset category and asset status visualizations |
| Upcoming subscription renewals and warranty expirations | `/dashboard/upcoming-renewals` |
| Eight frontend screens and usable navigation | Next.js App Router and shared UI |
| Node.js frontend and Python REST backend | Next.js and FastAPI |
| All 18 mandatory endpoints | Four registered API routers |
| Relational database, integrity and migrations | PostgreSQL, SQLAlchemy models, Alembic |
| At least 5 employees, 10 assets, 8 subscriptions | `backend/scripts/seed.py` |
| Documentation and environment examples | Root README, architecture notes, example env files |
| 4–6 screenshots including five required views | Six files in `screenshots/` |
| Public GitHub repository | Repository visibility must remain Public |

## Optional features included

- Automated API, unit and concurrent assignment tests.
- Docker Compose PostgreSQL setup.
- Swagger UI and OpenAPI schema.

Authentication, RBAC, payment/renewal automation, history tracking, CSV export and live deployment are not included. See the README for limitations.

## Final verification (run locally)

- [ ] All backend tests pass against `smart_it_test_db`.
- [ ] Ruff and Alembic checks pass.
- [ ] Frontend typecheck and production build pass.
- [ ] All eight screens and mutation workflows work in the browser.
- [ ] README setup works from a fresh clone and database.
- [ ] No actual credentials or private data are committed.
- [ ] Submit repository link before the stated deadline.
