'use client';

import { memo, useCallback } from 'react';

import { APP_CONFIG } from '@/lib/constants';
import { getErrorMessage, userMessages } from '@/lib/messages';

interface FileUploadProps {
  file: File | null;
  onFileChange: (file: File | null) => void;
  onError?: (error: string) => void;
  disabled?: boolean;
}

export const FileUpload = memo(function FileUpload({
  file,
  onFileChange,
  onError,
  disabled = false,
}: FileUploadProps) {
  const validateFile = useCallback(
    (selectedFile: File): boolean => {
      // Check file size
      if (selectedFile.size > APP_CONFIG.maxFileSize) {
        onError?.(userMessages.errors.fileTooLarge);
        return false;
      }

      // Check file type
      const fileExtension = selectedFile.name
        .toLowerCase()
        .substring(selectedFile.name.lastIndexOf('.'));
      
      if (!APP_CONFIG.allowedFileTypes.includes(fileExtension)) {
        onError?.(userMessages.errors.invalidFileType);
        return false;
      }

      // Check if file is empty
      if (selectedFile.size === 0) {
        onError?.(userMessages.errors.emptyFile);
        return false;
      }

      return true;
    },
    [onError]
  );

  const handleFileChange = useCallback(
    (e: React.ChangeEvent<HTMLInputElement>) => {
      const selectedFile = e.target.files?.[0] || null;
      
      if (selectedFile && validateFile(selectedFile)) {
        onFileChange(selectedFile);
      } else if (!selectedFile) {
        onFileChange(null);
      }
    },
    [onFileChange, validateFile]
  );

  return (
    <div className="animate-fade-in">
      <label className="block text-white mb-2 font-medium">
        Upload Chat Log
      </label>
      <div className="flex items-center space-x-4">
        <input
          type="file"
          onChange={handleFileChange}
          accept={APP_CONFIG.allowedFileTypes.join(',')}
          className="flex-1 px-4 py-3 bg-white/20 border border-white/30 rounded-xl text-white placeholder-white/50 focus:outline-none focus:ring-2 focus:ring-purple-500 disabled:opacity-50 disabled:cursor-not-allowed transition-all duration-200"
          disabled={disabled}
          aria-label="Upload chat log file"
        />
        {file && (
          <span className="text-white/80 text-sm truncate max-w-xs animate-slide-in">
            {file.name}
          </span>
        )}
      </div>
      <p className="text-white/60 text-sm mt-2">
        {userMessages.info.supportedFormats} ({userMessages.info.maxFileSize})
      </p>
    </div>
  );
});

