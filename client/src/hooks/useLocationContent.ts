import { useMemo } from 'react';
import { useLocation } from '@/contexts/LocationContext';
import { CITIES } from '@/../../shared/serviceConfig';
interface LocationContentConfig {
 city: string;
 distance: number;
 arrivalTime: string;
 priceAdjustment: number;
 region: string;
}
// Get region name
function getRegion(cityName: string): string {
 const city = CITIES.find(c => c.name === cityName);
 if (!city) return 'Trás-os-Montes';
 // If it's a village, return parent city
 if (city.parentCity) {
 return city.parentCity;
 }
 return city.district;
}
export function useLocationContent(): LocationContentConfig {
 const { getCurrentCity } = useLocation();
 return useMemo(() => {
 const city = getCurrentCity();
 // Single travel fee everywhere: no distance, no price adjustment (20-BUSINESS-FACTS).
 const distance = 0;
 const arrivalTime = 'A confirmar';
 const priceAdjustment = 0;
 const region = getRegion(city);
 return {
 city,
 distance,
 arrivalTime,
 priceAdjustment,
 region};
 }, [getCurrentCity]);
}
// Hook for personalized WhatsApp message
export function usePersonalizedWhatsAppMessage(baseMessage: string): string {
 const { city } = useLocationContent();
 return useMemo(() => {
 return `Olá! Estou em ${city}. ${baseMessage}`;
 }, [city, baseMessage]);
}
// Hook for filtering testimonials by location
export function useLocalTestimonials<T extends { location: string }>(
 testimonials: T[]
): T[] {
 const { city, region } = useLocationContent();
 return useMemo(() => {
 // First, try to find testimonials from the same city
 const sameCity = testimonials.filter(t => t.location === city);
 if (sameCity.length >= 3) {
 return sameCity.slice(0, 3);
 }
 // Then, try to find testimonials from the same region
 const sameRegion = testimonials.filter(t =>
 t.location.includes(region) || region.includes(t.location)
 );
 if (sameRegion.length >= 3) {
 return sameRegion.slice(0, 3);
 }
 // Fallback: return first 3 testimonials
 return testimonials.slice(0, 3);
 }, [testimonials, city, region]);
}
