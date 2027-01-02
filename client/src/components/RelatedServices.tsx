import React from 'react';
import { SERVICES_NORTE_REPAROS } from '@/../../shared/cityServiceMatrix';
// memo removed from 'react';
import { ACTIVE_CONFIG } from '@/../../shared/serviceConfig';
import { SERVICE_CITY_HREF } from '@/data/prerenderedLinks';
function RelatedServices({ currentService, city, citySlug }: { currentService: string; city: string; citySlug: string }) {
 const services = SERVICES_NORTE_REPAROS.filter(s => s.slug !== currentService);
 const accentColor = '#0e7490';
 return (
 <section className="bg-gray-50 py-12 px-4">
 <div className="max-w-6xl mx-auto">
 <h2 className="text-3xl font-bold mb-8 text-gray-900 text-center">
 Outros Serviços em {city}
 </h2>
 <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-6">
 {services.map(service => {
 const href = SERVICE_CITY_HREF[service.slug]?.[citySlug];
 const cls = "bg-white p-6 rounded-lg hover:shadow-lg transition-all border-2 border-transparent hover:border-current";
 const card = (
 <>
 <div className="text-4xl mb-4">{service.icon}</div>
 <h3 className="font-bold text-lg mb-2 text-gray-900">{service.name}</h3>
 <p className="text-gray-600 text-sm mb-4">{service.description}</p>
 <span className="font-semibold" style={{ color: accentColor }}>
 Desde {service.basePrice}€ →
 </span>
 </>
 );
 // Seuls les href 200 de la map générée (scripts/gen-prerendered-links-cnr.py).
 return href
 ? <a key={service.slug} href={href} className={cls} style={{ '--hover-color': accentColor } as React.CSSProperties}>{card}</a>
 : <div key={service.slug} className={cls} style={{ '--hover-color': accentColor } as React.CSSProperties}>{card}</div>;
 })}
 </div>
 </div>
 </section>
 );
}
export default React.memo(RelatedServices);
