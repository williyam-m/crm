# 🏢 CRM SaaS Platform

A **production-grade, modular, scalable, multi-tenant CRM SaaS platform** built with Django (Python) backend and React (TypeScript) frontend. Designed with API-first clean architecture, dynamic configuration, RBAC, real-time WebSocket, Redis caching, PostgreSQL, and full documentation.

> **All configuration (CRM name, modules, fields, roles, pipeline stages, etc.) is DB/config-driven — no hardcoded values.**

---

## 📋 Table of Contents

- [Architecture Overview](#architecture-overview)
- [Tech Stack](#tech-stack)
- [Features](#features)
- [Project Structure](#project-structure)
- [Getting Started](#getting-started)
- [Environment Variables](#environment-variables)
- [API Documentation](#api-documentation)
- [Database Schema](#database-schema)
- [WebSocket & Real-Time](#websocket--real-time)
- [Module Reference](#module-reference)
- [Frontend Architecture](#frontend-architecture)
- [DevOps & Deployment](#devops--deployment)
- [Testing](#testing)
- [Contributing](#contributing)

---

## 🏗 Architecture Overview

```
┌──────────────────────────────────────────────────────────────────┐
│                        CLIENTS                                   │
│  ┌──────────────────┐  ┌──────────────────┐  ┌────────────────┐ │
│  │  React SPA       │  │  Mobile App      │  │  3rd Party     │ │
│  │  (TypeScript)    │  │  (Future)        │  │  Integrations  │ │
│  └────────┬─────────┘  └────────┬─────────┘  └───────┬────────┘ │
└───────────┼──────────────────────┼─────────────────────┼─────────┘
            │ HTTPS/WSS           │                      │
┌───────────▼──────────────────────▼─────────────────────▼─────────┐
│                      LOAD BALANCER / NGINX                       │
│                  (SSL termination, static files)                 │
└───────────┬──────────────────────────────────────────────────────┘
            │
┌───────────▼──────────────────────────────────────────────────────┐
│                    APPLICATION LAYER                              │
│                                                                   │
│  ┌─────────────────────────────────────────────────────────────┐ │
│  │              Django ASGI (Daphne / Uvicorn)                 │ │
│  │                                                             │ │
│  │  ┌─────────────┐  ┌──────────────┐  ┌───────────────────┐ │ │
│  │  │ REST API    │  │  WebSocket   │  │  Admin Panel      │ │ │
│  │  │ (DRF)      │  │  (Channels)  │  │  (Django Admin)   │ │ │
│  │  └──────┬──────┘  └──────┬───────┘  └───────────────────┘ │ │
│  │         │                │                                  │ │
│  │  ┌──────▼────────────────▼──────────────────────────────┐  │ │
│  │  │              SERVICE LAYER                            │  │ │
│  │  │    Business Logic / DTOs / Validators / Exceptions    │  │ │
│  │  └──────────────────────┬───────────────────────────────┘  │ │
│  │                         │                                   │ │
│  │  ┌──────────────────────▼───────────────────────────────┐  │ │
│  │  │            REPOSITORY LAYER                           │  │ │
│  │  │    Data Access / QuerySets / Tenant Isolation          │  │ │
│  │  └──────────────────────┬───────────────────────────────┘  │ │
│  │                         │                                   │ │
│  │  ┌──────────────────────▼───────────────────────────────┐  │ │
│  │  │            DOMAIN MODELS                              │  │ │
│  │  │    Django ORM / UUID PKs / Soft Delete / Timestamps   │  │ │
│  │  └──────────────────────────────────────────────────────┘  │ │
│  └─────────────────────────────────────────────────────────────┘ │
│                                                                   │
│  ┌─────────────────┐  ┌──────────────┐  ┌───────────────────┐   │
│  │  Celery Worker  │  │  Celery Beat │  │  Signal Handlers  │   │
│  │  (Async Tasks)  │  │  (Scheduler) │  │  (Event-Driven)   │   │
│  └────────┬────────┘  └──────┬───────┘  └───────────────────┘   │
└───────────┼──────────────────┼───────────────────────────────────┘
            │                  │
┌───────────▼──────────────────▼───────────────────────────────────┐
│                     DATA LAYER                                    │
│                                                                   │
│  ┌─────────────────┐  ┌──────────────┐  ┌───────────────────┐   │
│  │  PostgreSQL     │  │  Redis       │  │  File Storage     │   │
│  │  (Primary DB)   │  │  (Cache/     │  │  (Local/S3)       │   │
│  │                 │  │   Channels/  │  │                   │   │
│  │                 │  │   Celery)    │  │                   │   │
│  └─────────────────┘  └──────────────┘  └───────────────────┘   │
└──────────────────────────────────────────────────────────────────┘
```

### Design Principles

| Principle | Implementation |
|-----------|----------------|
| **API-First** | All functionality exposed via versioned REST API (`/api/v1/`) |
| **Clean Architecture** | Controller → Service → Repository → Model layers |
| **Multi-Tenant** | Organization-scoped data with automatic tenant isolation |
| **Config-Driven** | All CRM fields, statuses, roles, modules are DB-configurable |
| **Event-Driven** | Django signals + Celery tasks for async operations |
| **Real-Time** | WebSocket via Django Channels + Redis Channel Layer |
| **RBAC** | Dynamic roles and permissions per organization |
| **Pluggable Modules** | Each module is isolated with its own models, services, APIs |

---

## 🛠 Tech Stack

### Backend
| Technology | Purpose |
|-----------|---------|
| **Python 3.12** | Runtime |
| **Django 5.x** | Web framework |
| **Django REST Framework** | REST API |
| **Django Channels** | WebSocket support |
| **PostgreSQL 16** | Primary database |
| **Redis 7** | Cache, channel layer, Celery broker |
| **Celery** | Async task queue |
| **SimpleJWT** | JWT authentication |
| **django-allauth** | Social auth (Google OAuth) |
| **django-filter** | API filtering |
| **Daphne** | ASGI server |

### Frontend
| Technology | Purpose |
|-----------|---------|
| **React 18** | UI library |
| **TypeScript** | Type safety |
| **Vite** | Build tool |
| **Tailwind CSS** | Styling |
| **Zustand** | State management |
| **React Query** | Server state management |
| **React Router 6** | Routing |
| **React Hook Form + Zod** | Form handling + validation |
| **Recharts** | Charts and reporting |
| **Lucide React** | Icons |

### Infrastructure
| Technology | Purpose |
|-----------|---------|
| **Docker & Docker Compose** | Containerization |
| **Nginx** | Reverse proxy |
| **GitHub Actions** | CI/CD |

---

## ✨ Features

### Core Platform
- ✅ Multi-tenant architecture (Organization-based isolation)
- ✅ Dynamic RBAC (Roles, Permissions, Feature Flags — DB-driven)
- ✅ JWT authentication with refresh tokens
- ✅ Google OAuth integration
- ✅ Real-time notifications via WebSocket
- ✅ Audit trail for all operations
- ✅ Soft delete with restore capability
- ✅ Custom fields per entity per organization
- ✅ Bulk operations (create, update, delete)
- ✅ Advanced filtering, searching, sorting, pagination

### CRM Modules
| Module | Description | Status |
|--------|-------------|--------|
| **Leads** | Lead management, scoring, conversion | ✅ Full |
| **Contacts** | Contact management with relationships | ✅ Full |
| **Accounts** | Company/organization management | ✅ Full |
| **Deals** | Deal tracking with pipeline stages | ✅ Full |
| **Activities** | Tasks, calls, meetings, events | ✅ Full |
| **Pipeline** | Visual pipeline with drag-and-drop stages | ✅ Full |
| **Notes** | Notes attached to any entity | ✅ Full |
| **Email Integration** | Email tracking and templates | ✅ Full |
| **Notifications** | Real-time + email notifications | ✅ Full |
| **Reporting** | Dynamic reports and dashboards | ✅ Full |
| **Settings** | System and org-level configuration | ✅ Full |
| **Custom Fields** | Dynamic custom fields per entity | ✅ Full |
| **Audit** | Complete audit trail | ✅ Full |
| **Users** | User management per organization | ✅ Full |
| **Organization** | Multi-tenant org management | ✅ Full |

---

## 📁 Project Structure

```
crm/
├── README.md                       # This file
├── docker-compose.yml              # Full stack Docker Compose
├── .env.example                    # Environment variables template
├── Makefile                        # Developer convenience commands
├── .github/                        # CI/CD workflows
│   └── workflows/
│       └── ci.yml
│
├── backend/                        # Django Backend
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── manage.py
│   ├── config/                     # Django project config
│   │   ├── settings.py             # Production-grade settings
│   │   ├── urls.py                 # API-first URL routing
│   │   ├── asgi.py                 # ASGI config (Channels)
│   │   ├── wsgi.py                 # WSGI fallback
│   │   └── celery.py               # Celery configuration
│   │
│   ├── core/                       # Shared core infrastructure
│   │   ├── models/                 # Abstract base models (UUID, soft delete, tenant)
│   │   ├── repositories/           # Base repository pattern
│   │   ├── services/               # Base service layer
│   │   ├── dto/                    # Base DTOs
│   │   ├── exceptions/             # Custom exceptions + handler
│   │   ├── permissions/            # RBAC permission classes
│   │   ├── middleware/             # Tenant, audit, rate-limit middleware
│   │   ├── pagination/             # Standard pagination
│   │   ├── validators/             # Common validators
│   │   ├── mixins/                 # View mixins (service injection, bulk ops)
│   │   ├── utils/                  # Renderers, helpers
│   │   ├── decorators/             # Custom decorators
│   │   └── management/commands/    # seed_data command
│   │
│   ├── modules/                    # Pluggable CRM modules
│   │   ├── organization/           # Multi-tenant org management
│   │   ├── users/                  # User management
│   │   ├── authentication/         # Auth (JWT, OAuth, RBAC)
│   │   ├── leads/                  # 📌 Reference module
│   │   │   ├── models/             # Lead, LeadStatus, LeadSource, LeadRating
│   │   │   ├── repositories/       # LeadRepository
│   │   │   ├── services/           # LeadService (business logic)
│   │   │   ├── dto/                # Lead DTOs
│   │   │   ├── api/v1/             # Serializers, views, URLs, filters
│   │   │   └── tests/              # Unit + integration tests
│   │   ├── contacts/
│   │   ├── accounts/
│   │   ├── deals/
│   │   ├── activities/
│   │   ├── notes/
│   │   ├── email_integration/
│   │   ├── audit/
│   │   ├── notifications/
│   │   ├── custom_fields/
│   │   ├── pipeline/
│   │   ├── reporting/
│   │   └── settings/
│   │
│   ├── websockets/                 # WebSocket layer
│   │   ├── middleware.py           # JWT auth for WS
│   │   ├── consumers.py           # Notification + Activity consumers
│   │   ├── routing.py             # WS URL routing
│   │   └── dispatch.py            # Event dispatcher utility
│   │
│   ├── tasks/                      # Celery async tasks
│   │   └── crm_tasks.py           # Notifications, emails, scoring, cleanup
│   │
│   └── shared/                     # Shared constants, helpers, signals
│       ├── constants/
│       ├── helpers/
│       └── signals/
│
├── frontend/                       # React Frontend
│   ├── Dockerfile
│   ├── package.json
│   ├── vite.config.ts
│   ├── tsconfig.json
│   ├── tailwind.config.js
│   ├── index.html
│   └── src/
│       ├── main.tsx                # Entry point
│       ├── App.tsx                 # Router + providers
│       ├── core/
│       │   ├── api/client.ts       # Axios instance + JWT interceptors
│       │   ├── config/index.ts     # Environment configuration
│       │   ├── stores/             # Zustand stores (auth, UI, notifications)
│       │   └── types/index.ts      # TypeScript domain types
│       ├── shared/
│       │   ├── components/         # Reusable UI components
│       │   ├── hooks/              # Custom hooks (CRUD, WebSocket, debounce)
│       │   └── utils/              # Formatting, date, currency helpers
│       ├── layouts/                # AppLayout, AuthLayout, Sidebar, Topbar
│       ├── pages/                  # Module pages
│       └── routes/                 # Route guards
│
├── docs/                           # Documentation
│   ├── api/                        # API reference
│   ├── architecture/               # Architecture decisions
│   └── deployment/                 # Deployment guides
│
└── nginx/                          # Production Nginx config
    └── default.conf
```

---

## 🚀 Getting Started

### Prerequisites

- **Docker & Docker Compose** (recommended)
- OR: Python 3.12+, Node.js 18+, PostgreSQL 16, Redis 7

### Option 1: Docker (Recommended)

```bash
# 1. Clone the repository
git clone <repo-url> crm && cd crm

# 2. Copy environment config
cp .env.example .env

# 3. Start all services
docker compose up --build

# 4. Access the app
#    Frontend: http://localhost:3000
#    Backend:  http://localhost:8000
#    Admin:    http://localhost:8000/admin
```

### Option 2: Local Development

```bash
# Backend
cd backend
python -m venv venv
source venv/bin/activate            # macOS/Linux
pip install -r requirements.txt
cp ../.env.example ../.env          # Edit .env as needed
python manage.py migrate
python manage.py seed_data          # Seed demo data
python manage.py runserver          # or daphne config.asgi:application

# Frontend (in a new terminal)
cd frontend
npm install
npm run dev
```

### Option 3: Makefile Shortcuts

```bash
make setup      # Full setup (Docker)
make dev        # Start development servers
make migrate    # Run migrations
make seed       # Seed demo data
make test       # Run all tests
make lint       # Lint backend + frontend
```

### Default Credentials (after seeding)

| Role | Email | Password |
|------|-------|----------|
| Super Admin | `admin@crm.io` | `admin123!` |
| Manager | `manager@crm.io` | `manager123!` |
| Sales Rep | `rep@crm.io` | `rep123!` |

---

## 🔐 Environment Variables

See [`.env.example`](.env.example) for all available configuration. Key variables:

| Variable | Description | Default |
|----------|-------------|---------|
| `DJANGO_SECRET_KEY` | Django secret key | (required) |
| `DJANGO_DEBUG` | Debug mode | `True` |
| `DB_NAME` | PostgreSQL database name | `crm_db` |
| `REDIS_URL` | Redis connection URL | `redis://127.0.0.1:6379` |
| `CORS_ALLOWED_ORIGINS` | Frontend URLs | `http://localhost:3000` |
| `JWT_ACCESS_LIFETIME_MINUTES` | JWT access token lifetime | `60` |
| `GOOGLE_CLIENT_ID` | Google OAuth client ID | (optional) |

---

## 📡 API Documentation

### Base URL
```
http://localhost:8000/api/v1/
```

### Authentication
All endpoints (except login/register) require JWT authentication:
```
Authorization: Bearer <access_token>
```

### Standard Response Format
```json
{
  "success": true,
  "message": "Operation successful",
  "data": { ... },
  "meta": {
    "page": 1,
    "page_size": 25,
    "total_count": 150,
    "total_pages": 6
  }
}
```

### Endpoint Summary

| Module | Endpoints | Description |
|--------|-----------|-------------|
| **Auth** | `POST /auth/login/` `POST /auth/register/` `POST /auth/refresh/` `POST /auth/google/` `GET /auth/profile/` | Authentication & profile |
| **Leads** | `GET,POST /leads/` `GET,PUT,PATCH,DELETE /leads/{id}/` `POST /leads/{id}/convert/` `POST /leads/{id}/assign/` `GET /leads/stats/` `POST /leads/bulk-delete/` | Lead management |
| **Contacts** | `GET,POST /contacts/` `GET,PUT,PATCH,DELETE /contacts/{id}/` | Contact management |
| **Accounts** | `GET,POST /accounts/` `GET,PUT,PATCH,DELETE /accounts/{id}/` | Company management |
| **Deals** | `GET,POST /deals/` `GET,PUT,PATCH,DELETE /deals/{id}/` | Deal tracking |
| **Activities** | `GET,POST /activities/` `GET,PUT,PATCH,DELETE /activities/{id}/` | Tasks & events |
| **Pipeline** | `GET,POST /pipelines/` `GET,PUT,PATCH,DELETE /pipelines/{id}/` | Pipeline config |
| **Notes** | `GET,POST /notes/` `GET,PUT,PATCH,DELETE /notes/{id}/` | Note management |
| **Emails** | `GET,POST /emails/` `GET,PUT,PATCH,DELETE /emails/{id}/` | Email integration |
| **Notifications** | `GET /notifications/` `POST /notifications/{id}/read/` | Notifications |
| **Reports** | `GET /reports/` `GET /reports/{id}/` | Reporting |
| **Settings** | `GET,PUT /settings/` | System settings |
| **Custom Fields** | `GET,POST /custom-fields/` `GET,PUT,DELETE /custom-fields/{id}/` | Dynamic fields |
| **Audit** | `GET /audit/` | Audit trail |
| **Users** | `GET,POST /users/` `GET,PUT,DELETE /users/{id}/` | User management |
| **Orgs** | `GET,POST /organizations/` `GET,PUT /organizations/{id}/` | Organizations |

See [`docs/api/`](docs/api/) for detailed endpoint documentation with request/response examples.

---

## 🗃 Database Schema

### Core Design Principles
- **UUID primary keys** (no auto-increment integers)
- **Soft delete** on all domain entities
- **Timestamps** (created_at, updated_at) on everything
- **Tenant isolation** (organization_id FK on every record)
- **Audit trail** (created_by, updated_by on every record)
- **Dynamic lookups** (statuses, sources, ratings configurable per org)

### Entity Relationship Summary

```
Organization (Tenant)
├── Users (with Roles & Permissions)
├── Leads ──→ LeadStatus, LeadSource, LeadRating
│   └── converts to → Contact + Account + Deal
├── Contacts ──→ Account (belongs to)
├── Accounts
├── Deals ──→ PipelineStage, Contact, Account
├── Activities ──→ any entity (polymorphic)
├── Notes ──→ any entity (polymorphic)
├── Pipeline ──→ PipelineStages (ordered)
├── Email Templates
├── Custom Fields ──→ per entity type
├── Notifications ──→ User
├── Audit Logs ──→ any entity
├── Reports (dynamic, config-driven)
└── Settings (key-value, org-scoped)
```

---

## 🔌 WebSocket & Real-Time

### Connection
```javascript
ws://localhost:8000/ws/notifications/?token=<jwt_access_token>
ws://localhost:8000/ws/activity-feed/?token=<jwt_access_token>
```

### Events

| Channel | Event | Description |
|---------|-------|-------------|
| `notifications` | `new_notification` | New notification for user |
| `notifications` | `notification_read` | Notification marked as read |
| `activity-feed` | `new_activity` | New CRM activity (lead created, deal updated, etc.) |
| `activity-feed` | `entity_updated` | Entity was modified |

### Architecture
```
Client WebSocket ←→ Django Channels (Daphne/ASGI)
                         ↕
                    Redis Channel Layer (pub/sub)
                         ↕
              Celery Tasks / Signal Handlers → dispatch events
```

---

## 📦 Module Reference

Every module follows the same clean architecture pattern:

```
module_name/
├── __init__.py
├── apps.py                 # Django AppConfig
├── models/                 # Domain models
│   ├── __init__.py
│   └── model_name.py
├── repositories/           # Data access layer
│   ├── __init__.py
│   └── model_repository.py
├── services/               # Business logic layer
│   ├── __init__.py
│   └── model_service.py
├── dto/                    # Data Transfer Objects
│   └── __init__.py
├── api/
│   └── v1/                 # Versioned API
│       ├── __init__.py
│       ├── serializers.py  # DRF serializers
│       ├── views.py        # ViewSets (thin controllers)
│       ├── urls.py         # Router registration
│       └── filters.py      # django-filter FilterSets
└── tests/                  # Unit + integration tests
    └── __init__.py
```

### Adding a New Module

1. Create the module directory under `modules/`
2. Define models inheriting from `BaseModel`
3. Create repository extending `BaseRepository`
4. Create service extending `BaseService`
5. Create serializers, views, and URL routing
6. Register in `config/settings.py` `INSTALLED_APPS`
7. Add URL pattern in `config/urls.py`
8. Run migrations: `python manage.py makemigrations && python manage.py migrate`

---

## 🎨 Frontend Architecture

### State Management
- **Zustand** for client state (auth, UI, notifications)
- **React Query** for server state (API data, caching, sync)

### Key Patterns
- **Custom hooks** (`useCrud`, `useWebSocket`) abstract API interactions
- **Shared components** are generic and reusable
- **Pages** are module-specific and lazy-loaded
- **Route guards** protect authenticated routes

### Folder Structure
```
src/
├── core/           # Config, API client, stores, types
├── shared/         # Reusable components, hooks, utils
├── layouts/        # App shell (sidebar, topbar)
├── pages/          # Module pages (lazy-loaded)
└── routes/         # Route guards and definitions
```

---

## 🐳 DevOps & Deployment

### Docker Services
| Service | Port | Description |
|---------|------|-------------|
| `frontend` | 3000 | React dev server |
| `backend` | 8000 | Django ASGI (Daphne) |
| `db` | 5432 | PostgreSQL 16 |
| `redis` | 6379 | Redis 7 |
| `celery_worker` | — | Celery async worker |
| `celery_beat` | — | Celery periodic scheduler |

### Production Deployment
See [`docs/deployment/`](docs/deployment/) for:
- Production Docker setup
- Nginx reverse proxy configuration
- SSL/TLS with Let's Encrypt
- Scaling strategy (horizontal workers, read replicas)
- Monitoring and logging

---

## 🧪 Testing

```bash
# Backend tests
cd backend
python manage.py test

# Frontend tests
cd frontend
npm test

# Full test suite via Make
make test
```

---

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Follow the module pattern (models → repository → service → API)
4. Write tests for new functionality
5. Run linting (`make lint`)
6. Submit a pull request

---

## 📄 License

This project is proprietary. All rights reserved.
