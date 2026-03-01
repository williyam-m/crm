/**
 * Sidebar — CRM navigation sidebar.
 */
import { NavLink } from 'react-router-dom';
import { cn } from '@/shared/utils';
import { useUIStore } from '@/core/stores';
import {
  LayoutDashboard,
  Users,
  UserCircle,
  Building2,
  HandCoins,
  CalendarCheck,
  GitBranch,
  Settings,
  ChevronLeft,
  ChevronRight,
  Zap,
} from 'lucide-react';

const navItems = [
  { label: 'Dashboard', path: '/', icon: LayoutDashboard },
  { label: 'Leads', path: '/leads', icon: Zap },
  { label: 'Contacts', path: '/contacts', icon: UserCircle },
  { label: 'Accounts', path: '/accounts', icon: Building2 },
  { label: 'Deals', path: '/deals', icon: HandCoins },
  { label: 'Activities', path: '/activities', icon: CalendarCheck },
  { label: 'Pipeline', path: '/pipeline', icon: GitBranch },
  { label: 'Team', path: '/team', icon: Users },
  { label: 'Settings', path: '/settings', icon: Settings },
];

export function Sidebar() {
  const { sidebarCollapsed, toggleSidebar } = useUIStore();

  return (
    <aside
      className={cn(
        'fixed left-0 top-0 z-30 flex h-screen flex-col border-r border-gray-200 bg-white transition-all duration-300',
        sidebarCollapsed ? 'w-[68px]' : 'w-64',
      )}
    >
      {/* Logo */}
      <div className="flex h-16 items-center justify-between border-b border-gray-200 px-4">
        {!sidebarCollapsed && (
          <div className="flex items-center gap-2">
            <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-primary-600 text-white font-bold text-sm">
              C
            </div>
            <span className="text-lg font-bold text-gray-900">CRM</span>
          </div>
        )}
        <button
          onClick={toggleSidebar}
          className="rounded-lg p-1.5 text-gray-400 hover:bg-gray-100 hover:text-gray-600"
        >
          {sidebarCollapsed ? <ChevronRight className="h-5 w-5" /> : <ChevronLeft className="h-5 w-5" />}
        </button>
      </div>

      {/* Navigation */}
      <nav className="flex-1 overflow-y-auto py-4">
        <ul className="space-y-1 px-3">
          {navItems.map((item) => (
            <li key={item.path}>
              <NavLink
                to={item.path}
                end={item.path === '/'}
                className={({ isActive }) =>
                  cn(
                    'flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm font-medium transition-colors',
                    isActive
                      ? 'bg-primary-50 text-primary-700'
                      : 'text-gray-600 hover:bg-gray-100 hover:text-gray-900',
                    sidebarCollapsed && 'justify-center px-2',
                  )
                }
                title={sidebarCollapsed ? item.label : undefined}
              >
                <item.icon className="h-5 w-5 flex-shrink-0" />
                {!sidebarCollapsed && <span>{item.label}</span>}
              </NavLink>
            </li>
          ))}
        </ul>
      </nav>

      {/* Footer */}
      {!sidebarCollapsed && (
        <div className="border-t border-gray-200 p-4">
          <p className="text-xs text-gray-400">© 2024 CRM Platform</p>
        </div>
      )}
    </aside>
  );
}
