"use client";

import { useCallback, useState } from "react";

interface FileUploadProps {
  onFileSelect: (file: File) => void;
  disabled?: boolean;
}

const ACCEPTED_TYPES = [
  "application/pdf",
  "image/png",
  "image/jpeg",
  "image/jpg",
];

const ACCEPTED_EXTENSIONS = [".pdf", ".png", ".jpg", ".jpeg"];
const MAX_SIZE_MB = 10;

export default function FileUpload({ onFileSelect, disabled }: FileUploadProps) {
  const [dragOver, setDragOver] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const validate = useCallback((file: File): string | null => {
    const ext = "." + file.name.split(".").pop()?.toLowerCase();
    if (!ACCEPTED_EXTENSIONS.includes(ext)) {
      return `Unsupported file type. Accepted: ${ACCEPTED_EXTENSIONS.join(", ")}`;
    }
    if (file.size > MAX_SIZE_MB * 1024 * 1024) {
      return `File exceeds ${MAX_SIZE_MB} MB limit`;
    }
    return null;
  }, []);

  const handleFile = useCallback(
    (file: File) => {
      const err = validate(file);
      if (err) {
        setError(err);
        return;
      }
      setError(null);
      onFileSelect(file);
    },
    [validate, onFileSelect]
  );

  const onDrop = useCallback(
    (e: React.DragEvent) => {
      e.preventDefault();
      setDragOver(false);
      if (disabled) return;
      const file = e.dataTransfer.files[0];
      if (file) handleFile(file);
    },
    [disabled, handleFile]
  );

  return (
    <div className="upload-wrapper">
      <div
        className={`upload-zone ${dragOver ? "drag-over" : ""} ${disabled ? "disabled" : ""}`}
        onDragOver={(e) => { e.preventDefault(); setDragOver(true); }}
        onDragLeave={() => setDragOver(false)}
        onDrop={onDrop}
      >
        <div className="upload-icon">
          <svg width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5">
            <path d="M21 15v4a2 2 0 01-2 2H5a2 2 0 01-2-2v-4" />
            <polyline points="17 8 12 3 7 8" />
            <line x1="12" y1="3" x2="12" y2="15" />
          </svg>
        </div>
        <p className="upload-title">Drop isometric drawing here</p>
        <p className="upload-subtitle">PDF, PNG, JPG up to {MAX_SIZE_MB} MB</p>
        <label className="btn btn-primary upload-btn">
          Browse Files
          <input
            type="file"
            accept={ACCEPTED_TYPES.join(",")}
            disabled={disabled}
            onChange={(e) => {
              const file = e.target.files?.[0];
              if (file) handleFile(file);
            }}
            hidden
          />
        </label>
      </div>
      {error && <p className="upload-error">{error}</p>}

      <style jsx>{`
        .upload-wrapper {
          width: 100%;
        }
        .upload-zone {
          border: 2px dashed var(--color-border);
          border-radius: var(--radius-lg);
          padding: 3rem 2rem;
          text-align: center;
          transition: all 0.2s ease;
          background: var(--color-surface);
        }
        .upload-zone.drag-over {
          border-color: var(--color-primary);
          background: var(--color-surface-elevated);
        }
        .upload-zone.disabled {
          opacity: 0.5;
          pointer-events: none;
        }
        .upload-icon {
          color: var(--color-text-muted);
          margin-bottom: 1rem;
        }
        .upload-title {
          font-size: 1.125rem;
          font-weight: 600;
          margin-bottom: 0.25rem;
        }
        .upload-subtitle {
          color: var(--color-text-muted);
          font-size: 0.875rem;
          margin-bottom: 1.5rem;
        }
        .upload-btn {
          cursor: pointer;
        }
        .upload-error {
          color: var(--color-error);
          font-size: 0.875rem;
          margin-top: 0.75rem;
          text-align: center;
        }
      `}</style>
    </div>
  );
}
