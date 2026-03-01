# 🗃 Database Schema Reference

## Core Tables

### Organizations & Users

| Table | Description | Key Fields |
|-------|-------------|------------|
| `crm_organizations` | Root tenant entities | `id` (UUID), `name`, `slug`, `plan`, `max_users` |
| `crm_organization_settings` | Org-level key-value settings | `organization_id`, `key`, `value` (JSON) |
| `crm_users` | Custom user model | `id` (UUID), `email`, `organization_id`, `role_id` |

### Authentication & RBAC

| Table | Description | Key Fields |
|-------|-------------|------------|
| `crm_roles` | Dynamic roles per org | `organization_id`, `name`, `slug`, `permissions` (JSON) |
| `crm_permissions` | Granular permissions | `module`, `action`, `description` |
| `crm_feature_flags` | Feature toggles per org | `organization_id`, `key`, `is_enabled` |

### CRM Domain

| Table | Description | Key Fields |
|-------|-------------|------------|
| `crm_leads` | Lead/prospect records | `first_name`, `last_name`, `email`, `status_id`, `source_id`, `lead_score`, `is_converted` |
| `crm_lead_statuses` | Dynamic lead statuses | `organization_id`, `name`, `slug`, `color`, `is_default` |
| `crm_lead_sources` | Dynamic lead sources | `organization_id`, `name`, `slug` |
| `crm_lead_ratings` | Dynamic lead ratings | `organization_id`, `name`, `slug`, `score` |
| `crm_contacts` | Contact records | `first_name`, `last_name`, `email`, `account_id` |
| `crm_accounts` | Company/org accounts | `name`, `industry`, `website`, `annual_revenue` |
| `crm_deals` | Deal/opportunity records | `name`, `amount`, `stage_id`, `closing_date`, `account_id` |
| `crm_activities` | Tasks, calls, meetings | `type`, `subject`, `due_date`, `status`, `assigned_to_id` |
| `crm_notes` | Notes on any entity | `content`, `entity_type`, `entity_id` |

### Pipeline

| Table | Description | Key Fields |
|-------|-------------|------------|
| `crm_pipelines` | Sales pipelines | `organization_id`, `name`, `is_default` |
| `crm_pipeline_stages` | Pipeline stages | `pipeline_id`, `name`, `sort_order`, `probability` |

### Communication

| Table | Description | Key Fields |
|-------|-------------|------------|
| `crm_email_templates` | Email templates | `name`, `subject`, `body`, `variables` (JSON) |
| `crm_email_logs` | Email tracking | `to`, `subject`, `sent_at`, `opened_at` |
| `crm_notifications` | User notifications | `user_id`, `title`, `message`, `is_read`, `type` |

### System

| Table | Description | Key Fields |
|-------|-------------|------------|
| `crm_audit_logs` | Audit trail | `user_id`, `action`, `entity_type`, `entity_id`, `changes` (JSON) |
| `crm_custom_field_definitions` | Custom field definitions | `entity_type`, `field_name`, `field_type`, `required` |
| `crm_report_definitions` | Report configurations | `name`, `entity_type`, `filters` (JSON), `columns` (JSON) |
| `crm_system_settings` | System-level settings | `key`, `value` (JSON), `category` |

## Common Fields (Inherited)

Every domain table inherits these from `BaseModel`:

| Field | Type | Description |
|-------|------|-------------|
| `id` | UUID | Primary key |
| `organization_id` | UUID FK | Tenant isolation |
| `created_at` | DateTime | Record creation timestamp |
| `updated_at` | DateTime | Last update timestamp |
| `created_by_id` | UUID FK | User who created |
| `updated_by_id` | UUID FK | User who last updated |
| `is_deleted` | Boolean | Soft delete flag |
| `deleted_at` | DateTime | Soft delete timestamp |
| `deleted_by_id` | UUID FK | User who deleted |

## Indexes

### Performance Indexes
```
crm_leads: (organization_id, status_id)
crm_leads: (organization_id, assigned_to_id)
crm_leads: (organization_id, is_converted)
crm_leads: (organization_id, lead_score)
crm_leads: (email)
crm_users: (email) UNIQUE
crm_organizations: (slug) UNIQUE
```

## Relationships

```
Organization 1──N Users
Organization 1──N Leads
Organization 1──N Contacts
Organization 1──N Accounts
Organization 1──N Deals
Organization 1──N Pipelines
Organization 1──N LeadStatuses
Organization 1──N LeadSources

Lead N──1 LeadStatus
Lead N──1 LeadSource
Lead N──1 LeadRating
Lead N──1 User (assigned_to)
Lead 1──1 Contact (converted_contact)
Lead 1──1 Account (converted_account)
Lead 1──1 Deal (converted_deal)

Contact N──1 Account
Deal N──1 PipelineStage
Deal N──1 Account
Deal N──1 Contact
Pipeline 1──N PipelineStages

Activity N──1 User (assigned_to)
Note ──polymorphic──→ any entity
AuditLog ──polymorphic──→ any entity
Notification N──1 User
```
