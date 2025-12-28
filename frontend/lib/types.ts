export type DocumentStatus = 'proposed' | 'validated' | 'rejected';
export type DeliveryStatus = 'proposed' | 'validated';
export type CheckStatus = 'pass' | 'warn' | 'fail';

export interface ExtractedField {
    key: string;
    value: string;
    confidence: number;
}

export interface EvidenceSpan {
    text: string;
    page: number;
    boundingBox?: number[];
}

export interface Document {
    id: string;
    filename: string;
    uploadDate: string; // ISO string
    periodStr: string; // e.g., "2024-Q1"
    status: DocumentStatus;
    extractedFields: ExtractedField[];
    evidenceSpans?: Record<string, EvidenceSpan>; // keyed by field name
    fileUrl?: string;
}

export interface Delivery {
    id: string;
    airport: string;
    supplier: string;
    date: string; // ISO string
    totalVolume: number;
    safVolume: number;
    syntheticVolume: number;
    batchId: string;
    linkedDocumentIds: string[];
    linkedCertificateIds: string[];
    status: DeliveryStatus;
}

export interface ComplianceCheck {
    id: string;
    name: string;
    description?: string;
    status: CheckStatus;
    evidenceLinks?: { docId: string; page: number }[];
}

export interface ComplianceRun {
    id: string;
    periodStr: string; // Renamed from dateStr
    jurisdiction: 'UK' | 'EU';
    runDate: string; // ISO string
    checks: ComplianceCheck[];
    status: 'completed' | 'failed' | 'running';
}

export interface ExportResult {
    allowed: boolean;
    blockers?: { reason: string; fixSuggestion: string }[];
    downloadUrl?: string;
    evidenceIndexUrl?: string;
}

export interface ApiConnectionStatus {
    connected: boolean;
    latency?: number;
}
