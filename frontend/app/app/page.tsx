'use client';

import { useEffect, useState } from 'react';
import { getApiClient, isDemoMode } from '../../lib/api';

export default function AppHome() {
    const [connected, setConnected] = useState<boolean | null>(null);
    const [baseUrl, setBaseUrl] = useState<string>('');
    const [testResult, setTestResult] = useState<string>('');

    const checkHealth = async () => {
        setTestResult('Testing...');
        const client = getApiClient();

        // Update base URL display
        if (client.getBaseUrl) {
            setBaseUrl(client.getBaseUrl());
        }

        const healthy = await client.healthCheck();
        setConnected(healthy);
        setTestResult(healthy ? 'Success: Connection Established' : 'Error: Backend Unreachable');
    };

    useEffect(() => {
        // Initial check
        checkHealth();
    }, []);

    return (
        <section className="mx-auto max-w-6xl">
            <h1 className="text-3xl font-semibold tracking-tight">Dashboard</h1>

            {/* Connection Status & Diagnostics */}
            <div className="mt-4 rounded-xl border border-white/10 bg-white/5 p-4 flex flex-col gap-2">
                <div className="flex items-center gap-2">
                    <div className={`h-2.5 w-2.5 rounded-full ${connected ? 'bg-green-500 shadow-[0_0_8px_rgba(34,197,94,0.6)]' : connected === false ? 'bg-red-500' : 'bg-gray-500 animate-pulse'}`} />
                    <span className="text-sm font-medium">
                        {connected === null ? 'Checking connection...' : connected ? 'Backend System Online' : 'Backend Unreachable'}
                    </span>
                </div>

                {baseUrl && (
                    <div className="text-xs text-white/40 font-mono mt-1">
                        API Target: {baseUrl}
                    </div>
                )}

                <div className="flex items-center gap-4 mt-2">
                    <button
                        onClick={checkHealth}
                        className="text-xs bg-white/10 hover:bg-white/20 px-2 py-1 rounded text-white/70 transition"
                    >
                        ↻ Test Connection
                    </button>
                    {testResult && (
                        <span className={`text-xs ${testResult.startsWith('Success') ? 'text-green-400' : 'text-red-400'}`}>
                            {testResult}
                        </span>
                    )}
                </div>
            </div>

            <div className="mt-8 grid gap-4 md:grid-cols-2 lg:grid-cols-4">
                {[
                    { title: "Documents", href: "/app/documents", desc: "Upload and review extracted fields", icon: "📄" },
                    { title: "Deliveries", href: "/app/deliveries", desc: "Fuel deliveries & certificate links", icon: "🚛" },
                    { title: "Compliance Runs", href: "/app/runs", desc: "Run checks for reporting periods", icon: "✅" },
                    { title: "Export", href: "/app/export", desc: "Generate audit pack (QA-gated)", icon: "📤" }
                ].map((x) => (
                    <a
                        key={x.title}
                        href={x.href}
                        className="group relative overflow-hidden rounded-2xl border border-white/10 bg-white/5 p-6 hover:border-white/20 hover:bg-white/10 transition-all duration-300"
                    >
                        <div className="text-2xl mb-3">{x.icon}</div>
                        <div className="text-lg font-semibold group-hover:text-blue-400 transition-colors">{x.title}</div>
                        <div className="mt-1 text-sm text-white/60">{x.desc}</div>
                    </a>
                ))}
            </div>

            <div className="mt-12 rounded-2xl border border-white/5 bg-gradient-to-br from-white/5 to-transparent p-8">
                <h2 className="text-xl font-semibold">Quick Actions</h2>
                <div className="mt-4 flex flex-wrap gap-4">
                    <a href="/app/documents" className="rounded-full bg-blue-600 px-5 py-2 text-sm font-semibold hover:bg-blue-500">Upload Document</a>
                    <a href="/app/runs" className="rounded-full border border-white/20 bg-transparent px-5 py-2 text-sm font-semibold hover:bg-white/10 transition">Start Compliance Run</a>
                </div>
            </div>
        </section>
    );
}
