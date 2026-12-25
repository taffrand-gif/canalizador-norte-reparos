import React from 'react';
import BlogLayout from '@/components/blog/BlogLayout';
import { useSEO } from '@/hooks/useSEO';

// Lot P1 concurrents (GO Filipe 2026-12-25) : blog CNR, axe « deteção de fugas / infiltrações » (positionnement CNR).
// Équipement autorisé CNR (20-BUSINESS-FACTS equipment.plumbing_only) ; relatório escrito = CNR.
// Conformité 30-CONTENT : zéro délai chiffré, zéro avis, pluriel, pas de promesse assurance.
// Contenu 100 % littéral (pas de JSX dynamique) : requis par scripts/prerender-guias-cnr.mjs.

const URL_PAGE = 'https://canalizador-norte-reparos.pt/blog/infiltracao-parede-origem';

const InfiltracaoParedeOrigem: React.FC = () => {
  useSEO({
    title: 'Infiltração na Parede: Como Descobrir a Origem | Norte Reparos',
    description: 'Mancha de humidade ou bolor na parede? Veja como distinguir fuga de canalização, telhado ou chuva, os sinais de alarme e como se localiza a fuga sem partir tudo.',
    keywords: 'infiltração parede, mancha de humidade, bolor parede, fuga encastrada, deteção de fugas, origem da infiltração',
  });

  return (
    <BlogLayout
      title="Infiltração na Parede: Como Descobrir a Origem"
      description="Guia para perceber de onde vem a humidade numa parede e quando é preciso um diagnóstico técnico."
    >
      <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: JSON.stringify({
        '@context': 'https://schema.org',
        '@type': 'Article',
        headline: 'Infiltração na Parede: Como Descobrir a Origem',
        description: 'Mancha de humidade ou bolor na parede? Veja como distinguir fuga de canalização, telhado ou chuva e como se localiza a fuga sem partir tudo.',
        inLanguage: 'pt-PT',
        datePublished: '2026-12-25',
        dateModified: '2026-12-25',
        author: { '@type': 'Organization', name: 'Norte Reparos' },
        publisher: { '@type': 'Organization', name: 'Norte Reparos', logo: { '@type': 'ImageObject', url: 'https://canalizador-norte-reparos.pt/logo.png' } },
        mainEntityOfPage: URL_PAGE,
      }) }} />
      <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: JSON.stringify({
        '@context': 'https://schema.org',
        '@type': 'FAQPage',
        mainEntity: [{"@type": "Question", "name": "Infiltração na parede é sempre uma fuga de canalização?", "acceptedAnswer": {"@type": "Answer", "text": "Não. Uma infiltração pode vir da canalização, de um telhado ou cobertura, de juntas de vedação das casas de banho ou do exterior (chuva, humidade do solo). A origem muda completamente a intervenção, e por isso o primeiro passo é o diagnóstico."}}, {"@type": "Question", "name": "Como sei se a mancha é de canalização ou de chuva?", "acceptedAnswer": {"@type": "Answer", "text": "Um bom indicador: se a mancha cresce ou aumenta de humidade depois de usar o duche ou o lava-loiça, a origem provável é a canalização. Se aparece ou piora nos dias de chuva e se cala no verão, é mais provável que venha do telhado, terraço ou fachada. Não é uma regra absoluta: o diagnóstico no local confirma."}}, {"@type": "Question", "name": "É preciso partir a parede para encontrar a fuga?", "acceptedAnswer": {"@type": "Answer", "text": "O objetivo é exatamente o contrário: localizar a fuga antes de abrir. Usamos detetor de humidade, fluoresceína (corante fluorescente), luz UV quando é pertinente e câmara endoscópica. O acesso, quando necessário, é explicado no orçamento escrito antes da intervenção."}}, {"@type": "Question", "name": "Recebo um relatório da deteção?", "acceptedAnswer": {"@type": "Answer", "text": "Sim. A Norte Reparos entrega relatório escrito da deteção, que pode apresentar à sua seguradora."}}, {"@type": "Question", "name": "A Norte Reparos é um serviço de urgência?", "acceptedAnswer": {"@type": "Answer", "text": "A Norte Reparos é especialista em diagnosticar e reparar danos por água e fugas encastradas ou visíveis, com deteção não destrutiva. Para fugas urgentes, com água a correr, contacte-nos: a janela de chegada é confirmada por telefone e depende da situação operacional."}}],
      }) }} />

      <article className="max-w-4xl mx-auto">
        <div className="mb-8">
          <span className="inline-block px-3 py-1 bg-cyan-100 text-cyan-800 font-semibold rounded-full text-sm mb-4">Deteção de fugas</span>
          <p className="text-lg text-gray-700 leading-relaxed">
            Uma mancha que aparece e cresce, tinta a descascar, cheiro a mofo. A humidade nas paredes custa caro quando
            se ignora, e o maior erro é começar a picar a parede sem saber onde está a fuga. O caminho certo é
            diagnosticar primeiro. Este guia mostra os sinais de cada tipo de infiltração e como se localiza a origem.
          </p>
        </div>

        <section className="prose prose-lg max-w-none text-gray-800">
          <h2>1. Os sinais de que algo se passa</h2>
          <ul>
            <li>Mancha de humidade que se alarga com o tempo.</li>
            <li>Tinta a empolar ou a descascar, sobretudo na parte de baixo da parede.</li>
            <li>Bolor cinzento ou negro, sobretudo em cantos e atrás de móveis.</li>
            <li>Cheiro a mofo que persiste mesmo com ventilação.</li>
            <li>Rodapés inchados ou a soltar-se.</li>
            <li>Contador da água que continua a girar com as torneiras fechadas.</li>
          </ul>

          <h2>2. Três origens possíveis (e porque é que importa distinguir)</h2>
          <h3>Fuga de canalização</h3>
          <p>
            Tubos encastrados, ligações do duche, aquecedores, autoclismos ou o ramal de entrada. A mancha tende a
            estar perto de casas de banho e cozinhas, a crescer depois do uso da água e, por vezes, o contador gira
            sem ninguém usar água.
          </p>
          <h3>Telhado, terraço ou juntas</h3>
          <p>
            Infiltrações que pioram nos dias de chuva e aparecem no teto ou na parte de cima da parede. A causa pode
            ser telha deslocada, rufo deteriorado, terraço sem impermeabilização eficaz ou juntas abertas.
          </p>
          <h3>Humidade do solo e do exterior</h3>
          <p>
            Mais comum em rés-do-chão e paredes exteriores: manchas na base da parede, por vezes com eflorescências
            brancas (sais). Neste caso o problema está normalmente na impermeabilização exterior ou na drenagem.
          </p>

          <h2>3. Testes que pode fazer antes de chamar</h2>
          <ol>
            <li>Feche todas as torneiras e observe o contador: se gira, há uma fuga na canalização.</li>
            <li>Anote a data e o tamanho da mancha e compare passado alguns dias.</li>
            <li>Repare se a mancha cresce depois do duche ou da máquina de lavar.</li>
            <li>Veja se a mancha piora com a chuva.</li>
            <li>Verifique se o telhado ou a caleira têm telhas ou rufos soltos, só se for seguro subir.</li>
          </ol>

          <h2>4. Como localizamos a fuga sem abrir tudo</h2>
          <p>
            Na Norte Reparos, a deteção é não destrutiva sempre que possível. Com o <strong>detetor de humidade</strong>
            medimos a humidade ao longo da parede e desenhamos a mancha para perceber de onde vem. Com a
            <strong> fluoresceína (corante fluorescente)</strong> e a <strong>luz UV</strong>, quando é pertinente,
            seguimos o rasto da água entre o autoclismo, o ralo e a tubagem. A <strong>câmara endoscópica</strong>
            permite ver o interior da tubagem sem grandes aberturas. O objetivo é chegar a uma conclusão fundamentada
            antes de qualquer obra.
          </p>
          <p>
            No fim, entregamos relatório escrito da deteção, que pode apresentar à sua seguradora.
          </p>

          <h2>5. Não ignore, mas também não improvise</h2>
          <p>
            Pintar por cima ou aplicar impermeabilizante na parede sem diagnosticar só esconde o problema: a água
            continua a caminho e o dano aumenta. Se a humidade estiver perto de tomadas ou aparelhos elétricos,
            desligue a eletricidade desse circuito e não mexa.
          </p>

          <h2>Perguntas frequentes</h2>
            <div className="mb-6">
              <h3>Infiltração na parede é sempre uma fuga de canalização?</h3>
              <p>Não. Uma infiltração pode vir da canalização, de um telhado ou cobertura, de juntas de vedação das casas de banho ou do exterior (chuva, humidade do solo). A origem muda completamente a intervenção, e por isso o primeiro passo é o diagnóstico.</p>
            </div>
            <div className="mb-6">
              <h3>Como sei se a mancha é de canalização ou de chuva?</h3>
              <p>Um bom indicador: se a mancha cresce ou aumenta de humidade depois de usar o duche ou o lava-loiça, a origem provável é a canalização. Se aparece ou piora nos dias de chuva e se cala no verão, é mais provável que venha do telhado, terraço ou fachada. Não é uma regra absoluta: o diagnóstico no local confirma.</p>
            </div>
            <div className="mb-6">
              <h3>É preciso partir a parede para encontrar a fuga?</h3>
              <p>O objetivo é exatamente o contrário: localizar a fuga antes de abrir. Usamos detetor de humidade, fluoresceína (corante fluorescente), luz UV quando é pertinente e câmara endoscópica. O acesso, quando necessário, é explicado no orçamento escrito antes da intervenção.</p>
            </div>
            <div className="mb-6">
              <h3>Recebo um relatório da deteção?</h3>
              <p>Sim. A Norte Reparos entrega relatório escrito da deteção, que pode apresentar à sua seguradora.</p>
            </div>
            <div className="mb-6">
              <h3>A Norte Reparos é um serviço de urgência?</h3>
              <p>A Norte Reparos é especialista em diagnosticar e reparar danos por água e fugas encastradas ou visíveis, com deteção não destrutiva. Para fugas urgentes, com água a correr, contacte-nos: a janela de chegada é confirmada por telefone e depende da situação operacional.</p>
            </div>
        </section>

        <div className="bg-gradient-to-r from-cyan-600 to-blue-600 text-white rounded-xl p-6 mt-10">
          <h3 className="text-2xl font-bold mb-3">Infiltração na parede? Diagnostiquemos a origem.</h3>
          <p className="mb-4">Deteção não destrutiva, orçamento por escrito antes de qualquer intervenção e relatório escrito da deteção.</p>
          <div className="flex flex-col sm:flex-row gap-4">
            <a href="tel:+351928484451" className="flex-1 bg-white text-cyan-600 px-6 py-4 rounded-lg font-bold text-center hover:bg-gray-100 transition-colors">📞 928 484 451</a>
            <a href="https://wa.me/351928484451?text=Ol%C3%A1%2C%20tenho%20uma%20infiltra%C3%A7%C3%A3o%20na%20parede" className="flex-1 bg-green-500 text-white px-6 py-4 rounded-lg font-bold text-center hover:bg-green-600 transition-colors">💬 WhatsApp com fotos</a>
          </div>
        </div>

        <div className="bg-gray-50 p-6 rounded-xl mt-6">
          <h3 className="text-xl font-bold text-gray-900 mb-4">Artigos relacionados</h3>
          <ul className="space-y-2">
            <li><a href="/blog/fuga-agua-como-detetar-reparar" className="text-cyan-600 hover:text-cyan-700 font-medium">→ Fuga de Água: Como Detetar e Reparar</a></li>
            <li><a href="/blog/sinais-fugas-agua-escondidas" className="text-cyan-600 hover:text-cyan-700 font-medium">→ Sinais de Fugas de Água Escondidas</a></li>
            <li><a href="/blog/evitar-fugas-agua-prevencao" className="text-cyan-600 hover:text-cyan-700 font-medium">→ Evitar Fugas de Água: Prevenção</a></li>
          </ul>
        </div>
      </article>
    </BlogLayout>
  );
};

export default InfiltracaoParedeOrigem;
