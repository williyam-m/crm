/**
 * Pipeline board — Kanban-style deal pipeline view.
 */
import { useState } from 'react';
import { useList } from '@/shared/hooks';
import { PageHeader, Loading, Badge } from '@/shared/components';
import type { Deal, Pipeline } from '@/core/types';
import { formatCurrency } from '@/shared/utils';
import { useQuery } from '@tanstack/react-query';
import apiClient from '@/core/api/client';

export default function PipelinePage() {
  // Fetch pipelines
  const { data: pipelinesRes, isLoading: loadingPipelines } = useQuery({
    queryKey: ['pipelines'],
    queryFn: async () => {
      const { data } = await apiClient.get('/pipelines/');
      return (data.data || []) as Pipeline[];
    },
  });

  const pipelines = pipelinesRes || [];
  const [activePipeline, setActivePipeline] = useState<string | null>(null);

  const currentPipeline = activePipeline
    ? pipelines.find((p) => p.id === activePipeline)
    : pipelines[0];

  // Fetch deals for this pipeline
  const { data: dealsRes, isLoading: loadingDeals } = useList<Deal>(
    'pipeline-deals',
    '/deals/',
    {
      page_size: 100,
      pipeline: currentPipeline?.id,
    },
    { enabled: !!currentPipeline },
  );

  if (loadingPipelines) return <Loading />;

  const stages = currentPipeline?.stages || [];
  const deals = dealsRes?.data || [];

  // Group deals by stage
  const dealsByStage: Record<string, Deal[]> = {};
  stages.forEach((s) => {
    dealsByStage[s.id] = deals.filter((d) => d.stage === s.id);
  });

  return (
    <div className="space-y-6">
      <PageHeader
        title="Pipeline"
        subtitle={currentPipeline ? currentPipeline.name : 'No pipelines configured'}
        actions={
          pipelines.length > 1 ? (
            <div className="flex gap-2">
              {pipelines.map((p) => (
                <button
                  key={p.id}
                  onClick={() => setActivePipeline(p.id)}
                  className={`rounded-lg px-3 py-1.5 text-sm font-medium transition-colors ${
                    currentPipeline?.id === p.id
                      ? 'bg-primary-100 text-primary-700'
                      : 'text-gray-600 hover:bg-gray-100'
                  }`}
                >
                  {p.name}
                </button>
              ))}
            </div>
          ) : undefined
        }
      />

      {/* Kanban board */}
      <div className="flex gap-4 overflow-x-auto pb-4">
        {stages.map((stage) => (
          <div
            key={stage.id}
            className="min-w-[280px] max-w-[320px] flex-shrink-0"
          >
            {/* Stage header */}
            <div
              className="mb-3 flex items-center justify-between rounded-lg px-4 py-2"
              style={{ backgroundColor: stage.color ? `${stage.color}20` : '#f3f4f6' }}
            >
              <div className="flex items-center gap-2">
                <div
                  className="h-2.5 w-2.5 rounded-full"
                  style={{ backgroundColor: stage.color || '#6b7280' }}
                />
                <span className="text-sm font-semibold text-gray-900">{stage.name}</span>
              </div>
              <span className="text-xs font-medium text-gray-500">
                {dealsByStage[stage.id]?.length || 0}
              </span>
            </div>

            {/* Cards */}
            <div className="space-y-2">
              {loadingDeals ? (
                <div className="rounded-lg bg-white border border-gray-200 p-4">
                  <div className="animate-pulse space-y-2">
                    <div className="h-4 w-3/4 rounded bg-gray-200" />
                    <div className="h-3 w-1/2 rounded bg-gray-200" />
                  </div>
                </div>
              ) : (
                (dealsByStage[stage.id] || []).map((deal) => (
                  <div
                    key={deal.id}
                    className="cursor-pointer rounded-lg border border-gray-200 bg-white p-4 shadow-sm hover:shadow-md transition-shadow"
                  >
                    <p className="text-sm font-medium text-gray-900">{deal.name}</p>
                    <p className="mt-1 text-lg font-bold text-gray-900">
                      {formatCurrency(deal.amount)}
                    </p>
                    <div className="mt-2 flex items-center justify-between">
                      <span className="text-xs text-gray-500">{deal.probability}% prob.</span>
                      {deal.is_won && <Badge variant="success">Won</Badge>}
                      {deal.is_lost && <Badge variant="danger">Lost</Badge>}
                    </div>
                  </div>
                ))
              )}
              {!loadingDeals && (dealsByStage[stage.id] || []).length === 0 && (
                <div className="rounded-lg border-2 border-dashed border-gray-200 p-8 text-center">
                  <p className="text-xs text-gray-400">No deals</p>
                </div>
              )}
            </div>
          </div>
        ))}

        {stages.length === 0 && (
          <div className="flex-1 flex items-center justify-center py-20">
            <p className="text-gray-500">No pipeline stages configured. Add stages in settings.</p>
          </div>
        )}
      </div>
    </div>
  );
}
