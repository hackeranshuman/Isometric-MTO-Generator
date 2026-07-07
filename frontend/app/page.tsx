"use client";

import { useCallback, useEffect, useState } from "react";
import FileUpload from "@/components/FileUpload";
import ProjectInfo from "@/components/ProjectInfo";
import ResultsTable from "@/components/ResultsTable";
import SummaryCards from "@/components/SummaryCards";
import {
  checkHealth,
  extractMTO,
  getCsvDownloadUrl,
  MTOReport,
} from "@/lib/api";

type AppState = "idle" | "processing" | "complete" | "error";

export default function Home() {
  const [state, setState] = useState<AppState>("idle");
  const [mto, setMto] = useState<MTOReport | null>(null);
  const [jobId, setJobId] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [filename, setFilename] = useState<string | null>(null);
  const [backendOnline, setBackendOnline] = useState<boolean | null>(null);

  useEffect(() => {
    checkHealth().then(setBackendOnline);
  }, []);

  const handleFileSelect = useCallback(async (file: File) => {
    setState("processing");
    setError(null);
    setMto(null);
    setFilename(file.name);

    try {
      const result = await extractMTO(file);
      if (result.mto) {
        setMto(result.mto);
        setJobId(result.job_id);
        setState("complete");
      } else {
        throw new Error(result.error || "No MTO data returned");
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : "Extraction failed");
      setState("error");
    }
  }, []);

  const handleReset = () => {
    setState("idle");
    setMto(null);
    setJobId(null);
    setError(null);
    setFilename(null);
  };

  return (
    <main>
      <header className="header">
        <div className="container header-inner">
          <div className="logo">
            <svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="var(--color-accent)" strokeWidth="2">
              <rect x="3" y="3" width="18" height="18" rx="2" />
              <path d="M3 9h18M9 21V9" />
            </svg>
            <div>
              <h1>Isometric MTO Generator</h1>
              <p className="tagline">AI-powered Material Take-Off from piping drawings</p>
            </div>
          </div>
          <div className="status-indicator">
            <span className={`status-dot ${backendOnline ? "online" : backendOnline === false ? "offline" : ""}`} />
            <span className="status-text">
              {backendOnline === null ? "Checking..." : backendOnline ? "API Online" : "API Offline"}
            </span>
          </div>
        </div>
      </header>

      <div className="container main-content">
        {state === "idle" && (
          <section className="upload-section fade-in">
            <FileUpload onFileSelect={handleFileSelect} disabled={backendOnline === false} />
          </section>
        )}

        {state === "processing" && (
          <section className="processing-section fade-in">
            <div className="card processing-card">
              <div className="spinner" />
              <h2>Extracting MTO...</h2>
              <p className="processing-file">{filename}</p>
              <p className="processing-hint">
                Analyzing isometric drawing with vision AI. This may take up to 60 seconds.
              </p>
            </div>
          </section>
        )}

        {state === "error" && (
          <section className="error-section fade-in">
            <div className="card error-card">
              <h2>Extraction Failed</h2>
              <p className="error-message">{error}</p>
              <button className="btn btn-primary" onClick={handleReset}>
                Try Again
              </button>
            </div>
          </section>
        )}

        {state === "complete" && mto && (
          <section className="results-section">
            <div className="results-header fade-in">
              <div>
                <h2>MTO Report</h2>
                <p className="results-filename">{filename}</p>
              </div>
              <div className="results-actions">
                {jobId && (
                  <a
                    href={getCsvDownloadUrl(jobId)}
                    className="btn btn-secondary"
                    download
                  >
                    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                      <path d="M21 15v4a2 2 0 01-2 2H5a2 2 0 01-2-2v-4" />
                      <polyline points="7 10 12 15 17 10" />
                      <line x1="12" y1="15" x2="12" y2="3" />
                    </svg>
                    Download CSV
                  </a>
                )}
                <button className="btn btn-primary" onClick={handleReset}>
                  New Upload
                </button>
              </div>
            </div>

            <div className="results-body">
              <ProjectInfo info={mto.project_info} />
              <SummaryCards summary={mto.summary} />
              <div className="card table-card fade-in">
                <h3 className="section-title">Line Items</h3>
                <ResultsTable items={mto.line_items} />
              </div>
            </div>
          </section>
        )}
      </div>

      <style jsx>{`
        .header {
          border-bottom: 1px solid var(--color-border);
          background: var(--color-surface);
          padding: 1.25rem 0;
        }
        .header-inner {
          display: flex;
          justify-content: space-between;
          align-items: center;
        }
        .logo {
          display: flex;
          align-items: center;
          gap: 0.75rem;
        }
        .logo h1 {
          font-size: 1.25rem;
          font-weight: 700;
        }
        .tagline {
          font-size: 0.8125rem;
          color: var(--color-text-muted);
        }
        .status-indicator {
          display: flex;
          align-items: center;
          gap: 0.5rem;
          font-size: 0.8125rem;
          color: var(--color-text-muted);
        }
        .status-dot {
          width: 8px;
          height: 8px;
          border-radius: 50%;
          background: var(--color-warning);
        }
        .status-dot.online {
          background: var(--color-success);
        }
        .status-dot.offline {
          background: var(--color-error);
        }
        .main-content {
          padding: 2rem 1.5rem 4rem;
        }
        .upload-section {
          max-width: 600px;
          margin: 3rem auto;
        }
        .processing-section,
        .error-section {
          max-width: 500px;
          margin: 4rem auto;
        }
        .processing-card,
        .error-card {
          text-align: center;
          padding: 3rem 2rem;
        }
        .processing-card .spinner {
          margin: 0 auto 1.5rem;
          width: 32px;
          height: 32px;
        }
        .processing-file {
          color: var(--color-accent);
          font-family: var(--font-mono);
          font-size: 0.875rem;
          margin: 0.5rem 0;
        }
        .processing-hint {
          color: var(--color-text-muted);
          font-size: 0.8125rem;
          margin-top: 0.5rem;
        }
        .error-message {
          color: var(--color-error);
          margin: 1rem 0 1.5rem;
        }
        .results-header {
          display: flex;
          justify-content: space-between;
          align-items: flex-start;
          margin-bottom: 1.5rem;
          flex-wrap: wrap;
          gap: 1rem;
        }
        .results-header h2 {
          font-size: 1.5rem;
        }
        .results-filename {
          color: var(--color-text-muted);
          font-size: 0.875rem;
          font-family: var(--font-mono);
        }
        .results-actions {
          display: flex;
          gap: 0.75rem;
        }
        .results-body {
          display: flex;
          flex-direction: column;
          gap: 1.5rem;
        }
        .table-card {
          overflow: hidden;
        }
        .section-title {
          font-size: 0.875rem;
          font-weight: 600;
          text-transform: uppercase;
          letter-spacing: 0.05em;
          color: var(--color-text-muted);
          margin-bottom: 1rem;
        }
      `}</style>
    </main>
  );
}
