/**
 * Team page — manage team members.
 */
import { useState } from 'react';
import { useList, useDebounce } from '@/shared/hooks';
import { PageHeader, DataTable, Pagination, SearchInput, Avatar, Badge } from '@/shared/components';
import type { Column } from '@/shared/components';
import type { User } from '@/core/types';

export default function TeamPage() {
  const [page, setPage] = useState(1);
  const [search, setSearch] = useState('');
  const debouncedSearch = useDebounce(search);

  const { data, isLoading } = useList<User>('team', '/users/', {
    page, page_size: 20, search: debouncedSearch,
  });

  const columns: Column<User>[] = [
    {
      key: 'full_name', label: 'Member',
      render: (u) => (
        <div className="flex items-center gap-3">
          <Avatar name={u.full_name} src={u.avatar} size="sm" />
          <div>
            <p className="font-medium text-gray-900">{u.full_name}</p>
            <p className="text-xs text-gray-500">{u.email}</p>
          </div>
        </div>
      ),
    },
    {
      key: 'role', label: 'Role',
      render: (u) => <Badge variant={u.role?.is_admin ? 'purple' : 'default'}>{u.role?.name || 'Member'}</Badge>,
    },
    { key: 'phone', label: 'Phone' },
    {
      key: 'organization', label: 'Organization',
      render: (u) => <span className="text-sm text-gray-600">{u.organization?.name || '—'}</span>,
    },
  ];

  return (
    <div className="space-y-6">
      <PageHeader title="Team" subtitle={`${data?.meta?.count || 0} members`} />
      <SearchInput value={search} onChange={setSearch} placeholder="Search team..." className="max-w-md" />
      <DataTable<User> columns={columns} data={data?.data || []} loading={isLoading} />
      <Pagination page={page} pageSize={20} total={data?.meta?.count || 0} onPageChange={setPage} />
    </div>
  );
}
