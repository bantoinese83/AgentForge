/**
 * Custom hook for file upload and analysis state management.
 * Follows DRY, SOLID, and KISS principles.
 */

import { useCallback, useMemo, useState } from 'react';

import { apiClient } from '@/lib/api';
import { APP_CONFIG } from '@/lib/constants';
import { getErrorMessage } from '@/lib/messages';
import { measurePerformance } from '@/lib/performance';
import { AnalysisResult } from '@/lib/types';

interface UseFileUploadReturn {
  file: File | null;
  uploading: boolean;
  analyzing: boolean;
  result: AnalysisResult | null;
  error: string | null;
  setFile: (file: File | null) => void;
  handleUpload: () => Promise<void>;
  reset: () => void;
}

export function useFileUpload(): UseFileUploadReturn {
  const [file, setFile] = useState<File | null>(null);
  const [uploading, setUploading] = useState(false);
  const [analyzing, setAnalyzing] = useState(false);
  const [result, setResult] = useState<AnalysisResult | null>(null);
  const [error, setError] = useState<string | null>(null);

  const handleUpload = useCallback(async () => {
    if (!file) return;

    // Edge case: Validate file before upload
    if (file.size === 0) {
      setError('The selected file is empty. Please choose a different file.');
      return;
    }

    if (file.size > APP_CONFIG.maxFileSize) {
      setError(`File is too large. Maximum size is ${APP_CONFIG.maxFileSize / 1024 / 1024}MB.`);
      return;
    }

    setUploading(true);
    setError(null);
    setResult(null);

    try {
      // Measure upload performance
      const chatLog = await measurePerformance('file_upload', async () => {
        const uploadPromise = apiClient.uploadChatLog(file);
        const timeoutPromise = new Promise<never>((_, reject) =>
          setTimeout(() => reject(new Error('Upload timeout')), APP_CONFIG.apiTimeout)
        );
        return Promise.race([uploadPromise, timeoutPromise]);
      });

      setUploading(false);
      setAnalyzing(true);

      // Measure analysis performance with retry logic
      const analysis = await measurePerformance('chat_analysis', async () => {
        let result;
        let lastError: Error | null = null;

        for (let attempt = 0; attempt < APP_CONFIG.retryAttempts; attempt++) {
          try {
            result = await apiClient.analyzeChatLog(chatLog.id);
            break;
          } catch (err) {
            lastError = err instanceof Error ? err : new Error('Analysis failed');
            if (attempt < APP_CONFIG.retryAttempts - 1) {
              await new Promise((resolve) =>
                setTimeout(resolve, APP_CONFIG.retryDelay * (attempt + 1))
              );
            }
          }
        }

        if (!result && lastError) {
          throw lastError;
        }

        return result!;
      });

      setResult(analysis.result);
      setAnalyzing(false);
    } catch (err) {
      setError(getErrorMessage(err));
      setUploading(false);
      setAnalyzing(false);
    }
  }, [file]);

  const reset = useCallback(() => {
    setFile(null);
    setUploading(false);
    setAnalyzing(false);
    setResult(null);
    setError(null);
  }, []);

  // Memoize computed values for performance
  const isProcessing = useMemo(
    () => uploading || analyzing,
    [uploading, analyzing]
  );

  const canUpload = useMemo(() => !isProcessing && file !== null, [isProcessing, file]);

  return {
    file,
    uploading,
    analyzing,
    result,
    error,
    isProcessing,
    canUpload,
    setFile,
    handleUpload,
    reset,
  };
}

