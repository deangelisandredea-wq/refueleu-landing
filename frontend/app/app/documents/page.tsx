'use client';

import { useEffect, useState, useRef } from 'react';
import { getApiClient } from '../../../lib/api';
import { Document } from '../../../lib/types';
import Link from 'next/link';

export default function DocumentsPage() {
    const [documents, setDocuments] = useState<Document[]>([]);
    const [filteredDocs, setFilteredDocs] = useState<Document[]>([]);
    const [loading, setLoading] = useState(true);
    const [filterPeriod, setFilterPeriod] = useState<string>('');
    const [viewMode, setViewMode] = useState<'all' | 'queue'>('all');
    const [uploading, setUploading] = useState(false);

    // File upload ref
    const fileInputRef = useRef<HTMLInputElement>(null);

    const loadDocuments = async () => {
        setLoading(true);
        try {
            const client = getApiClient();
            const docs = await client.getDocuments(filterPeriod || undefined);
            setDocuments(docs);
        } catch (error) {
            console.error("Failed to load documents", error);
        } finally {
            setLoading(false);
        }
    };

    useEffect(() => {
        loadDocuments();
    }, [filterPeriod]);

    useEffect(() => {
        if (viewMode === 'queue') {
            // Filter: low confidence (implied for now as pending/rejected checks if real metadata existed) or simply Status not Validated
            // Requirement: "Review Queue view: filter to low-confidence/pending validation"
            // We'll treat 'proposed' as pending validation.
            setFilteredDocs(documents.filter(d => d.status === 'proposed'));
        } else {
            setFilteredDocs(documents);
        }
    }, [documents, viewMode]);

    const handleFileUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
        const file = e.target.files?.[0];
        if (!file) return;

        setUploading(true);
        try {
            const client = getApiClient();
            await client.uploadDocument(file);
            // Reload list
            await loadDocuments();
            // Switch to queue to see the new upload usually
            setViewMode('queue');
        } catch (error) {
            alert('Upload failed. See console.');
            console.error(error);
        } finally {
            setUploading(false);
            if (fileInputRef.current) fileInputRef.current.value = '';
        }
    };

    return (
        <section>
            <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
                <div>
                    <h1 className="text-3xl font-semibold tracking-tight">Documents</h1>
                    <p className="text-white/60 mt-1">Upload and validate sustainability documents.</p>
                </div>

                <div className="flex items-center gap-3">
                    <button
                        onClick={() => fileInputRef.current?.click()}
                        disabled={uploading}
                        className="rounded-full bg-blue-600 px-4 py-2 text-sm font-semibold hover:bg-blue-500 disabled:opacity-50 disabled:cursor-not-allowed"
                    >
                        {uploading ? 'Uploading...' : 'Upload PDF/CSV'}
                    </button>
                    <input
                        type="file"
                        ref={fileInputRef}
                        className="hidden"
                        accept=".pdf,.csv"
                        onChange={handleFileUpload}
                    />
                </div>
            </div>

            {/* Filters */}
            <div className="mt-8 flex flex-wrap items-center gap-4 border-b border-white/10 pb-4">
                <button
                    onClick={() => setViewMode('all')}
                    className={`text-sm font-medium transition ${viewMode === 'all' ? 'text-white border-b-2 border-white pb-4 -mb-4.5' : 'text-white/50 hover:text-white'}`}
                >
                    All Documents
                </button>
                <button
                    onClick={() => setViewMode('queue')}
                    className={`text-sm font-medium transition flex items-center gap-2 ${viewMode === 'queue' ? 'text-white border-b-2 border-white pb-4 -mb-4.5' : 'text-white/50 hover:text-white'}`}
                >
                    Review Queue
                    {documents.filter(d => d.status === 'proposed').length > 0 && (
                        <span className="rounded-full bg-amber-500/20 text-amber-400 px-1.5 py-0.5 text-xs">
                            {documents.filter(d => d.status === 'proposed').length}
                        </span>
                    )}
                </button>

                <div className="ml-auto flex items-center gap-2">
                    <span className="text-xs text-white/50">Filter Period:</span>
                    <input
                        type="text"
                        placeholder="e.g. 2024-Q1"
                        className="bg-white/5 border border-white/10 rounded-lg px-3 py-1 text-sm text-white focus:outline-none focus:border-blue-500 w-32"
                        value={filterPeriod}
                        onChange={(e) => setFilterPeriod(e.target.value)}
                    />
                </div>
            </div>

            {/* List */}
            <div className="mt-6 space-y-2">
                {loading ? (
                    <div className="text-center py-12 text-white/50">Loading documents...</div>
                ) : filteredDocs.length === 0 ? (
                    <div className="text-center py-12 text-white/50 border border-white/5 rounded-xl bg-white/5">
                        {viewMode === 'queue' ? 'Review queue cleared! 🎉' : 'No documents found.'}
                    </div>
                ) : (
                    <div className="overflow-hidden rounded-xl border border-white/10 bg-white/5">
                        <table className="w-full text-left text-sm">
                            <thead className="border-b border-white/10 bg-white/5 text-white/60">
                                <tr>
                                    <th className="px-6 py-3 font-medium">Filename</th>
                                    <th className="px-6 py-3 font-medium">Period</th>
                                    <th className="px-6 py-3 font-medium">Uploaded</th>
                                    <th className="px-6 py-3 font-medium">Status</th>
                                    <th className="px-6 py-3 font-medium text-right">Actions</th>
                                </tr>
                            </thead>
                            <tbody className="divide-y divide-white/5">
                                {filteredDocs.map((doc) => (
                                    <tr key={doc.id} className="hover:bg-white/5 transition">
                                        <td className="px-6 py-4 font-medium text-white">
                                            <div className="flex items-center gap-3">
                                                <div className="h-8 w-8 rounded bg-blue-500/20 flex items-center justify-center text-blue-400">📄</div>
                                                {doc.filename}
                                            </div>
                                        </td>
                                        <td className="px-6 py-4 text-white/70">{doc.periodStr}</td>
                                        <td className="px-6 py-4 text-white/70">{new Date(doc.uploadDate).toLocaleDateString()}</td>
                                        <td className="px-6 py-4">
                                            <StatusBadge status={doc.status} />
                                        </td>
                                        <td className="px-6 py-4 text-right">
                                            <Link href={`/app/documents/${doc.id}`} className="text-blue-400 hover:text-blue-300 font-medium">
                                                Review
                                            </Link>
                                        </td>
                                    </tr>
                                ))}
                            </tbody>
                        </table>
                    </div>
                )}
            </div>
        </section>
    );
}

function StatusBadge({ status }: { status: string }) {
    const styles = {
        proposed: 'bg-amber-500/20 text-amber-400 border-amber-500/20',
        validated: 'bg-green-500/20 text-green-400 border-green-500/20',
        rejected: 'bg-red-500/20 text-red-400 border-red-500/20',
    };
    const labels = {
        proposed: 'Pending Review',
        validated: 'Validated',
        rejected: 'Rejected'
    };
    return (
        <span className={`inline-flex items-center rounded-full border px-2.5 py-0.5 text-xs font-semibold ${styles[status as keyof typeof styles] || styles.proposed}`}>
            {labels[status as keyof typeof labels] || status}
        </span>
    );
}
