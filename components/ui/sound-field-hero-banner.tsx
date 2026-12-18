"use client";

import React, { useState } from 'react';

export interface SoundFieldHeroBannerProps {
    onRunPipeline?: () => void;
    onExploreMap?: () => void;
}

export const SoundFieldHeroBanner: React.FC<SoundFieldHeroBannerProps> = ({
    onRunPipeline,
    onExploreMap
}) => {
    const [mobileMenuOpen, setMobileMenuOpen] = useState(false);

    const handleRunClick = (e: React.MouseEvent) => {
        e.preventDefault();
        if (onRunPipeline) {
            onRunPipeline();
        } else if (typeof window !== 'undefined' && (window as any).triggerPipeline) {
            (window as any).triggerPipeline();
        }
    };

    const handleTabClick = (tabId: string, e: React.MouseEvent) => {
        e.preventDefault();
        if (typeof window !== 'undefined' && (window as any).switchTab) {
            (window as any).switchTab(tabId, true);
        }
    };

    return (
        <section className="w-full isolate min-h-[500px] overflow-hidden relative rounded-3xl border border-sky-900/30 bg-[#05070e] text-white flex flex-col justify-between shadow-2xl font-sans">
            {/* Deep Blue Radial Ambient Spotlight from Top */}
            <div 
                className="pointer-events-none absolute inset-0 z-0 opacity-90"
                style={{
                    background: 'radial-gradient(circle at 50% 10%, rgba(14, 165, 233, 0.16) 0%, rgba(3, 7, 18, 0.98) 75%)'
                }}
            />

            {/* Navigation Header: Centered Multi-Button Capsule */}
            <header className="z-20 relative px-6 sm:px-10 pt-6 flex justify-center">
                <nav className="flex items-center justify-center gap-1.5 rounded-full bg-black/75 border border-sky-500/25 px-2 py-1.5 backdrop-blur-md shadow-lg shadow-black/40 flex-wrap">
                    <button
                        id="topNav-tabMap"
                        onClick={(e) => handleTabClick('tabMap', e)}
                        className="px-4 py-1.5 rounded-full text-xs font-semibold bg-sky-500/20 text-sky-300 border border-sky-500/40 shadow-sm transition-all cursor-pointer"
                    >
                        Spatial Field
                    </button>
                    <button
                        id="topNav-tabCluster"
                        onClick={(e) => handleTabClick('tabCluster', e)}
                        className="px-4 py-1.5 rounded-full text-xs font-medium text-slate-300 hover:text-sky-300 border border-transparent transition-all cursor-pointer"
                    >
                        OSHA Zones
                    </button>
                    <button
                        id="topNav-tabHmm"
                        onClick={(e) => handleTabClick('tabHmm', e)}
                        className="px-4 py-1.5 rounded-full text-xs font-medium text-slate-300 hover:text-sky-300 border border-transparent transition-all cursor-pointer"
                    >
                        HMM Tracking
                    </button>
                    <button
                        id="topNav-tabBench"
                        onClick={(e) => handleTabClick('tabBench', e)}
                        className="px-4 py-1.5 rounded-full text-xs font-medium text-slate-300 hover:text-sky-300 border border-transparent transition-all cursor-pointer"
                    >
                        Benchmarks
                    </button>
                    <a
                        href="https://arxiv.org/abs/2602.03398"
                        target="_blank"
                        rel="noopener noreferrer"
                        className="px-4 py-1.5 rounded-full text-xs font-medium text-sky-400 hover:text-sky-300 transition-all flex items-center gap-1"
                    >
                        <span>arXiv:2602.03398</span>
                        <span className="text-[10px]">↗</span>
                    </a>
                </nav>
            </header>

            {/* Core Hero Content */}
            <div className="z-10 relative px-6 py-12 sm:py-16 max-w-4xl mx-auto text-center space-y-6">
                {/* Main Headline with Font Pairing (Bold Sans + Electric Blue Italic Serif) */}
                <h1 className="text-4xl sm:text-6xl md:text-7xl font-extrabold tracking-tight text-white leading-[1.08]">
                    <span>Predictive sound fields</span>
                    <br />
                    <span className="font-bold text-white">with </span>
                    <span 
                        className="italic font-normal font-instrument-serif text-transparent bg-clip-text bg-gradient-to-r from-sky-400 via-blue-400 to-cyan-300"
                        style={{ fontFamily: "'Instrument Serif', Georgia, serif" }}
                    >
                        modal precision
                    </span>
                </h1>

                {/* Subtitle */}
                <p className="text-sm sm:text-base text-slate-300 max-w-2xl mx-auto leading-relaxed font-sans">
                    Recovering sparse room-wide acoustic fields from 96-channel hybrid spherical-linear arrays, segmenting OSHA hazard zones and predicting cumulative noise exposure in real time.
                </p>

                {/* CTA Row: Blue & Black Theme */}
                <div className="flex flex-col sm:flex-row items-center justify-center gap-6 pt-3">
                    {/* Primary Button */}
                    <button
                        onClick={handleRunClick}
                        className="inline-flex items-center gap-2.5 rounded-full bg-gradient-to-r from-sky-500 to-blue-600 hover:from-sky-400 hover:to-blue-500 text-white pl-6 pr-3 py-2.5 text-sm font-semibold shadow-lg shadow-sky-500/30 transition-all active:scale-95 cursor-pointer"
                    >
                        <span>Execute Pipeline</span>
                        <span className="w-6 h-6 rounded-full bg-black/30 text-white flex items-center justify-center text-xs">
                            ↗
                        </span>
                    </button>

                    {/* Secondary Button */}
                    <button
                        onClick={onExploreMap || ((e) => handleTabClick('tabMap', e))}
                        className="inline-flex items-center gap-2 rounded-full bg-black/60 hover:bg-slate-900 border border-sky-500/30 hover:border-sky-400/60 px-5 py-2.5 text-sm font-medium text-sky-300 hover:text-white transition-all cursor-pointer"
                    >
                        <span>Explore Room Map</span>
                        <span className="text-xs">↓</span>
                    </button>

                    {/* Social Proof & Verification Badge */}
                    <div className="flex items-center gap-3 bg-black/40 border border-sky-500/20 px-3.5 py-1.5 rounded-full backdrop-blur">
                        <div className="flex items-center text-sky-400 text-xs tracking-wider">
                            ★★★★★
                        </div>
                        <span className="text-slate-300 text-xs font-medium">
                            <b className="text-white">95.2% GMM</b> Accuracy • <b class="text-sky-400">3.0s</b> Lead Time
                        </span>
                    </div>
                </div>
            </div>

            {/* Footer Standards Bar: Sleek Blue and Black Badges */}
            <div className="z-10 relative px-6 pb-7 pt-2 border-t border-sky-950/60 bg-black/40 backdrop-blur-sm">
                <p className="text-[11px] text-slate-400 text-center uppercase tracking-wider font-semibold mb-3">
                    Validated Across Acoustic Modal Physics & Regulatory Standards
                </p>
                <div className="flex items-center justify-center flex-wrap gap-4 sm:gap-8">
                    <div className="flex items-center gap-2 px-3 py-1 rounded-full bg-black/50 border border-sky-900/40 text-slate-300 text-xs font-semibold">
                        <span className="w-2 h-2 rounded-full bg-sky-400"></span>
                        <span>ICASSP 2026</span>
                    </div>
                    <div className="flex items-center gap-2 px-3 py-1 rounded-full bg-black/50 border border-sky-900/40 text-slate-300 text-xs font-semibold">
                        <span className="w-2 h-2 rounded-full bg-cyan-400"></span>
                        <span>OSHA 1910.95</span>
                    </div>
                    <div className="flex items-center gap-2 px-3 py-1 rounded-full bg-black/50 border border-sky-900/40 text-slate-300 text-xs font-semibold">
                        <span className="w-2 h-2 rounded-full bg-blue-500"></span>
                        <span>Hybrid SMA+LMA (96ch)</span>
                    </div>
                    <div className="flex items-center gap-2 px-3 py-1 rounded-full bg-black/50 border border-sky-900/40 text-slate-300 text-xs font-semibold">
                        <span className="w-2 h-2 rounded-full bg-indigo-400"></span>
                        <span>SVD Modal K=16</span>
                    </div>
                    <div className="flex items-center gap-2 px-3 py-1 rounded-full bg-black/50 border border-sky-900/40 text-slate-300 text-xs font-semibold">
                        <span className="w-2 h-2 rounded-full bg-teal-400"></span>
                        <span>HMM Lookahead</span>
                    </div>
                </div>
            </div>
        </section>
    );
};

export default SoundFieldHeroBanner;
