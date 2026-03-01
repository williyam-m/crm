/**
 * Lead detail page.
 */
import React from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useDetail, useUpdate } from '@/shared/hooks';
import type { Lead } from '@/core/types';
import { PageHeader, Badge, Loading, Button } from '@/shared/components';
import { formatDate, getStatusColor } from '@/shared/utils';
import { ArrowLeft, Mail, Phone, Building2, Star } from 'lucide-react';

export default function LeadDetailPage() {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const { data, isLoading } = useDetail<Lead>('lead', '/leads/', id);
  const updateMutation = useUpdate<Lead>('leads', '/leads/');

  if (isLoading) return <Loading />;
  const lead = data?.data;
  if (!lead) return <div className="py-20 text-center text-gray-500">Lead not found</div>;

  return (
    <div className="space-y-6">
      <PageHeader
        title={lead.full_name}
        subtitle={lead.company || lead.title || 'Lead'}
        actions={
          <div className="flex gap-3">
            <Button variant="secondary" icon={<ArrowLeft className="h-4 w-4" />} onClick={() => navigate('/leads')}>
              Back
            </Button>
            <Button
              onClick={() => updateMutation.mutate({ id: lead.id, data: { is_converted: true } })}
              disabled={lead.is_converted}
            >
              {lead.is_converted ? 'Converted' : 'Convert to Contact'}
            </Button>
          </div>
        }
      />

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
        {/* Main Info */}
        <div className="card lg:col-span-2 space-y-6">
          <h3 className="text-lg font-semibold text-gray-900">Lead Information</h3>
          <div className="grid grid-cols-2 gap-4">
            <InfoRow icon={<Mail className="h-4 w-4" />} label="Email" value={lead.email} />
            <InfoRow icon={<Phone className="h-4 w-4" />} label="Phone" value={lead.phone} />
            <InfoRow icon={<Building2 className="h-4 w-4" />} label="Company" value={lead.company} />
            <InfoRow icon={<Star className="h-4 w-4" />} label="Title" value={lead.title} />
          </div>
        </div>

        {/* Sidebar */}
        <div className="space-y-4">
          <div className="card">
            <h4 className="text-sm font-semibold text-gray-900 mb-3">Status</h4>
            {lead.status ? (
              <span className={`inline-flex items-center rounded-full px-3 py-1 text-sm font-medium ${getStatusColor(lead.status.slug)}`}>
                {lead.status.name}
              </span>
            ) : (
              <Badge>New</Badge>
            )}
          </div>
          <div className="card">
            <h4 className="text-sm font-semibold text-gray-900 mb-3">Lead Score</h4>
            <div className="flex items-center gap-3">
              <div className="flex-1 h-3 rounded-full bg-gray-200">
                <div
                  className="h-3 rounded-full bg-primary-500 transition-all"
                  style={{ width: `${Math.min(lead.lead_score, 100)}%` }}
                />
              </div>
              <span className="text-lg font-bold text-primary-600">{lead.lead_score}</span>
            </div>
          </div>
          <div className="card">
            <h4 className="text-sm font-semibold text-gray-900 mb-3">Details</h4>
            <dl className="space-y-2 text-sm">
              <div className="flex justify-between">
                <dt className="text-gray-500">Source</dt>
                <dd className="text-gray-900">{lead.source?.name || '—'}</dd>
              </div>
              <div className="flex justify-between">
                <dt className="text-gray-500">Rating</dt>
                <dd className="text-gray-900">{lead.rating?.name || '—'}</dd>
              </div>
              <div className="flex justify-between">
                <dt className="text-gray-500">Assigned To</dt>
                <dd className="text-gray-900">{lead.assigned_to_name || '—'}</dd>
              </div>
              <div className="flex justify-between">
                <dt className="text-gray-500">Created</dt>
                <dd className="text-gray-900">{formatDate(lead.created_at)}</dd>
              </div>
            </dl>
          </div>
        </div>
      </div>
    </div>
  );
}

function InfoRow({ icon, label, value }: { icon: React.ReactNode; label: string; value: string }) {
  return (
    <div className="flex items-start gap-3">
      <div className="mt-0.5 text-gray-400">{icon}</div>
      <div>
        <p className="text-xs text-gray-500">{label}</p>
        <p className="text-sm font-medium text-gray-900">{value || '—'}</p>
      </div>
    </div>
  );
}
