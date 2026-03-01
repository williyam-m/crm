/**
 * Deals list page.
 */
import { useState, useCallback } from 'react';
import { useNavigate } from 'react-router-dom';
import { useList, useCreate, useDelete, useDebounce } from '@/shared/hooks';
import {
  PageHeader, DataTable, Pagination, SearchInput, Button,
  ConfirmDialog, Modal, Input, Badge,
} from '@/shared/components';
import type { Column } from '@/shared/components';
import type { Deal } from '@/core/types';
import { formatDate, formatCurrency } from '@/shared/utils';
import { Plus, Trash2 } from 'lucide-react';
import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { z } from 'zod';

const dealSchema = z.object({
  name: z.string().min(1, 'Required'),
  amount: z.coerce.number().min(0).optional(),
  closing_date: z.string().optional(),
});

type DealFormData = z.infer<typeof dealSchema>;

export default function DealsPage() {
  const navigate = useNavigate();
  const [page, setPage] = useState(1);
  const [search, setSearch] = useState('');
  const [sortField, setSortField] = useState('');
  const [sortDir, setSortDir] = useState<'asc' | 'desc'>('desc');
  const [showCreate, setShowCreate] = useState(false);
  const [deleteId, setDeleteId] = useState<string | null>(null);

  const debouncedSearch = useDebounce(search);
  const ordering = sortField ? `${sortDir === 'desc' ? '-' : ''}${sortField}` : '-created_at';

  const { data, isLoading } = useList<Deal>('deals', '/deals/', {
    page, page_size: 20, search: debouncedSearch, ordering,
  });

  const createMutation = useCreate<Deal>('deals', '/deals/', { successMessage: 'Deal created!' });
  const deleteMutation = useDelete('deals', '/deals/', { successMessage: 'Deal deleted!' });

  const { register, handleSubmit, reset, formState: { errors } } = useForm<DealFormData>({
    resolver: zodResolver(dealSchema),
  });

  const handleSort = useCallback((field: string) => {
    setSortDir((prev) => (sortField === field && prev === 'asc' ? 'desc' : 'asc'));
    setSortField(field);
  }, [sortField]);

  const columns: Column<Deal>[] = [
    {
      key: 'name', label: 'Deal Name', sortable: true,
      render: (d) => <span className="font-medium text-gray-900">{d.name}</span>,
    },
    {
      key: 'amount', label: 'Amount', sortable: true,
      render: (d) => <span className="text-sm font-semibold">{formatCurrency(d.amount)}</span>,
    },
    {
      key: 'stage_name', label: 'Stage',
      render: (d) => <Badge variant="info">{d.stage_name || 'New'}</Badge>,
    },
    {
      key: 'probability', label: 'Probability',
      render: (d) => <span className="text-sm">{d.probability}%</span>,
    },
    {
      key: 'closing_date', label: 'Close Date', sortable: true,
      render: (d) => <span className="text-sm text-gray-500">{formatDate(d.closing_date)}</span>,
    },
    {
      key: 'status', label: 'Status',
      render: (d) => d.is_won ? <Badge variant="success">Won</Badge> : d.is_lost ? <Badge variant="danger">Lost</Badge> : <Badge variant="info">Open</Badge>,
    },
    {
      key: 'actions', label: '',
      render: (d) => (
        <button onClick={(e) => { e.stopPropagation(); setDeleteId(d.id); }}
          className="rounded p-1 text-gray-400 hover:bg-red-50 hover:text-red-600">
          <Trash2 className="h-4 w-4" />
        </button>
      ),
    },
  ];

  return (
    <div className="space-y-6">
      <PageHeader
        title="Deals"
        subtitle={`${data?.meta?.count || 0} total deals`}
        actions={
          <Button icon={<Plus className="h-4 w-4" />} onClick={() => setShowCreate(true)}>
            Add Deal
          </Button>
        }
      />
      <SearchInput value={search} onChange={setSearch} placeholder="Search deals..." className="max-w-md" />
      <DataTable<Deal> columns={columns} data={data?.data || []} loading={isLoading}
        sortField={sortField} sortDir={sortDir} onSort={handleSort}
        onRowClick={(d) => navigate(`/deals/${d.id}`)} />
      <Pagination page={page} pageSize={20} total={data?.meta?.count || 0} onPageChange={setPage} />

      <Modal open={showCreate} onClose={() => setShowCreate(false)} title="New Deal">
        <form onSubmit={handleSubmit(async (d) => { await createMutation.mutateAsync(d); setShowCreate(false); reset(); })} className="space-y-4">
          <Input label="Deal Name" error={errors.name?.message} {...register('name')} />
          <Input label="Amount" type="number" {...register('amount')} />
          <Input label="Closing Date" type="date" {...register('closing_date')} />
          <div className="flex justify-end gap-3 pt-4">
            <Button variant="secondary" type="button" onClick={() => setShowCreate(false)}>Cancel</Button>
            <Button type="submit" loading={createMutation.isPending}>Create</Button>
          </div>
        </form>
      </Modal>

      <ConfirmDialog open={!!deleteId} onClose={() => setDeleteId(null)}
        onConfirm={async () => { if (deleteId) { await deleteMutation.mutateAsync(deleteId); setDeleteId(null); } }}
        title="Delete Deal" confirmLabel="Delete" loading={deleteMutation.isPending} />
    </div>
  );
}
