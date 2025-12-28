'use client';

import { useEffect, useState } from 'react';
import { getApiClient } from '../../../lib/api';
import { ComplianceRun, ExportResult } from '../../../lib/types';

export default function ExportPage() {
    const [runs, setRuns] = useState<ComplianceRun[]>([]);
    const [selectedRunId, setSelectedRunId] = useState<string>('');
    const [exporting, setExporting] = useState(false);
    const [result, setResult] = useState<ExportResult | null>(null);

    useEffect(() => {
        const loadRuns = async () => {
            const client = getApiClient();
            const data = await client.getRuns();
            // Only completed runs can be exported usually
            setRuns(data.filter(r => r.status === 'completed' || r.status === 'failed')); // Keep failed visible to show blockers maybe?
            if (data.length > 0) setSelectedRunId(data[0].id);
        };
        loadRuns();
    }, []);

    const handleExport = async () => {
        if (!selectedRunId) return;
        setExporting(true);
        setResult(null);
        try {
            const client = getApiClient();
            const res = await client.triggerExport(selectedRunId);
            setResult(res);
        } catch (error) {
            console.error(error);
            alert('Export request failed');
        } finally {
            setExporting(false);
        }
    };

    return (
        <section className="max-w-3xl mx-auto">
            <h1 className="text-3xl font-semibold tracking-tight">Export Audit Pack</h1>
            <p className="text-white/60 mt-1">Generate a QA-gated audit pack for verification.</p>

            <div className="mt-8 rounded-xl border border-white/10 bg-white/5 p-8">
                <div className="flex flex-col gap-4">
                    <label className="text-sm font-medium">Select Compliance Run</label>
                    <select
                        value={selectedRunId}
                        onChange={(e) => {
                            setSelectedRunId(e.target.value);
                            setResult(null);
                        }}
                        className="bg-black/20 border border-white/10 rounded-lg px-4 py-3 text-white focus:outline-none focus:border-blue-500"
                    >
                        {runs.length === 0 && <option value="">No runs available</option>}
                        {runs.map(run => (
                            <option key={run.id} value={run.id}>
                                {run.periodStr} - {run.jurisdiction} ({new Date(run.runDate).toLocaleDateString()}) - {run.status.toUpperCase()}
                                {typeof window !== 'undefined' && localStorage.getItem('saf_demo_mode') === 'true' ? ' (DEMO)' : ''}
                            </option>
                        ))}
                    </select>

                    <button
                        onClick={handleExport}
                        disabled={!selectedRunId || exporting}
                        className="mt-4 w-full rounded-lg bg-blue-600 py-3 font-semibold hover:bg-blue-500 disabled:opacity-50 transition"
                    >
                        {exporting ? 'Generating Audit Pack...' : 'Generate Audit Pack'}
                    </button>
                </div>
            </div>

            {/* Results Area */}
            {result && (
                <div className={`mt-6 rounded-xl border p-6 ${result.allowed ? 'bg-green-500/10 border-green-500/20' : 'bg-red-500/10 border-red-500/20'}`}>
                    {result.allowed ? (
                        <div>
                            <h3 className="text-xl font-semibold text-green-400 mb-2">Export Ready</h3>
                            <p className="text-white/70 mb-4">The audit pack has been successfully generated and verified.</p>
                            <div className="flex gap-4">
                                <a href={result.downloadUrl} className="flex-1 text-center rounded-lg bg-white/10 hover:bg-white/20 py-2 text-sm font-semibold transition" onClick={(e) => e.preventDefault()}>
                                    ⬇ Download PDF Report
                                </a>
                                <a href={result.evidenceIndexUrl} className="flex-1 text-center rounded-lg bg-white/10 hover:bg-white/20 py-2 text-sm font-semibold transition" onClick={(e) => e.preventDefault()}>
                                    ⬇ Download Evidence Index
                                </a>
                            </div>
                        </div>
                    ) : (
                        <div>
                            <h3 className="text-xl font-semibold text-red-400 mb-2">Export Blocked</h3>
                            <p className="text-white/70 mb-4">The following issues must be resolved before export:</p>
                            <div className="space-y-3">
                                {result.blockers?.map((blocker, idx) => (
                                    <div key={idx} className="bg-black/20 p-3 rounded border border-red-500/10">
                                        <div className="font-medium text-red-200">{blocker.reason}</div>
                                        <div className="text-sm text-white/50 mt-1">Suggested Fix: {blocker.fixSuggestion}</div>
                                    </div>
                                ))}
                            </div>
                        </div>
                    )}
                </div>
            )}
        </section>
    );
}
