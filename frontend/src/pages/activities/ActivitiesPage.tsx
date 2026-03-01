/**
 * Activities list page.
 */
import { useState, useCallback } from 'react';
import { useList, useCreate, useDelete, useDebounce } from '@/shared/hooks';
import {
  PageHeader, DataTable, Pagination, SearchInput, Button,
  ConfirmDialog, Modal, Input, Select, Badge,
} from '@/shared/components';
import type { Column } from '@/shared/components';
import type { Activity } from '@/core/types';
import { formatDate } from '@/shared/utils';
import { Plus, Trash2, CheckCircle } from 'lucide-react';
import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { z } from 'zod';

const activitySchema = z.object({
  subject: z.string().min(1, 'Required'),
  activity_type: z.string().optional(),
  due_date: z.string().optional(),
  priority: z.string().optional(),
});

type ActivityFormData = z.infer<typeof activitySchema>;

export default function ActivitiesPage() {
  const [page, setPage] = useState(1);
  const [search, setSearch] = useState('');
  const [sortField, setSortField] = useState('');
  const [sortDir, setSortDir] = useState<'asc' | 'desc'>('desc');
  const [showCreate, setShowCreate] = useState(false);
  const [deleteId, setDeleteId] = useState<string | null>(null);

  const debouncedSearch = useDebounce(search);
  const ordering = sortField ? `${sortDir === 'desc' ? '-' : ''}${sortField}` : '-created_at';

  const { data, isLoading } = useList<Activity>('activities', '/activities/', {
    page, page_size: 20, search: debouncedSearch, ordering,
  });

  const createMutation = useCreate<Activity>('activities', '/activities/', { successMessage: 'Activity created!' });
  const deleteMutation = useDelete('activities', '/activities/', { successMessage: 'Activity deleted!' });

  const { register, handleSubmit, reset, formState: { errors } } = useForm<ActivityFormData>({
    resolver: zodResolver(activitySchema),
  });

  const handleSort = useCallback((field: string) => {
    setSortDir((prev) => (sortField === field && prev === 'asc' ? 'desc' : 'asc'));
    setSortField(field);
  }, [sortField]);

  const columns: Column<Activity>[] = [
    {
      key: 'subject', label: 'Subject', sortable: true,
      render: (a) => (
        <div className="flex items-center gap-2">
          {a.is_completed && <CheckCircle className="h-4 w-4 text-green-500" />}
          <span className={`font-medium ${a.is_completed ? 'text-gray-400 line-through' : 'text-gray-900'}`}>
            {a.subject}
          </span>
        </div>
      ),
    },
    {
      key: 'type_name', label: 'Type',
      render: (a) => <Badge>{a.type_name || a.activity_type || '—'}</Badge>,
    },
    {
      key: 'priority', label: 'Priority',
      render: (a) => {
        const variant = a.priority === 'high' ? 'danger' : a.priority === 'medium' ? 'warning' : 'default';
        return <Badge variant={variant}>{a.priority || '—'}</Badge>;
      },
    },
    {
      key: 'due_date', label: 'Due Date', sortable: true,
      render: (a) => <span className="text-sm text-gray-500">{formatDate(a.due_date)}</span>,
    },
    {
      key: 'status', label: 'Status',
      render: (a) => (
        <Badge variant={a.is_completed ? 'success' : 'info'}>
          {a.is_completed ? 'Done' : a.status || 'Open'}
        </Badge>
      ),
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
        title="Activities"
        subtitle={`${data?.meta?.count || 0} total activities`}
        actions={
          <Button icon={<Plus className="h-4 w-4" />} onClick={() => setShowCreate(true)}>
            Add Activity
          </Button>
        }
      />
      <SearchInput value={search} onChange={setSearch} placeholder="Search activities..." className="max-w-md" />
      <DataTable<Activity> columns={columns} data={data?.data || []} loading={isLoading}
        sortField={sortField} sortDir={sortDir} onSort={handleSort} />
      <Pagination page={page} pageSize={20} total={data?.meta?.count || 0} onPageChange={setPage} />

      <Modal open={showCreate} onClose={() => setShowCreate(false)} title="New Activity">
        <form onSubmit={handleSubmit(async (d) => { await createMutation.mutateAsync(d); setShowCreate(false); reset(); })} className="space-y-4">
          <Input label="Subject" error={errors.subject?.message} {...register('subject')} />
          <Select label="Type" options={[
            { value: 'call', label: 'Call' },
            { value: 'meeting', label: 'Meeting' },
            { value: 'task', label: 'Task' },
            { value: 'email', label: 'Email' },
          ]} placeholder="Select type" {...register('activity_type')} />
          <Input label="Due Date" type="date" {...register('due_date')} />
          <Select label="Priority" options={[
            { value: 'low', label: 'Low' },
            { value: 'medium', label: 'Medium' },
            { value: 'high', label: 'High' },
          ]} placeholder="Select priority" {...register('priority')} />
          <div className="flex justify-end gap-3 pt-4">
            <Button variant="secondary" type="button" onClick={() => setShowCreate(false)}>Cancel</Button>
            <Button type="submit" loading={createMutation.isPending}>Create</Button>
          </div>
        </form>
      </Modal>

      <ConfirmDialog open={!!deleteId} onClose={() => setDeleteId(null)}
        onConfirm={async () => { if (deleteId) { await deleteMutation.mutateAsync(deleteId); setDeleteId(null); } }}
        title="Delete Activity" confirmLabel="Delete" loading={deleteMutation.isPending} />
    </div>
  );
}
