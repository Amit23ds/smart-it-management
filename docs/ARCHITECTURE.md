# Architecture and database design

## Request flow

```mermaid
flowchart TD
    A[Browser / Next.js] -->|JSON over HTTP| B[FastAPI router]
    B --> C[Pydantic input validation]
    C --> D[Service business rules]
    D --> E[Repository SQLAlchemy queries]
    E --> F[(PostgreSQL)]
    F --> E
    E --> D
    D --> G[Pydantic response serialization]
    G --> A
```

FastAPI dependency injection supplies one synchronous SQLAlchemy session per request. Services own transaction commits and business-state validation, repositories own queries, and the frontend uses TanStack Query to retrieve and invalidate cached data. SQLAlchemy uses Psycopg to connect to PostgreSQL. Alembic tracks schema changes. No microservices or distributed locks are required.

## Entity relationship diagram

```mermaid
erDiagram
    EMPLOYEES o|--o{ ASSETS : holds
    EMPLOYEES {
        int id PK
        string employee_id UK
        string employee_name
        string email UK
        string department
        string employment_status
        datetime created_at
        datetime updated_at
    }
    ASSETS {
        int id PK
        string asset_code UK
        string asset_name
        string asset_category
        string brand
        string model
        string serial_number
        date purchase_date
        decimal purchase_price
        date warranty_expiry_date
        string asset_status
        int assigned_employee_id FK
        text notes
        datetime created_at
        datetime updated_at
    }
    SUBSCRIPTIONS {
        int id PK
        string subscription_name
        string service_provider
        string subscription_category
        decimal subscription_cost
        string billing_cycle
        date subscription_start_date
        date next_renewal_date
        int total_licenses
        int used_licenses
        string subscription_status
        boolean auto_renewal
        text notes
        datetime created_at
        datetime updated_at
    }
```

`assets.assigned_employee_id` references `employees.id`, is nullable and uses `ON DELETE RESTRICT`. An employee may hold zero or more assets. Each asset can have at most one employee. Subscriptions do not have a direct relationship to the other tables. Monetary columns use `NUMERIC(14,2)`. Status/category values are constrained enumerations. Indexes cover frequent filtering fields including status, category, employee association, renewal date and warranty date.

## Asset assignment transaction

```mermaid
sequenceDiagram
    participant C as Client
    participant S as FastAPI service
    participant P as PostgreSQL
    C->>S: POST /assets/id/assign
    S->>P: SELECT asset FOR UPDATE
    P-->>S: Locked asset row
    alt Asset not available
        S-->>C: 409 Conflict
    else Available
        S->>P: SELECT employee FOR UPDATE
        P-->>S: Locked employee row
        alt Employee active
            S->>P: Update status and employee FK; commit
            P-->>S: Release locks
            S-->>C: 200 Assigned asset
        else Employee inactive or missing
            S-->>C: 409 or 404
        end
    end
```

The session is closed after the request, rolling back any uncommitted transaction. Competing transactions must acquire the same asset lock and re-check status. The second assignment cannot succeed once the first has committed an Assigned status. The database consistency constraint provides another layer of protection.

## Financial and dashboard flow

Subscription detail calculations use reusable Decimal functions. Dashboard queries perform counts, sums, conditional aggregations and grouped expense calculations directly in PostgreSQL. The annual equivalent is calculated with integer billing-cycle multipliers; monthly costs are derived from annual totals before rounding. License utilization and unused cost are calculated from purchased and used license counts. The dashboard uses three endpoints: summary, expense breakdowns and upcoming events. All calendar windows use IST.
