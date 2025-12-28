import { Document, Delivery, ComplianceRun } from './types';

export const MOCK_DOCUMENTS: Document[] = [
    {
        id: 'doc-1',
        filename: 'SAF_Delivery_Note_001.pdf',
        uploadDate: '2024-03-15T10:30:00Z',
        periodStr: '2024-Q1',
        status: 'validated',
        extractedFields: [
            { key: 'supplier', value: 'Neste', confidence: 0.98 },
            { key: 'volume', value: '50000', confidence: 0.95 },
            { key: 'date', value: '2024-03-14', confidence: 0.99 }
        ],
        evidenceSpans: {
            'supplier': { text: 'Neste Oil', page: 1 },
            'volume': { text: '50,000 L', page: 1 }
        }
    },
    {
        id: 'doc-2',
        filename: 'Sustainability_Cert_A380.pdf',
        uploadDate: '2024-03-16T14:20:00Z',
        periodStr: '2024-Q1',
        status: 'proposed',
        extractedFields: [
            { key: 'batch_id', value: 'BATCH-2024-X4', confidence: 0.85 },
            { key: 'ghg_reduction', value: '80%', confidence: 0.92 }
        ]
    },
    {
        id: 'doc-3',
        filename: 'Invoice_Unknown.pdf',
        uploadDate: '2024-03-18T09:00:00Z',
        periodStr: '2024-Q1',
        status: 'rejected',
        extractedFields: [],
        evidenceSpans: {}
    }
];

export const MOCK_DELIVERIES: Delivery[] = [
    {
        id: 'del-1',
        airport: 'LHR',
        supplier: 'Neste',
        date: '2024-03-14T00:00:00Z',
        totalVolume: 50000,
        safVolume: 15000,
        syntheticVolume: 0,
        batchId: 'BATCH-2024-X4',
        linkedDocumentIds: ['doc-1'],
        linkedCertificateIds: ['cert-1'],
        status: 'validated'
    },
    {
        id: 'del-2',
        airport: 'AMS',
        supplier: 'Shell',
        date: '2024-03-15T00:00:00Z',
        totalVolume: 80000,
        safVolume: 24000,
        syntheticVolume: 2000,
        batchId: 'BATCH-SHELL-99',
        linkedDocumentIds: [],
        linkedCertificateIds: [],
        status: 'proposed'
    }
];

export const MOCK_RUNS: ComplianceRun[] = [
    {
        id: 'run-1',
        periodStr: '2024-Q1',
        jurisdiction: 'UK',
        runDate: '2024-03-20T16:00:00Z',
        status: 'completed',
        checks: [
            { id: 'check-1', name: 'GHG Intensity', status: 'pass', evidenceLinks: [{ docId: 'doc-1', page: 1 }] },
            { id: 'check-2', name: 'Feedstock Sustainability', status: 'pass' },
            { id: 'check-3', name: 'Mass Balance', status: 'warn' }
        ]
    },
    {
        id: 'run-2',
        periodStr: '2024-Q2',
        jurisdiction: 'EU',
        runDate: '2024-06-01T10:00:00Z',
        status: 'failed',
        checks: [
            { id: 'check-1', name: 'RedII Compliance', status: 'fail' }
        ]
    }
];
