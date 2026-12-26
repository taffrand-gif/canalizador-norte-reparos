import { useEffect } from 'react';
import Header from '@/components/Header';
import Footer from '@/components/Footer';
import EmotionalHero from '@/components/EmotionalHero';
import PainPointSection from '@/components/PainPointSection';
import SolutionTimeline from '@/components/SolutionTimeline';
import GuaranteeBox from '@/components/GuaranteeBox';
import FAQSection from '@/components/FAQSection';
import faqCatalog from '../../../data/cnr-faqpage-20261225.json';
import { ACTIVE_CONFIG } from '@/../../shared/serviceConfig';
export default function EsquentadorAvariado() {
 useEffect(() => {
document.title = "Esquentador Avariado? Água Quente | Norte Reparos"
 let meta = document.querySelector('meta[name="description"]');
 if (!meta) {
 meta = document.createElement('meta');
 meta.setAttribute('name', 'description');
 document.head.appendChild(meta);
 }
 meta.setAttribute('content', 'Esquentador avariado? Sem água quente? Arranjamos ou substituímos em algumas horas. Atendimento 24h/24. Ligue +351 928 484 451.');
 }, []);
 return (
 <>
 <Header />
 <EmotionalHero
 painPoint="ESQUENTADOR AVARIADO"
 headline="Sem Água Quente? Chamenos Agora"
 subheadline="Sabemos o desconforto que sente. Banhos frios no inverno, louça por lavar, família a reclamar. Devolvemos o conforto hoje."
 urgencyText="Disponível 24h/24, 7 dias por semana"
 phone={ACTIVE_CONFIG.phone}
 whatsapp={ACTIVE_CONFIG.whatsappNumber}
 whatsappMessage="Olá! O meu esquentador avariou. Preciso de arranjo urgente!"
 ctaPrimary="REPARAR AGORA"
 ctaSecondary="WhatsApp Urgente"
 responseTime="A confirmar"
 />
 <PainPointSection
 title="Sabemos o Desconforto Que Está a Passar"
 subtitle="Viver sem água quente não é apenas inconveniente. É desconforto diário e stress familiar."
 empathyStatement="Já reparámos milhares de esquentadores em Trás-os-Montes. Sabemos que precisa de água quente HOJE. Chegamos ao local. Atendimento 24h/24, 7 dias por semana; arranjamos em algumas horas."
 painPoints={[
 {
 icon: 'alert',
 title: 'Banhos Frios no Inverno',
 description: 'Acordar cedo, frio lá fora, entrar no duche e... água gelada. Tortura diária. Filhos recusam-se a tomar banho.',
 consequence: 'Desconforto extremo. Risco de constipações. Família infeliz.'
 },
 {
 icon: 'time',
 title: 'Rotina Familiar Destruída',
 description: 'Não consegue lavar louça, roupa acumula-se, casa de banho por limpar. Tudo depende de água quente.',
 consequence: 'Casa desorganizada. Stress aumenta a cada dia.'
 },
 {
 icon: 'money',
 title: 'Medo do Preço',
 description: 'Não sabe se é arranjo simples ou precisa esquentador novo. Medo de gastar €500-1000. Adia a chamada.',
 consequence: 'Problema piora. Arranjo fica mais cara. Desconforto continua.'
 },
 {
 icon: 'trending',
 title: 'Risco de Fuga de Gás',
 description: 'Esquentador faz barulhos estranhos, cheiro a gás, não acende bem. Preocupação com segurança da família.',
 consequence: 'Perigo real de fuga de gás ou intoxicação. Não pode ignorar.'
 }
 ]}
 />
 <SolutionTimeline
 title="Como Devolvemos Água Quente em algumas horas"
 subtitle="Diagnóstico rápido, arranjo eficaz, água quente garantida."
 totalTime="2-4 horas"
 steps={[
 {
 time: 'A confirmar',
 title: 'Liga e Descreve',
 description: 'Atendemos, fazemos perguntas sobre os sintomas. Já sabemos o que pode ser. Preparamos peças.',
 icon: 'phone'
 },
 {
 time: 'A confirmar',
 title: 'Chegamos Preparados',
 description: 'Técnico especializado em esquentadores chega com ferramentas e peças comuns. Pronto para arranjar.',
 icon: 'map'
 },
 {
 time: 'A confirmar',
 title: 'Diagnóstico e Arranjo',
 description: 'Inspecionamos, identificamos o problema, arranjamos ou substituímos peças. Testamos tudo.',
 icon: 'wrench'
 },
 {
 time: 'A confirmar',
 title: 'Água Quente Garantida',
 description: 'Esquentador funciona perfeitamente. Testamos temperatura, pressão, segurança. Explicamos tudo.',
 icon: 'check'
 }
 ]}
 />
 <GuaranteeBox
 title="Garantias de Conforto"
 subtitle="Arranjamos com. Água quente garantida ou ."
 phone={ACTIVE_CONFIG.phone}
 guarantees={[
 {
 icon: 'shield',
 title: 'Garantia do Fabricante',
 description: 'Nos equipamentos e peças aplica-se a garantia do fabricante.'
 },
 {
 icon: 'check',
 title: 'estimativa indicativa',
 description: 'Diagnóstico e orçamento por escrito antes da intervençãoos. Só paga se aprovar e arranjarmos.'
 },
 {
 icon: 'clock',
 title: 'Arranjo no Dia',
 description: 'Na maioria dos casos arranjamos no mesmo dia. Água quente em 2-4 horas.'
 },
 {
 icon: 'award',
 title: 'nossa equipa técnica',
 description: 'Especialistas em esquentadores de todas as marcas. Certificação de gás.'
 }
 ]}
 />
 {/* Price Transparency */}
 <section className="py-16 px-4 bg-white">
 <div className="max-w-5xl mx-auto">
 <h2 className="text-3xl md:text-5xl font-black text-center mb-4 text-gray-900">
 Preços Transparentes
 </h2>
 <p className="text-xl text-gray-700 text-center mb-12 max-w-3xl mx-auto">
 Sem surpresas. Preço fixo antes de começar. Só paga se aprovar.
 </p>
 <div className="grid md:grid-cols-3 gap-6">
 <div className="bg-blue-50 p-8 rounded-xl border-2 border-blue-200 text-center">
 <h3 className="text-2xl font-bold text-gray-900 mb-2">Arranjo Simples</h3>
 <div className="text-4xl font-black text-blue-600 mb-4">sob orçamento</div>
 <ul className="text-left text-gray-700 space-y-2">
 <li>✓ Substituição pilhas</li>
 <li>✓ Limpeza queimador</li>
 <li>✓ Ajustes simples</li>
 <li>✓ Garantia do fabricante nos equipamentos e peças</li>
 </ul>
 </div>
 <div className="bg-green-50 p-8 rounded-xl border-2 border-green-400 text-center relative">
 <div className="absolute -top-4 left-1/2 transform -translate-x-1/2 bg-green-600 text-white px-4 py-1 rounded-full text-sm font-bold">
 MAIS COMUM
 </div>
 <h3 className="text-2xl font-bold text-gray-900 mb-2">Substituição Peças</h3>
 <div className="text-4xl font-black text-green-600 mb-4">sob orçamento</div>
 <ul className="text-left text-gray-700 space-y-2">
 <li>✓ Membrana</li>
 <li>✓ Termostato</li>
 <li>✓ Válvulas</li>
 <li>✓ A garantia dos equipamentos e peças é a do fabricante.</li>
 </ul>
 </div>
 <div className="bg-orange-50 p-8 rounded-xl border-2 border-orange-200 text-center">
 <h3 className="text-2xl font-bold text-gray-900 mb-2">Esquentador Novo</h3>
 <div className="text-4xl font-black text-orange-600 mb-4">sob orçamento</div>
 <ul className="text-left text-gray-700 space-y-2">
 <li>✓ Esquentador novo</li>
 <li>✓ Instalação completa</li>
 <li>✓ Remoção do antigo</li>
 <li>✓ A garantia dos equipamentos e peças é a do fabricante.</li>
 </ul>
 </div>
 </div>
 <p className="text-center text-gray-600 mt-8">
 * Preços incluem deslocação, mão de obra e IVA. Peças à parte quando necessário.
 </p>
 </div>
 </section>
 {/* FAQ Section */}
 <FAQSection faqs={faqCatalog['esquentador-avariado'].faqs} title="Perguntas frequentes" showCta={false} />
 {/* Final CTA */}
 <section className="py-16 px-4 bg-gradient-to-r from-blue-600 to-blue-700 text-white">
 <div className="max-w-4xl mx-auto text-center">
 <h2 className="text-3xl md:text-5xl font-black mb-4">
 Recupere o Conforto Hoje
 </h2>
 <p className="text-xl md:text-2xl mb-8 font-semibold">
 Técnico especializado disponível. Água quente em algumas horas..
 </p>
 <div className="flex flex-col sm:flex-row gap-4 justify-center mb-6">
 <a
 href={`tel:${ACTIVE_CONFIG.phone}`}
 className="inline-flex items-center justify-center text-2xl px-12 py-6 font-black text-blue-600 bg-white hover:bg-gray-100 rounded-xl shadow-xl transition-all active:scale-95"
 >
 📞 {ACTIVE_CONFIG.phone}
 </a>
 <a
 href={`https://wa.me/${ACTIVE_CONFIG.whatsappNumber}?text=${encodeURIComponent('Olá! O meu esquentador avariou. Preciso de arranjo urgente!')}`}
 target="_blank"
 rel="noopener noreferrer"
 className="inline-flex items-center justify-center text-2xl px-12 py-6 font-black text-white bg-green-600 hover:bg-green-700 rounded-xl shadow-xl transition-all active:scale-95"
 >
 💬 WhatsApp Urgente
 </a>
 </div>
 <p className="text-lg opacity-90">
 ✓ estimativa indicativa • ✓ Arranjo no Dia • ✓ Garantia do fabricante nos equipamentos e peças
 </p>
 </div>
 </section>
 <Footer />
 </>
);
}
