# CRM Frontend

React + TypeScript SPA for the CRM Platform.

## Tech Stack

- **React 18** — UI library
- **TypeScript** — Type safety
- **Vite** — Fast build tool
- **Tailwind CSS** — Utility-first CSS
- **Zustand** — Client state management
- **React Query** — Server state management
- **React Router 6** — Client-side routing
- **React Hook Form + Zod** — Forms + validation
- **Recharts** — Data visualization
- **Lucide React** — Icon library
- **Axios** — HTTP client

## Quick Start

```bash
npm install
npm run dev
```

The dev server runs at `http://localhost:3000` and proxies API requests to the backend at `http://localhost:8000`.

## Scripts

| Command | Description |
|---------|-------------|
| `npm run dev` | Start dev server |
| `npm run build` | Production build |
| `npm run preview` | Preview production build |
| `npm run lint` | Run ESLint |

## Project Structure

```
src/
├── main.tsx            # Entry point (providers, QueryClient, Router)
├── App.tsx             # Root component with route definitions
├── index.css           # Global styles (Tailwind directives)
│
├── core/               # Core infrastructure
│   ├── api/client.ts   # Axios instance with JWT interceptors
│   ├── config/         # Environment configuration (API URL, WS URL)
│   ├── stores/         # Zustand stores (auth, UI, notifications)
│   └── types/          # TypeScript type definitions
│
├── shared/             # Reusable across all modules
│   ├── components/     # UI components (Button, DataTable, Modal, etc.)
│   ├── hooks/          # Custom hooks (useCrud, useWebSocket, useDebounce)
│   └── utils/          # Formatting helpers (date, currency, status)
│
├── layouts/            # Application layouts
│   ├── AppLayout.tsx   # Authenticated app shell (sidebar + topbar)
│   ├── AuthLayout.tsx  # Login/Register layout
│   ├── Sidebar.tsx     # Navigation sidebar
│   └── Topbar.tsx      # Top navigation bar
│
├── pages/              # Module pages (lazy-loaded)
│   ├── auth/           # Login, Register
│   ├── dashboard/      # Dashboard with stats & charts
│   ├── leads/          # Lead list + detail
│   ├── contacts/       # Contact management
│   ├── accounts/       # Account management
│   ├── deals/          # Deal tracking
│   ├── activities/     # Activities & tasks
│   ├── pipeline/       # Kanban-style pipeline view
│   ├── team/           # Team management
│   ├── settings/       # Organization settings
│   └── NotFoundPage    # 404 page
│
└── routes/             # Route guards
    └── PrivateRoute    # Auth-protected route wrapper
```

## Key Patterns

### API Client
The API client (`core/api/client.ts`) is an Axios instance that:
- Automatically attaches JWT access tokens to requests
- Handles 401 errors by refreshing the token
- Queues failed requests during token refresh

### State Management
- **Zustand** for client-side state (auth, UI, notifications)
- **React Query** for server state (API data, caching, optimistic updates)

### Custom Hooks
- `useCrud(resource, endpoint)` — Full CRUD operations with React Query
- `useWebSocket(url)` — WebSocket connection with auto-reconnect
- `useDebounce(value, delay)` — Debounced value for search inputs

### Component Library
All shared components are in `shared/components/` and exported from a barrel file.
