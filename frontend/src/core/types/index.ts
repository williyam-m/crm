/**
 * API Types — mirrors the backend response format.
 */

export interface ApiResponse<T = unknown> {
  success: boolean;
  message: string;
  data: T;
  meta: Record<string, unknown>;
}

export interface PaginatedResponse<T> {
  success: boolean;
  message: string;
  data: T[];
  meta: {
    count: number;
    next: string | null;
    previous: string | null;
    page_size: number;
  };
}

export interface User {
  id: string;
  email: string;
  first_name: string;
  last_name: string;
  full_name: string;
  phone: string;
  avatar: string | null;
  organization: {
    id: string;
    name: string;
    slug: string;
  } | null;
  role: {
    id: string;
    name: string;
    slug: string;
    is_admin: boolean;
  } | null;
  preferences: Record<string, unknown>;
  timezone: string;
  language: string;
}

export interface AuthTokens {
  access: string;
  refresh: string;
}

export interface Lead {
  id: string;
  first_name: string;
  last_name: string;
  full_name: string;
  email: string;
  phone: string;
  company: string;
  title: string;
  status: LookupItem | null;
  source: LookupItem | null;
  rating: LookupItem | null;
  assigned_to: string | null;
  assigned_to_name: string | null;
  lead_score: number;
  is_converted: boolean;
  created_at: string;
  updated_at: string;
}

export interface Contact {
  id: string;
  first_name: string;
  last_name: string;
  full_name: string;
  email: string;
  phone: string;
  title: string;
  account: string | null;
  account_name: string | null;
  assigned_to: string | null;
  created_at: string;
}

export interface Account {
  id: string;
  name: string;
  phone: string;
  website: string;
  industry: LookupItem | null;
  account_type: LookupItem | null;
  assigned_to: string | null;
  annual_revenue: number | null;
  created_at: string;
}

export interface Deal {
  id: string;
  name: string;
  amount: number | null;
  closing_date: string | null;
  probability: number;
  pipeline: string | null;
  pipeline_name: string | null;
  stage: string | null;
  stage_name: string | null;
  account: string | null;
  contact: string | null;
  assigned_to: string | null;
  is_won: boolean;
  is_lost: boolean;
  created_at: string;
}

export interface Activity {
  id: string;
  subject: string;
  activity_type: string | null;
  type_name: string | null;
  status: string | null;
  priority: string | null;
  start_datetime: string | null;
  end_datetime: string | null;
  due_date: string | null;
  assigned_to: string | null;
  is_completed: boolean;
  created_at: string;
}

export interface Notification {
  id: string;
  title: string;
  message: string;
  notification_type: string;
  entity_id: string | null;
  entity_type: string;
  action_url: string;
  is_read: boolean;
  created_at: string;
}

export interface Pipeline {
  id: string;
  name: string;
  slug: string;
  description: string;
  is_active: boolean;
  is_default: boolean;
  stage_count: number;
  stages: PipelineStage[];
  created_at: string;
}

export interface PipelineStage {
  id: string;
  pipeline: string;
  name: string;
  slug: string;
  probability: number;
  color: string;
  is_won: boolean;
  is_lost: boolean;
  sort_order: number;
}

export interface LookupItem {
  id: string;
  name: string;
  slug: string;
  color?: string;
  sort_order?: number;
}

export interface DashboardStats {
  leads: { total: number };
  contacts: { total: number };
  accounts: { total: number };
  deals: { total: number; won: number; lost: number; total_revenue: number };
  activities: { total: number };
}
