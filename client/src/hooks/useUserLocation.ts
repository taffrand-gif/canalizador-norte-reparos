import { useState, useEffect } from 'react';
interface LocationData {
 city: string;
 region: string;
 country: string;
}
const TRAS_OS_MONTES_CITIES = [
 'Bragança',
 'Mirandela',
 'Miranda do Douro',
 'Vinhais',
 'Mogadouro',
 'Alfândega da Fé',
 'Carrazeda de Ansiães',
 'Freixo de Espada à Cinta',
 'Torre de Moncorvo',
 'Vila Flor',
 'Vimioso'
];
export function useUserLocation() {
 const [location, setLocation] = useState<LocationData | null>({
 city: 'Trás-os-Montes',
 region: 'Trás-os-Montes',
 country: 'Portugal'
 });
 const [loading, setLoading] = useState(false);
 useEffect(() => {
 // ipapi.co disabled — causes 429 errors and not needed for local site
 // No city by default (geo neutre) — Trás-os-Montes is the service area
 }, []);
 // Vérifier si la ville détectée est dans Trás-os-Montes
 const isLocalCity = location ? TRAS_OS_MONTES_CITIES.includes(location.city) : false;
 
 // Retourner la ville locale ou la zone de service par défaut
 const displayCity = isLocalCity && location ? location.city : 'Trás-os-Montes';
 return {
 city: displayCity,
 region: location?.region || 'Trás-os-Montes',
 country: location?.country || 'Portugal',
 loading,
 isLocalCity
 };
}
