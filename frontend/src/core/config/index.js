/**
 * Application Configuration — all config-driven, no hardcoded values.
 */

export const APP_CONFIG = {
  API_BASE_URL: import.meta.env.VITE_API_BASE_URL || '/api/v1',
  WS_BASE_URL: import.meta.env.VITE_WS_BASE_URL || `ws://${window.location.host}/ws`,
  APP_NAME: import.meta.env.VITE_APP_NAME || 'CRM Platform',
  DEFAULT_PAGE_SIZE: 20,
  TOKEN_STORAGE_KEY: 'crm_tokens',
  THEME_STORAGE_KEY: 'crm_theme',
  SIDEBAR_STORAGE_KEY: 'crm_sidebar_collapsed',
  DATE_FORMAT: 'MMM dd, yyyy',
  DATETIME_FORMAT: 'MMM dd, yyyy HH:mm',
  DEBOUNCE_MS: 400,
  TOAST_DURATION: 4000,
  MAX_FILE_SIZE: 10 * 1024 * 1024, // 10MB
};
