# 🏗 Architecture Documentation

## Overview

This CRM platform follows **Clean Architecture** principles with clear separation of concerns across multiple layers. The architecture is designed for **multi-tenancy**, **modularity**, and **scalability**.

---

## Layered Architecture

```
┌────────────────────────────────────────────┐
│            Presentation Layer              │
│  (Views / Serializers / WebSocket)         │
│  ─ HTTP request/response handling          │
│  ─ Input validation & serialization        │
│  ─ No business logic                       │
├────────────────────────────────────────────┤
│              Service Layer                 │
│  (Business Logic / DTOs / Exceptions)      │
│  ─ All business rules live here            │
│  ─ Orchestrates repositories               │
│  ─ Handles cross-cutting concerns          │
├────────────────────────────────────────────┤
│            Repository Layer                │
│  (Data Access / QuerySets)                 │
│  ─ Database queries                        │
│  ─ Tenant isolation enforcement            │
│  ─ Soft delete filtering                   │
├────────────────────────────────────────────┤
│              Domain Layer                  │
│  (Models / Entities)                       │
│  ─ Django ORM models                       │
│  ─ Abstract base models                    │
│  ─ Relationships & constraints             │
├────────────────────────────────────────────┤
│           Infrastructure Layer             │
│  (Database / Cache / Queue / Storage)      │
│  ─ PostgreSQL, Redis, Celery, S3           │
└────────────────────────────────────────────┘
```

---

## Multi-Tenancy Design

### Strategy: Shared Database, Shared Schema, Row-Level Isolation

Every domain model inherits from `TenantModel`, which adds an `organization` foreign key:

```python
class TenantModel(models.Model):
    organization = models.ForeignKey(
        "organization.Organization",
        on_delete=models.CASCADE,
        related_name="%(class)s_set",
        db_index=True,
    )
    class Meta:
        abstract = True
```

### Tenant Isolation Enforcement

1. **Middleware Layer**: `TenantMiddleware` extracts `organization_id` from the JWT token and attaches it to `request.organization_id`
2. **Repository Layer**: `BaseRepository.__init__` accepts `organization_id` and all queries filter by it
3. **Permission Layer**: `IsTenantMember` permission class verifies user belongs to the requested organization
4. **Database Level**: Composite indexes include `organization` for performance

```
Request → TenantMiddleware → Permission Check → Repository (filtered) → Response
```

---

## Module Architecture

Each CRM module is a self-contained Django app:

```
module/
├── models/          # Domain entities
├── repositories/    # Data access (extends BaseRepository)
├── services/        # Business logic (extends BaseService)
├── dto/             # Data Transfer Objects
├── api/v1/          # REST API (serializers, views, urls, filters)
└── tests/           # Module-specific tests
```

### Data Flow

```
HTTP Request
    ↓
ViewSet (thin controller)
    ↓ calls
Service (business logic)
    ↓ calls
Repository (data access)
    ↓ queries
Django ORM (model)
    ↓
PostgreSQL
```

### Adding a New Module

1. Create directory structure under `modules/`
2. Define models inheriting `BaseModel` or `BaseLookupModel`
3. Create repository extending `BaseRepository`
4. Create service extending `BaseService` with custom business logic
5. Create DRF serializers (list, detail, create, update)
6. Create ViewSet extending `ServiceViewMixin`
7. Register URLs in `config/urls.py`
8. Add to `INSTALLED_APPS` in `config/settings.py`
9. Write tests

---

## Authentication & Authorization

### Authentication Flow
```
Login Request (email+password)
    ↓
Validate credentials
    ↓
Issue JWT (access + refresh tokens)
    ↓
Client stores tokens
    ↓
Subsequent requests include: Authorization: Bearer <access_token>
    ↓
SimpleJWT validates token on each request
```

### RBAC Model
```
User ──(has)──→ Role(s) ──(has)──→ Permission(s)
                                        ↓
                              Module-level access
                              (leads.view, leads.create, etc.)
```

- Roles and permissions are **DB-driven** (configurable per organization)
- `HasModulePermission` checks role-based access per API endpoint
- `HasObjectPermission` checks object-level ownership
- `FeatureFlags` enable/disable features per organization

---

## Event-Driven Architecture

### Django Signals
```python
# Defined in shared/signals/crm_signals.py
lead_created = Signal()        # Fires after lead creation
lead_converted = Signal()      # Fires after lead conversion
deal_stage_changed = Signal()  # Fires on pipeline stage change
```

### Signal → Celery Task → WebSocket Pipeline
```
Model save/update
    ↓ (post_save signal)
Signal Handler
    ↓ (dispatches)
Celery Task (async)
    ↓ (sends)
WebSocket Event (via Channel Layer)
    ↓ (received by)
Connected Clients
```

---

## Caching Strategy

### Redis Usage
| Purpose | Redis DB | TTL |
|---------|----------|-----|
| Django Cache | 1 | Varies |
| Channel Layer | 0 | Session |
| Celery Broker | 0 | Until consumed |
| Rate Limiting | 1 | Per-window |
| Session Store | 2 | Session timeout |

### Cache Patterns
- **Query caching**: Frequently accessed lookups (statuses, sources)
- **Rate limiting**: Redis-backed per-IP/per-user counters
- **Real-time**: Redis pub/sub for WebSocket Channel Layer

---

## Database Design Principles

1. **UUID Primary Keys** — No auto-increment, safe for distributed systems
2. **Soft Delete** — Records marked `is_deleted=True`, never physically removed
3. **Timestamps** — `created_at`, `updated_at` on every record
4. **Audit Fields** — `created_by`, `updated_by` tracked automatically
5. **Tenant Isolation** — `organization_id` on every record
6. **Dynamic Lookups** — Statuses, sources, types are DB tables, not enums
7. **JSON Custom Fields** — `custom_field_values` JSONField for extensibility
8. **Composite Indexes** — `(organization, status)`, `(organization, assigned_to)`, etc.

---

## Scalability Considerations

### Horizontal Scaling
- **Application**: Run multiple Daphne/Uvicorn workers behind a load balancer
- **Celery**: Scale workers independently
- **Database**: Read replicas for query-heavy operations
- **Redis**: Redis Cluster for high availability

### Performance Optimizations
- `select_related` / `prefetch_related` to minimize N+1 queries
- Database indexes on frequently queried fields
- API pagination (default 25, max 100)
- Rate limiting at Nginx and application levels
- Static file serving via CDN/Nginx

### Future Scaling Path
```
Single Server → Docker Compose → Kubernetes
     ↓              ↓                ↓
  Dev/MVP     Small Production    Enterprise
```
