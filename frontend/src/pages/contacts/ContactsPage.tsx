/**
 * Contacts list page.
 */
import { useState, useCallback } from 'react';
import { useNavigate } from 'react-router-dom';
import { useList, useCreate, useDelete, useDebounce } from '@/shared/hooks';
import {
  PageHeader, DataTable, Pagination, SearchInput, Button,
  ConfirmDialog, Modal, Input,
} from '@/shared/components';
import type { Column } from '@/shared/components';
import type { Contact } from '@/core/types';
import { formatDate } from '@/shared/utils';
import { Plus, Trash2 } from 'lucide-react';
import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { z } from 'zod';

const contactSchema = z.object({
  first_name: z.string().min(1, 'Required'),
  last_name: z.string().min(1, 'Required'),
  email: z.string().email('Valid email required'),
  phone: z.string().optional(),
  title: z.string().optional(),
});

type ContactFormData = z.infer<typeof contactSchema>;

export default function ContactsPage() {
  const navigate = useNavigate();
  const [page, setPage] = useState(1);
  const [search, setSearch] = useState('');
  const [sortField, setSortField] = useState('');
  const [sortDir, setSortDir] = useState<'asc' | 'desc'>('desc');
  const [showCreate, setShowCreate] = useState(false);
  const [deleteId, setDeleteId] = useState<string | null>(null);

  const debouncedSearch = useDebounce(search);
  const ordering = sortField ? `${sortDir === 'desc' ? '-' : ''}${sortField}` : '-created_at';

  const { data, isLoading } = useList<Contact>('contacts', '/contacts/', {
    page, page_size: 20, search: debouncedSearch, ordering,
  });

  const createMutation = useCreate<Contact>('contacts', '/contacts/', { successMessage: 'Contact created!' });
  const deleteMutation = useDelete('contacts', '/contacts/', { successMessage: 'Contact deleted!' });

  const { register, handleSubmit, reset, formState: { errors } } = useForm<ContactFormData>({
    resolver: zodResolver(contactSchema),
  });

  const handleSort = useCallback((field: string) => {
    setSortDir((prev) => (sortField === field && prev === 'asc' ? 'desc' : 'asc'));
    setSortField(field);
  }, [sortField]);

  const columns: Column<Contact>[] = [
    {
      key: 'full_name', label: 'Name', sortable: true,
      render: (c) => (
        <div>
          <p className="font-medium text-gray-900">{c.full_name}</p>
          <p className="text-xs text-gray-500">{c.email}</p>
        </div>
      ),
    },
    { key: 'phone', label: 'Phone' },
    { key: 'title', label: 'Title' },
    {
      key: 'account_name', label: 'Account',
      render: (c) => <span className="text-sm text-gray-600">{c.account_name || '—'}</span>,
    },
    {
      key: 'created_at', label: 'Created', sortable: true,
      render: (c) => <span className="text-sm text-gray-500">{formatDate(c.created_at)}</span>,
    },
    {
      key: 'actions', label: '',
      render: (c) => (
        <button onClick={(e) => { e.stopPropagation(); setDeleteId(c.id); }}
          className="rounded p-1 text-gray-400 hover:bg-red-50 hover:text-red-600">
          <Trash2 className="h-4 w-4" />
        </button>
      ),
    },
  ];

  return (
    <div className="space-y-6">
      <PageHeader
        title="Contacts"
        subtitle={`${data?.meta?.count || 0} total contacts`}
        actions={
          <Button icon={<Plus className="h-4 w-4" />} onClick={() => setShowCreate(true)}>
            Add Contact
          </Button>
        }
      />
      <SearchInput value={search} onChange={setSearch} placeholder="Search contacts..." className="max-w-md" />
      <DataTable<Contact> columns={columns} data={data?.data || []} loading={isLoading}
        sortField={sortField} sortDir={sortDir} onSort={handleSort}
        onRowClick={(c) => navigate(`/contacts/${c.id}`)} />
      <Pagination page={page} pageSize={20} total={data?.meta?.count || 0} onPageChange={setPage} />

      <Modal open={showCreate} onClose={() => setShowCreate(false)} title="New Contact">
        <form onSubmit={handleSubmit(async (d) => { await createMutation.mutateAsync(d); setShowCreate(false); reset(); })} className="space-y-4">
          <div className="grid grid-cols-2 gap-4">
            <Input label="First Name" error={errors.first_name?.message} {...register('first_name')} />
            <Input label="Last Name" error={errors.last_name?.message} {...register('last_name')} />
          </div>
          <Input label="Email" type="email" error={errors.email?.message} {...register('email')} />
          <Input label="Phone" {...register('phone')} />
          <Input label="Title" {...register('title')} />
          <div className="flex justify-end gap-3 pt-4">
            <Button variant="secondary" type="button" onClick={() => setShowCreate(false)}>Cancel</Button>
            <Button type="submit" loading={createMutation.isPending}>Create</Button>
          </div>
        </form>
      </Modal>

      <ConfirmDialog open={!!deleteId} onClose={() => setDeleteId(null)}
        onConfirm={async () => { if (deleteId) { await deleteMutation.mutateAsync(deleteId); setDeleteId(null); } }}
        title="Delete Contact" confirmLabel="Delete" loading={deleteMutation.isPending} />
    </div>
  );
}
