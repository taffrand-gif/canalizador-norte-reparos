import React from 'react';
import BlogLayout from '@/components/blog/BlogLayout';
import { useSEO } from '@/hooks/useSEO';
import FAQSection from '@/components/FAQSection';
import faqCatalog from '../../../../data/cnr-faqpage-20261225.json';

// Lot P1 concurrents (GO Filipe 2026-12-25) : blog CNR, requête « esgoto entupido ».
// Angle distinct des pages existantes (guia-prevencao-esgotos = prévention, guia-desentupir-canos = geste).
// Conformité 30-CONTENT : prix = 20-BUSINESS-FACTS pricing, zéro délai chiffré, zéro avis, pluriel.

const URL_PAGE = 'https://canalizador-norte-reparos.pt/blog/esgoto-entupido-sinais';

const EsgotoEntupidoSinais: React.FC = () => {
  useSEO({
    title: 'Esgoto Entupido: Sinais, Riscos e O Que Fazer | Norte Reparos',
    description: 'Água a voltar pelos ralos, ralos a borbulhar, mau cheiro? Veja os sinais de esgoto entupido, o que fazer já em casa e quando chamar um canalizador.',
    keywords: 'esgoto entupido, ralos a borbulhar, água a voltar pelo ralo, mau cheiro esgoto, desentupir esgoto',
  });

  return (
    <BlogLayout
      title="Esgoto Entupido: Sinais, Riscos e O Que Fazer"
      description="Guia para reconhecer um esgoto entupido, agir em segurança e decidir quando intervir."
    >
      <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: JSON.stringify({
        '@context': 'https://schema.org',
        '@type': 'Article',
        headline: 'Esgoto Entupido: Sinais, Riscos e O Que Fazer',
        description: 'Água a voltar pelos ralos, ralos a borbulhar, mau cheiro? Veja os sinais de esgoto entupido e o que fazer em casa.',
        inLanguage: 'pt-PT',
        datePublished: '2026-12-25',
        dateModified: '2026-12-25',
        author: { '@type': 'Organization', name: 'Norte Reparos' },
        publisher: { '@type': 'Organization', name: 'Norte Reparos', logo: { '@type': 'ImageObject', url: 'https://canalizador-norte-reparos.pt/logo.png' } },
        mainEntityOfPage: URL_PAGE,
      }) }} />

      <article className="max-w-4xl mx-auto">
        <div className="mb-8">
          <span className="inline-block px-3 py-1 bg-cyan-100 text-cyan-800 font-semibold rounded-full text-sm mb-4">Sinais de alarme</span>
          <p className="text-lg text-gray-700 leading-relaxed">
            O esgoto não entope de um dia para o outro. Começa com um escoamento mais lento, depois os ralos
            borbulham, e só quando a água volta é que muitos percebem que o problema é no esgoto e não no ralo. Este
            guia mostra os sinais por ordem de gravidade, o que fazer já em casa e quando é altura de intervir.
          </p>
        </div>

        <section className="prose prose-lg max-w-none text-gray-800">
          <h2>1. Os sinais, do menos grave ao mais grave</h2>
          <ol>
            <li><strong>Escoamento lento em vários pontos</strong>: o duche, o lava-loiça e o autoclismo ficam mais lentos ao mesmo tempo.</li>
            <li><strong>Ralos a borbulhar</strong> quando a máquina de lavar despeja ou quando se descarrega o autoclismo.</li>
            <li><strong>Mau cheiro generalizado</strong>, sobretudo na casa de banho, que não desaparece com ventilação.</li>
            <li><strong>Água a voltar pelo ralo mais baixo</strong> (duche ou ralo do chão).</li>
            <li><strong>Água suja a subir pela sanita</strong>, o sinal mais grave: o esgoto não tem para onde ir.</li>
          </ol>

          <h2>2. Porque é que o esgoto entope</h2>
          <ul>
            <li>Gordura de cozinha que solidifica nas paredes do tubo.</li>
            <li>Papel, toalhetes e outros objetos sólidos.</li>
            <li>Cabelos acumulados no ralo do duche que depois passam para a tubagem.</li>
            <li>Incrustações e tubagem antiga com pouco declive.</li>
            <li>Raízes que penetram nas juntas da tubagem, mais comuns em ramais no exterior.</li>
          </ul>

          <h2>3. Riscos de deixar andar</h2>
          <p>
            Um esgoto entupido não é só um incómodo. A água que volta traz sujidade para o chão e paredes, pode
            infiltrar-se nos pavimentos e alimentar o mau cheiro. Os gases do esgoto também não devem passar para o
            interior da casa, porque os selos de água dos sifões deixam de funcionar quando o escoamento trava. E quanto
            mais tempo o entupimento ficar, mais a gordura e os resíduos se compactam.
          </p>

          <h2>4. O que fazer já em casa</h2>
          <ul>
            <li>Pare de usar sanitas, duches e máquinas até à desobstrução.</li>
            <li>Não use produtos químicos nem misture produtos.</li>
            <li>Se a água estiver a subir, feche a torneira de segurança da casa.</li>
            <li>Tire fotos e envie por WhatsApp com a morada: ajudam a preparar a intervenção.</li>
          </ul>

          <h2>5. Como intervimos</h2>
          <p>
            Confirmamos por telefone a janela de chegada e a tarifa aplicável. No local, verificamos os pontos de
            escoamento para localizar o entupimento e fazemos o orçamento por escrito antes de qualquer intervenção.
            A desobstrução é feita com o método adequado ao diagnóstico. Quando o entupimento se repete, inspecionamos
            a tubagem com câmara endoscópica para perceber a causa e evitar que volte.
          </p>

          <FAQSection faqs={faqCatalog['blog/esgoto-entupido-sinais'].faqs} title="Perguntas frequentes" showCta={false} />
        </section>

        <div className="bg-gradient-to-r from-cyan-600 to-blue-600 text-white rounded-xl p-6 mt-10">
          <h3 className="text-2xl font-bold mb-3">Esgoto entupido? Não espere que a água volte.</h3>
          <p className="mb-4">Atendimento telefónico 24h/24, 7 dias por semana. Orçamento por escrito antes de qualquer intervenção.</p>
          <div className="flex flex-col sm:flex-row gap-4">
            <a href="tel:+351928484451" className="flex-1 bg-white text-cyan-600 px-6 py-4 rounded-lg font-bold text-center hover:bg-gray-100 transition-colors">📞 928 484 451</a>
            <a href="https://wa.me/351928484451?text=Ol%C3%A1%2C%20o%20esgoto%20est%C3%A1%20entupido" className="flex-1 bg-green-500 text-white px-6 py-4 rounded-lg font-bold text-center hover:bg-green-600 transition-colors">💬 WhatsApp com fotos</a>
          </div>
        </div>

        <div className="bg-gray-50 p-6 rounded-xl mt-6">
          <h3 className="text-xl font-bold text-gray-900 mb-4">Artigos relacionados</h3>
          <ul className="space-y-2">
            <li><a href="/blog/guia-prevencao-esgotos" className="text-cyan-600 hover:text-cyan-700 font-medium">→ Guia de Prevenção de Esgotos</a></li>
            <li><a href="/blog/guia-desentupir-canos" className="text-cyan-600 hover:text-cyan-700 font-medium">→ Guia para Desentupir Canos</a></li>
            <li><a href="/desentupimentos" className="text-cyan-600 hover:text-cyan-700 font-medium">→ Serviço de Desentupimentos</a></li>
          </ul>
        </div>
      </article>
    </BlogLayout>
  );
};

export default EsgotoEntupidoSinais;
