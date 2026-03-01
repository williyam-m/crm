# CRM Backend

Django + DRF API backend for the CRM Platform.

## Tech Stack

- **Python 3.12** / **Django 5.x** / **DRF**
- **PostgreSQL 16** — Primary database
- **Redis 7** — Cache, Channel Layer, Celery Broker
- **Django Channels** — WebSocket support
- **Celery** — Async task queue
- **SimpleJWT** — JWT authentication
- **django-allauth** — Google OAuth

## Quick Start

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp ../.env.example ../.env
# Edit .env with your database settings

# Run migrations
python manage.py migrate

# Seed demo data
python manage.py seed_data

# Start server
python manage.py runserver
# For WebSocket support:
daphne -b 0.0.0.0 -p 8000 config.asgi:application
```

## Project Structure

```
backend/
├── config/                 # Django project settings
│   ├── settings.py         # Production-grade config
│   ├── urls.py             # Versioned API routing
│   ├── asgi.py             # ASGI (Channels/WebSocket)
│   ├── wsgi.py             # WSGI fallback
│   └── celery.py           # Celery configuration
│
├── core/                   # Shared infrastructure
│   ├── models/base.py      # Abstract base models
│   ├── repositories/       # Base repository pattern
│   ├── services/           # Base service layer
│   ├── dto/                # Base DTOs
│   ├── exceptions/         # Custom exceptions
│   ├── permissions/        # RBAC permission classes
│   ├── middleware/         # Tenant, audit, rate-limit
│   ├── pagination/         # Standard pagination
│   ├── validators/         # Common validators
│   ├── mixins/             # View mixins
│   └── management/         # Management commands
│
├── modules/                # Pluggable CRM modules
│   ├── organization/       # Multi-tenant foundation
│   ├── users/              # User management
│   ├── authentication/     # Auth (JWT, OAuth, RBAC)
│   ├── leads/              # Lead management
│   ├── contacts/           # Contact management
│   ├── accounts/           # Account management
│   ├── deals/              # Deal tracking
│   ├── activities/         # Tasks & events
│   ├── notes/              # Notes (polymorphic)
│   ├── email_integration/  # Email tracking
│   ├── audit/              # Audit trail
│   ├── notifications/      # Real-time notifications
│   ├── custom_fields/      # Dynamic custom fields
│   ├── pipeline/           # Sales pipeline
│   ├── reporting/          # Dynamic reports
│   └── settings/           # System settings
│
├── websockets/             # WebSocket layer
├── tasks/                  # Celery async tasks
└── shared/                 # Constants, helpers, signals
```

## Architecture

Each module follows clean architecture:

```
API Request
  → ViewSet (thin controller, no business logic)
    → Service (business logic, validation)
      → Repository (data access, tenant isolation)
        → Model (Django ORM)
          → PostgreSQL
```

## Running Tests

```bash
python manage.py test --verbosity=2
```

## Management Commands

```bash
python manage.py seed_data          # Seed demo data
python manage.py createsuperuser    # Create admin user
python manage.py migrate            # Run migrations
```
