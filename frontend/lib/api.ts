import { Document, Delivery, ComplianceRun, ExportResult, ApiConnectionStatus } from './types';
import { MOCK_DOCUMENTS, MOCK_DELIVERIES, MOCK_RUNS } from './mockData';

const STORAGE_KEY = 'saf_demo_mode';

// Helper to check demo mode from storage or environment
export const isDemoMode = (): boolean => {
    if (typeof window !== 'undefined') {
        return localStorage.getItem(STORAGE_KEY) === 'true';
    }
    return false;
};

export const setDemoMode = (enabled: boolean) => {
    if (typeof window !== 'undefined') {
        localStorage.setItem(STORAGE_KEY, String(enabled));
        window.dispatchEvent(new Event('demo-mode-changed'));
    }
};

const joinUrl = (base: string, path: string): string => {
    const normalizedBase = base.replace(/\/+$/, '');
    const normalizedPath = path.replace(/^\/+/, '');
    return `${normalizedBase}/${normalizedPath}`;
};

interface ApiClientInterface {
    healthCheck(): Promise<boolean>;
    getDocuments(period?: string): Promise<Document[]>;
    getDocument(id: string): Promise<Document | undefined>;
    uploadDocument(file: File): Promise<Document>;
    validateDocument(id: string, isValid: boolean): Promise<boolean>;
    getDeliveries(period?: string): Promise<Delivery[]>;
    getRuns(): Promise<ComplianceRun[]>;
    getPeriods(): Promise<{ id: string; name: string }[]>;
    triggerRun(periodId: string, jurisdiction: 'UK' | 'EU'): Promise<ComplianceRun>;
    triggerExport(runId: string): Promise<ExportResult>;
    getBaseUrl?(): string; // Optional for diagnostics
}

class MockApi implements ApiClientInterface {
    async healthCheck(): Promise<boolean> { return true; }

    async getDocuments(period?: string): Promise<Document[]> {
        await new Promise(r => setTimeout(r, 600));
        if (period) return MOCK_DOCUMENTS.filter(d => d.periodStr === period);
        return MOCK_DOCUMENTS;
    }

    async getDocument(id: string): Promise<Document | undefined> {
        await new Promise(r => setTimeout(r, 400));
        return MOCK_DOCUMENTS.find(d => d.id === id);
    }

    async uploadDocument(file: File): Promise<Document> {
        await new Promise(r => setTimeout(r, 1000));
        const newDoc: Document = {
            id: `doc-${Date.now()}`,
            filename: file.name,
            uploadDate: new Date().toISOString(),
            periodStr: '2024-QCurrent',
            status: 'proposed',
            extractedFields: [{ key: 'mock_field', value: 'scanned_val', confidence: 0.88 }],
            evidenceSpans: {}
        };
        MOCK_DOCUMENTS.push(newDoc);
        return newDoc;
    }

    async validateDocument(id: string, isValid: boolean): Promise<boolean> {
        await new Promise(r => setTimeout(r, 500));
        const doc = MOCK_DOCUMENTS.find(d => d.id === id);
        if (doc) doc.status = isValid ? 'validated' : 'rejected';
        return true;
    }

    async getDeliveries(period?: string): Promise<Delivery[]> {
        await new Promise(r => setTimeout(r, 600));
        return MOCK_DELIVERIES;
    }

    async getRuns(): Promise<ComplianceRun[]> {
        await new Promise(r => setTimeout(r, 600));
        return MOCK_RUNS;
    }

    async triggerRun(period: string, jurisdiction: 'UK' | 'EU'): Promise<ComplianceRun> {
        await new Promise(r => setTimeout(r, 1500));
        const newRun: ComplianceRun = {
            id: `run-${Date.now()}`,
            periodStr: period,
            jurisdiction,
            runDate: new Date().toISOString(),
            status: 'completed',
            checks: [
                { id: 'c1', name: 'Mock Check 1', status: 'pass' },
                { id: 'c2', name: 'Mock Check 2', status: 'warn' }
            ]
        };
        MOCK_RUNS.push(newRun);
        return newRun;
    }

    async triggerExport(runId: string): Promise<ExportResult> {
        await new Promise(r => setTimeout(r, 1000));
        if (runId === 'run-2') {
            return {
                allowed: false,
                blockers: [{ reason: 'Missing data', fixSuggestion: 'Upload file X' }]
            };
        }
        return {
            allowed: true,
            downloadUrl: '#mock-download',
            evidenceIndexUrl: '#mock-index'
        };
    }

    async getPeriods(): Promise<{ id: string; name: string }[]> {
        return [{ id: 'p1', name: '2024-Q3' }, { id: 'p2', name: '2024-Q4' }];
    }

    getBaseUrl(): string { return 'MOCK_MODE'; }
}

class RealApi implements ApiClientInterface {
    private baseUrl: string;

    constructor() {
        this.baseUrl = process.env.NEXT_PUBLIC_API_BASE_URL || 'http://127.0.0.1:8000';
    }

    getBaseUrl(): string { return this.baseUrl; }

    private async request<T>(endpoint: string, options?: RequestInit): Promise<T> {
        const url = joinUrl(this.baseUrl, endpoint);
        try {
            console.log(`[API Request] ${options?.method || 'GET'} ${url}`);
            const res = await fetch(url, options);
            if (!res.ok) {
                throw new Error(`API Error: ${res.status} ${res.statusText} for ${url}`);
            }
            // Add a check for 204 No Content if relevant, but typically we return JSON
            if (res.status === 204) return {} as T;
            return res.json();
        } catch (e) {
            console.error("API Call Failed", e);
            // Re-throw with more info if it's a generic fetch error (likely CORS or Network)
            if (e instanceof TypeError && e.message === 'Failed to fetch') {
                throw new Error(`Network Error: Failed to connect to ${url}. Check CORS and if backend is running.`);
            }
            throw e;
        }
    }

    async healthCheck(): Promise<boolean> {
        try {
            await this.request('/health'); // assuming /health exists, or fallback to something valid
            return true;
        } catch (e) {
            // Try /docs as a fallback check if /health specific endpoint is missing but app is up
            try {
                const res = await fetch(joinUrl(this.baseUrl, '/docs'), { method: 'HEAD' });
                return res.ok;
            } catch {
                return false;
            }
        }
    }

    async getDocuments(period?: string): Promise<Document[]> {
        return this.request<Document[]>(`/api/v1/docs/${period ? `?status=${period}` : ''}`);
    }

    async getDocument(id: string): Promise<Document | undefined> {
        return this.request<Document>(`/api/v1/docs/${id}`);
    }

    async uploadDocument(file: File): Promise<Document> {
        const formData = new FormData();
        formData.append('file', file);
        // Note: Upload requires period_id, airport_id, supplier_id params - simplified for now
        return this.request<Document>('/api/v1/docs/upload', {
            method: 'POST',
            body: formData
        });
    }

    async validateDocument(id: string, isValid: boolean): Promise<boolean> {
        await this.request<unknown>(`/api/v1/docs/${id}/validate`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ valid: isValid })
        });
        return true;
    }

    async getDeliveries(period?: string): Promise<Delivery[]> {
        return this.request<Delivery[]>(`/api/v1/deliveries/${period ? `?period_id=${period}` : ''}`);
    }

    async getRuns(): Promise<ComplianceRun[]> {
        return this.request<ComplianceRun[]>('/api/v1/compliance/runs');
    }

    async getPeriods(): Promise<{ id: string; name: string }[]> {
        return this.request<{ id: string; name: string }[]>('/api/v1/compliance/periods');
    }

    async triggerRun(periodId: string, jurisdiction: 'UK' | 'EU'): Promise<ComplianceRun> {
        // Backend expects period_id UUID and user_id
        return this.request<ComplianceRun>(`/api/v1/compliance/runs?period_id=${periodId}&user_id=00000000-0000-0000-0000-000000000001`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' }
        });
    }

    async triggerExport(runId: string): Promise<ExportResult> {
        return this.request<ExportResult>(`/api/v1/export/audit-pack?run_id=${runId}&user_id=00000000-0000-0000-0000-000000000001`, { method: 'POST' });
    }
}

// Factory to get correct client
export const getApiClient = (): ApiClientInterface => {
    if (isDemoMode()) {
        return new MockApi();
    }
    return new RealApi();
};
