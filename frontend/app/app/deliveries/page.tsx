'use client';

import { useEffect, useState } from 'react';
import { getApiClient } from '../../../lib/api';
import { Delivery } from '../../../lib/types';
import Link from 'next/link';

export default function DeliveriesPage() {
    const [deliveries, setDeliveries] = useState<Delivery[]>([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState<string | null>(null);

    useEffect(() => {
        const loadDeliveries = async () => {
            setLoading(true);
            setError(null);
            try {
                const client = getApiClient();
                const data = await client.getDeliveries();
                setDeliveries(data);
            } catch (err) {
                console.error(err);
                setError("Failed to load deliveries. Check backend connectivity.");
            } finally {
                setLoading(false);
            }
        };
        loadDeliveries();
    }, []);

    return (
        <section>
            <h1 className="text-3xl font-semibold tracking-tight">Deliveries</h1>
            <p className="text-white/60 mt-1">Normalized fuel delivery ledger from uploaded documents.</p>

            {error && (
                <div className="mt-4 p-4 rounded-xl bg-red-500/10 border border-red-500/20 text-red-400 text-sm">
                    <strong>Error:</strong> {error}
                </div>
            )}

            <div className="mt-8 overflow-hidden rounded-xl border border-white/10 bg-white/5">
                {loading ? (
                    <div className="p-0">
                        <table className="w-full text-left text-sm whitespace-nowrap opacity-50">
                            <thead className="border-b border-white/10 bg-white/5 text-white/60">
                                <tr>
                                    <th className="px-6 py-3 font-medium uppercase text-[10px] tracking-wider">Date</th>
                                    <th className="px-6 py-3 font-medium uppercase text-[10px] tracking-wider">Airport</th>
                                    <th className="px-6 py-3 font-medium uppercase text-[10px] tracking-wider text-right">Vol</th>
                                    <th className="px-6 py-3 font-medium uppercase text-[10px] tracking-wider">Status</th>
                                </tr>
                            </thead>
                            <tbody>
                                {[1, 2, 3].map(i => (
                                    <tr key={i} className="animate-pulse border-b border-white/5">
                                        <td className="px-6 py-4"><div className="h-4 w-20 bg-white/10 rounded" /></td>
                                        <td className="px-6 py-4"><div className="h-4 w-32 bg-white/10 rounded" /></td>
                                        <td className="px-6 py-4"><div className="h-4 w-16 bg-white/10 rounded ml-auto" /></td>
                                        <td className="px-6 py-4"><div className="h-4 w-12 bg-white/10 rounded" /></td>
                                    </tr>
                                ))}
                            </tbody>
                        </table>
                    </div>
                ) : deliveries.length === 0 ? (
                    <div className="p-12 text-center text-white/50 italic">No fuel deliveries recorded for this period.</div>
                ) : (
                    <div className="overflow-x-auto">
                        <table className="saf-table">
                            <thead>
                                <tr>
                                    <th>Date</th>
                                    <th>Airport</th>
                                    <th>Supplier</th>
                                    <th className="text-right">Total Vol (L)</th>
                                    <th className="text-right">SAF Vol (L)</th>
                                    <th>Batch ID</th>
                                    <th>Status</th>
                                    <th>Docs</th>
                                </tr>
                            </thead>
                            <tbody className="divide-y divide-white/5">
                                {deliveries.map((d) => (
                                    <tr key={d.id}>
                                        <td className="text-white/50">{new Date(d.date).toLocaleDateString()}</td>
                                        <td className="text-white font-medium flex items-center gap-2">
                                            {d.airport}
                                            {typeof window !== 'undefined' && localStorage.getItem('saf_demo_mode') === 'true' && (
                                                <span className="text-[9px] bg-amber-400/10 text-amber-400 px-1 border border-amber-400/20 rounded-sm font-bold">Demo</span>
                                            )}
                                        </td>
                                        <td className="text-white/70">{d.supplier}</td>
                                        <td className="text-right font-mono text-white/50">{d.totalVolume.toLocaleString()}</td>
                                        <td className="text-right font-mono text-blue-400 font-semibold">{d.safVolume.toLocaleString()}</td>
                                        <td className="text-white/40 font-mono text-[11px]">{d.batchId}</td>
                                        <td>
                                            <span className={`saf-badge ${d.status === 'validated' ? 'bg-green-500/10 text-green-400 border-green-500/20' : 'bg-amber-500/10 text-amber-400 border-amber-500/20'}`}>
                                                {d.status}
                                            </span>
                                        </td>
                                        <td>
                                            <div className="flex gap-1.5">
                                                {d.linkedDocumentIds.map(docId => (
                                                    <Link key={docId} href={`/app/documents/${docId}`} className="text-[10px] bg-white/5 border border-white/10 px-1.5 py-0.5 rounded hover:bg-white/20 transition">
                                                        VIEW
                                                    </Link>
                                                ))}
                                            </div>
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
