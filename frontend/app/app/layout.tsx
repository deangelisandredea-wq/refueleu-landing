'use client';

import { useEffect, useState } from 'react';
import { isDemoMode, setDemoMode } from '../../lib/api';

export default function AppLayout({
    children,
}: {
    children: React.ReactNode;
}) {
    const [demoEnabled, setDemoEnabled] = useState(false);

    useEffect(() => {
        setDemoEnabled(isDemoMode());

        // Listen for changes
        const handleStorageChange = () => {
            setDemoEnabled(isDemoMode());
        };

        window.addEventListener('demo-mode-changed', handleStorageChange);
        return () => window.removeEventListener('demo-mode-changed', handleStorageChange);
    }, []);

    const toggleDemo = () => {
        const newState = !demoEnabled;
        setDemoMode(newState);
        setDemoEnabled(newState);
        // Force reload to ensure all components pick up the new API client state if they don't react to the event
        window.location.reload();
    };

    return (
        <div className="min-h-screen bg-black text-white selection:bg-gray-800">
            {/* Sticky Header */}
            <header className="sticky top-0 z-50 border-b border-white/10 bg-black/80 backdrop-blur-md">
                <div className="mx-auto flex max-w-7xl items-center justify-between px-6 py-4">
                    <div className="flex items-center gap-6">
                        <a href="/app" className="text-lg font-bold tracking-tight">SAF OS</a>
                        <nav className="hidden items-center gap-6 md:flex">
                            <a href="/app/documents" className="text-sm text-white/70 transition hover:text-white">Documents</a>
                            <a href="/app/deliveries" className="text-sm text-white/70 transition hover:text-white">Deliveries</a>
                            <a href="/app/runs" className="text-sm text-white/70 transition hover:text-white">Runs</a>
                            <a href="/app/export" className="text-sm text-white/70 transition hover:text-white">Export</a>
                        </nav>
                    </div>

                    <div className="flex items-center gap-4">
                        {/* Demo Toggle */}
                        <div className="flex items-center gap-3 rounded-full border border-white/10 bg-white/5 px-3 py-1.5">
                            <div className={`h-2 w-2 rounded-full ${demoEnabled ? 'bg-amber-400' : 'bg-gray-600'}`} />
                            <span className="text-xs font-medium text-white/70 uppercase tracking-wider">
                                {demoEnabled ? 'Demo Mode' : 'Live Mode'}
                            </span>
                            <button
                                onClick={toggleDemo}
                                className="ml-2 text-xs font-semibold text-blue-400 hover:text-blue-300 hover:underline"
                            >
                                Switch
                            </button>
                        </div>
                        <a href="/" className="text-sm text-white/50 hover:text-white">Logout</a>
                    </div>
                </div>
            </header>

            {demoEnabled && (
                <div className="bg-amber-400 py-1.5 px-6 text-center text-black text-[11px] font-bold uppercase tracking-[0.1em] border-b border-amber-500">
                    Demo Mode Active: Viewing Sample Data (London Heathrow / SAF Fuel Solutions)
                </div>
            )}

            <main className="mx-auto max-w-7xl px-6 py-8">
                {children}
            </main>
        </div>
    );
}
