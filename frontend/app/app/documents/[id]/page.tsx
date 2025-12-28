'use client';

import { useEffect, useState, use } from 'react';
import { getApiClient } from '../../../../lib/api';
import { Document } from '../../../../lib/types';
import { useRouter } from 'next/navigation';

export default function DocumentDetailsPage({ params }: { params: Promise<{ id: string }> }) {
    const { id } = use(params);
    const router = useRouter();
    const [document, setDocument] = useState<Document | null>(null);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState<string | null>(null);
    const [validating, setValidating] = useState(false);

    useEffect(() => {
        const fetchDoc = async () => {
            setLoading(true);
            setError(null);
            try {
                const client = getApiClient();
                const doc = await client.getDocument(id);
                if (doc) {
                    setDocument(doc);
                } else {
                    setError('Document not found.');
                }
            } catch (err) {
                console.error(err);
                setError('Failed to fetch document details. Please ensure the backend is running.');
            } finally {
                setLoading(false);
            }
        };
        fetchDoc();
    }, [id]);

    const handleValidation = async (isValid: boolean) => {
        if (!document) return;
        setValidating(true);
        try {
            const client = getApiClient();
            await client.validateDocument(document.id, isValid);
            router.push('/app/documents');
        } catch (error) {
            console.error(error);
            alert('Action failed. See console.');
        } finally {
            setValidating(false);
        }
    };

    if (loading) return (
        <div className="py-24 text-center">
            <div className="animate-spin h-8 w-8 border-4 border-blue-500 border-t-transparent rounded-full mx-auto mb-4" />
            <div className="text-white/50">Loading document details...</div>
        </div>
    );

    if (error || !document) return (
        <div className="py-24 max-w-md mx-auto text-center">
            <div className="rounded-xl border border-red-500/20 bg-red-500/10 p-8">
                <div className="text-red-400 text-lg font-semibold mb-2">Error</div>
                <div className="text-white/70 text-sm mb-6">{error || 'Document not found'}</div>
                <button
                    onClick={() => router.push('/app/documents')}
                    className="text-sm text-blue-400 hover:text-blue-300 underline"
                >
                    Back to Documents
                </button>
            </div>
        </div>
    );

    const client = getApiClient();
    const baseUrl = (client as any).getBaseUrl?.() || '';

    // Extreme defensive data extraction
    const filename = document?.filename || (document as any)?.file_name || 'Untitled Document';
    const status = document?.status || 'unknown';
    const uploadDate = document?.uploadDate || (document as any)?.uploaded_at || (document as any)?.upload_date;
    const periodStr = document?.periodStr || (document as any)?.period_str || 'N/A';
    const extractedFields = document?.extractedFields || (document as any)?.extracted_fields || [];
    const evidenceSpans = document?.evidenceSpans || (document as any)?.evidence_spans || {};
    const fileUrl = document?.fileUrl || (document as any)?.file_url;
    const fullFileUrl = fileUrl ? (fileUrl.startsWith('http') ? fileUrl : `${baseUrl}${fileUrl}`) : null;

    return (
        <section className="max-w-6xl mx-auto px-4 pb-12">
            <div className="mb-8">
                <button
                    onClick={() => router.push('/app/documents')}
                    className="text-sm text-white/50 hover:text-white mb-4 flex items-center gap-2 transition-colors"
                >
                    <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M10 19l-7-7m0 0l7-7m-7 7h18" />
                    </svg>
                    Back to Documents
                </button>
                <div className="flex flex-col md:flex-row md:items-end justify-between gap-4">
                    <div>
                        <div className="flex items-center gap-3 mb-2">
                            <h1 className="text-3xl font-bold text-white">{filename}</h1>
                            <span className={`text-xs px-2 py-1 rounded-md font-bold uppercase tracking-wider ${status === 'validated' ? 'bg-green-500/20 text-green-400 border border-green-500/20' :
                                status === 'rejected' ? 'bg-red-500/20 text-red-400 border border-red-500/20' :
                                    'bg-blue-500/20 text-blue-400 border border-blue-500/20'
                                }`}>
                                {status}
                            </span>
                        </div>
                        <div className="flex flex-wrap gap-x-6 gap-y-2 text-sm text-white/60">
                            <div className="flex items-center gap-2">
                                <span className="text-white/30">Period:</span>
                                <span className="text-white/90">{periodStr}</span>
                            </div>
                            <div className="flex items-center gap-2">
                                <span className="text-white/30">Uploaded:</span>
                                <span className="text-white/90 font-mono text-xs">
                                    {uploadDate ? new Date(uploadDate).toLocaleString() : 'N/A'}
                                </span>
                            </div>
                        </div>
                    </div>

                    <div className="flex gap-3">
                        {status === 'proposed' && (
                            <>
                                <button
                                    onClick={() => handleValidation(true)}
                                    disabled={validating}
                                    className="rounded-xl bg-green-600 px-6 py-2.5 text-sm font-bold text-white shadow-lg shadow-green-900/20 hover:bg-green-500 transition-all disabled:opacity-50"
                                >
                                    Approve
                                </button>
                                <button
                                    onClick={() => handleValidation(false)}
                                    disabled={validating}
                                    className="rounded-xl bg-white/5 border border-white/10 px-6 py-2.5 text-sm font-bold text-white hover:bg-white/10 transition-all disabled:opacity-50"
                                >
                                    Reject
                                </button>
                            </>
                        )}
                    </div>
                </div>
            </div>

            {(!extractedFields || extractedFields.length === 0) && (
                <div className="mb-8 p-4 rounded-xl border border-amber-500/20 bg-amber-500/5 flex items-center gap-3 text-amber-200/80 text-sm">
                    <svg className="w-5 h-5 text-amber-400 flex-shrink-0" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
                    </svg>
                    <span>Partial Data: Advanced metadata is not available for this record type yet.</span>
                </div>
            )}

            <div className="grid gap-8 lg:grid-cols-3">
                {/* Extracted Fields */}
                <div className="lg:col-span-1 space-y-6">
                    <div className="rounded-2xl border border-white/10 bg-white/5 overflow-hidden">
                        <div className="bg-white/5 px-6 py-4 border-b border-white/10">
                            <h2 className="text-lg font-bold text-white">Extracted Metadata</h2>
                        </div>
                        <div className="p-6">
                            {(extractedFields || []).length === 0 ? (
                                <div className="text-white/30 text-sm italic py-4 text-center">No fields extracted.</div>
                            ) : (
                                <div className="space-y-6">
                                    {(extractedFields || []).map((field: any, idx: number) => (
                                        <div key={idx} className="group flex flex-col gap-1.5">
                                            <div className="flex justify-between items-center bg">
                                                <span className="text-[10px] uppercase font-bold tracking-widest text-white/40">{field.key}</span>
                                                {field.confidence !== undefined && (
                                                    <span className={`text-[10px] font-bold px-1.5 py-0.5 rounded ${field.confidence > 0.9 ? 'text-green-400 bg-green-400/10' : 'text-amber-400 bg-amber-400/10'
                                                        }`}>
                                                        {(field.confidence * 100).toFixed(0)}% Match
                                                    </span>
                                                )}
                                            </div>
                                            <div className="bg-white/5 rounded-lg px-3 py-2 text-white font-medium border border-transparent group-hover:border-white/10 transition-all">
                                                {field.value}
                                            </div>
                                        </div>
                                    ))}
                                </div>
                            )}
                        </div>
                    </div>

                    {/* Evidence Snippets */}
                    {evidenceSpans && Object.keys(evidenceSpans).length > 0 && (
                        <div className="rounded-2xl border border-white/10 bg-white/5 overflow-hidden">
                            <div className="bg-white/5 px-6 py-4 border-b border-white/10">
                                <h2 className="text-lg font-bold text-white">Verification Logs</h2>
                            </div>
                            <div className="p-4 space-y-3">
                                {Object.entries(evidenceSpans).map(([key, span]: [string, any]) => (
                                    <div key={key} className="text-xs bg-black/30 p-3 rounded-xl border border-white/5 hover:border-blue-500/30 transition-all">
                                        <div className="text-blue-400 font-bold mb-1 uppercase tracking-tighter opacity-80">{key}</div>
                                        <div className="text-white/80 italic leading-relaxed">"{span.text}"</div>
                                        <div className="mt-2 text-[10px] text-white/30">Found on Page {span.page}</div>
                                    </div>
                                ))}
                            </div>
                        </div>
                    )}
                </div>

                {/* Document Viewer / File Access */}
                <div className="lg:col-span-2">
                    <div className="rounded-2xl border border-white/10 bg-white/5 flex flex-col h-full min-h-[500px] overflow-hidden">
                        <div className="bg-white/5 px-6 py-4 border-b border-white/10 flex justify-between items-center">
                            <h2 className="text-lg font-bold text-white">Physical Evidence</h2>
                            {fullFileUrl && (
                                <div className="flex gap-2">
                                    <a
                                        href={fullFileUrl}
                                        target="_blank"
                                        rel="noopener noreferrer"
                                        className="text-xs font-bold text-blue-400 border border-blue-400/20 hover:bg-blue-400/10 px-3 py-1.5 rounded-lg transition-all flex items-center gap-1.5"
                                    >
                                        <svg className="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M10 6H6a2 2 0 00-2 2v10a2 2 0 002 2h10a2 2 0 002-2v-4M14 4h6m0 0v6m0-6L10 14" />
                                        </svg>
                                        Open Original
                                    </a>
                                </div>
                            )}
                        </div>
                        <div className="flex-1 bg-black/40 flex flex-col items-center justify-center p-8">
                            {fullFileUrl && filename?.toLowerCase().endsWith('.pdf') ? (
                                <iframe
                                    src={`${fullFileUrl}#toolbar=0&navpanes=0&scrollbar=0`}
                                    className="w-full h-full min-h-[600px] border-0 rounded-lg"
                                    title="PDF Preview"
                                />
                            ) : (
                                <div className="text-center max-w-sm">
                                    <div className="w-16 h-16 bg-white/5 rounded-full flex items-center justify-center mx-auto mb-6 border border-white/10">
                                        <svg className="w-8 h-8 text-white/20" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M7 21h10a2 2 0 002-2V9.414a1 1 0 00-.293-.707l-5.414-5.414A1 1 0 0012.586 3H7a2 2 0 00-2 2v14a2 2 0 002 2z" />
                                        </svg>
                                    </div>
                                    <h3 className="text-xl font-bold text-white mb-2">
                                        {filename?.toLowerCase().endsWith('.csv') ? 'CSV File Detected' : 'Document Ready'}
                                    </h3>
                                    <p className="text-white/40 mb-8 text-sm">
                                        {filename?.toLowerCase().endsWith('.csv')
                                            ? 'Structured CSV data can be viewed in the ledger. Open the file to download the raw copy.'
                                            : 'Click below to view the original physical document for verification.'}
                                    </p>
                                    {fullFileUrl && (
                                        <a
                                            href={fullFileUrl}
                                            target="_blank"
                                            rel="noopener noreferrer"
                                            className="inline-flex items-center gap-2 bg-blue-600 hover:bg-blue-500 text-white font-bold py-3 px-8 rounded-xl transition-all shadow-xl shadow-blue-900/20"
                                        >
                                            View Original Document
                                        </a>
                                    )}
                                </div>
                            )}
                        </div>
                        <div className="bg-white/5 px-6 py-4 border-t border-white/10 flex items-center justify-between text-[10px] text-white/30 uppercase tracking-widest font-bold">
                            <span>Document ID: {document?.id}</span>
                            <span>Mime-Type: {filename?.toLowerCase().endsWith('.pdf') ? 'application/pdf' : 'text/csv'}</span>
                        </div>
                    </div>
                </div>
            </div>
        </section>
    );
}
