'use client';

import { Upload, FileText } from 'lucide-react';

interface EmptyStateProps {
  type: 'no-file' | 'no-results' | 'no-history';
  onAction?: () => void;
}

export function EmptyState({ type, onAction }: EmptyStateProps) {
  const states = {
    'no-file': {
      icon: Upload,
      title: 'Ready to transform your chat logs?',
      description: 'Select a chat log file to get started with AI-powered analysis',
      actionLabel: 'Select File',
    },
    'no-results': {
      icon: FileText,
      title: 'No results yet',
      description: 'Upload a chat log file to see analysis results',
      actionLabel: 'Upload File',
    },
    'no-history': {
      icon: FileText,
      title: 'No chat logs yet',
      description: 'Start by uploading your first chat log file',
      actionLabel: 'Upload File',
    },
  };

  const state = states[type];
  const Icon = state.icon;

  return (
    <div className="flex flex-col items-center justify-center py-12 px-4 text-center">
      <div className="mb-4 p-4 bg-white/10 rounded-full">
        <Icon className="h-8 w-8 text-white/60" />
      </div>
      <h3 className="text-xl font-semibold text-white mb-2">{state.title}</h3>
      <p className="text-white/70 mb-6 max-w-md">{state.description}</p>
      {onAction && (
        <button
          onClick={onAction}
          className="px-6 py-3 bg-gradient-to-r from-purple-500 to-blue-500 hover:from-purple-600 hover:to-blue-600 text-white font-medium rounded-xl transition-all duration-200"
        >
          {state.actionLabel}
        </button>
      )}
    </div>
  );
}

