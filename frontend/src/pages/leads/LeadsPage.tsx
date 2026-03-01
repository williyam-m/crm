/**
 * Leads list page.
 */
import { useState, useCallback } from 'react';
import { useNavigate } from 'react-router-dom';
import { useList, useCreate, useDelete, useDebounce } from '@/shared/hooks';
import {
  PageHeader, DataTable, Pagination, SearchInput, Button, Badge,
  ConfirmDialog, Modal, Input,
} from '@/shared/components';
import type { Column } from '@/shared/components';
import type { Lead } from '@/core/types';
import { formatDate, getStatusColor } from '@/shared/utils';
import { Plus, Download, Trash2 } from 'lucide-react';
import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { z } from 'zod';

const leadSchema = z.object({
  first_name: z.string().min(1, 'First name required'),
  last_name: z.string().min(1, 'Last name required'),
  email: z.string().email('Valid email required'),
  phone: z.string().optional(),
  company: z.string().optional(),
  title: z.string().optional(),
});

type LeadFormData = z.infer<typeof leadSchema>;

export default function LeadsPage() {
  const navigate = useNavigate();
  const [page, setPage] = useState(1);
  const [search, setSearch] = useState('');
  const [sortField, setSortField] = useState('');
  const [sortDir, setSortDir] = useState<'asc' | 'desc'>('desc');
  const [showCreateModal, setShowCreateModal] = useState(false);
  const [deleteId, setDeleteId] = useState<string | null>(null);

  const debouncedSearch = useDebounce(search);
  const ordering = sortField ? `${sortDir === 'desc' ? '-' : ''}${sortField}` : '-created_at';

  const { data, isLoading } = useList<Lead>('leads', '/leads/', {
    page,
    page_size: 20,
    search: debouncedSearch,
    ordering,
  });

  const createMutation = useCreate<Lead>('leads', '/leads/', { successMessage: 'Lead created!' });
  const deleteMutation = useDelete('leads', '/leads/', { successMessage: 'Lead deleted!' });

  const {
    register,
    handleSubmit,
    reset,
    formState: { errors },
  } = useForm<LeadFormData>({ resolver: zodResolver(leadSchema) });

  const handleSort = useCallback((field: string) => {
    setSortDir((prev) => (sortField === field && prev === 'asc' ? 'desc' : 'asc'));
    setSortField(field);
  }, [sortField]);

  const onCreateSubmit = async (formData: LeadFormData) => {
    await createMutation.mutateAsync(formData);
    setShowCreateModal(false);
    reset();
  };

  const handleDelete = async () => {
    if (deleteId) {
      await deleteMutation.mutateAsync(deleteId);
      setDeleteId(null);
    }
  };

  const columns: Column<Lead>[] = [
    {
      key: 'full_name',
      label: 'Name',
      sortable: true,
      render: (lead) => (
        <div>
          <p className="font-medium text-gray-900">{lead.full_name}</p>
          <p className="text-xs text-gray-500">{lead.email}</p>
        </div>
      ),
    },
    { key: 'company', label: 'Company', sortable: true },
    {
      key: 'status',
      label: 'Status',
      render: (lead) =>
        lead.status ? (
          <span className={`inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-medium ${getStatusColor(lead.status.slug)}`}>
            {lead.status.name}
          </span>
        ) : (
          <Badge>New</Badge>
        ),
    },
    {
      key: 'source',
      label: 'Source',
      render: (lead) => <span className="text-sm text-gray-600">{lead.source?.name || '—'}</span>,
    },
    {
      key: 'lead_score',
      label: 'Score',
      sortable: true,
      render: (lead) => (
        <div className="flex items-center gap-2">
          <div className="h-2 w-16 rounded-full bg-gray-200">
            <div
              className="h-2 rounded-full bg-primary-500"
              style={{ width: `${Math.min(lead.lead_score, 100)}%` }}
            />
          </div>
          <span className="text-xs text-gray-500">{lead.lead_score}</span>
        </div>
      ),
    },
    {
      key: 'created_at',
      label: 'Created',
      sortable: true,
      render: (lead) => <span className="text-sm text-gray-500">{formatDate(lead.created_at)}</span>,
    },
    {
      key: 'actions',
      label: '',
      render: (lead) => (
        <button
          onClick={(e) => { e.stopPropagation(); setDeleteId(lead.id); }}
          className="rounded p-1 text-gray-400 hover:bg-red-50 hover:text-red-600"
        >
          <Trash2 className="h-4 w-4" />
        </button>
      ),
    },
  ];

  return (
    <div className="space-y-6">
      <PageHeader
        title="Leads"
        subtitle={`${data?.meta?.count || 0} total leads`}
        actions={
          <div className="flex gap-3">
            <Button variant="secondary" icon={<Download className="h-4 w-4" />}>
              Export
            </Button>
            <Button icon={<Plus className="h-4 w-4" />} onClick={() => setShowCreateModal(true)}>
              Add Lead
            </Button>
          </div>
        }
      />

      <SearchInput
        value={search}
        onChange={setSearch}
        placeholder="Search leads by name, email, company..."
        className="max-w-md"
      />

      <DataTable<Lead>
        columns={columns}
        data={data?.data || []}
        loading={isLoading}
        sortField={sortField}
        sortDir={sortDir}
        onSort={handleSort}
        onRowClick={(lead) => navigate(`/leads/${lead.id}`)}
      />

      <Pagination
        page={page}
        pageSize={20}
        total={data?.meta?.count || 0}
        onPageChange={setPage}
      />

      {/* Create Lead Modal */}
      <Modal open={showCreateModal} onClose={() => setShowCreateModal(false)} title="New Lead" size="lg">
        <form onSubmit={handleSubmit(onCreateSubmit)} className="space-y-4">
          <div className="grid grid-cols-2 gap-4">
            <Input label="First Name" error={errors.first_name?.message} {...register('first_name')} />
            <Input label="Last Name" error={errors.last_name?.message} {...register('last_name')} />
          </div>
          <Input label="Email" type="email" error={errors.email?.message} {...register('email')} />
          <div className="grid grid-cols-2 gap-4">
            <Input label="Phone" error={errors.phone?.message} {...register('phone')} />
            <Input label="Company" error={errors.company?.message} {...register('company')} />
          </div>
          <Input label="Title" error={errors.title?.message} {...register('title')} />
          <div className="flex justify-end gap-3 pt-4">
            <Button variant="secondary" type="button" onClick={() => setShowCreateModal(false)}>
              Cancel
            </Button>
            <Button type="submit" loading={createMutation.isPending}>
              Create Lead
            </Button>
          </div>
        </form>
      </Modal>

      {/* Delete Confirm */}
      <ConfirmDialog
        open={!!deleteId}
        onClose={() => setDeleteId(null)}
        onConfirm={handleDelete}
        title="Delete Lead"
        message="Are you sure you want to delete this lead? This action cannot be undone."
        confirmLabel="Delete"
        loading={deleteMutation.isPending}
      />
    </div>
  );
}
