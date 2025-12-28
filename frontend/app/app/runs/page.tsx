'use client';

import { useEffect, useState } from 'react';
import { getApiClient } from '../../../lib/api';
import { ComplianceRun } from '../../../lib/types';

export default function RunsPage() {
    const [runs, setRuns] = useState<ComplianceRun[]>([]);
    const [loading, setLoading] = useState(true);
    const [triggering, setTriggering] = useState(false);

    const [periods, setPeriods] = useState<{ id: string; name: string }[]>([]);
    const [periodName, setPeriodName] = useState('2024-Q3');
    const [jurisdiction, setJurisdiction] = useState<'UK' | 'EU'>('UK');
    const [pageError, setPageError] = useState<string | null>(null);

    const loadData = async () => {
        setLoading(true);
        setPageError(null);
        try {
            const client = getApiClient();
            const [runsData, periodsData] = await Promise.all([
                client.getRuns(),
                client.getPeriods()
            ]);
            setRuns(runsData.sort((a, b) => new Date(b.runDate).getTime() - new Date(a.runDate).getTime()));
            setPeriods(periodsData);
            if (periodsData.length > 0 && !periodsData.find(p => p.name === periodName)) {
                setPeriodName(periodsData[0].name);
            }
        } catch (error) {
            console.error(error);
            setPageError("Failed to load compliance data. Check if backend is running.");
        } finally {
            setLoading(false);
        }
    };

    useEffect(() => {
        loadData();
    }, []);

    const handleRun = async () => {
        setTriggering(true);
        try {
            const client = getApiClient();
            const selectedPeriod = periods.find(p => p.name === periodName);
            if (!selectedPeriod) throw new Error(`Period ${periodName} not found`);

            await client.triggerRun(selectedPeriod.id, jurisdiction);
            await loadData();
        } catch (error: any) {
            alert(`Run failed: ${error.message || 'Unknown error'}`);
            console.error(error);
        } finally {
            setTriggering(false);
        }
    };

    return (
        <section className="max-w-5xl mx-auto">
            <h1 className="text-3xl font-semibold tracking-tight">Compliance Runs</h1>
            <p className="text-white/60 mt-1">Manage reporting periods and execute compliance checks.</p>

            {pageError && (
                <div className="mt-4 p-4 rounded-xl bg-red-500/10 border border-red-500/20 text-red-400 text-sm">
                    <strong>Error:</strong> {pageError}
                </div>
            )}

            {/* Run Trigger Form */}
            <div className="mt-8 rounded-xl border border-white/10 bg-white/5 p-6">
                <h2 className="text-lg font-semibold">Start New Run</h2>
                <div className="mt-4 flex flex-wrap items-end gap-4">
                    <div>
                        <label className="block text-xs font-medium text-white/50 mb-1">Period</label>
                        <select
                            value={periodName}
                            onChange={(e) => setPeriodName(e.target.value)}
                            className="bg-black/20 border border-white/10 rounded-lg px-3 py-2 text-sm text-white focus:outline-none focus:border-blue-500 w-40"
                        >
                            {periods.map(p => (
                                <option key={p.id} value={p.name}>{p.name}</option>
                            ))}
                            {periods.length === 0 && <option value="2024-Q3">2024-Q3</option>}
                        </select>
                    </div>
                    <div>
                        <label className="block text-xs font-medium text-white/50 mb-1">Jurisdiction</label>
                        <div className="flex bg-black/20 rounded-lg p-1 border border-white/10">
                            <button
                                onClick={() => setJurisdiction('UK')}
                                className={`px-3 py-1 rounded-md text-sm font-medium transition ${jurisdiction === 'UK' ? 'bg-white/10 text-white' : 'text-white/50 hover:text-white'}`}
                            >UK</button>
                            <button
                                onClick={() => setJurisdiction('EU')}
                                className={`px-3 py-1 rounded-md text-sm font-medium transition ${jurisdiction === 'EU' ? 'bg-white/10 text-white' : 'text-white/50 hover:text-white'}`}
                            >EU</button>
                        </div>
                    </div>
                    <button
                        onClick={handleRun}
                        disabled={triggering}
                        className="rounded-lg bg-blue-600 px-6 py-2 text-sm font-semibold hover:bg-blue-500 disabled:opacity-50 disabled:cursor-not-allowed ml-auto"
                    >
                        {triggering ? 'Running Checks...' : 'Run Compliance'}
                    </button>
                </div>
            </div>

            {/* Runs List */}
            <div className="mt-8 space-y-4">
                <h2 className="text-xl font-semibold">History</h2>
                {loading ? (
                    <div className="space-y-4">
                        {[1, 2, 3].map(i => (
                            <div key={i} className="animate-pulse rounded-xl border border-white/5 bg-white/5 p-6 flex justify-between items-center">
                                <div className="flex items-center gap-6">
                                    <div className="h-10 w-10 rounded-full bg-white/10" />
                                    <div className="space-y-2">
                                        <div className="h-5 w-32 bg-white/10 rounded" />
                                        <div className="h-3 w-24 bg-white/10 rounded" />
                                    </div>
                                </div>
                                <div className="h-6 w-16 bg-white/10 rounded-full" />
                            </div>
                        ))}
                    </div>
                ) : runs.length === 0 ? (
                    <div className="text-white/50 py-8 italic bg-white/5 rounded-xl border border-white/5 text-center">No compliance runs found.</div>
                ) : (
                    runs.map((run) => (
                        <RunCard key={run.id} run={run} />
                    ))
                )}
            </div>
        </section>
    );
}

function RunCard({ run }: { run: ComplianceRun }) {
    const [expanded, setExpanded] = useState(false);

    return (
        <div className="rounded-xl border border-white/10 bg-white/5 overflow-hidden">
            <div
                className="flex items-center justify-between p-6 cursor-pointer hover:bg-white/5 transition"
                onClick={() => setExpanded(!expanded)}
            >
                <div className="flex items-center gap-6">
                    <div className={`h-10 w-10 rounded-full flex items-center justify-center font-bold text-lg ${run.status === 'completed' ? 'bg-green-500/10 text-green-400' : run.status === 'failed' ? 'bg-red-500/10 text-red-400' : 'bg-blue-500/10 text-blue-400'}`}>
                        {run.status === 'completed' ? '✓' : run.status === 'failed' ? '✕' : '⋯'}
                    </div>
                    <div>
                        <div className="font-semibold text-lg flex items-center gap-2">
                            {run.periodStr}
                            {typeof window !== 'undefined' && localStorage.getItem('saf_demo_mode') === 'true' && (
                                <span className="text-[9px] bg-amber-400/10 text-amber-400 px-1 border border-amber-400/20 rounded-sm font-bold">Demo</span>
                            )}
                            <span className="text-white/40 text-[13px] font-normal tracking-wide">({run.jurisdiction})</span>
                        </div>
                        <div className="text-[11px] text-white/30 uppercase tracking-widest font-medium">{new Date(run.runDate).toLocaleString()}</div>
                    </div>
                </div>
                <div className="flex items-center gap-4">
                    <span className={`saf-badge ${run.status === 'completed' ? 'bg-green-500/10 text-green-400 border-green-500/20' : 'bg-white/5 text-white/50 border-white/10'}`}>
                        {run.status}
                    </span>
                    <span className="text-white/30 text-[11px] font-bold uppercase tracking-wider">{expanded ? 'Close' : 'Inspect'}</span>
                </div>
            </div>

            {expanded && (
                <div className="border-t border-white/10 bg-black/20 p-6">
                    <h3 className="text-sm font-semibold text-white/70 mb-3 uppercase tracking-wider">Checks Results</h3>
                    <div className="space-y-2">
                        {run.checks.map((check) => (
                            <div key={check.id} className="flex items-center justify-between bg-white/5 p-3 rounded border border-white/5">
                                <span className="font-medium">{check.name}</span>
                                <div className="flex items-center gap-3">
                                    {check.evidenceLinks && check.evidenceLinks.length > 0 && (
                                        <div className="flex gap-1">
                                            {check.evidenceLinks.map((link, idx) => (
                                                <a key={idx} href={`/app/documents/${link.docId}`} className="text-xs text-blue-400 hover:underline">
                                                    Evidence (Pg {link.page})
                                                </a>
                                            ))}
                                        </div>
                                    )}
                                    <span className={`text-xs font-bold px-2 py-1 rounded ${check.status === 'pass' ? 'bg-green-500/20 text-green-400' :
                                        check.status === 'fail' ? 'bg-red-500/20 text-red-400' :
                                            'bg-amber-500/20 text-amber-400'
                                        }`}>
                                        {check.status.toUpperCase()}
                                    </span>
                                </div>
                            </div>
                        ))}
                    </div>
                </div>
            )}
        </div>
    );
}
