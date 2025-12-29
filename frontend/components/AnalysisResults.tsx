'use client';

import { memo } from 'react';
import { BarChart3, Sparkles } from 'lucide-react';

import { AnalysisResult } from '@/lib/types';

interface AnalysisResultsProps {
  result: AnalysisResult;
}

export const AnalysisResults = memo(function AnalysisResults({
  result,
}: AnalysisResultsProps) {
  return (
    <div className="space-y-6 mt-8">
      {/* Insights */}
      {result.insights && (
        <div className="bg-green-500/20 border border-green-500/50 rounded-xl p-6">
          <h3 className="text-xl font-bold text-white mb-4 flex items-center space-x-2">
            <BarChart3 className="h-5 w-5" />
            <span>Analysis Insights</span>
          </h3>
          <div className="grid grid-cols-2 gap-4 text-white/90">
            <div>
              <p className="text-sm text-white/60">Sentiment</p>
              <p className="font-semibold capitalize">
                {result.insights.sentiment}
              </p>
            </div>
            <div>
              <p className="text-sm text-white/60">Intent</p>
              <p className="font-semibold">{result.insights.intent}</p>
            </div>
            <div>
              <p className="text-sm text-white/60">Topics</p>
              <p className="font-semibold">
                {result.insights.topics.join(', ') || 'None'}
              </p>
            </div>
            <div>
              <p className="text-sm text-white/60">Pain Points</p>
              <p className="font-semibold">
                {result.insights.pain_points.join(', ') || 'None'}
              </p>
            </div>
          </div>
        </div>
      )}

      {/* Generated Agent */}
      {(result.generated_agent || result.agent) && (
        <div className="bg-blue-500/20 border border-blue-500/50 rounded-xl p-6">
          <h3 className="text-xl font-bold text-white mb-4 flex items-center space-x-2">
            <Sparkles className="h-5 w-5" />
            <span>Generated Agent</span>
          </h3>
          <div className="space-y-3 text-white/90">
            <div>
              <p className="text-sm text-white/60">Name</p>
              <p className="font-semibold">
                {(result.generated_agent || result.agent)?.name || 'Unknown'}
              </p>
            </div>
            <div>
              <p className="text-sm text-white/60">Type</p>
              <p className="font-semibold capitalize">
                {((result.generated_agent || result.agent)?.type || '')
                  .replace('_', ' ')}
              </p>
            </div>
            {(result.generated_agent || result.agent)?.prompt_template && (
              <div>
                <p className="text-sm text-white/60">Prompt Preview</p>
                <p className="text-sm bg-black/20 p-3 rounded-lg mt-1">
                  {(result.generated_agent || result.agent)?.prompt_template?.substring(0, 200) || ''}...
                </p>
              </div>
            )}
          </div>
        </div>
      )}

      {/* Microsite Content */}
      {result.microsite_content && (
        <div className="bg-purple-500/20 border border-purple-500/50 rounded-xl p-6">
          <h3 className="text-xl font-bold text-white mb-4">
            Microsite Content
          </h3>
          <div className="space-y-3 text-white/90">
            <div>
              <p className="text-sm text-white/60">Hero Title</p>
              <p className="font-semibold">
                {result.microsite_content.hero_title}
              </p>
            </div>
            <div>
              <p className="text-sm text-white/60">Features</p>
              <ul className="list-disc list-inside mt-1">
                {result.microsite_content.features.map((feature, i) => (
                  <li key={i} className="text-sm">
                    {feature}
                  </li>
                ))}
              </ul>
            </div>
          </div>
        </div>
      )}
    </div>
  );
});

