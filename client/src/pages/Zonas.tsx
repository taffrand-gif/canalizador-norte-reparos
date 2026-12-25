// Página SEO: Zona de Intervenção - Canalizador em Trás-os-Montes
// Lista completa das 34 cidades servidas
import Header from '@/components/Header';
import Footer from '@/components/Footer';
import { useSite } from '@/contexts/SiteContext';
import { useEffect } from 'react';
import { MapPin, Clock, Phone } from 'lucide-react';
interface City {
 name: string;
 slug: string;
}
const districts = {
 braganca: {
 name: 'Distrito de Bragança',
 cities: [
 { name: 'Bragança', slug: 'braganca' },
 { name: 'Trás-os-Montes', slug: 'macedo-de-cavaleiros' },
 { name: 'Mirandela', slug: 'mirandela' },
 { name: 'Miranda do Douro', slug: 'miranda-douro' },
 { name: 'Mogadouro', slug: 'mogadouro' },
 { name: 'Vinhais', slug: 'vinhais' },
 { name: 'Torre de Moncorvo', slug: 'torre-moncorvo' },
 { name: 'Freixo de Espada à Cinta', slug: 'freixo-espada-cinta' },
 { name: 'Alfândega da Fé', slug: 'alfandega-da-fe' },
 { name: 'Vila Flor', slug: 'vila-flor' },
 { name: 'Carrazeda de Ansiães', slug: 'carrazeda-de-ansiaes' },
 { name: 'Vimioso', slug: 'vimioso' },
 ] as City[]},
 vilaReal: {
 name: 'Distrito de Vila Real',
 cities: [
 { name: 'Vila Real', slug: 'vila-real' },
 { name: 'Chaves', slug: 'chaves' },
 { name: 'Valpaços', slug: 'valpacos' },
 { name: 'Murça', slug: 'murca' },
 { name: 'Alijó', slug: 'alijo' },
 { name: 'Sabrosa', slug: 'sabrosa' },
 { name: 'Vila Pouca de Aguiar', slug: 'vila-pouca-de-aguiar' },
 { name: 'Ribeira de Pena', slug: 'ribeira-de-pena' },
 { name: 'Mondim de Basto', slug: 'mondim-de-basto' },
 { name: 'Peso da Régua', slug: 'peso-da-regua' },
 { name: 'Santa Marta de Penaguião', slug: 'santa-marta-de-penaguiao' },
 { name: 'Mesão Frio', slug: 'mesao-frio' },
 ] as City[]},
 viseuGuarda: {
 name: 'Distrito de Viseu / Guarda',
 cities: [
	 { name: 'Lamego', slug: 'lamego' },
	 { name: 'São João da Pesqueira', slug: 'sao-joao-da-pesqueira' },
 { name: 'Tabuaço', slug: 'tabuaco' },
 { name: 'Armamar', slug: 'armamar' },
 { name: 'Sernancelhe', slug: 'sernancelhe' },
 { name: 'Penedono', slug: 'penedono' },
 { name: 'Vila Nova de Foz Côa', slug: 'vila-nova-foz-coa' },
 ] as City[]}};
export default function Zonas() {
 const { config } = useSite();
 useEffect(() => {
 document.title = 'Zona de Intervenção - Canalizador em Trás-os-Montes | 34 Cidades Servidas';
 let metaDescription = document.querySelector('meta[name="description"]');
 if (!metaDescription) {
 metaDescription = document.createElement('meta');
 metaDescription.setAttribute('name', 'description');
 document.head.appendChild(metaDescription);
 }
 metaDescription.setAttribute(
 'content',
 'Canalizador profissional em 34 cidades de Trás-os-Montes. Orçamento por escrito em 48h. Bragança, Vila Real, Chaves, Mirandela e toda a região.'
 );
 let canonical = document.querySelector('link[rel="canonical"]');
 if (!canonical) {
 canonical = document.createElement('link');
 canonical.setAttribute('rel', 'canonical');
 document.head.appendChild(canonical);
 }
 canonical.setAttribute('href', 'https://canalizador-norte-reparos.pt/zonas');
 // Schema.org ServiceArea
 const schemaScript = document.createElement('script');
 schemaScript.type = 'application/ld+json';
 schemaScript.text = JSON.stringify({
 '@context': 'https://schema.org',
 '@type': 'Service',
 name: 'Canalizador Profissional em Trás-os-Montes',
 provider: {
 '@type': 'LocalBusiness',
 name: 'Norte Reparos',
 telephone: config.phone},
 areaServed: [
 ...districts.braganca.cities.map((city) => ({
 '@type': 'City',
 name: city.name,
 containedInPlace: {
 '@type': 'AdministrativeArea',
 name: 'Bragança'}})),
 ...districts.vilaReal.cities.map((city) => ({
 '@type': 'City',
 name: city.name,
 containedInPlace: {
 '@type': 'AdministrativeArea',
 name: 'Vila Real'}})),
 ...districts.viseuGuarda.cities.map((city) => ({
 '@type': 'City',
 name: city.name,
 containedInPlace: {
 '@type': 'AdministrativeArea',
 name: 'Viseu/Guarda'}})),
 ],
 serviceType: 'Canalizador',
 description:
 'Serviços de canalização profissional em 34 cidades de Trás-os-Montes.'});
 document.head.appendChild(schemaScript);
 return () => {
 if (schemaScript.parentNode) {
 document.head.removeChild(schemaScript);
 }
 };
 }, [config]);
 const CityCard = ({ city }: { city: City }) => (
 <a
 href={`/canalizador-${city.slug}`}
 className="block p-4 bg-white rounded-lg border border-gray-200 hover:border-[#1E5F8C] hover:shadow-md transition-all duration-200"
 >
 <div className="flex items-start justify-between">
 <div className="flex-1">
 <h3 className="font-semibold text-gray-900 mb-1">{city.name}</h3>
 <div className="flex items-center text-sm text-gray-600">
 <MapPin className="w-4 h-4 mr-1" />
 <span>Trás-os-Montes</span>
 </div>
 </div>
 <div className="text-[#0e7490] text-sm font-medium">Ver página →</div>
 </div>
 </a>
 );
 return (
 <>
 <Header />
 <main className="min-h-screen bg-gray-50">
 {/* Hero Section */}
 <section className="bg-gradient-to-br from-[#1E5F8C] to-[#1a7a8f] text-white py-16">
 <div className="container mx-auto px-4">
 <div className="max-w-4xl mx-auto text-center">
 <h1 className="text-4xl md:text-5xl font-bold mb-6">
 Zona de Intervenção — Canalizador em Trás-os-Montes
 </h1>
 <p className="text-xl text-blue-100 mb-8">
 Servimos 34 cidades em Trás-os-Montes. A disponibilidade é confirmada conforme a localização e a situação operacional.
 </p>
 <div className="flex flex-wrap justify-center gap-6 text-lg">
 <div className="flex items-center">
 <Clock className="w-6 h-6 mr-2" />
 <span>Orçamento por escrito em 48h</span>
 </div>
 <div className="flex items-center">
 <MapPin className="w-6 h-6 mr-2" />
 <span>Trás-os-Montes</span>
 </div>
 <div className="flex items-center">
 <Phone className="w-6 h-6 mr-2" />
 <span>{config.phone}</span>
 </div>
 </div>
 </div>
 </div>
 </section>
 {/* Districts Grid */}
 <section className="py-16">
 <div className="container mx-auto px-4">
 <div className="max-w-6xl mx-auto">
 {/* Distrito de Bragança */}
 <div className="mb-12">
 <h2 className="text-3xl font-bold text-gray-900 mb-6 flex items-center">
 <MapPin className="w-8 h-8 mr-3 text-[#0e7490]" />
 {districts.braganca.name}
 <span className="ml-3 text-lg font-normal text-gray-600">(12 cidades)</span>
 </h2>
 <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
 {districts.braganca.cities.map((city) => (
 <CityCard key={city.slug} city={city} />
 ))}
 </div>
 </div>
 {/* Distrito de Vila Real */}
 <div className="mb-12">
 <h2 className="text-3xl font-bold text-gray-900 mb-6 flex items-center">
 <MapPin className="w-8 h-8 mr-3 text-[#0e7490]" />
 {districts.vilaReal.name}
 <span className="ml-3 text-lg font-normal text-gray-600">(12 cidades)</span>
 </h2>
 <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
 {districts.vilaReal.cities.map((city) => (
 <CityCard key={city.slug} city={city} />
 ))}
 </div>
 </div>
 {/* Distrito de Viseu / Guarda */}
 <div className="mb-12">
 <h2 className="text-3xl font-bold text-gray-900 mb-6 flex items-center">
 <MapPin className="w-8 h-8 mr-3 text-[#0e7490]" />
 {districts.viseuGuarda.name}
 <span className="ml-3 text-lg font-normal text-gray-600">(10 cidades)</span>
 </h2>
 <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
 {districts.viseuGuarda.cities.map((city) => (
 <CityCard key={city.slug} city={city} />
 ))}
 </div>
 </div>
 </div>
 </div>
 </section>
 {/* CTA Section */}
 <section className="bg-white py-16 border-t border-gray-200">
 <div className="container mx-auto px-4">
 <div className="max-w-3xl mx-auto text-center">
 <h2 className="text-3xl font-bold text-gray-900 mb-4">Precisa de um Canalizador?</h2>
 <p className="text-lg text-gray-600 mb-8">
 Atendemos toda a região de Trás-os-Montes com rapidez e profissionalismo. Orçamento por escrito.
 compromisso.
 </p>
 <div className="flex flex-col sm:flex-row gap-4 justify-center">
 <a
 href={`tel:+351${config.phone.replace(/\s/g, '')}`}
 className="inline-flex items-center justify-center px-8 py-4 bg-[#0e7490] text-white font-semibold rounded-lg hover:bg-[#1a7a8f] transition-colors"
 >
 <Phone className="w-5 h-5 mr-2" />
 Ligar Agora: {config.phone}
 </a>
 <a
 href={`https://wa.me/${config.whatsapp}?text=${encodeURIComponent(config.whatsappMessage)}`}
 target="_blank"
 rel="noopener noreferrer"
 className="inline-flex items-center justify-center px-8 py-4 bg-green-700 text-white font-semibold rounded-lg hover:bg-green-700 transition-colors"
 >
 WhatsApp
 </a>
 </div>
 </div>
 </div>
 </section>
 </main>
 <Footer />
 </>
 );
}
