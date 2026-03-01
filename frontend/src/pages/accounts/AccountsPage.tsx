/**
 * Accounts list page.
 */
import { useState, useCallback } from 'react';
import { useNavigate } from 'react-router-dom';
import { useList, useCreate, useDelete, useDebounce } from '@/shared/hooks';
import {
  PageHeader, DataTable, Pagination, SearchInput, Button,
  ConfirmDialog, Modal, Input,
} from '@/shared/components';
import type { Column } from '@/shared/components';
import type { Account } from '@/core/types';
import { formatDate, formatCurrency } from '@/shared/utils';
import { Plus, Trash2 } from 'lucide-react';
import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { z } from 'zod';

const accountSchema = z.object({
  name: z.string().min(1, 'Required'),
  phone: z.string().optional(),
  website: z.string().optional(),
});

type AccountFormData = z.infer<typeof accountSchema>;

export default function AccountsPage() {
  const navigate = useNavigate();
  const [page, setPage] = useState(1);
  const [search, setSearch] = useState('');
  const [sortField, setSortField] = useState('');
  const [sortDir, setSortDir] = useState<'asc' | 'desc'>('desc');
  const [showCreate, setShowCreate] = useState(false);
  const [deleteId, setDeleteId] = useState<string | null>(null);

  const debouncedSearch = useDebounce(search);
  const ordering = sortField ? `${sortDir === 'desc' ? '-' : ''}${sortField}` : '-created_at';

  const { data, isLoading } = useList<Account>('accounts', '/accounts/', {
    page, page_size: 20, search: debouncedSearch, ordering,
  });

  const createMutation = useCreate<Account>('accounts', '/accounts/', { successMessage: 'Account created!' });
  const deleteMutation = useDelete('accounts', '/accounts/', { successMessage: 'Account deleted!' });

  const { register, handleSubmit, reset, formState: { errors } } = useForm<AccountFormData>({
    resolver: zodResolver(accountSchema),
  });

  const handleSort = useCallback((field: string) => {
    setSortDir((prev) => (sortField === field && prev === 'asc' ? 'desc' : 'asc'));
    setSortField(field);
  }, [sortField]);

  const columns: Column<Account>[] = [
    {
      key: 'name', label: 'Name', sortable: true,
      render: (a) => <span className="font-medium text-gray-900">{a.name}</span>,
    },
    {
      key: 'industry', label: 'Industry',
      render: (a) => <span className="text-sm text-gray-600">{a.industry?.name || '—'}</span>,
    },
    { key: 'phone', label: 'Phone' },
    {
      key: 'annual_revenue', label: 'Revenue', sortable: true,
      render: (a) => <span className="text-sm font-medium">{formatCurrency(a.annual_revenue)}</span>,
    },
    {
      key: 'created_at', label: 'Created', sortable: true,
      render: (a) => <span className="text-sm text-gray-500">{formatDate(a.created_at)}</span>,
    },
    {
      key: 'actions', label: '',
      render: (a) => (
        <button onClick={(e) => { e.stopPropagation(); setDeleteId(a.id); }}
          className="rounded p-1 text-gray-400 hover:bg-red-50 hover:text-red-600">
          <Trash2 className="h-4 w-4" />
        </button>
      ),
    },
  ];

  return (
    <div className="space-y-6">
      <PageHeader
        title="Accounts"
        subtitle={`${data?.meta?.count || 0} total accounts`}
        actions={
          <Button icon={<Plus className="h-4 w-4" />} onClick={() => setShowCreate(true)}>
            Add Account
          </Button>
        }
      />
      <SearchInput value={search} onChange={setSearch} placeholder="Search accounts..." className="max-w-md" />
      <DataTable<Account> columns={columns} data={data?.data || []} loading={isLoading}
        sortField={sortField} sortDir={sortDir} onSort={handleSort}
        onRowClick={(a) => navigate(`/accounts/${a.id}`)} />
      <Pagination page={page} pageSize={20} total={data?.meta?.count || 0} onPageChange={setPage} />

      <Modal open={showCreate} onClose={() => setShowCreate(false)} title="New Account">
        <form onSubmit={handleSubmit(async (d) => { await createMutation.mutateAsync(d); setShowCreate(false); reset(); })} className="space-y-4">
          <Input label="Account Name" error={errors.name?.message} {...register('name')} />
          <Input label="Phone" {...register('phone')} />
          <Input label="Website" {...register('website')} />
          <div className="flex justify-end gap-3 pt-4">
            <Button variant="secondary" type="button" onClick={() => setShowCreate(false)}>Cancel</Button>
            <Button type="submit" loading={createMutation.isPending}>Create</Button>
          </div>
        </form>
      </Modal>

      <ConfirmDialog open={!!deleteId} onClose={() => setDeleteId(null)}
        onConfirm={async () => { if (deleteId) { await deleteMutation.mutateAsync(deleteId); setDeleteId(null); } }}
        title="Delete Account" confirmLabel="Delete" loading={deleteMutation.isPending} />
    </div>
  );
}
