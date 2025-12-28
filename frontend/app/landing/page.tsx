'use client';

import React from 'react';

export default function LandingPage() {
    return (
        <div className="min-h-screen bg-neutral-950 text-white selection:bg-emerald-500/30">
            {/* Navigation */}
            <nav className="fixed top-0 w-full z-50 border-b border-white/5 bg-neutral-950/80 backdrop-blur-md">
                <div className="max-w-7xl mx-auto px-6 h-20 flex items-center justify-between">
                    <div className="flex items-center gap-2">
                        <div className="w-8 h-8 bg-emerald-500 rounded-lg flex items-center justify-center font-bold text-neutral-950 text-lg">R</div>
                        <span className="text-xl font-bold tracking-tight">RefuelEU <span className="text-emerald-400">SAF OS</span></span>
                    </div>
                    <div className="hidden md:flex items-center gap-8 text-sm font-medium text-white/60">
                        <a href="#how-it-works" className="hover:text-white transition-colors">How it works</a>
                        <a href="#security" className="hover:text-white transition-colors">Security</a>
                        <a href="#pricing" className="hover:text-white transition-colors">Pricing</a>
                    </div>
                    <a href="#request-pilot" className="bg-white text-neutral-950 px-5 py-2.5 rounded-full text-sm font-bold hover:bg-emerald-400 transition-all">
                        Request Pilot
                    </a>
                </div>
            </nav>

            {/* Hero Section */}
            <section className="relative pt-40 pb-24 overflow-hidden">
                <div className="absolute top-0 left-1/2 -translate-x-1/2 w-full h-[600px] bg-emerald-500/10 blur-[120px] rounded-full -z-10" />
                <div className="max-w-7xl mx-auto px-6 grid md:grid-cols-2 gap-16 items-center">
                    <div>
                        <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-emerald-500/10 border border-emerald-500/20 text-emerald-400 text-xs font-bold uppercase tracking-widest mb-6">
                            <span className="relative flex h-2 w-2">
                                <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-75"></span>
                                <span className="relative inline-flex rounded-full h-2 w-2 bg-emerald-500"></span>
                            </span>
                            Built for EU/UK Cargo Operators
                        </div>
                        <h1 className="text-5xl md:text-7xl font-bold leading-[1.1] mb-8 tracking-tight">
                            Traceable SAF Compliance. <span className="text-white/40 italic">Audit-Ready.</span>
                        </h1>
                        <p className="text-xl text-white/50 leading-relaxed mb-10 max-w-xl">
                            Stop the spreadsheet struggle. RefuelEU SAF OS reconciles fuel delivery notes and generates verifiable audit trails in minutes, not days.
                        </p>
                        <div className="flex flex-col sm:flex-row gap-4">
                            <a href="#request-pilot" className="bg-emerald-500 text-neutral-950 h-14 px-8 rounded-2xl flex items-center justify-center font-bold text-lg hover:bg-emerald-400 hover:scale-[1.02] transition-all shadow-xl shadow-emerald-500/20">
                                Start 14-Day Technical Discovery
                            </a>
                            <a href="#how-it-works" className="h-14 px-8 rounded-2xl border border-white/10 flex items-center justify-center font-bold text-lg hover:bg-white/5 transition-all">
                                See How It Works
                            </a>
                        </div>
                        <div className="mt-12 flex items-center gap-8">
                            <div className="flex -space-x-3">
                                {[1, 2, 3].map((i) => (
                                    <div key={i} className="w-10 h-10 rounded-full border-2 border-neutral-950 bg-neutral-800" />
                                ))}
                            </div>
                            <p className="text-sm text-white/40">
                                <span className="text-white font-bold">Safe by Design</span>: Deployed in your private VPC via Docker.
                            </p>
                        </div>
                    </div>
                    <div className="relative group">
                        <div className="absolute -inset-1 bg-gradient-to-r from-emerald-500 to-blue-500 rounded-3xl blur opacity-25 group-hover:opacity-40 transition-opacity" />
                        <div className="relative bg-neutral-900 border border-white/10 rounded-3xl overflow-hidden shadow-2xl skew-y-1 group-hover:skew-y-0 transition-transform duration-500">
                            {/* Mock UI Element */}
                            <div className="p-6 border-b border-white/5 flex items-center justify-between bg-white/5">
                                <div className="flex gap-2">
                                    <div className="w-3 h-3 rounded-full bg-white/10" />
                                    <div className="w-3 h-3 rounded-full bg-white/10" />
                                    <div className="w-3 h-3 rounded-full bg-white/10" />
                                </div>
                                <div className="text-[10px] text-white/30 font-mono tracking-widest uppercase font-bold">VERIFIED LEDGER // LHR_HUB</div>
                            </div>
                            <div className="p-8 space-y-6">
                                {[
                                    { label: 'SAF TOTAL', value: '45,200 L', color: 'text-emerald-400' },
                                    { label: 'BATCH ACCURACY', value: '100.0%', color: 'text-emerald-400' },
                                    { label: 'AUDIT RISK', value: '0 FLAGS', color: 'text-white/40' }
                                ].map((stat, idx) => (
                                    <div key={idx} className="flex items-center justify-between border-b border-white/5 pb-4 last:border-0 last:pb-0">
                                        <span className="text-xs text-white/30 font-bold uppercase tracking-wider">{stat.label}</span>
                                        <span className={`font-mono text-xl font-bold ${stat.color}`}>{stat.value}</span>
                                    </div>
                                ))}
                                <div className="pt-4">
                                    <div className="bg-emerald-500/10 border border-emerald-500/20 p-4 rounded-xl">
                                        <div className="text-[10px] text-emerald-400 font-bold mb-2 uppercase">Compliance Engine Output</div>
                                        <div className="text-sm text-white/80 italic font-medium">"Physical document trail successfully linked for 12 weekly flights."</div>
                                    </div>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
            </section>

            {/* Trust Bar */}
            <section className="py-12 border-y border-white/5 bg-white/[0.02]">
                <div className="max-w-7xl mx-auto px-6 flex flex-wrap justify-between items-center gap-8 grayscale opacity-50 contrast-125">
                    <span className="text-xl font-bold tracking-tighter italic">REFUEL_EU_2025</span>
                    <span className="text-xl font-bold tracking-tighter italic">UK_SAF_MANDATE</span>
                    <span className="text-xl font-bold tracking-tighter italic">AFIR_REPORTING</span>
                    <span className="text-xl font-bold tracking-tighter italic">EU_ETS_TRACABILITY</span>
                </div>
            </section>

            {/* How it Works */}
            <section id="how-it-works" className="py-32">
                <div className="max-w-7xl mx-auto px-6">
                    <div className="text-center max-w-3xl mx-auto mb-20">
                        <h2 className="text-4xl font-bold mb-6">From Messy PDFs to One-Click Audits.</h2>
                        <p className="text-xl text-white/50">Stop wasting 40 hours a month on manual fuel document reconciliation. Our logic handles the lineage; you handle the operations.</p>
                    </div>
                    <div className="grid md:grid-cols-3 gap-12">
                        {[
                            {
                                step: '01',
                                title: 'Secure Ingest',
                                body: 'Drop your fuel delivery notes, invoices, and sustainability certificates into your private local folder.',
                                icon: 'M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z'
                            },
                            {
                                step: '02',
                                title: 'Auto-Reconcile',
                                body: 'The OS identifies Batch IDs and cross-references physical volumes against financial records instantly.',
                                icon: 'M13 10V3L4 14h7v7l9-11h-7z'
                            },
                            {
                                step: '03',
                                title: 'Audit Pack Export',
                                body: 'Generate a single, verifiable PDF containing the full linked document trail for your reporting window.',
                                icon: 'M12 10v6m0 0l-3-3m3 3l3-3m2 8H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z'
                            }
                        ].map((feature, idx) => (
                            <div key={idx} className="relative p-8 rounded-3xl bg-white/5 border border-white/10 hover:border-emerald-500/30 transition-all group">
                                <div className="text-5xl font-black text-white/5 absolute -top-4 -right-2 tracking-tighter uppercase">{feature.step}</div>
                                <div className="w-12 h-12 bg-emerald-500/10 rounded-xl flex items-center justify-center mb-6 border border-emerald-500/20">
                                    <svg className="w-6 h-6 text-emerald-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d={feature.icon} />
                                    </svg>
                                </div>
                                <h3 className="text-xl font-bold mb-4">{feature.title}</h3>
                                <p className="text-white/50 leading-relaxed">{feature.body}</p>
                            </div>
                        ))}
                    </div>
                </div>
            </section>

            {/* Security Section */}
            <section id="security" className="py-32 bg-emerald-500 text-neutral-950 rounded-[4rem] mx-4 overflow-hidden relative">
                <div className="absolute top-0 right-0 p-12 opacity-10">
                    <svg className="w-96 h-96" fill="currentColor" viewBox="0 0 24 24"><path d="M12 1L3 5v6c0 5.55 3.84 10.74 9 12 5.16-1.26 9-6.45 9-12V5l-9-4zm-2 16l-4-4 1.41-1.41L10 14.17l6.59-6.59L18 9l-8 8z" /></svg>
                </div>
                <div className="max-w-7xl mx-auto px-6 grid md:grid-cols-2 gap-16 items-center">
                    <div>
                        <h2 className="text-4xl md:text-5xl font-bold mb-8 leading-tight">Data Sovereignty is Non-Negotiable.</h2>
                        <p className="text-xl text-neutral-900/70 mb-10 leading-relaxed">
                            We never see your fuel data. RefuelEU SAF OS is deployed via Docker in your private VPC. Your sensitive document lineage stays within your firewall, always.
                        </p>
                        <ul className="space-y-4 font-bold text-lg">
                            <li className="flex items-center gap-3">
                                <div className="w-6 h-6 rounded-full bg-neutral-950 flex items-center justify-center">
                                    <svg className="w-4 h-4 text-emerald-400" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={3} d="M5 13l4 4L19 7" /></svg>
                                </div>
                                Zero Cloud Sync
                            </li>
                            <li className="flex items-center gap-3">
                                <div className="w-6 h-6 rounded-full bg-neutral-950 flex items-center justify-center">
                                    <svg className="w-4 h-4 text-emerald-400" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={3} d="M5 13l4 4L19 7" /></svg>
                                </div>
                                Host-Agnostic Docker Deployment
                            </li>
                            <li className="flex items-center gap-3">
                                <div className="w-6 h-6 rounded-full bg-neutral-950 flex items-center justify-center">
                                    <svg className="w-4 h-4 text-emerald-400" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={3} d="M5 13l4 4L19 7" /></svg>
                                </div>
                                Your Hardware, Your Keys
                            </li>
                        </ul>
                    </div>
                    <div className="bg-neutral-950 p-1 rounded-3xl overflow-hidden shadow-2xl">
                        <div className="bg-neutral-900 p-8 rounded-[1.4rem]">
                            <div className="text-xs font-mono text-emerald-500 mb-4 animate-pulse uppercase tracking-widest font-bold">Encrypted Local Store // ACTIVE</div>
                            <div className="space-y-3 font-mono text-[10px] text-emerald-500/40 leading-tight">
                                <div>{'>'} INITIALIZING DOCKER STACK...</div>
                                <div>{'>'} DETECTING VPC BOUNDARIES...</div>
                                <div>{'>'} MOUNTING VOLUMES /UPLOADS/...</div>
                                <div className="text-emerald-500">{'>'} DATA_ISOLATION_PROTOCOL: PASS</div>
                                <div className="text-emerald-500">{'>'} EXTERNAL_SYNC: DISABLED</div>
                            </div>
                        </div>
                    </div>
                </div>
            </section>

            {/* Pricing / CTA Section */}
            <section id="pricing" className="py-40">
                <div className="max-w-7xl mx-auto px-6 text-center">
                    <h2 className="text-5xl font-bold mb-8">Ready for the mandate?</h2>
                    <p className="text-xl text-white/50 mb-16 max-w-2xl mx-auto">
                        Join the 14-day discovery sprint to verify your document extraction accuracy before the next reporting window closes.
                    </p>

                    <div className="grid md:grid-cols-2 gap-8 max-w-4xl mx-auto text-left">
                        <div className="p-10 rounded-3xl bg-white/5 border border-white/10 flex flex-col">
                            <div className="flex justify-between items-start mb-8">
                                <div>
                                    <h3 className="text-2xl font-bold mb-2">Technical Discovery</h3>
                                    <div className="text-sm text-white/40">14-Day Performance Proof</div>
                                </div>
                                <div className="text-3xl font-black">£0</div>
                            </div>
                            <ul className="space-y-4 mb-12 flex-1">
                                <li className="flex items-center gap-3 text-sm text-white/70">
                                    <svg className="w-5 h-5 text-emerald-500" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path d="M5 13l4 4L19 7" strokeWidth={2} /></svg>
                                    Setup of 1 Sandbox Env
                                </li>
                                <li className="flex items-center gap-3 text-sm text-white/70">
                                    <svg className="w-5 h-5 text-emerald-500" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path d="M5 13l4 4L19 7" strokeWidth={2} /></svg>
                                    20 PDF Ingestion Test
                                </li>
                                <li className="flex items-center gap-3 text-sm text-white/70">
                                    <svg className="w-5 h-5 text-emerald-500" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path d="M5 13l4 4L19 7" strokeWidth={2} /></svg>
                                    Audit Pack Scenario Export
                                </li>
                            </ul>
                            <a href="#request-pilot" className="w-full h-14 bg-white text-neutral-950 rounded-2xl flex items-center justify-center font-bold hover:bg-emerald-400 transition-all">Start Discovery</a>
                        </div>

                        <div className="p-10 rounded-3xl bg-emerald-500/5 border border-emerald-500/20 flex flex-col relative overflow-hidden">
                            <div className="absolute top-0 right-0 bg-emerald-500 text-neutral-950 px-4 py-1.5 text-xs font-black uppercase tracking-widest rounded-bl-xl font-bold">Most Popular</div>
                            <div className="flex justify-between items-start mb-8">
                                <div>
                                    <h3 className="text-2xl font-bold mb-2 text-emerald-400">Operator Pilot</h3>
                                    <div className="text-sm text-white/40">Full Reporting Window</div>
                                </div>
                                <div className="text-right">
                                    <div className="text-3xl font-black italic">£1,500<span className="text-sm font-bold opacity-40 not-italic">/mo</span></div>
                                    <div className="text-[10px] text-white/30 uppercase font-black">+ £2,000 SETUP</div>
                                </div>
                            </div>
                            <ul className="space-y-4 mb-12 flex-1">
                                <li className="flex items-center gap-3 text-sm text-white/70">
                                    <svg className="w-5 h-5 text-emerald-500" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path d="M5 13l4 4L19 7" strokeWidth={2} /></svg>
                                    VPC Private Deployment
                                </li>
                                <li className="flex items-center gap-3 text-sm text-white/70">
                                    <svg className="w-5 h-5 text-emerald-500" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path d="M5 13l4 4L19 7" strokeWidth={2} /></svg>
                                    Unlimited Ingestion (5 Hubs)
                                </li>
                                <li className="flex items-center gap-3 text-sm text-white/70">
                                    <svg className="w-5 h-5 text-emerald-500" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path d="M5 13l4 4L19 7" strokeWidth={2} /></svg>
                                    Live Filing Support
                                </li>
                            </ul>
                            <a href="#request-pilot" className="w-full h-14 bg-emerald-500 text-neutral-950 rounded-2xl flex items-center justify-center font-bold hover:bg-emerald-400 transition-all">Select Operator Pilot</a>
                        </div>
                    </div>
                </div>
            </section>

            {/* Detailed FAQ */}
            <section className="py-24 border-t border-white/5">
                <div className="max-w-4xl mx-auto px-6">
                    <h2 className="text-3xl font-bold mb-16 text-center">Frequently Asked Questions</h2>
                    <div className="space-y-8">
                        {[
                            { q: 'Does this satisfy RefuelEU mandates?', a: 'We provide the technical traceability and audit-ready outputs required for reporting. Final responsibility remains with the operator.' },
                            { q: 'Where is data stored?', a: 'Locally in your docker container or private cloud. Not on our servers.' },
                            { q: 'Is it legal advice?', a: 'No. We provide technical infrastructure to support your compliance workflows.' },
                            { q: 'How long to deploy?', a: 'Under 1 hour for technical teams using Docker.' }
                        ].map((item, idx) => (
                            <div key={idx} className="border-b border-white/5 pb-8">
                                <h4 className="text-lg font-bold mb-4">{item.q}</h4>
                                <p className="text-white/50 leading-relaxed">{item.a}</p>
                            </div>
                        ))}
                    </div>
                </div>
            </section>

            {/* Footer */}
            <footer className="py-20 border-t border-white/5 bg-neutral-950">
                <div className="max-w-7xl mx-auto px-6 flex flex-col md:flex-row justify-between items-center gap-12">
                    <div className="flex items-center gap-2">
                        <div className="w-6 h-6 bg-white/20 rounded flex items-center justify-center font-bold text-neutral-950 text-xs">R</div>
                        <span className="text-lg font-bold tracking-tight">RefuelEU SAF OS</span>
                    </div>
                    <div className="text-white/30 text-xs font-medium text-center md:text-right">
                        <div className="mb-2">© 2025 RefuelEU SAF OS. Not Legal Advice.</div>
                        <div>Built for European and UK Cargo Operators.</div>
                    </div>
                </div>
            </footer>
        </div>
    );
}
