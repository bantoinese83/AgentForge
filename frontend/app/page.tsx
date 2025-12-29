'use client';

import { lazy, Suspense, useCallback } from 'react';
import { BarChart3, Sparkles, Upload, Zap } from 'lucide-react';

import { ErrorBoundary } from '@/components/ErrorBoundary';
import { EmptyState } from '@/components/EmptyState';
import { FileUpload } from '@/components/FileUpload';
import { AnalysisSkeleton } from '@/components/SkeletonLoader';
import { useFileUpload } from '@/hooks/useFileUpload';
import { userMessages } from '@/lib/messages';

// Lazy load AnalysisResults for code splitting and performance
const AnalysisResults = lazy(() =>
  import('@/components/AnalysisResults').then((mod) => ({
    default: mod.AnalysisResults,
  }))
);

export default function Home() {
  const {
    file,
    uploading,
    analyzing,
    result,
    error,
    setFile,
    handleUpload,
  } = useFileUpload();

  const handleError = useCallback((errorMessage: string) => {
    // Error is handled by the hook, but we can add additional handling here
    // In production, you might want to send to error tracking service
    if (process.env.NODE_ENV === 'development') {
      // eslint-disable-next-line no-console
      console.error('File upload error:', errorMessage);
    }
  }, []);

  return (
    <ErrorBoundary>
      <div className="min-h-screen bg-gradient-to-br from-purple-900 via-blue-900 to-indigo-900">
      {/* Header */}
      <header className="container mx-auto px-4 py-6">
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-2">
            <Sparkles className="h-8 w-8 text-white" />
            <h1 className="text-2xl font-bold text-white">AgentForge</h1>
          </div>
          <nav className="hidden md:flex space-x-6">
            <a href="#" className="text-white/80 hover:text-white">Features</a>
            <a href="#" className="text-white/80 hover:text-white">Pricing</a>
            <a href="#" className="text-white/80 hover:text-white">Docs</a>
          </nav>
        </div>
      </header>

      {/* Hero Section */}
      <main className="container mx-auto px-4 py-12">
        <div className="max-w-4xl mx-auto text-center mb-12">
          <h2 className="text-5xl font-bold text-white mb-6">
            Transform Chat Logs into
            <span className="block text-transparent bg-clip-text bg-gradient-to-r from-purple-400 to-blue-400">
              Production-Ready AI Agents
            </span>
          </h2>
          <p className="text-xl text-white/80 mb-8">
            Upload customer support conversations and get instant AI agents, microsites, and outreach sequences
          </p>
        </div>

        {/* Upload Section */}
        <div className="max-w-2xl mx-auto">
          <div className="bg-white/10 backdrop-blur-xl rounded-2xl p-8 border border-white/20">
            <div className="space-y-6">
              {/* File Input */}
              <FileUpload
                file={file}
                onFileChange={setFile}
                onError={handleError}
                disabled={uploading || analyzing}
              />

              {/* Upload Button */}
              <button
                onClick={handleUpload}
                disabled={!file || uploading || analyzing}
                className="w-full bg-gradient-to-r from-purple-500 to-blue-500 hover:from-purple-600 hover:to-blue-600 disabled:from-gray-500 disabled:to-gray-600 text-white font-bold py-4 px-8 rounded-xl transition-all duration-200 flex items-center justify-center space-x-2 disabled:cursor-not-allowed"
              >
                {uploading ? (
                  <>
                    <div className="animate-spin rounded-full h-5 w-5 border-b-2 border-white"></div>
                    <span>{userMessages.status.uploading}</span>
                  </>
                ) : analyzing ? (
                  <>
                    <div className="animate-spin rounded-full h-5 w-5 border-b-2 border-white"></div>
                    <span>{userMessages.status.analyzing}</span>
                  </>
                ) : (
                  <>
                    <Zap className="h-5 w-5" />
                    <span>Generate AI Agent</span>
                  </>
                )}
              </button>

              {/* Error Message */}
              {error && (
                <div className="bg-red-500/20 border border-red-500/50 rounded-xl p-4 text-red-200">
                  {error}
                </div>
              )}

              {/* Loading State */}
              {analyzing && <AnalysisSkeleton />}

              {/* Empty State */}
              {!file && !uploading && !analyzing && !result && (
                <EmptyState type="no-file" />
              )}

              {/* Results - Lazy loaded for performance */}
              {result && !analyzing && (
                <Suspense fallback={<AnalysisSkeleton />}>
                  <AnalysisResults result={result} />
                </Suspense>
              )}
            </div>
          </div>
        </div>

        {/* Features Section */}
        <div className="max-w-6xl mx-auto mt-20 grid grid-cols-1 md:grid-cols-3 gap-8">
          <div className="bg-white/10 backdrop-blur-xl rounded-xl p-6 border border-white/20">
            <Upload className="h-10 w-10 text-purple-400 mb-4" />
            <h3 className="text-xl font-bold text-white mb-2">Upload Chat Logs</h3>
            <p className="text-white/70">
              Support TXT, CSV, JSON, and PDF formats. Process in seconds.
            </p>
          </div>
          <div className="bg-white/10 backdrop-blur-xl rounded-xl p-6 border border-white/20">
            <Sparkles className="h-10 w-10 text-blue-400 mb-4" />
            <h3 className="text-xl font-bold text-white mb-2">AI Analysis</h3>
            <p className="text-white/70">
              Multi-agent LangGraph workflow extracts insights and generates agents.
            </p>
          </div>
          <div className="bg-white/10 backdrop-blur-xl rounded-xl p-6 border border-white/20">
            <BarChart3 className="h-10 w-10 text-green-400 mb-4" />
            <h3 className="text-xl font-bold text-white mb-2">Deploy Instantly</h3>
            <p className="text-white/70">
              Get production-ready agents, microsites, and outreach sequences.
            </p>
          </div>
        </div>
      </main>

      {/* Footer */}
      <footer className="container mx-auto px-4 py-8 mt-20 border-t border-white/20">
        <div className="text-center text-white/60">
          <p>&copy; 2025 AgentForge. Built for AI/LLM Agent Engineer portfolio.</p>
        </div>
      </footer>
      </div>
    </ErrorBoundary>
  );
}

