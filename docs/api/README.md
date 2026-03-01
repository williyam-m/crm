# 📡 API Reference

## Overview

The CRM API is a RESTful API built with Django REST Framework. All endpoints are versioned under `/api/v1/` and require JWT authentication unless otherwise noted.

### Base URL
```
http://localhost:8000/api/v1/
```

### Authentication
Include the JWT access token in the `Authorization` header:
```
Authorization: Bearer <access_token>
```

### Standard Response Format
Every response follows this format:
```json
{
  "success": true,
  "message": "Operation completed",
  "data": { ... },
  "meta": {
    "page": 1,
    "page_size": 25,
    "total_count": 100,
    "total_pages": 4
  }
}
```

### Error Response
```json
{
  "success": false,
  "message": "Validation failed",
  "data": null,
  "meta": {
    "errors": {
      "email": ["This field is required."]
    }
  }
}
```

### HTTP Status Codes
| Code | Meaning |
|------|---------|
| 200 | Success |
| 201 | Created |
| 204 | No Content (deleted) |
| 400 | Bad Request (validation error) |
| 401 | Unauthorized (missing/invalid token) |
| 403 | Forbidden (insufficient permissions) |
| 404 | Not Found |
| 429 | Rate Limited |
| 500 | Internal Server Error |

### Pagination
All list endpoints support pagination:
```
GET /api/v1/leads/?page=1&page_size=25
```

### Filtering
Endpoints support filtering via query parameters:
```
GET /api/v1/leads/?status=new&assigned_to=<user_id>&search=john
```

### Sorting
```
GET /api/v1/leads/?ordering=-created_at
GET /api/v1/leads/?ordering=lead_score
```

---

## Authentication Endpoints

### POST /api/v1/auth/login/
Login with email and password. Returns JWT tokens.

**Request:**
```json
{
  "email": "user@example.com",
  "password": "securepassword"
}
```

**Response (200):**
```json
{
  "success": true,
  "data": {
    "access": "eyJ...",
    "refresh": "eyJ...",
    "user": {
      "id": "uuid",
      "email": "user@example.com",
      "first_name": "John",
      "last_name": "Doe",
      "role": "admin"
    }
  }
}
```

### POST /api/v1/auth/register/
Register a new user and organization.

**Request:**
```json
{
  "email": "user@example.com",
  "password": "securepassword",
  "first_name": "John",
  "last_name": "Doe",
  "organization_name": "Acme Corp"
}
```

### POST /api/v1/auth/refresh/
Refresh an expired access token.

**Request:**
```json
{
  "refresh": "eyJ..."
}
```

### GET /api/v1/auth/profile/
Get the authenticated user's profile.

### POST /api/v1/auth/google/
Login/register with Google OAuth.

**Request:**
```json
{
  "access_token": "<google_access_token>"
}
```

---

## Leads API

### GET /api/v1/leads/
List all leads for the organization.

**Query Parameters:**
| Param | Type | Description |
|-------|------|-------------|
| `page` | int | Page number |
| `page_size` | int | Results per page (default: 25) |
| `search` | string | Search first_name, last_name, email, company |
| `status` | uuid | Filter by status ID |
| `source` | uuid | Filter by source ID |
| `assigned_to` | uuid | Filter by assigned user |
| `is_converted` | bool | Filter converted/unconverted |
| `ordering` | string | Sort field (prefix `-` for desc) |

### POST /api/v1/leads/
Create a new lead.

**Request:**
```json
{
  "first_name": "Jane",
  "last_name": "Smith",
  "email": "jane@company.com",
  "phone": "+1-555-0100",
  "company": "TechCorp",
  "title": "VP Engineering",
  "status": "<status_uuid>",
  "source": "<source_uuid>",
  "description": "Interested in enterprise plan"
}
```

### GET /api/v1/leads/{id}/
Get lead details.

### PUT /api/v1/leads/{id}/
Full update of a lead.

### PATCH /api/v1/leads/{id}/
Partial update of a lead.

### DELETE /api/v1/leads/{id}/
Soft-delete a lead.

### POST /api/v1/leads/{id}/convert/
Convert a lead to Contact + Account + Deal.

**Request:**
```json
{
  "create_contact": true,
  "create_account": true,
  "create_deal": true,
  "deal_name": "Enterprise Deal",
  "deal_amount": 50000.00,
  "closing_date": "2024-12-31"
}
```

### POST /api/v1/leads/{id}/assign/
Assign a lead to a team member.

**Request:**
```json
{
  "user_id": "<user_uuid>"
}
```

### GET /api/v1/leads/stats/
Get lead statistics.

**Response:**
```json
{
  "success": true,
  "data": {
    "total": 250,
    "unconverted": 200,
    "converted": 50,
    "by_status": [
      {"status__name": "New", "count": 80},
      {"status__name": "Contacted", "count": 70},
      {"status__name": "Qualified", "count": 50}
    ]
  }
}
```

### POST /api/v1/leads/bulk-delete/
Bulk delete leads.

**Request:**
```json
{
  "ids": ["<uuid1>", "<uuid2>", "<uuid3>"]
}
```

---

## Contacts API

### GET /api/v1/contacts/
List contacts. Supports filtering by `account`, `search`, `ordering`.

### POST /api/v1/contacts/
Create a contact.

### GET/PUT/PATCH/DELETE /api/v1/contacts/{id}/
Standard CRUD operations.

---

## Accounts API

### GET /api/v1/accounts/
List accounts. Supports filtering by `industry`, `type`, `search`.

### POST /api/v1/accounts/
Create an account.

### GET/PUT/PATCH/DELETE /api/v1/accounts/{id}/
Standard CRUD operations.

---

## Deals API

### GET /api/v1/deals/
List deals. Supports filtering by `stage`, `account`, `contact`, `closing_date`.

### POST /api/v1/deals/
Create a deal.

### GET/PUT/PATCH/DELETE /api/v1/deals/{id}/
Standard CRUD operations.

---

## Activities API

### GET /api/v1/activities/
List activities. Supports filtering by `type`, `status`, `assigned_to`, `due_date`.

### POST /api/v1/activities/
Create an activity.

### GET/PUT/PATCH/DELETE /api/v1/activities/{id}/
Standard CRUD operations.

---

## Pipeline API

### GET /api/v1/pipelines/
List pipelines and their stages.

### POST /api/v1/pipelines/
Create a pipeline.

### GET/PUT/PATCH/DELETE /api/v1/pipelines/{id}/
Standard CRUD operations.

---

## Notifications API

### GET /api/v1/notifications/
List user notifications.

### POST /api/v1/notifications/{id}/read/
Mark a notification as read.

---

## Other Endpoints

| Endpoint | Methods | Description |
|----------|---------|-------------|
| `/api/v1/notes/` | GET, POST | Notes (attached to entities) |
| `/api/v1/emails/` | GET, POST | Email integration |
| `/api/v1/audit/` | GET | Audit trail logs |
| `/api/v1/custom-fields/` | GET, POST | Custom field definitions |
| `/api/v1/reports/` | GET | Dynamic reports |
| `/api/v1/settings/` | GET, PUT | Organization settings |
| `/api/v1/users/` | GET, POST | User management |
| `/api/v1/organizations/` | GET, POST | Organization management |
