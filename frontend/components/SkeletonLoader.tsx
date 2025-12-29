'use client';

/**
 * Skeleton loader component for loading states.
 * Provides smooth loading experience with animated placeholders.
 */

export function SkeletonLoader() {
  return (
    <div className="space-y-6 animate-pulse">
      <div className="h-8 bg-white/10 rounded-lg w-3/4"></div>
      <div className="space-y-3">
        <div className="h-4 bg-white/10 rounded w-full"></div>
        <div className="h-4 bg-white/10 rounded w-5/6"></div>
        <div className="h-4 bg-white/10 rounded w-4/6"></div>
      </div>
      <div className="grid grid-cols-2 gap-4">
        <div className="h-20 bg-white/10 rounded-xl"></div>
        <div className="h-20 bg-white/10 rounded-xl"></div>
      </div>
    </div>
  );
}

export function AnalysisSkeleton() {
  return (
    <div className="space-y-6 mt-8 animate-pulse">
      {/* Insights Skeleton */}
      <div className="bg-white/10 border border-white/20 rounded-xl p-6">
        <div className="h-6 bg-white/20 rounded w-1/3 mb-4"></div>
        <div className="grid grid-cols-2 gap-4">
          {[1, 2, 3, 4].map((i) => (
            <div key={i} className="space-y-2">
              <div className="h-3 bg-white/20 rounded w-1/2"></div>
              <div className="h-4 bg-white/20 rounded w-3/4"></div>
            </div>
          ))}
        </div>
      </div>
      
      {/* Agent Skeleton */}
      <div className="bg-white/10 border border-white/20 rounded-xl p-6">
        <div className="h-6 bg-white/20 rounded w-1/3 mb-4"></div>
        <div className="space-y-3">
          <div className="h-4 bg-white/20 rounded w-1/4"></div>
          <div className="h-4 bg-white/20 rounded w-1/3"></div>
          <div className="h-20 bg-white/20 rounded-lg"></div>
        </div>
      </div>
    </div>
  );
}

