"use client";

import React, { useState } from 'react';

interface NavLink {
    label: string;
    href: string;
    isActive?: boolean;
}

interface Partner {
    logoUrl?: string;
    name?: string;
    href: string;
}

interface ResponsiveHeroBannerProps {
    logoText?: string;
    backgroundImageUrl?: string;
    navLinks?: NavLink[];
    ctaButtonText?: string;
    ctaButtonHref?: string;
    onCtaClick?: () => void;
    titleLine1?: string;
    titleLine2Prefix?: string;
    titleLine2Italic?: string;
    description?: string;
    primaryButtonText?: string;
    primaryButtonHref?: string;
    onPrimaryClick?: () => void;
    ratingText?: string;
    partnersTitle?: string;
    partners?: Partner[];
}

const ResponsiveHeroBanner: React.FC<ResponsiveHeroBannerProps> = ({
    logoText = "shadcnspace.",
    backgroundImageUrl,
    navLinks = [
        { label: "Home", href: "#", isActive: true },
        { label: "About us", href: "#" },
        { label: "Services", href: "#" },
        { label: "Team", href: "#" },
        { label: "Pricing", href: "#" },
        { label: "Awards", href: "#" }
    ],
    ctaButtonText = "Let's Collaborate",
    ctaButtonHref = "#",
    onCtaClick,
    titleLine1 = "Building bold brands",
    titleLine2Prefix = "with ",
    titleLine2Italic = "thoughtful design",
    description = "At shadcn space, we help small startups tackle the world's biggest challenges with tailored solutions, guiding you from strategy to success in a competitive market.",
    primaryButtonText = "Get Started",
    primaryButtonHref = "#",
    onPrimaryClick,
    ratingText = "Trusted by 1000+ clients",
    partnersTitle = "Loved by 1000+ big and small brands around the worlds",
    partners = [
        { name: "Logoipsum", href: "#" },
        { name: "Logoipsum", href: "#" },
        { name: "Logoipsum", href: "#" },
        { name: "Logoipsum", href: "#" },
        { name: "Logoipsum", href: "#" }
    ]
}) => {
    const [mobileMenuOpen, setMobileMenuOpen] = useState(false);

    return (
        <section className="w-full isolate min-h-[640px] overflow-hidden relative rounded-3xl border border-white/10 bg-[#0c0d0e] text-white flex flex-col justify-between shadow-2xl font-sans">
            {/* Soft Ambient Radial Spotlight from Top */}
            <div 
                className="pointer-events-none absolute inset-0 z-0 opacity-80"
                style={{
                    background: 'radial-gradient(circle at 50% 15%, rgba(255, 255, 255, 0.08) 0%, rgba(12, 13, 14, 0.98) 72%)'
                }}
            />
            {backgroundImageUrl && (
                <img
                    src={backgroundImageUrl}
                    alt=""
                    className="w-full h-full object-cover absolute inset-0 opacity-15 filter blur-[1px] pointer-events-none"
                />
            )}

            {/* Navigation Header */}
            <header className="z-20 relative px-6 sm:px-10 pt-6">
                <div className="flex items-center justify-between">
                    {/* Brand Logo */}
                    <div className="flex items-center gap-2.5">
                        <div className="w-7 h-7 rounded-full bg-white flex items-center justify-center font-bold text-black text-sm select-none">
                            s
                        </div>
                        <span className="text-white font-bold text-lg tracking-tight">
                            {logoText}
                        </span>
                    </div>

                    {/* Desktop Center Pill Nav */}
                    <nav className="hidden md:flex items-center gap-1 rounded-full bg-white/[0.06] border border-white/10 px-2 py-1 backdrop-blur-md">
                        {navLinks.map((link, idx) => (
                            <a
                                key={idx}
                                href={link.href}
                                className={`px-4 py-1.5 rounded-full text-xs font-medium transition-all ${
                                    link.isActive
                                        ? 'bg-white/15 text-white shadow-sm'
                                        : 'text-white/70 hover:text-white'
                                }`}
                            >
                                {link.label}
                            </a>
                        ))}
                    </nav>

                    {/* Right CTA Button */}
                    <div className="hidden sm:flex items-center">
                        <a
                            href={ctaButtonHref}
                            onClick={(e) => {
                                if (onCtaClick) {
                                    e.preventDefault();
                                    onCtaClick();
                                }
                            }}
                            className="inline-flex items-center gap-2 rounded-full bg-white pl-4 pr-2 py-1.5 text-xs font-semibold text-black hover:bg-neutral-200 transition-all active:scale-95 shadow-sm cursor-pointer"
                        >
                            <span>{ctaButtonText}</span>
                            <span className="w-5 h-5 rounded-full bg-black text-white flex items-center justify-center text-[10px]">
                                ↗
                            </span>
                        </a>
                    </div>

                    {/* Mobile Hamburger */}
                    <button
                        onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
                        className="md:hidden inline-flex h-9 w-9 items-center justify-center rounded-full bg-white/10 text-white"
                        aria-label="Toggle menu"
                    >
                        <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M4 6h16M4 12h16M4 18h16"/>
                        </svg>
                    </button>
                </div>

                {/* Mobile Dropdown */}
                {mobileMenuOpen && (
                    <div className="md:hidden mt-3 p-4 rounded-2xl bg-neutral-900 border border-white/10 space-y-2">
                        {navLinks.map((link, idx) => (
                            <a
                                key={idx}
                                href={link.href}
                                className="block px-3 py-2 text-sm text-white/80 hover:text-white"
                            >
                                {link.label}
                            </a>
                        ))}
                    </div>
                )}
            </header>

            {/* Core Hero Content */}
            <div className="z-10 relative px-6 py-14 max-w-4xl mx-auto text-center space-y-6">
                {/* Main Headline */}
                <h1 className="text-4xl sm:text-6xl md:text-7xl font-bold tracking-tight text-white leading-[1.08]">
                    <span>{titleLine1}</span>
                    <br />
                    <span className="font-bold text-white">{titleLine2Prefix}</span>
                    <span 
                        className="italic font-normal text-white"
                        style={{ fontFamily: "'Instrument Serif', Georgia, serif" }}
                    >
                        {titleLine2Italic}
                    </span>
                </h1>

                {/* Subtitle */}
                <p className="text-sm sm:text-base text-white/70 max-w-2xl mx-auto leading-relaxed">
                    {description}
                </p>

                {/* CTA Row with Avatars and Stars */}
                <div className="flex flex-col sm:flex-row items-center justify-center gap-6 pt-4">
                    {/* Primary Button */}
                    <a
                        href={primaryButtonHref}
                        onClick={(e) => {
                            if (onPrimaryClick) {
                                e.preventDefault();
                                onPrimaryClick();
                            }
                        }}
                        className="inline-flex items-center gap-2.5 rounded-full bg-white pl-5 pr-2.5 py-2 text-sm font-semibold text-black hover:bg-neutral-200 transition-all active:scale-95 shadow-lg shadow-white/10 cursor-pointer"
                    >
                        <span>{primaryButtonText}</span>
                        <span className="w-6 h-6 rounded-full bg-black text-white flex items-center justify-center text-xs">
                            ↗
                        </span>
                    </a>

                    {/* Social Proof Avatar Group & Stars */}
                    <div className="flex items-center gap-3">
                        <div className="flex -space-x-2">
                            <img className="w-8 h-8 rounded-full border-2 border-[#0c0d0e] object-cover" src="https://images.unsplash.com/photo-1534528741775-53994a69daeb?auto=format&fit=crop&w=80&h=80&q=80" alt="Avatar 1" />
                            <img className="w-8 h-8 rounded-full border-2 border-[#0c0d0e] object-cover" src="https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?auto=format&fit=crop&w=80&h=80&q=80" alt="Avatar 2" />
                            <img className="w-8 h-8 rounded-full border-2 border-[#0c0d0e] object-cover" src="https://images.unsplash.com/photo-1494790108377-be9c29b29330?auto=format&fit=crop&w=80&h=80&q=80" alt="Avatar 3" />
                            <img className="w-8 h-8 rounded-full border-2 border-[#0c0d0e] object-cover" src="https://images.unsplash.com/photo-1500648767791-00dcc994a43e?auto=format&fit=crop&w=80&h=80&q=80" alt="Avatar 4" />
                        </div>
                        <div className="text-left text-xs">
                            <div className="flex text-amber-400 text-xs tracking-widest">
                                ★★★★★
                            </div>
                            <span className="text-white/60 font-medium">
                                {ratingText}
                            </span>
                        </div>
                    </div>
                </div>
            </div>

            {/* Footer Logos Bar */}
            <div className="z-10 relative px-6 pb-8 pt-4">
                <p className="text-xs text-white/45 text-center font-normal mb-5 tracking-wide">
                    {partnersTitle}
                </p>
                <div className="flex items-center justify-center flex-wrap gap-8 sm:gap-12 opacity-70 hover:opacity-100 transition-opacity">
                    {partners.map((partner, idx) => (
                        <a
                            key={idx}
                            href={partner.href}
                            className="flex items-center gap-2 text-white/80 hover:text-white text-sm font-semibold tracking-tight transition-colors"
                        >
                            <span className="w-4 h-4 rounded-full bg-white/20 inline-block"></span>
                            <span>{partner.name || "Logoipsum"}</span>
                        </a>
                    ))}
                </div>
            </div>
        </section>
    );
};

export default ResponsiveHeroBanner;
