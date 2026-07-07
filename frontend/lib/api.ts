export interface ProjectInfo {
  project_name?: string | null;
  drawing_number?: string | null;
  line_number?: string | null;
  revision?: string | null;
  material_spec?: string | null;
  design_pressure?: string | null;
  design_temperature?: string | null;
}

export interface LineItem {
  item_number: number;
  description: string;
  category: string;
  size?: string | null;
  rating?: string | null;
  material?: string | null;
  quantity: number;
  unit: string;
  length_m?: number | null;
  notes?: string | null;
  confidence?: number | null;
}

export interface MTOSummary {
  total_items: number;
  total_pipe_length_m: number;
  fitting_count: number;
  valve_count: number;
  flange_count: number;
  support_count: number;
  categories: Record<string, number>;
}

export interface MTOReport {
  project_info: ProjectInfo;
  line_items: LineItem[];
  components: unknown[];
  summary: MTOSummary;
}

export interface ExtractResponse {
  job_id: string;
  status: string;
  mto?: MTOReport;
  error?: string;
}

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export async function extractMTO(file: File): Promise<ExtractResponse> {
  const formData = new FormData();
  formData.append("file", file);

  const controller = new AbortController();
  const timeout = setTimeout(() => controller.abort(), 65000);

  try {
    const response = await fetch(`${API_BASE}/api/extract`, {
      method: "POST",
      body: formData,
      signal: controller.signal,
    });

    if (!response.ok) {
      const error = await response.json().catch(() => ({ detail: "Request failed" }));
      throw new Error(error.detail || `HTTP ${response.status}`);
    }

    return response.json();
  } finally {
    clearTimeout(timeout);
  }
}

export function getCsvDownloadUrl(jobId: string): string {
  return `${API_BASE}/api/mto/${jobId}/csv`;
}

export async function checkHealth(): Promise<boolean> {
  try {
    const response = await fetch(`${API_BASE}/api/health`);
    return response.ok;
  } catch {
    return false;
  }
}
