// SEO Head component - Manages all meta tags, Open Graph, Twitter Cards, and tracking
// Preserves all existing SEO work from the original sites
import { useEffect, useMemo } from 'react';
import { useSite } from '@/contexts/SiteContext';
import { useUserLocation } from '@/hooks/useUserLocation';
export default function SEOHead() {
 const { config } = useSite();
 const { city, loading, isLocalCity } = useUserLocation();
 
 // Criar um título dinâmico baseado na localização
 const dynamicTitle = useMemo(() => {
 // Sem cidade detectada: manter o título estático da página (geo neutro)
 if (loading || !isLocalCity) return config.title;
 const serviceType = config.serviceType; // "Canalizador" ou "Eletricista"
 return `${serviceType} em ${city} | Trás-os-Montes`;
 }, [config, city, loading, isLocalCity]);
 useEffect(() => {
 // Update document title with dynamic location
 document.title = dynamicTitle;
 // Helper function to update or create meta tag
 const updateMetaTag = (selector: string, attribute: string, value: string) => {
 let element = document.querySelector(selector);
 if (!element) {
 element = document.createElement('meta');
 if (selector.includes('property=')) {
 const prop = selector.match(/property="([^"]+)"/)?.[1];
 if (prop) element.setAttribute('property', prop);
 } else if (selector.includes('name=')) {
 const name = selector.match(/name="([^"]+)"/)?.[1];
 if (name) element.setAttribute('name', name);
 }
 document.head.appendChild(element);
 }
 element.setAttribute(attribute, value);
 };
 // Basic meta tags
 updateMetaTag('meta[name="description"]', 'content', config.description);
 updateMetaTag('meta[name="author"]', 'content', config.name);
 updateMetaTag('meta[name="robots"]', 'content', 'index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1');
 updateMetaTag('meta[name="googlebot"]', 'content', 'index, follow');
 // Open Graph tags
 updateMetaTag('meta[property="og:type"]', 'content', 'website');
 updateMetaTag('meta[property="og:locale"]', 'content', 'pt_PT');
 updateMetaTag('meta[property="og:site_name"]', 'content', config.name);
 updateMetaTag('meta[property="og:title"]', 'content', dynamicTitle);
 updateMetaTag('meta[property="og:description"]', 'content', config.description);
 updateMetaTag('meta[property="og:image"]', 'content', config.seo.ogImage);
 updateMetaTag('meta[property="og:url"]', 'content', `https://${config.domain}`);
 // Twitter Card
 updateMetaTag('meta[name="twitter:card"]', 'content', 'summary_large_image');
 updateMetaTag('meta[name="twitter:title"]', 'content', dynamicTitle);
 updateMetaTag('meta[name="twitter:description"]', 'content', config.description);
 updateMetaTag('meta[name="twitter:image"]', 'content', config.seo.ogImage);
 // Canonical URL
 let canonical = document.querySelector('link[rel="canonical"]') as HTMLLinkElement;
 if (!canonical) {
 canonical = document.createElement('link');
 canonical.rel = 'canonical';
 document.head.appendChild(canonical);
 }
 canonical.href = `https://${config.domain}`;
 }, [config, dynamicTitle]);
 return null; // This component doesn't render anything
}
// Extend Window interface for TypeScript
declare global {
 interface Window {
 dataLayer: any[];
 gtag: (...args: any[]) => void;
 }
}
