/**
 * Dashboard page — overview with stats, charts, recent activity.
 */
import { useNavigate } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import apiClient from '@/core/api/client';
import { useAuthStore } from '@/core/stores';
import { StatsCard, PageHeader, PageSkeleton } from '@/shared/components';
import { formatCurrency, formatNumber, formatDate } from '@/shared/utils';
import { useList } from '@/shared/hooks';
import type { Lead, Deal, Activity, DashboardStats } from '@/core/types';
import {
  Zap,
  UserCircle,
  HandCoins,
  TrendingUp,
  ArrowUpRight,
} from 'lucide-react';
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  PieChart,
  Pie,
  Cell,
} from 'recharts';

const COLORS = ['#2563eb', '#16a34a', '#eab308', '#dc2626', '#8b5cf6'];

export default function DashboardPage() {
  const { user } = useAuthStore();
  const navigate = useNavigate();

  // Fetch dashboard stats
  const { data: statsRes, isLoading: loadingStats } = useQuery({
    queryKey: ['dashboard-stats'],
    queryFn: async () => {
      const { data } = await apiClient.get('/reports/dashboard/');
      return data.data as DashboardStats;
    },
  });

  // Recent leads
  const { data: leadsRes } = useList<Lead>('dashboard-leads', '/leads/', {
    page_size: 5,
    ordering: '-created_at',
  });

  // Recent deals
  const { data: dealsRes } = useList<Deal>('dashboard-deals', '/deals/', {
    page_size: 5,
    ordering: '-created_at',
  });

  // Upcoming activities
  const { data: activitiesRes } = useList<Activity>('dashboard-activities', '/activities/', {
    page_size: 5,
    ordering: 'due_date',
    is_completed: false,
  });

  if (loadingStats) return <PageSkeleton />;

  const stats = statsRes || {
    leads: { total: 0 },
    contacts: { total: 0 },
    accounts: { total: 0 },
    deals: { total: 0, won: 0, lost: 0, total_revenue: 0 },
    activities: { total: 0 },
  };

  // Pipeline chart data (mock for now, can be API-driven)
  const pipelineData = [
    { name: 'Qualification', value: 12 },
    { name: 'Proposal', value: 8 },
    { name: 'Negotiation', value: 5 },
    { name: 'Closed Won', value: 15 },
    { name: 'Closed Lost', value: 3 },
  ];

  const revenueData = [
    { month: 'Jan', revenue: 42000 },
    { month: 'Feb', revenue: 38000 },
    { month: 'Mar', revenue: 55000 },
    { month: 'Apr', revenue: 47000 },
    { month: 'May', revenue: 62000 },
    { month: 'Jun', revenue: 58000 },
  ];

  return (
    <div className="space-y-6">
      <PageHeader
        title={`Welcome back, ${user?.first_name || 'there'}!`}
        subtitle="Here's what's happening in your CRM today."
      />

      {/* Stats Grid */}
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <StatsCard
          title="Total Leads"
          value={formatNumber(stats.leads.total)}
          icon={<Zap className="h-6 w-6" />}
          change="+12% from last month"
          changeType="positive"
        />
        <StatsCard
          title="Total Contacts"
          value={formatNumber(stats.contacts.total)}
          icon={<UserCircle className="h-6 w-6" />}
          change="+5% from last month"
          changeType="positive"
        />
        <StatsCard
          title="Open Deals"
          value={formatNumber(stats.deals.total)}
          icon={<HandCoins className="h-6 w-6" />}
          change={`${stats.deals.won} won`}
          changeType="positive"
        />
        <StatsCard
          title="Revenue"
          value={formatCurrency(stats.deals.total_revenue)}
          icon={<TrendingUp className="h-6 w-6" />}
          change="+18% from last month"
          changeType="positive"
        />
      </div>

      {/* Charts */}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        {/* Revenue Chart */}
        <div className="card">
          <h3 className="mb-4 text-lg font-semibold text-gray-900">Revenue Trend</h3>
          <ResponsiveContainer width="100%" height={280}>
            <BarChart data={revenueData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
              <XAxis dataKey="month" fontSize={12} tickLine={false} />
              <YAxis fontSize={12} tickLine={false} tickFormatter={(v) => `$${v / 1000}k`} />
              <Tooltip formatter={(v: number) => formatCurrency(v)} />
              <Bar dataKey="revenue" fill="#2563eb" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>

        {/* Pipeline Chart */}
        <div className="card">
          <h3 className="mb-4 text-lg font-semibold text-gray-900">Deal Pipeline</h3>
          <ResponsiveContainer width="100%" height={280}>
            <PieChart>
              <Pie
                data={pipelineData}
                cx="50%"
                cy="50%"
                innerRadius={60}
                outerRadius={100}
                paddingAngle={5}
                dataKey="value"
                label={({ name, value }) => `${name}: ${value}`}
              >
                {pipelineData.map((_, idx) => (
                  <Cell key={idx} fill={COLORS[idx % COLORS.length]} />
                ))}
              </Pie>
              <Tooltip />
            </PieChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Recent activity tables */}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
        {/* Recent Leads */}
        <div className="card">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-lg font-semibold text-gray-900">Recent Leads</h3>
            <button
              onClick={() => navigate('/leads')}
              className="flex items-center gap-1 text-sm text-primary-600 hover:text-primary-700"
            >
              View all <ArrowUpRight className="h-3.5 w-3.5" />
            </button>
          </div>
          <div className="space-y-3">
            {(leadsRes?.data || []).map((lead) => (
              <div
                key={lead.id}
                className="flex items-center justify-between rounded-lg border border-gray-100 p-3 hover:bg-gray-50 cursor-pointer"
                onClick={() => navigate(`/leads/${lead.id}`)}
              >
                <div>
                  <p className="text-sm font-medium text-gray-900">{lead.full_name}</p>
                  <p className="text-xs text-gray-500">{lead.company || lead.email}</p>
                </div>
                <span className="text-xs font-medium text-primary-600">
                  {lead.status?.name || 'New'}
                </span>
              </div>
            ))}
            {(!leadsRes?.data || leadsRes.data.length === 0) && (
              <p className="text-sm text-gray-500 text-center py-4">No recent leads</p>
            )}
          </div>
        </div>

        {/* Recent Deals */}
        <div className="card">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-lg font-semibold text-gray-900">Recent Deals</h3>
            <button
              onClick={() => navigate('/deals')}
              className="flex items-center gap-1 text-sm text-primary-600 hover:text-primary-700"
            >
              View all <ArrowUpRight className="h-3.5 w-3.5" />
            </button>
          </div>
          <div className="space-y-3">
            {(dealsRes?.data || []).map((deal) => (
              <div
                key={deal.id}
                className="flex items-center justify-between rounded-lg border border-gray-100 p-3 hover:bg-gray-50 cursor-pointer"
                onClick={() => navigate(`/deals/${deal.id}`)}
              >
                <div>
                  <p className="text-sm font-medium text-gray-900">{deal.name}</p>
                  <p className="text-xs text-gray-500">{deal.stage_name || 'New'}</p>
                </div>
                <span className="text-sm font-semibold text-gray-900">
                  {formatCurrency(deal.amount)}
                </span>
              </div>
            ))}
            {(!dealsRes?.data || dealsRes.data.length === 0) && (
              <p className="text-sm text-gray-500 text-center py-4">No recent deals</p>
            )}
          </div>
        </div>

        {/* Upcoming Activities */}
        <div className="card">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-lg font-semibold text-gray-900">Upcoming Tasks</h3>
            <button
              onClick={() => navigate('/activities')}
              className="flex items-center gap-1 text-sm text-primary-600 hover:text-primary-700"
            >
              View all <ArrowUpRight className="h-3.5 w-3.5" />
            </button>
          </div>
          <div className="space-y-3">
            {(activitiesRes?.data || []).map((act) => (
              <div
                key={act.id}
                className="flex items-center justify-between rounded-lg border border-gray-100 p-3 hover:bg-gray-50"
              >
                <div>
                  <p className="text-sm font-medium text-gray-900">{act.subject}</p>
                  <p className="text-xs text-gray-500">{act.type_name || act.activity_type}</p>
                </div>
                <span className="text-xs text-gray-500">{formatDate(act.due_date)}</span>
              </div>
            ))}
            {(!activitiesRes?.data || activitiesRes.data.length === 0) && (
              <p className="text-sm text-gray-500 text-center py-4">No upcoming tasks</p>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
