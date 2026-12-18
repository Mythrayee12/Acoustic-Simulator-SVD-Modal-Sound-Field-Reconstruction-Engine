import React from 'react';
import ResponsiveHeroBanner from './ui/responsive-hero-banner';

export const HeroDemo: React.FC = () => {
    return (
        <ResponsiveHeroBanner
            logoText="shadcnspace."
            titleLine1="Building bold brands"
            titleLine2Prefix="with "
            titleLine2Italic="thoughtful design"
            description="At shadcn space, we help small startups tackle the world's biggest challenges with tailored solutions, guiding you from strategy to success in a competitive market."
            primaryButtonText="Get Started"
            ctaButtonText="Let's Collaborate"
            ratingText="Trusted by 1000+ clients"
            partnersTitle="Loved by 1000+ big and small brands around the worlds"
            partners={[
                { name: "Logoipsum", href: "#" },
                { name: "Logoipsum", href: "#" },
                { name: "Logoipsum", href: "#" },
                { name: "Logoipsum", href: "#" },
                { name: "Logoipsum", href: "#" }
            ]}
        />
    );
};

export default HeroDemo;
