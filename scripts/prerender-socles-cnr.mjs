#!/usr/bin/env node
/**
 * CNR — génération des 11 pages socles (Lot 0 homepage + Lot A).
 *
 * Source éditoriale unique : ce fichier. Il rend du HTML statique dans
 * client/public, avec JSON-LD sérialisé côté build. Aucune page supprimée.
 *
 * Doctrine : NORTE-GOVERNANCE.md §9 ; faits : _governance (business facts JSON).
 */
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const PUBLIC = path.join(ROOT, 'client', 'public');
const DOMAIN = 'https://canalizador-norte-reparos.pt';
const PHONE_DISPLAY = '+351 928 484 451';
const PHONE = '+351928484451';
const WHATSAPP = '351928484451';
const EMAIL = 'contacto@canalizador-norte-reparos.pt';
const OG_IMAGE = `${DOMAIN}/og-image.png`;
const TRACKING_SEED = path.join(PUBLIC, 'politica-cookies.html');

const esc = (value) => String(value).replace(/[&<>"']/g, (c) => ({
  '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'
}[c]));

const p = (text) => `<p>${text}</p>`;
const ul = (items) => `<ul>${items.map((item) => `<li>${item}</li>`).join('')}</ul>`;
const ol = (items) => `<ol>${items.map((item) => `<li>${item}</li>`).join('')}</ol>`;
const section = (title, body) => `<section class="card"><h2>${title}</h2>${body}</section>`;

const priceTable = `
<table>
  <caption>Preços de mão de obra e deslocação</caption>
  <thead><tr><th>Período</th><th>Mão de obra</th><th>Deslocação</th></tr></thead>
  <tbody>
    <tr><td>Dias úteis, 09:00–18:00</td><td>70 €/hora</td><td>30 €</td></tr>
    <tr><td>Noite, fins de semana e feriados</td><td>100 €/hora</td><td>50 €</td></tr>
  </tbody>
</table>`;

const priceSection = (title = 'Quanto custa?') => section(title, `
  <p>A tabela abaixo é a referência de mão de obra e deslocação. O orçamento por escrito é confirmado antes de qualquer intervenção.</p>
  ${priceTable}
  <p><strong>Valores TTC, IVA incluído.</strong> A hora começada é devida. A deslocação é devida quando é realizada.</p>
`);

const ZONES = [
  'Macedo de Cavaleiros', 'Bragança', 'Mirandela', 'Vila Real', 'Chaves',
  'Lamego', 'Peso da Régua', 'Alijó', 'Mêda', 'Pinhel', 'Vinhais',
  'Miranda do Douro', 'Mogadouro', 'Torre de Moncorvo', 'Valpaços'
];

const zonesSection = (intro) => section('Que zonas cobre?', `
  <p>${intro}</p>
  <p>A área de trabalho é Trás-os-Montes. A disponibilidade é confirmada conforme a localização e a situação operacional.</p>
  <p>Localidades de referência para pedidos:</p>
  ${ul(ZONES)}
  <p>A lista é de referência e não constitui uma promessa de cobertura imediata. Indique sempre a freguesia e o código postal.</p>
`);

const stepsSection = (steps, after = '') => section('Como funciona?', `
  ${ol(steps)}
  <p>A janela de chegada é confirmada por telefone e depende da situação operacional. Não é anunciado um prazo de chegada.</p>
  ${after}
`);

const faqSection = (faqs) => `<section class="card faq"><h2>Perguntas frequentes</h2>${faqs.map((f) => `<h3>${f.q}</h3>${p(f.a)}`).join('')}</section>`;

// Carte de maillage générée depuis le sitemap (~/agents/maillage/gen_hub.py -> data/hub-maillage.json).
const HUB = JSON.parse(fs.readFileSync(path.join(ROOT, 'data', 'hub-maillage.json'), 'utf8'));
const hubLinks = (links) => `<ul class="links">${links.map((l) => `<li><a href="${esc(l.href)}">${esc(l.text)}</a></li>`).join('')}</ul>`;
const hubSections = () => [
  section('Concelhos e serviços por distrito', HUB.districts.map((d) => `<h3>Distrito de ${esc(d.name)}</h3>${d.concelhos.map((c) => `<h4>${esc(c.name)}</h4>${hubLinks(c.links)}`).join('')}`).join('')),
  ...HUB.groups.map((g) => section(esc(g.title), hubLinks(g.links)))
];
const relatedSection = (links) => section('Onde continuar?', `<ul class="links">${links.map(([href, label]) => `<li><a href="${href}">${label}</a></li>`).join('')}</ul>`);

const HOME_MAILLAGE = JSON.parse(fs.readFileSync(path.join(ROOT, 'data', 'maillage-home.json'), 'utf8'));
const homeMaillageSection = () => `<section style="margin:1rem 0;padding:1.5rem 1rem;border-top:1px solid #ffffff33"><h2 style="margin:0 0 1rem;color:#fff;font-size:1.2rem">Explore a Norte Reparos</h2><div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:1rem">${HOME_MAILLAGE.groups.map((group) => `<nav aria-label="${esc(group.title)}"><h3 style="margin:0 0 .5rem;color:#fff;font-size:1rem">${esc(group.title)}</h3><ul style="list-style:none;padding:0;margin:0">${group.links.map((link) => `<li style="margin:.35rem 0"><a class="maillage-link" href="${esc(link.href)}">${esc(link.text)}</a></li>`).join('')}</ul></nav>`).join('')}</div></section>`;

const commonRelated = [
  ['/instalacao-esquentadores', 'Instalação de esquentadores'],
  ['/deteccao-fugas', 'Deteção de fugas de água'],
  ['/manutencao-canalizacao', 'Manutenção de canalização'],
  ['/contactos', 'Contactos e pedido de orçamento']
];

const pages = [
  {
    slug: 'home',
    file: 'home.html',
    path: '/',
    title: 'Deteção de fugas e danos por água em Trás-os-Montes | Norte Reparos',
    description: 'Deteção de fugas não destrutiva, infiltrações e danos por água em Trás-os-Montes. ROLeak, fluoresceína, câmara endoscópica e câmara térmica. Orçamento por escrito.',
    eyebrow: 'Canalizador especializado em deteção de fugas',
    h1: 'Deteção de fugas e danos por água em Trás-os-Montes',
    answer: 'Somos uma equipa de canalização especializada em encontrar a origem de fugas de água, infiltrações e humidade. Usamos ROLeak, fluoresceína, câmara endoscópica e câmara térmica, conforme o caso, para localizar o problema antes de abrir paredes ou pavimentos. O orçamento é confirmado por escrito antes de qualquer intervenção.',
    serviceName: 'Deteção de fugas de água e diagnóstico de danos por água',
    serviceType: 'Deteção de fugas não destrutiva',
    sections: [
      section('Em que situações podemos ajudar?', `
        <p>Trabalhamos sobretudo quando há água onde não devia haver e ninguém sabe de onde vem.</p>
        <div class="service-grid">
          <a class="service-card" href="/deteccao-fugas"><strong>Fugas encastradas ou visíveis</strong><span>Tubagens dentro de paredes e pavimentos, ou à vista: localizamos a fuga antes de abrir.</span></a>
          <a class="service-card" href="/deteccao-fugas"><strong>Danos por água e infiltrações</strong><span>Manchas, humidade, tetos molhados ou água entre vizinhos: procuramos a origem.</span></a>
          <a class="service-card" href="/camera-inspecao-canalizacao"><strong>Canalização obstruída</strong><span>Inspeção com câmara endoscópica para ver o interior do tubo e o ponto do problema.</span></a>
        </div>
        <p>Sinais frequentes: a conta da água subiu sem explicação, o contador gira com as torneiras fechadas, a pressão desce, aparece uma mancha que cresce ou um cheiro a humidade que não desaparece.</p>
      `),
      section('Que tecnologias utilizamos?', `
        <p>Cada método responde a uma situação diferente. Escolhemos o que faz sentido para o seu caso; nem todos são usados em todas as intervenções.</p>
        ${ul([
          '<strong>ROLeak Aqua 3 Plus com microfone de solo:</strong> deteção acústica do ruído de uma fuga em tubagens sob pressão, através do pavimento ou da parede.',
          '<strong>Fluoresceína:</strong> corante fluorescente que segue o caminho da água e ajuda a confirmar de onde vem uma infiltração; com luz UV quando é pertinente.',
          '<strong>Câmara endoscópica:</strong> inspeção visual do interior de tubagens e esgotos, para ver fissuras, obstruções ou ligações defeituosas.',
          '<strong>Câmara térmica:</strong> mostra diferenças de temperatura em paredes e pavimentos, úteis para seguir uma tubagem de água quente ou uma zona húmida.',
          '<strong>Detetor de humidade:</strong> mede a humidade dos materiais e delimita a zona afetada.'
        ])}
        <p>Os resultados dependem da instalação, dos materiais e do acesso. Explicamos sempre o que foi possível confirmar e o que continua por confirmar.</p>
      `),
      section('Como trabalhamos?', `
        ${ol([
          'Ouvimos a descrição do problema e pedimos fotografias das manchas, do contador ou da zona afetada.',
          'Indicamos os valores e confirmamos por escrito o âmbito da deteção antes de qualquer intervenção.',
          'No local, combinamos os métodos adequados para localizar a origem da fuga ou da infiltração.',
          'Explicamos o que encontrámos e, se for preciso reparar, apresentamos o orçamento da reparação por escrito.'
        ])}
        <p>O objetivo é abrir apenas onde é necessário, depois de localizar o problema.</p>
      `),
      section('Recebe um relatório para a seguradora?', `
        <p>Sim. No fim da deteção, entregamos um relatório escrito da deteção, que pode apresentar à sua seguradora. O relatório descreve o que foi verificado e o que foi encontrado.</p>
        <p>A decisão de cobertura cabe sempre à seguradora, de acordo com a sua apólice.</p>
      `),
      priceSection(),
      zonesSection('Trabalhamos em Trás-os-Montes e recebemos pedidos de deteção de fugas dentro da cobertura definida.'),
      section('Porque escolher a Norte Reparos?', `
        ${ul([
          'Especialização em deteção de fugas, infiltrações e danos por água.',
          'Equipamento próprio: ROLeak, fluoresceína, câmara endoscópica e câmara térmica.',
          'Orçamento por escrito antes de qualquer intervenção, sem surpresas na fatura.',
          'Preços TTC, com IVA incluído, sem zonas de preço nem preço ao quilómetro.',
          'Seguro de responsabilidade civil profissional até 50.000 €.'
        ])}
      `)
    ],
    faqs: [
      { q: 'Como sei se tenho uma fuga de água escondida?', a: 'Feche todas as torneiras e observe o contador. Se continuar a rodar, há provavelmente uma fuga. Outros sinais são uma conta da água invulgarmente alta, manchas de humidade que crescem ou a pressão que desce sem motivo.' },
      { q: 'É preciso partir paredes para encontrar a fuga?', a: 'Primeiro localizamos a fuga com os métodos adequados ao caso, como o ROLeak, a fluoresceína ou a câmara térmica. Só depois se abre, no ponto identificado, se a reparação o exigir.' },
      { q: 'Quanto custa uma deteção de fugas?', a: 'Em dias úteis, entre as 09:00 e as 18:00, a mão de obra é de 70 €/hora e a deslocação de 30 €. À noite, aos fins de semana e feriados, a mão de obra é de 100 €/hora e a deslocação de 50 €. Os valores são TTC, com IVA incluído. A hora começada é devida.' },
      { q: 'Entregam relatório para o seguro?', a: 'Sim. Entregamos um relatório escrito da deteção, que pode apresentar à sua seguradora. A decisão de cobertura cabe à seguradora.' },
      { q: 'Têm uma urgência com água a correr?', a: 'Feche a torneira de segurança geral e ligue para 928 484 451. Confirmamos a situação por telefone e indicamos a melhor forma de avançar.' }
    ],
    related: [
      ['/deteccao-fugas', 'Deteção de fugas de água não destrutiva'],
      ['/camera-inspecao-canalizacao', 'Inspeção de canalização com câmara'],
      ['/fuga-agua-entre-vizinhos', 'Fuga de água entre vizinhos'],
      ['/conta-agua-subiu-muito', 'A conta da água subiu muito?'],
      ['/precos', 'Preços'],
      ['/contactos', 'Contactos e pedido de orçamento']
    ]
  },
  {
    slug: 'instalacao-esquentadores',
    bandeau: 'esquentador',
    file: 'instalacao-esquentadores.html',
    path: '/instalacao-esquentadores',
    title: 'Instalação de esquentadores em Trás-os-Montes | Norte Reparos',
    description: 'Instalação e substituição de esquentadores elétricos e a gás em Trás-os-Montes. Avaliação do local, evacuação de gases e pontos de água. Orçamento por escrito.',
    h1: 'Instalação de esquentadores em Trás-os-Montes',
    answer: 'Instalamos e substituímos esquentadores elétricos e a gás em habitações de Trás-os-Montes. Avaliamos o local, a evacuação de gases e os pontos de água antes de propor o equipamento e o âmbito. Envie a localidade e fotografias para preparar um orçamento por escrito.',
    serviceName: 'Instalação de esquentadores',
    serviceType: 'Instalação de esquentadores elétricos e a gás',
    sections: [
      section('O que está incluído?', `
        <p>A instalação começa por uma avaliação do espaço e das condições existentes. O objetivo é evitar surpresas e definir o âmbito com clareza.</p>
        ${ul([
          'Avaliação do local, da ventilação e da evacuação de gases.',
          'Verificação dos pontos de água fria e quente e da ligação elétrica quando aplicável.',
          'Remoção do equipamento antigo, quando o âmbito inclui essa operação.',
          'Instalação do novo esquentador e ligação aos pontos de água e gás.',
          'Testes de funcionamento e explicação dos cuidados de utilização.'
        ])}
        <p>A nossa equipa realiza intervenções em esquentadores elétricos e a gás, com a habilitação necessária. A ligação elétrica deve ser verificada por um profissional habilitado para essa especialidade.</p>
      `),
      stepsSection([
        'Ligue para 928 484 451 ou envie WhatsApp com a localidade e o modelo atual.',
        'Enviamos as indicações para fotografias e medidas do espaço.',
        'Avaliamos o local, a evacuação de gases e os pontos de água.',
        'Apresentamos o orçamento por escrito com o âmbito definido.',
        'Executamos a instalação e testamos o funcionamento com a sua presença.'
      ]),
      priceSection(),
      section('Quanto tempo demora?', `
        <p>A duração depende do modelo, do estado da instalação e da necessidade de adaptar ligações. Não anunciamos um prazo fixo antes de conhecer o local.</p>
        <p>Depois da avaliação, o orçamento indica o âmbito e as condições da intervenção. A janela de chegada é confirmada por telefone e depende da situação operacional.</p>
      `),
      zonesSection('Recebemos pedidos de instalação de esquentadores em habitações de Trás-os-Montes dentro da cobertura definida.'),
      section('Esquentador elétrico ou a gás?', `
        <p>A escolha depende do espaço, da instalação existente e do uso previsto. Um esquentador elétrico exige uma ligação elétrica adequada; um esquentador a gás exige ventilação e evacuação de gases em condições.</p>
        ${ul([
          'Elétrico: avaliar potência, circuito e proteção da instalação.',
          'A gás: avaliar ventilação, evacuação de fumos e pontos de gás.',
          'Em ambos os casos: confirmar os pontos de água e o local de fixação.'
        ])}
        <p>Não escolhemos o equipamento por si. Explicamos os critérios e o orçamento identifica o modelo e o âmbito considerados.</p>
      `)
    ],
    faqs: [
      { q: 'Instalam esquentadores elétricos e a gás?', a: 'Sim. A nossa equipa realiza intervenções em esquentadores elétricos e a gás, com a habilitação necessária. A avaliação prévia do local e da evacuação de gases faz parte do processo.' },
      { q: 'Quanto custa a instalação?', a: 'Em dias úteis, entre as 09:00 e as 18:00, a mão de obra é de 70 €/hora e a deslocação de 30 €. À noite, aos fins de semana e feriados, a mão de obra é de 100 €/hora e a deslocação de 50 €. Os valores são TTC, com IVA incluído.' },
      { q: 'O que devo enviar antes do orçamento?', a: 'Envie a localidade, fotografias do local, o modelo atual e as medidas disponíveis. Se existir, envie também a planta ou a indicação do ponto de gás e da evacuação de fumos.' },
      { q: 'Quanto tempo demora a substituição?', a: 'A duração depende do estado da instalação e das adaptações necessárias. Não anunciamos um prazo fixo antes da avaliação. A janela de chegada é confirmada por telefone e depende da situação operacional.' },
      { q: 'O equipamento está incluído no preço?', a: 'O orçamento por escrito apresenta o âmbito e os valores aplicáveis. O modelo e as condições são definidos antes da intervenção, para que saiba o que está a contratar.' }
    ],
    related: [
      ['/arranjo-esquentadores', 'Arranjo de esquentadores'],
      ['/manutencao-canalizacao', 'Manutenção de esquentadores e canalização'],
      ['/transparence-prix', 'Tabela de preços e condições'],
      ...commonRelated.slice(2)
    ]
  },
  {
    slug: 'instalacao-caldeiras',
    file: 'instalacao-caldeiras.html',
    path: '/instalacao-caldeiras',
    title: 'Instalação e substituição de caldeiras em Trás-os-Montes | Norte Reparos',
    description: 'Instalação e substituição de caldeiras em Trás-os-Montes. Avaliação do local, ventilação, evacuação de fumos e pontos de água e gás. Orçamento por escrito.',
    h1: 'Instalação e substituição de caldeiras',
    answer: 'Instalamos e substituímos caldeiras em habitações de Trás-os-Montes. Avaliamos o local, a evacuação de fumos, a ventilação e os pontos de água e gás antes de definir o âmbito. Envie a localidade, fotografias e o modelo existente para receber um orçamento por escrito.',
    serviceName: 'Instalação e substituição de caldeiras',
    serviceType: 'Instalação e substituição de caldeiras',
    sections: [
      section('O que avaliamos?', `
        <p>A substituição de uma caldeira não é apenas a troca de um equipamento. O local, a evacuação de fumos e a instalação existente condicionam o trabalho.</p>
        ${ul([
          'Local de instalação, ventilação e acesso para manutenção.',
          'Evacuação de fumos e compatibilidade com o novo equipamento.',
          'Estado da tubagem, dos radiadores e dos pontos de água.',
          'Pressão da instalação e condições de funcionamento.',
          'Pontos de gás e espaço disponível para a intervenção.'
        ])}
        <p>A intervenção em gás é realizada com a habilitação necessária. O âmbito e as condições são confirmados por escrito antes de começar.</p>
      `),
      stepsSection([
        'Indique a localidade e o modelo da caldeira atual.',
        'Envie fotografias do local, da evacuação de fumos e da placa do equipamento.',
        'Avaliamos o espaço e a instalação existente.',
        'Apresentamos o orçamento por escrito com o âmbito definido.',
        'Executamos a substituição e testamos o funcionamento.'
      ]),
      priceSection(),
      section('Quanto tempo demora?', `
        <p>A duração depende do estado da instalação, da compatibilidade do novo equipamento e das adaptações necessárias. Não anunciamos um prazo fixo antes da avaliação.</p>
        <p>O orçamento define o âmbito e as condições da intervenção. A janela de chegada é confirmada por telefone e depende da situação operacional.</p>
      `),
      zonesSection('Recebemos pedidos de instalação e substituição de caldeiras em habitações de Trás-os-Montes dentro da cobertura definida.'),
      section('A manutenção é importante?', `
        <p>A manutenção regular ajuda a manter o equipamento a funcionar dentro das condições previstas pelo fabricante. Também permite identificar sinais de desgaste antes de uma avaria maior.</p>
        ${ul([
          'Verificação do estado geral e da pressão da instalação.',
          'Observação de fugas, ruídos ou variações de funcionamento.',
          'Limpeza e verificação dos componentes acessíveis.',
          'Registo do que foi observado e do que deve ser acompanhado.'
        ])}
        <p>Nos equipamentos, aplica-se a garantia do fabricante. O orçamento identifica o equipamento e o âmbito da intervenção.</p>
      `)
    ],
    faqs: [
      { q: 'Substituem caldeiras de qualquer modelo?', a: 'Avaliamos o modelo existente, o local e a evacuação de fumos antes de confirmar a substituição. O novo equipamento tem de ser compatível com o espaço e com a instalação.' },
      { q: 'Quanto custa a substituição?', a: 'Em dias úteis, entre as 09:00 e as 18:00, a mão de obra é de 70 €/hora e a deslocação de 30 €. À noite, aos fins de semana e feriados, a mão de obra é de 100 €/hora e a deslocação de 50 €. Os valores são TTC, com IVA incluído.' },
      { q: 'O que devo enviar para o orçamento?', a: 'Envie a localidade, fotografias do local, a placa do modelo atual, a indicação da evacuação de fumos e as medidas disponíveis. Se existir, envie também a planta da instalação.' },
      { q: 'Quanto tempo demora?', a: 'Depende do estado da instalação e das adaptações necessárias. Não anunciamos um prazo fixo antes da avaliação. A janela de chegada é confirmada por telefone e depende da situação operacional.' },
      { q: 'Fazem manutenção depois da instalação?', a: 'Sim. A manutenção pode ser pedida separadamente. O âmbito é definido após a observação do equipamento e o orçamento é confirmado por escrito antes da intervenção.' }
    ],
    related: [
      ['/instalacao-esquentadores', 'Instalação de esquentadores'],
      ['/manutencao-canalizacao', 'Manutenção de caldeiras e canalização'],
      ['/transparence-prix', 'Tabela de preços e condições'],
      ...commonRelated.slice(2)
    ]
  },
  {
    slug: 'remodelacao-casa-de-banho',
    file: 'remodelacao-casa-de-banho.html',
    path: '/remodelacao-casa-de-banho',
    title: 'Remodelação de casas de banho em Trás-os-Montes | Norte Reparos',
    description: 'Remodelação de casas de banho em Trás-os-Montes: canalização, pontos de água, esgoto e preparação de equipamentos. Orçamento por escrito antes da intervenção.',
    h1: 'Remodelação de casas de banho',
    answer: 'Remodelamos casas de banho em Trás-os-Montes, com foco na canalização, nos pontos de água, no esgoto e na preparação para os novos equipamentos. Avaliamos o espaço, o estado das tubagens e o âmbito antes de apresentar um orçamento por escrito. Envie fotografias, medidas e a localidade.',
    serviceName: 'Remodelação de casas de banho',
    serviceType: 'Remodelação de casas de banho',
    sections: [
      section('O que está incluído?', `
        <p>A remodelação começa por perceber o que vai mudar e o que pode ser aproveitado. A canalização é avaliada antes de definir os novos pontos de água e esgoto.</p>
        ${ul([
          'Levantamento do espaço e das ligações existentes.',
          'Definição dos novos pontos de água fria e quente.',
          'Adaptação da rede de esgoto para sanita, lavatório e duche ou banheira.',
          'Preparação dos pontos para os equipamentos escolhidos.',
          'Testes de estanquidade e de funcionamento antes de fechar os trabalhos.'
        ])}
        <p>A parte de canalização é coordenada com os restantes trabalhos da obra. A ligação elétrica deve ser executada por um profissional habilitado para essa especialidade.</p>
      `),
      stepsSection([
        'Envie fotografias, medidas e uma descrição do que pretende alterar.',
        'Avaliamos o espaço, as tubagens e os pontos de água existentes.',
        'Definimos o âmbito da canalização e dos esgotos.',
        'Apresentamos o orçamento por escrito antes de começar.',
        'Executamos os trabalhos e testamos os pontos de água e esgoto.'
      ]),
      priceSection(),
      section('Quanto tempo demora?', `
        <p>A duração depende do tamanho da casa de banho, do estado das tubagens e do número de pontos a alterar. Não anunciamos um prazo fixo antes de conhecer o espaço.</p>
        <p>O orçamento define o âmbito e a sequência dos trabalhos. A janela de chegada é confirmada por telefone e depende da situação operacional.</p>
      `),
      zonesSection('Recebemos pedidos de remodelação de casas de banho em habitações de Trás-os-Montes dentro da cobertura definida.'),
      section('Que materiais preciso de escolher?', `
        <p>Antes do orçamento, definimos os equipamentos e os pontos de água necessários. A escolha dos materiais deve considerar o espaço, a utilização e a compatibilidade com a instalação existente.</p>
        ${ul([
          'Sanita, lavatório, base de duche ou banheira.',
          'Torneiras e sistemas de descarga.',
          'Revestimentos e elementos de fixação.',
          'Acessórios de segurança e manutenção.'
        ])}
        <p>O orçamento por escrito apresenta o âmbito e os valores aplicáveis. Se houver alterações durante a obra, explicamos o impacto antes de avançar.</p>
      `)
    ],
    faqs: [
      { q: 'Fazem a remodelação completa da casa de banho?', a: 'A nossa intervenção concentra-se na canalização, nos pontos de água, no esgoto e na preparação para os equipamentos. A parte elétrica e os restantes trabalhos são coordenados com profissionais habilitados para essas especialidades.' },
      { q: 'Quanto custa uma remodelação?', a: 'Em dias úteis, entre as 09:00 e as 18:00, a mão de obra é de 70 €/hora e a deslocação de 30 €. À noite, aos fins de semana e feriados, a mão de obra é de 100 €/hora e a deslocação de 50 €. Os valores são TTC, com IVA incluído.' },
      { q: 'O que devo enviar para o orçamento?', a: 'Envie fotografias da casa de banho, as medidas, a localidade e uma descrição do que pretende alterar. Se existir, envie também a planta ou o desenho dos novos pontos de água.' },
      { q: 'Posso mudar a posição da sanita ou do duche?', a: 'A possibilidade depende da rede de esgoto e da estrutura do espaço. Avaliamos o local e explicamos as soluções viáveis antes de apresentar o orçamento.' },
      { q: 'Quanto tempo demora?', a: 'Depende do tamanho do espaço e do estado das tubagens. Não anunciamos um prazo fixo antes da avaliação. A janela de chegada é confirmada por telefone e depende da situação operacional.' }
    ],
    related: [
      ['/instalacao-sanitaria', 'Instalação sanitária e redes de água e esgoto'],
      ['/manutencao-canalizacao', 'Manutenção de canalização'],
      ['/transparence-prix', 'Tabela de preços e condições'],
      ...commonRelated.slice(2)
    ]
  },
  {
    slug: 'instalacao-sanitaria',
    file: 'instalacao-sanitaria.html',
    path: '/instalacao-sanitaria',
    title: 'Instalação sanitária e redes de água e esgoto | Norte Reparos',
    description: 'Instalação sanitária em obras novas e remodelações: redes de água fria e quente, esgotos e pontos para sanitas, lavatórios, banheiras e duches. Orçamento por escrito.',
    h1: 'Instalação sanitária e redes de água e esgoto',
    answer: 'Executamos instalação sanitária em obras novas e remodelações: redes de água fria e quente, esgotos e pontos para sanitas, lavatórios, banheiras e duches. O âmbito é levantado no local e confirmado por escrito. Envie plantas, medidas e a localidade para preparar o orçamento.',
    serviceName: 'Instalação sanitária',
    serviceType: 'Instalação sanitária e redes de água e esgoto',
    sections: [
      section('O que está incluído?', `
        <p>A instalação sanitária é planeada a partir da planta e do uso previsto para cada espaço. O objetivo é deixar os pontos de água e esgoto prontos para os equipamentos.</p>
        ${ul([
          'Leitura da planta e definição dos pontos de água fria e quente.',
          'Execução da rede de esgoto e das quedas necessárias.',
          'Preparação dos pontos para sanita, lavatório, banheira ou duche.',
          'Ligação aos equipamentos e verificação de estanquidade.',
          'Testes de funcionamento e identificação dos pontos para o cliente.'
        ])}
        <p>A parte elétrica deve ser executada por um profissional habilitado. A nossa intervenção concentra-se na canalização e nos esgotos.</p>
      `),
      stepsSection([
        'Envie a planta, as medidas e a localidade do trabalho.',
        'Avaliamos os pontos de água, os esgotos e as condicionantes do espaço.',
        'Definimos o âmbito e os materiais considerados.',
        'Apresentamos o orçamento por escrito antes de começar.',
        'Executamos a instalação e testamos os pontos de água e esgoto.'
      ]),
      priceSection(),
      section('Quanto tempo demora?', `
        <p>A duração depende da dimensão da rede, do número de pontos e das condições de acesso. Não anunciamos um prazo fixo antes de conhecer o espaço.</p>
        <p>O orçamento define o âmbito e a sequência dos trabalhos. A janela de chegada é confirmada por telefone e depende da situação operacional.</p>
      `),
      zonesSection('Recebemos pedidos de instalação sanitária em obras novas e remodelações de Trás-os-Montes dentro da cobertura definida.'),
      section('Trabalha com outras especialidades?', `
        <p>A instalação sanitária é coordenada com os restantes trabalhos da obra. A parte elétrica deve ser executada por um profissional habilitado; a nossa intervenção concentra-se na canalização e nos esgotos.</p>
        <p>Quando o trabalho envolve várias especialidades, o orçamento identifica o que está incluído na nossa intervenção e o que depende de outros profissionais. Assim evita-se sobreposição de responsabilidades.</p>
        <p>Antes de começar, confirmamos os pontos de água, os esgotos e as cotas do espaço. As alterações de última hora são avaliadas antes de avançar.</p>
      `)
    ],
    faqs: [
      { q: 'Fazem instalação sanitária em obras novas?', a: 'Sim. Executamos redes de água fria e quente, esgotos e pontos para sanitas, lavatórios, banheiras e duches. O âmbito é levantado a partir da planta e confirmado por escrito antes da intervenção.' },
      { q: 'Quanto custa a instalação?', a: 'Em dias úteis, entre as 09:00 e as 18:00, a mão de obra é de 70 €/hora e a deslocação de 30 €. À noite, aos fins de semana e feriados, a mão de obra é de 100 €/hora e a deslocação de 50 €. Os valores são TTC, com IVA incluído.' },
      { q: 'O que devo enviar para o orçamento?', a: 'Envie a planta, as medidas, a localidade e a descrição dos pontos de água e esgoto necessários. Se existir, envie também o desenho dos equipamentos previstos.' },
      { q: 'Quanto tempo demora?', a: 'Depende da dimensão da rede e das condições de acesso. Não anunciamos um prazo fixo antes da avaliação. A janela de chegada é confirmada por telefone e depende da situação operacional.' },
      { q: 'Fazem a ligação elétrica dos equipamentos?', a: 'A parte elétrica deve ser executada por um profissional habilitado para essa especialidade. A nossa intervenção concentra-se na canalização e nos esgotos, em coordenação com os restantes trabalhos.' }
    ],
    related: [
      ['/remodelacao-casa-de-banho', 'Remodelação de casas de banho'],
      ['/manutencao-canalizacao', 'Manutenção de canalização'],
      ['/transparence-prix', 'Tabela de preços e condições'],
      ...commonRelated.slice(2)
    ]
  },
  {
    slug: 'manutencao-canalizacao',
    bandeau: 'manutencao',
    file: 'manutencao-canalizacao.html',
    path: '/manutencao-canalizacao',
    title: 'Manutenção de canalização em Trás-os-Montes | Norte Reparos',
    description: 'Manutenção preventiva e corretiva de canalização em Trás-os-Montes: fugas, pressão, pontos de água e esquentadores. Orçamento por escrito.',
    h1: 'Manutenção de canalização',
    answer: 'Fazemos manutenção preventiva e corretiva de canalização em habitações e pequenos espaços de Trás-os-Montes: verificação de fugas, pressão, pontos de água e esquentadores. A intervenção começa por um diagnóstico e um orçamento por escrito. Envie a localidade e uma descrição do problema.',
    serviceName: 'Manutenção de canalização',
    serviceType: 'Manutenção preventiva e corretiva de canalização',
    sections: [
      section('O que inclui a manutenção?', `
        <p>A manutenção começa por ouvir o que observou e por verificar os pontos que podem explicar o problema. O objetivo é distinguir o que precisa de correção imediata do que pode ser acompanhado.</p>
        ${ul([
          'Inspeção visual de tubagens, torneiras, autoclismos e ligações.',
          'Verificação de fugas visíveis e de sinais de humidade.',
          'Leitura da pressão e observação do funcionamento dos pontos de água.',
          'Verificação do estado dos esquentadores.',
          'Registo do que foi observado e das recomendações.'
        ])}
        <p>Quando é necessária uma reparação, o âmbito é explicado antes de avançar. O orçamento por escrito apresenta os valores aplicáveis.</p>
      `),
      stepsSection([
        'Descreva o problema e indique a localidade.',
        'Envie fotografias ou um vídeo curto quando possível.',
        'Avaliamos o que pode ser verificado à distância e o que exige visita.',
        'Apresentamos o orçamento por escrito para a intervenção proposta.',
        'Executamos a manutenção ou a reparação e confirmamos o resultado.'
      ]),
      priceSection(),
      section('Quando devo pedir manutenção?', `
        <p>Há sinais que justificam uma verificação antes de se transformarem numa reparação maior. Não é necessário esperar por uma fuga ativa para pedir ajuda.</p>
        ${ul([
          'Manchas de humidade ou água a aparecer em paredes ou pavimentos.',
          'Ruídos de água corrente quando tudo está fechado.',
          'Pressão baixa ou irregular nas torneiras e no duche.',
          'Água quente com variações ou equipamento a apagar.',
          'Autoclismo a correr ou torneira a pingar de forma persistente.'
        ])}
        <p>Descreva o que observa e há quanto tempo. Essa informação ajuda a preparar a visita e a definir o âmbito.</p>
      `),
      zonesSection('Recebemos pedidos de manutenção de canalização em habitações e pequenos espaços de Trás-os-Montes dentro da cobertura definida.'),
      section('Quanto tempo demora?', `
        <p>A duração depende do que for encontrado no diagnóstico e do acesso aos pontos de canalização. Não anunciamos um prazo fixo antes de conhecer a situação.</p>
        <p>O orçamento define o âmbito e as condições da intervenção. A janela de chegada é confirmada por telefone e depende da situação operacional.</p>
      `)
    ],
    faqs: [
      { q: 'Fazem manutenção preventiva?', a: 'Sim. A manutenção pode incluir a verificação de fugas, pressão, pontos de água e esquentadores. O âmbito é definido depois de ouvir a descrição do problema e de avaliar o que é possível verificar.' },
      { q: 'Quanto custa uma visita de manutenção?', a: 'Em dias úteis, entre as 09:00 e as 18:00, a mão de obra é de 70 €/hora e a deslocação de 30 €. À noite, aos fins de semana e feriados, a mão de obra é de 100 €/hora e a deslocação de 50 €. Os valores são TTC, com IVA incluído.' },
      { q: 'O que devo enviar antes da visita?', a: 'Envie a localidade, uma descrição do problema, fotografias ou um vídeo curto. Indique também se a água foi cortada ou se existe alguma situação urgente a considerar.' },
      { q: 'Quanto tempo demora?', a: 'Depende do que for encontrado no diagnóstico e do acesso aos pontos de canalização. Não anunciamos um prazo fixo antes da avaliação. A janela de chegada é confirmada por telefone e depende da situação operacional.' },
      { q: 'A manutenção inclui a reparação?', a: 'A manutenção e a reparação são âmbitos diferentes. Se for necessária uma reparação, explicamos o que foi encontrado e apresentamos o orçamento por escrito antes de avançar.' }
    ],
    related: [
      ['/instalacao-esquentadores', 'Instalação de esquentadores'],
      ['/deteccao-fugas', 'Deteção de fugas de água'],
      ['/transparence-prix', 'Tabela de preços e condições'],
      ...commonRelated.slice(2)
    ]
  },
  {
    slug: 'zona-intervencao',
    file: 'zona-intervencao.html',
    path: '/zona-intervencao',
    title: 'Zona de intervenção em Trás-os-Montes | Norte Reparos',
    description: 'Zona de intervenção da Norte Reparos: Trás-os-Montes. Disponibilidade confirmada conforme a localização e a situação operacional.',
    h1: 'Zona de intervenção em Trás-os-Montes',
    answer: 'A Norte Reparos trabalha em Trás-os-Montes. A disponibilidade de cada localidade é confirmada conforme a localização e a situação operacional. Indique a freguesia e o código postal quando pedir um orçamento.',
    serviceName: 'Canalização em Trás-os-Montes',
    serviceType: 'Canalização',
    sections: [
      section('Como é definida a zona?', `
        <p>A área de trabalho é Trás-os-Montes. Não prometemos uma intervenção sem confirmar primeiro a localização.</p>
        <p>Cada localidade é verificada antes de confirmarmos a disponibilidade. Não assumimos pedidos fora de Portugal.</p>
        <p>A zona é uma referência operacional, não uma promessa de cobertura imediata. A confirmação depende da localização, do tipo de trabalho e da situação operacional.</p>
        <p>Quando a localidade está próxima do limite, pedimos o código postal e confirmamos a estrada utilizada. Não prometemos uma hora de chegada antes de validar a localização e a situação operacional.</p>
        <p>Se a localidade não estiver na lista, isso não significa que esteja automaticamente fora da cobertura. A confirmação é feita caso a caso.</p>
      `),
      section('Que localidades são referência?', `
        <p>As localidades abaixo são exemplos de referência para pedidos. A lista não substitui a confirmação por telefone.</p>
        ${ul(ZONES)}
        <p>Se a sua localidade não estiver na lista, indique a freguesia e o código postal. A disponibilidade é confirmada conforme a localização e a situação operacional.</p>
      `),
      section('Como confirmar a disponibilidade?', `
        ${ol([
          'Ligue para 928 484 451 ou envie WhatsApp com a freguesia e o código postal.',
          'Indique o tipo de trabalho e o prazo desejado, se existir.',
          'Enviamos as indicações para fotografias ou medidas quando ajudam a avaliar o pedido.',
          'Confirmamos se a localidade está dentro da cobertura e qual é a próxima etapa.'
        ])}
        <p>A confirmação é feita caso a caso. O facto de uma localidade estar na lista não significa que exista uma vaga imediata.</p>
      `),
      ...hubSections(),
      priceSection('Quanto custa a deslocação?'),
      section('A zona é uma promessa de cobertura?', `
        <p>Não. A lista de localidades é uma referência de trabalho, não um contrato de cobertura imediata. A disponibilidade é confirmada conforme a localização e a situação operacional.</p>
        <p>Quando a localidade fica mais afastada, a confirmação é feita com mais cuidado. Se não for possível garantir a deslocação, dizemo-lo antes de marcar a intervenção.</p>
      `)
    ],
    faqs: [
      { q: 'Qual é a área de trabalho?', a: 'A área de trabalho é Trás-os-Montes. A disponibilidade é confirmada conforme a localização e a situação operacional.' },
      { q: 'Como sei se a minha localidade está coberta?', a: 'Indique a freguesia e o código postal por telefone ou WhatsApp. Confirmamos a localização e a disponibilidade antes de marcar qualquer intervenção.' },
      { q: 'A deslocação tem um preço fixo?', a: 'Em dias úteis, entre as 09:00 e as 18:00, a deslocação é de 30 €. À noite, aos fins de semana e feriados, é de 50 €. Os valores são TTC, com IVA incluído. Não há preço ao quilómetro.' },
      { q: 'Fazem intervenções fora de Portugal?', a: 'Não assumimos pedidos fora de Portugal. A área de trabalho é Trás-os-Montes.' }
    ],
    related: [
      ['/contactos', 'Contactos e pedido de orçamento'],
      ['/transparence-prix', 'Tabela de preços e condições'],
      ...commonRelated.slice(0, 4)
    ]
  },
  {
    slug: 'sobre',
    file: 'sobre.html',
    path: '/sobre',
    title: 'Sobre a Norte Reparos | Canalização em Trás-os-Montes',
    description: 'Conheça a Norte Reparos: equipa de canalização em Trás-os-Montes, especializada em deteção de fugas e danos por água.',
    h1: 'Sobre a Norte Reparos',
    answer: 'A Norte Reparos é uma equipa de canalização em Trás-os-Montes, especializada em deteção de fugas e danos por água. O trabalho é planeado, o âmbito é confirmado por escrito e os valores são TTC. Falamos português europeu e trabalhamos em Portugal.',
    serviceName: 'Canalização em Trás-os-Montes',
    serviceType: 'Canalização',
    sections: [
      section('Quem somos?', `
        <p>Somos uma equipa de canalização dedicada a trabalhos planeados: deteção de fugas, inspeção de canalização e esquentadores. A área de trabalho é Trás-os-Montes e os pedidos são organizados por telefone e WhatsApp.</p>
        <p>O nosso foco são as habitações e os pequenos espaços de Trás-os-Montes. Cada pedido é avaliado antes de ser marcado, para que o âmbito e as condições fiquem claros.</p>
        <p>Não publicamos uma morada de atendimento ao público. A cobertura é confirmada no contacto.</p>
      `),
      section('O que fazemos?', `
        <p>O trabalho organiza-se em três áreas de canalização. Cada uma tem um processo próprio, mas todas seguem a mesma lógica: avaliar, definir o âmbito e confirmar por escrito.</p>
        ${ul([
          '<a href="/deteccao-fugas">Deteção de fugas de água</a> não destrutiva, infiltrações e danos por água.',
          '<a href="/camera-inspecao-canalizacao">Inspeção de canalização com câmara</a>.',
          '<a href="/instalacao-esquentadores">Esquentadores</a> elétricos e a gás, com a habilitação necessária.'
        ])}
        <p>A parte elétrica é executada por profissionais habilitados para essa especialidade. A nossa intervenção concentra-se na canalização e nos esgotos.</p>
      `),
      section('Como trabalhamos?', `
        ${ol([
          'Ouvimos o pedido e confirmamos a localidade e o tipo de trabalho.',
          'Pedimos fotografias, medidas ou plantas quando ajudam a compreender o espaço.',
          'Definimos o âmbito e apresentamos um orçamento por escrito.',
          'Executamos o trabalho combinado e testamos o resultado.',
          'Explicamos o que foi feito e o que deve ser acompanhado.'
        ])}
        <p>O orçamento é a referência do trabalho. Se for necessário alterar o âmbito, explicamos a razão e o impacto antes de avançar.</p>
      `),
      priceSection(),
      section('Que compromissos assumimos?', `
        ${ul([
          'Orçamento por escrito antes de qualquer intervenção.',
          'Preços TTC, com IVA incluído, sem zonas de preço nem preço ao quilómetro.',
          'Confirmação da disponibilidade conforme a localização e a situação operacional.',
          'Seguro de responsabilidade civil profissional até 50.000 €.',
          'Nos equipamentos, aplica-se a garantia do fabricante.'
        ])}
        <p>Estes compromissos são a base da relação de trabalho. Não anunciamos prazos de chegada antes de confirmar a situação operacional.</p>
      `),
      section('Onde estamos?', `
        <p>A área de trabalho é Trás-os-Montes, no norte de Portugal.</p>
        <p>Os pedidos são organizados por telefone e WhatsApp. Indique a freguesia e o código postal para confirmarmos a localização.</p>
        <p>Não temos uma morada de atendimento ao público publicada neste site.</p>
      `)
    ],
    faqs: [
      { q: 'Onde fica a Norte Reparos?', a: 'A área de trabalho é Trás-os-Montes, no norte de Portugal. A disponibilidade é confirmada conforme a localização e a situação operacional.' },
      { q: 'Que serviços prestam?', a: 'Deteção de fugas de água não destrutiva, diagnóstico de infiltrações e danos por água, inspeção de canalização com câmara e intervenções em esquentadores elétricos e a gás, com a habilitação necessária. O âmbito de cada trabalho é confirmado por escrito.' },
      { q: 'Trabalham com eletricidade?', a: 'A nossa intervenção concentra-se na canalização e nos esgotos. A parte elétrica deve ser executada por um profissional habilitado para essa especialidade.' },
      { q: 'Têm seguro?', a: 'Sim. Temos seguro de responsabilidade civil profissional até 50.000 €. O detalhe do âmbito do seguro não é apresentado como cobertura automática de todas as situações.' },
      { q: 'Como peço um orçamento?', a: 'Ligue para 928 484 451 ou envie WhatsApp. Indique a localidade, o tipo de trabalho e envie fotografias ou medidas quando existirem. O orçamento é confirmado por escrito antes da intervenção.' }
    ],
    related: [
      ['/zona-intervencao', 'Zona de intervenção'],
      ['/contactos', 'Contactos'],
      ['/transparence-prix', 'Transparência de preços'],
      ...commonRelated.slice(0, 4)
    ]
  },
  {
    slug: 'perguntas-frequentes',
    file: 'perguntas-frequentes.html',
    path: '/perguntas-frequentes',
    title: 'Perguntas frequentes sobre canalização | Norte Reparos',
    description: 'Respostas sobre deteção de fugas, danos por água e canalização em Trás-os-Montes: preços TTC, orçamento por escrito, zona de intervenção e garantias.',
    h1: 'Perguntas frequentes sobre canalização',
    answer: 'Reunimos as perguntas mais comuns sobre deteção de fugas, danos por água e canalização em Trás-os-Montes. As respostas explicam o processo, os preços TTC, a zona de intervenção e o que precisa de enviar para receber um orçamento por escrito com o âmbito definido.',
    serviceName: 'Canalização em Trás-os-Montes',
    serviceType: 'Canalização',
    sections: [
      priceSection('Quanto custa uma intervenção?'),
      stepsSection([
        'Ligue para 928 484 451 ou envie WhatsApp com a localidade.',
        'Descreva o trabalho e envie fotografias, medidas ou plantas quando existirem.',
        'Confirmamos o âmbito e a disponibilidade.',
        'Apresentamos o orçamento por escrito antes da intervenção.'
      ]),
      zonesSection('Recebemos pedidos de canalização em Trás-os-Montes dentro da cobertura definida.'),
      section('Os valores incluem IVA?', `
        <p>Sim. Todos os valores indicados são TTC, com IVA incluído. A hora começada é devida e a deslocação é devida quando é realizada.</p>
        <p>O orçamento por escrito apresenta o âmbito e os valores aplicáveis. Não usamos uma tabela separada com valores sem imposto.</p>
      `),
      section('Que garantia tenho?', `
        <p>Nos equipamentos, aplica-se a garantia do fabricante. O orçamento identifica o equipamento e o âmbito da intervenção.</p>
        <p>Não anunciamos uma garantia comercial própria nem prometemos resultados que dependam de condições que não controlamos. O que está incluído é explicado antes de começar.</p>
      `)
    ],
    faqs: [
      { q: 'Como é calculado o preço?', a: 'O preço tem duas componentes: mão de obra por hora e deslocação. Em dias úteis, entre as 09:00 e as 18:00, a mão de obra é de 70 €/hora e a deslocação de 30 €. À noite, aos fins de semana e feriados, a mão de obra é de 100 €/hora e a deslocação de 50 €. A hora começada é devida.' },
      { q: 'O orçamento é gratuito?', a: 'O orçamento por escrito é apresentado antes da intervenção. Quando é necessária uma deslocação para avaliar o trabalho, essa deslocação segue a tabela indicada. Não prometemos orçamento gratuito com deslocação.' },
      { q: 'Quanto tempo demora a chegar?', a: 'Não é anunciado um prazo de chegada. A janela de chegada é confirmada por telefone e depende da situação operacional.' },
      { q: 'Trabalham ao fim de semana?', a: 'A tabela inclui o período de noite, fins de semana e feriados. A disponibilidade real é confirmada por telefone, conforme a localização e a situação operacional.' },
      { q: 'Fazem intervenções em esquentadores a gás?', a: 'Sim. A nossa equipa realiza intervenções em esquentadores elétricos e a gás, com a habilitação necessária. A avaliação prévia do local e da evacuação de gases faz parte do processo.' },
      { q: 'Que zonas cobrem?', a: 'A área de trabalho é Trás-os-Montes. A disponibilidade é confirmada conforme a localização e a situação operacional.' },
      { q: 'Os equipamentos têm garantia?', a: 'Nos equipamentos, aplica-se a garantia do fabricante. O orçamento identifica o equipamento e o âmbito da intervenção. Não anunciamos uma garantia comercial própria.' },
      { q: 'Como peço um orçamento?', a: 'Ligue para 928 484 451 ou envie WhatsApp. Indique a localidade, o tipo de trabalho e envie fotografias ou medidas quando existirem. O orçamento é confirmado por escrito antes da intervenção.' }
    ],
    related: [
      ['/transparence-prix', 'Transparência de preços'],
      ['/zona-intervencao', 'Zona de intervenção'],
      ['/contactos', 'Contactos'],
      ...commonRelated.slice(0, 3)
    ]
  },
  {
    slug: 'contactos',
    file: 'contactos.html',
    path: '/contactos',
    title: 'Contactos da Norte Reparos | Canalização em Trás-os-Montes',
    description: 'Contacte a Norte Reparos pelo telefone 928 484 451 ou WhatsApp. Peça um orçamento de canalização em Trás-os-Montes com âmbito confirmado por escrito.',
    h1: 'Contactos da Norte Reparos',
    answer: 'Pode pedir um orçamento de canalização pelo telefone 928 484 451 ou por WhatsApp. Indique a localidade, o tipo de trabalho e envie fotografias ou medidas quando existirem. Confirmamos as próximas etapas e a disponibilidade conforme a localização e a situação operacional.',
    serviceName: 'Canalização em Trás-os-Montes',
    serviceType: 'Canalização',
    sections: [
      section('Como pedir um orçamento?', `
        ${ol([
          'Ligue para 928 484 451 ou envie uma mensagem por WhatsApp.',
          'Indique a localidade, a freguesia e o código postal.',
          'Descreva o trabalho e o que pretende instalar, substituir ou corrigir.',
          'Envie fotografias, medidas ou plantas quando existirem.',
          'Confirmamos o âmbito e apresentamos o orçamento por escrito.'
        ])}
        <p>Se preferir, comece por uma mensagem escrita. A chamada serve para confirmar os detalhes e a disponibilidade.</p>
      `),
      section('Que informações devo enviar?', `
        <p>Quanto mais claro for o pedido, mais rápida é a preparação do orçamento. Não precisa de ter tudo no primeiro contacto.</p>
        ${ul([
          'Localidade, freguesia e código postal.',
          'Tipo de problema: fuga, humidade, infiltração, obstrução ou esquentador.',
          'Fotografias do espaço e do equipamento existente.',
          'Medidas, planta ou desenho dos pontos de água, quando existirem.',
          'Descrição do problema e há quanto tempo o observa.'
        ])}
        <p>Não envie documentos pessoais nem informação sensível na primeira mensagem. Os dados necessários para o orçamento são os do trabalho.</p>
      `),
      section('O que acontece depois do contacto?', `
        <p>Depois do primeiro contacto, confirmamos a localidade e o tipo de trabalho. Se necessário, pedimos fotografias ou medidas adicionais para compreender melhor o espaço.</p>
        <p>Em seguida, indicamos se o pedido pode ser avaliado à distância ou se precisa de uma visita. O orçamento por escrito apresenta o âmbito e os valores aplicáveis antes de qualquer intervenção.</p>
        <p>Se a localidade estiver próxima do limite de cobertura, a confirmação é feita com mais cuidado. Dizemos-lhe com clareza se a deslocação é possível antes de marcar.</p>
      `),
      priceSection(),
      zonesSection('A área de trabalho é Trás-os-Montes. Recebemos pedidos de Trás-os-Montes dentro da cobertura definida.'),
      section('Onde trabalhamos?', `
        <p>A área de trabalho é Trás-os-Montes, no norte de Portugal. Os pedidos são organizados por telefone e WhatsApp, com confirmação da localização antes da deslocação.</p>
        <p>Não publicamos uma morada de atendimento ao público. A área de trabalho é Trás-os-Montes.</p>
      `)
    ],
    faqs: [
      { q: 'Qual é o número de telefone?', a: 'O número é 928 484 451. O mesmo número está disponível por WhatsApp. Indique a localidade e o tipo de trabalho para prepararmos o pedido.' },
      { q: 'Posso pedir orçamento por WhatsApp?', a: 'Sim. Envie a localidade, a descrição do trabalho e fotografias ou medidas quando existirem. Confirmamos o âmbito e apresentamos o orçamento por escrito.' },
      { q: 'Quanto custa a deslocação?', a: 'Em dias úteis, entre as 09:00 e as 18:00, a deslocação é de 30 €. À noite, aos fins de semana e feriados, é de 50 €. Os valores são TTC, com IVA incluído.' },
      { q: 'Qual é a zona de intervenção?', a: 'A área de trabalho é Trás-os-Montes. A disponibilidade é confirmada conforme a localização e a situação operacional.' },
      { q: 'Atendem fora de Portugal?', a: 'Não assumimos pedidos fora de Portugal. A área de trabalho é Trás-os-Montes.' }
    ],
    related: [
      ['/zona-intervencao', 'Zona de intervenção'],
      ['/transparence-prix', 'Transparência de preços'],
      ['/perguntas-frequentes', 'Perguntas frequentes'],
      ...commonRelated.slice(0, 3)
    ]
  },
  {
    slug: 'transparence-prix',
    file: 'transparence-prix.html',
    path: '/transparence-prix',
    title: 'Transparência de preços | Norte Reparos',
    description: 'Tabela de preços da Norte Reparos: 70 €/hora + 30 € de deslocação em dias úteis, 100 €/hora + 50 € à noite, fins de semana e feriados. Valores TTC.',
    h1: 'Transparência de preços',
    answer: 'Os valores de mão de obra e deslocação da Norte Reparos são fixos por período: 70 €/hora e 30 € de deslocação em dias úteis das 09:00 às 18:00; 100 €/hora e 50 € à noite, fins de semana e feriados. Todos os valores são TTC, com IVA incluído.',
    serviceName: 'Canalização em Trás-os-Montes',
    serviceType: 'Canalização',
    sections: [
      section('Qual é a tabela de preços?', `
        <p>A tabela é a referência para a mão de obra e a deslocação. O orçamento por escrito apresenta o âmbito e os valores aplicáveis antes da intervenção.</p>
        ${priceTable}
        <p><strong>Valores TTC, IVA incluído.</strong> A hora começada é devida. A deslocação é devida quando é realizada.</p>
      `),
      section('O que significa TTC?', `
        <p>TTC significa que o valor apresentado já inclui o IVA. Não acrescentamos IVA no fim nem usamos uma tabela separada com valores sem imposto.</p>
        <p>A hora começada é devida, mesmo que o trabalho termine antes da hora completa. O orçamento explica o que está incluído e o que depende de materiais ou equipamentos.</p>
      `),
      section('Como é calculado o preço?', `
        ${ol([
          'Confirmamos o tipo de trabalho e o período em que é realizado.',
          'Aplicamos a tabela de mão de obra e deslocação correspondente.',
          'Definimos o âmbito e os materiais ou equipamentos considerados.',
          'Apresentamos o orçamento por escrito antes de começar.'
        ])}
        <p>Não há zonas de preço nem preço ao quilómetro. A deslocação tem um valor fixo por período, dentro da cobertura definida.</p>
      `),
      section('Existem taxas escondidas?', `
        <p>Não. A tabela acima é a referência de mão de obra e deslocação. O orçamento por escrito apresenta o âmbito e os valores aplicáveis.</p>
        <p>Se o trabalho exigir uma alteração ao âmbito, explicamos a razão e o impacto antes de avançar. Não acrescentamos valores que não estejam explicados.</p>
        <p>A hora começada é devida. A deslocação é devida quando é realizada. Estas condições são explicadas antes da intervenção.</p>
      `),
      zonesSection('A tabela aplica-se em toda a área de trabalho, em Trás-os-Montes.'),
      section('O que pode alterar o valor final?', `
        <p>O valor final pode variar com o âmbito, o estado da instalação e os materiais ou equipamentos necessários. Essas variáveis são identificadas no orçamento.</p>
        ${ul([
          'Número de pontos de água ou de esgoto a instalar.',
          'Necessidade de adaptar tubagens ou ligações existentes.',
          'Equipamento escolhido e condições do local.',
          'Trabalhos adicionais pedidos durante a intervenção.'
        ])}
        <p>Qualquer alteração é explicada antes de ser executada. O objetivo é que o valor final corresponda ao que foi acordado por escrito.</p>
      `)
    ],
    faqs: [
      { q: 'Qual é o preço por hora?', a: 'Em dias úteis, entre as 09:00 e as 18:00, a mão de obra é de 70 €/hora. À noite, aos fins de semana e feriados, é de 100 €/hora. A hora começada é devida.' },
      { q: 'Quanto custa a deslocação?', a: 'Em dias úteis, entre as 09:00 e as 18:00, a deslocação é de 30 €. À noite, aos fins de semana e feriados, é de 50 €. A deslocação é devida quando é realizada.' },
      { q: 'Os valores incluem IVA?', a: 'Sim. Todos os valores são TTC, com IVA incluído. Não apresentamos uma tabela separada com valores sem imposto.' },
      { q: 'Há preço ao quilómetro?', a: 'Não. A deslocação tem um valor fixo por período. Não usamos zonas de preço nem preço ao quilómetro.' },
      { q: 'O orçamento é sempre por escrito?', a: 'Sim. O orçamento por escrito é confirmado antes de qualquer intervenção. Se o âmbito mudar, explicamos o impacto antes de avançar.' }
    ],
    related: [
      ['/contactos', 'Contactos e pedido de orçamento'],
      ['/zona-intervencao', 'Zona de intervenção'],
      ['/perguntas-frequentes', 'Perguntas frequentes'],
      ...commonRelated.slice(0, 4)
    ]
  }
];

function extractScripts(html, predicate) {
  const scripts = html.match(/<script\b[^>]*>[\s\S]*?<\/script>/gi) || [];
  return scripts.filter((script) => !/application\/ld\+json/i.test(script) && predicate(script));
}

function trackingFragments() {
  const seed = fs.readFileSync(TRACKING_SEED, 'utf8');
  const consentDefault = extractScripts(seed, (s) => s.includes('consent-default-denied')).join('\n');
  const banner = extractScripts(seed, (s) => s.includes('BANNER-cnr-v1')).join('\n');
  const ctaStack = extractScripts(seed, (s) => s.includes('data-cta-stack="v1"')).join('\n');
  return [consentDefault, banner, ctaStack].filter(Boolean).join('\n');
}

function jsonLd(page) {
  const pageUrl = `${DOMAIN}${page.path}`;
  const breadcrumbItems = page.path === '/'
    ? [{ '@type': 'ListItem', position: 1, name: 'Início', item: `${DOMAIN}/` }]
    : [
        { '@type': 'ListItem', position: 1, name: 'Início', item: `${DOMAIN}/` },
        { '@type': 'ListItem', position: 2, name: page.h1, item: pageUrl }
      ];
  return JSON.stringify({
    '@context': 'https://schema.org',
    '@graph': [
      {
        '@type': ['Plumber', 'LocalBusiness'],
        '@id': `${DOMAIN}/#organization`,
        name: 'Norte Reparos',
        url: `${DOMAIN}/`,
        telephone: PHONE,
        email: EMAIL,
        image: OG_IMAGE,
        priceRange: '70–100 €/hora; deslocação 30–50 €; TTC',
        address: {
          '@type': 'PostalAddress',
          addressRegion: 'Trás-os-Montes',
          addressCountry: 'PT'
        },
        areaServed: [
          { '@type': 'AdministrativeArea', name: 'Trás-os-Montes' },
          { '@type': 'Country', name: 'Portugal' }
        ],
        contactPoint: {
          '@type': 'ContactPoint',
          telephone: PHONE,
          contactType: 'customer service',
          areaServed: 'PT',
          availableLanguage: 'Portuguese'
        },
        sameAs: [
          'https://eletricista-norte-reparos.pt',
          'https://canalizador-urgente.pt',
          'https://eletricista-urgente.pt'
        ]
      },
      {
        '@type': 'WebSite',
        '@id': `${DOMAIN}/#website`,
        url: `${DOMAIN}/`,
        name: 'Norte Reparos',
        inLanguage: 'pt-PT',
        publisher: { '@id': `${DOMAIN}/#organization` }
      },
      {
        '@type': 'WebPage',
        '@id': `${pageUrl}#webpage`,
        url: pageUrl,
        name: page.title,
        description: page.description,
        inLanguage: 'pt-PT',
        isPartOf: { '@id': `${DOMAIN}/#website` },
        about: { '@id': `${pageUrl}#service` },
        primaryImageOfPage: { '@type': 'ImageObject', url: OG_IMAGE }
      },
      {
        '@type': 'Service',
        '@id': `${pageUrl}#service`,
        name: page.serviceName,
        serviceType: page.serviceType,
        provider: { '@id': `${DOMAIN}/#organization` },
        areaServed: { '@type': 'AdministrativeArea', name: 'Trás-os-Montes' },
        offers: {
          '@type': 'Offer',
          priceCurrency: 'EUR',
          description: 'Mão de obra: 70 €/hora em dias úteis das 09:00 às 18:00; 100 €/hora à noite, fins de semana e feriados. Deslocação: 30 € ou 50 €. Valores TTC, IVA incluído.',
          priceSpecification: [
            { '@type': 'UnitPriceSpecification', price: '70', priceCurrency: 'EUR', unitText: 'HORA', description: 'Dias úteis, 09:00–18:00' },
            { '@type': 'UnitPriceSpecification', price: '30', priceCurrency: 'EUR', unitText: 'DESLOCAÇÃO', description: 'Dias úteis, 09:00–18:00' },
            { '@type': 'UnitPriceSpecification', price: '100', priceCurrency: 'EUR', unitText: 'HORA', description: 'Noite, fins de semana e feriados' },
            { '@type': 'UnitPriceSpecification', price: '50', priceCurrency: 'EUR', unitText: 'DESLOCAÇÃO', description: 'Noite, fins de semana e feriados' }
          ]
        }
      },
      {
        '@type': 'FAQPage',
        '@id': `${pageUrl}#faq`,
        mainEntity: page.faqs.map((f) => ({
          '@type': 'Question',
          name: f.q,
          acceptedAnswer: { '@type': 'Answer', text: f.a }
        }))
      },
      {
        '@type': 'BreadcrumbList',
        '@id': `${pageUrl}#breadcrumb`,
        itemListElement: breadcrumbItems
      }
    ]
  });
}

// Pilote design accueil (2026-12-18) : styles limités à body.home, aucun texte ni lien modifié.
// Couleurs : DESIGN_SYSTEM.md (canalizador). Polices système : pas de requête Google avant consentement.
const SITE_CSS = `
<style>
@font-face{font-family:Poppins;font-style:normal;font-weight:400;font-display:swap;src:url(/fonts/poppins-400.woff2) format("woff2")}
@font-face{font-family:Poppins;font-style:normal;font-weight:600;font-display:swap;src:url(/fonts/poppins-600.woff2) format("woff2")}
@font-face{font-family:Poppins;font-style:normal;font-weight:700;font-display:swap;src:url(/fonts/poppins-700.woff2) format("woff2")}
@font-face{font-family:Poppins;font-style:normal;font-weight:900;font-display:swap;src:url(/fonts/poppins-900.woff2) format("woff2")}
.nr{--brand:#1E5F8C;--brand-dark:#144865;--tint:#EAF2F8;--ink:#16191D;--muted:#5B6470;--bg:#F4F5F7;--line:#E3E6EA;font-family:Poppins,system-ui,-apple-system,"Segoe UI",Arial,sans-serif;background:var(--bg);color:var(--ink)}
.nr .wrap{max-width:1200px;padding:0 1.25rem}
.nr .site-header{background:#fff;color:var(--ink);box-shadow:0 1px 3px rgba(0,0,0,.08);border-bottom:0}
.nr .brand,.nr .site-header nav a{color:var(--ink);font-weight:600}
.nr .site-header nav a:hover{color:var(--brand)}
.nr .brand-mark{background:var(--brand);color:#fff;border-radius:10px}
.nr .header-phone{background:var(--brand);color:#fff;min-height:44px;display:inline-flex;align-items:center;padding:.6rem 1.2rem;border-radius:999px;font-weight:700;box-shadow:0 4px 14px rgba(30,95,140,.35)}
.nr .hero{position:relative;text-align:center;padding:4.5rem 0 4rem;background:linear-gradient(135deg,var(--brand-dark) 0%,var(--brand) 100%)}
.home .hero{padding:6rem 0 5rem;background-color:var(--brand-dark);background-image:linear-gradient(180deg,rgba(0,0,0,.62),rgba(20,72,101,.78)),url(/images/home/hero-canalizador.jpg);background-image:linear-gradient(180deg,rgba(0,0,0,.62),rgba(20,72,101,.78)),image-set(url(/images/home/hero-canalizador.webp) type("image/webp"),url(/images/home/hero-canalizador.jpg) type("image/jpeg"));background-size:cover;background-position:center}
.nr .hero .wrap{display:flex;flex-direction:column;align-items:center}
.nr:not(.home) .hero h1{font-size:clamp(2rem,4.6vw,3.4rem)}
.nr .breadcrumb{max-width:1200px;padding:0 1.25rem}
.nr .eyebrow{display:inline-block;text-transform:none;letter-spacing:0;font-size:.95rem;font-weight:600;color:#fff;background:rgba(30,95,140,.85);border:1px solid rgba(255,255,255,.25);padding:.45rem 1.1rem;border-radius:999px;margin:0 0 1.4rem}
.nr .hero h1{font-size:clamp(2.3rem,6vw,4.4rem);line-height:1.05;font-weight:900;letter-spacing:-.02em;max-width:980px;margin:0 auto 1.4rem;color:#fff;background:linear-gradient(180deg,#fff 30%,#BFDDF2);-webkit-background-clip:text;background-clip:text;-webkit-text-fill-color:transparent}
.nr .answer{font-size:1.2rem;line-height:1.6;max-width:760px;margin:0 auto 2.2rem;color:#E6EEF4}
.nr .cta-row{gap:1rem;justify-content:center}
.nr .button{min-height:58px;display:inline-flex;align-items:center;justify-content:center;padding:0 2rem;border-radius:14px;font-size:1.1rem;font-weight:700;background:var(--brand);color:#fff;box-shadow:0 8px 24px rgba(0,0,0,.25);transition:transform .15s}
.nr .button:hover{transform:translateY(-2px)}
.nr .button.whatsapp{background:rgba(255,255,255,.1);color:#fff;border:2px solid #fff;box-shadow:none}
.nr .trust{margin-top:2.6rem;gap:1rem;justify-content:center;font-size:.95rem;color:#fff}
.nr .trust li{background:rgba(255,255,255,.1);border:1px solid rgba(255,255,255,.2);border-radius:16px;padding:.9rem 1.2rem;backdrop-filter:blur(6px);-webkit-backdrop-filter:blur(6px)}
.nr .content{padding:3rem 1.25rem 4rem}
.nr .card{background:#fff;border:0;border-radius:20px;box-shadow:0 4px 20px rgba(0,0,0,.06);padding:2.4rem 2rem;margin:0 0 1.6rem}
.nr .card h2{color:var(--ink);text-align:center;font-size:clamp(1.7rem,3.4vw,2.4rem);line-height:1.15;font-weight:900;letter-spacing:-.01em;margin:0 0 1.4rem}
.nr .card>p,.nr .card>ul,.nr .card>ol,.nr .card>h3{max-width:780px;margin-left:auto;margin-right:auto;font-size:1.05rem;line-height:1.7}
.nr .card ol li::marker{color:var(--brand);font-weight:700}
.nr .service-grid{grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:1.2rem;margin:1.6rem 0}
.nr .service-card{background:#fff;border:1px solid var(--line);border-radius:18px;padding:1.6rem;gap:.5rem;box-shadow:0 2px 10px rgba(0,0,0,.04);transition:transform .15s,box-shadow .15s,border-color .15s}
.nr .service-card strong{font-size:1.15rem;font-weight:700;color:var(--brand-dark)}
.nr .service-card span{font-size:.95rem;color:var(--muted)}
.nr .service-card:hover{transform:translateY(-3px);border-color:var(--brand);box-shadow:0 10px 28px rgba(30,95,140,.15)}
.nr table{max-width:820px;margin-left:auto;margin-right:auto;background:#fff;border-radius:14px;overflow:hidden}
.nr th{background:var(--tint);color:var(--brand-dark)}
.nr td:nth-child(2),.nr td:nth-child(3){font-size:1.2rem;font-weight:700;color:var(--brand-dark);white-space:nowrap}
.nr .faq h3{color:var(--ink);font-size:1.08rem;font-weight:700}
.nr .links a{color:var(--brand);font-weight:600}
.nr .site-footer{background:var(--ink)}
.nr .sticky-cta{background:var(--brand-dark)}
@media(max-width:640px){.nr .hero{padding:3.2rem 0 2.8rem}.nr .button{width:100%}.nr .trust{flex-direction:column;align-items:stretch}.nr .card{padding:1.6rem 1.1rem;border-radius:16px}}
</style>`;

function render(page, tracking) {
  const pageUrl = `${DOMAIN}${page.path}`;
  const breadcrumb = page.path === '/'
    ? ''
    : `<nav class="breadcrumb" aria-label="Breadcrumb"><a href="/">Início</a><span aria-hidden="true">/</span><span>${esc(page.h1)}</span></nav>`;
  const nav = `
    <header class="site-header">
      <div class="wrap header-inner">
        <a class="brand" href="/" aria-label="Norte Reparos — página inicial"><span class="brand-mark">NR</span><span>Norte Reparos<small>Canalização · Trás-os-Montes</small></span></a>
        <nav aria-label="Navegação principal">
          <a href="/deteccao-fugas">Deteção de fugas</a>
          <a href="/camera-inspecao-canalizacao">Inspeção câmara</a>
          <a href="/instalacao-esquentadores">Esquentadores</a>
          <a href="/precos">Preços</a>
          <a href="/zona-intervencao">Zona</a>
        </nav>
        <a class="header-phone" href="tel:${PHONE}">${PHONE_DISPLAY}</a>
      </div>
    </header>`;
  const hero = `
    <section class="hero">
      <div class="wrap">${page.bandeau ? `
        <div class="cnr-bandeau cnr-bandeau--${page.bandeau}" aria-hidden="true"></div>` : ''}
        <p class="eyebrow">${esc(page.eyebrow || 'Instalação · Manutenção')}</p>
        <h1>${esc(page.h1)}</h1>
        <p class="answer">${esc(page.answer)}</p>
        <div class="cta-row">
          <a class="button" href="tel:${PHONE}">Ligar ${PHONE_DISPLAY}</a>
          <a class="button whatsapp" href="https://wa.me/${WHATSAPP}">Pedir por WhatsApp</a>
        </div>
        <ul class="trust">
          <li>Orçamento por escrito</li>
          <li>Valores TTC, IVA incluído</li>
          <li>Disponibilidade confirmada por telefone</li>
        </ul>
      </div>
    </section>`;
  const footer = `
    <footer class="site-footer">
      <div class="wrap footer-grid">
        <div>
          <strong>Norte Reparos</strong>
          <p>Deteção de fugas e canalização em Trás-os-Montes.</p>
          <p>Valores TTC, IVA incluído.</p>
        </div>
        <div>
          <strong>Serviços</strong>
          <ul>
            <li><a href="/deteccao-fugas">Deteção de fugas</a></li>
            <li><a href="/camera-inspecao-canalizacao">Inspeção com câmara</a></li>
            <li><a href="/instalacao-esquentadores">Esquentadores</a></li>
          </ul>
        </div>
        <div>
          <strong>Confiança</strong>
          <ul>
            <li><a href="/sobre">Sobre</a></li>
            <li><a href="/zona-intervencao">Zona de intervenção</a></li>
            <li><a href="/perguntas-frequentes">Perguntas frequentes</a></li>
            <li><a href="/transparence-prix">Transparência de preços</a></li>
            <li><a href="/contactos">Contactos</a></li>
          </ul>
        </div>
        <div>
          <strong>Contacto</strong>
          <p><a href="tel:${PHONE}">${PHONE_DISPLAY}</a></p>
          <p><a href="https://wa.me/${WHATSAPP}">WhatsApp</a></p>
          <p>Seguro de responsabilidade civil profissional até 50.000 €.</p>
        </div>
      </div>${page.slug === 'home' ? homeMaillageSection() : ''}
      <div class="wrap legal">
        <p>© 2026 Norte Reparos. Conteúdo em português europeu. As condições de cada intervenção são confirmadas por escrito.</p>
      </div>
    </footer>
    <div class="sticky-cta"><a href="tel:${PHONE}">Ligar</a><a class="wa" href="https://wa.me/${WHATSAPP}">WhatsApp</a></div>`;
  const schema = jsonLd(page);
  return `<!doctype html>
<html lang="pt-PT">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>${esc(page.title)}</title>
<meta name="description" content="${esc(page.description)}">
<meta name="robots" content="index,follow">
<meta name="cnr-socle" content="v1">
<link rel="canonical" href="${pageUrl}">
<link rel="alternate" hreflang="pt-PT" href="${pageUrl}">
<meta name="theme-color" content="#0e7490">
<meta property="og:title" content="${esc(page.title)}">
<meta property="og:description" content="${esc(page.description)}">
<meta property="og:url" content="${pageUrl}">
<meta property="og:type" content="website">
<meta property="og:locale" content="pt_PT">
<meta property="og:site_name" content="Norte Reparos">
<meta property="og:image" content="${OG_IMAGE}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="${esc(page.title)}">
<meta name="twitter:description" content="${esc(page.description)}">
<meta name="twitter:image" content="${OG_IMAGE}">
<link rel="icon" type="image/svg+xml" href="/favicon.svg">
<link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png">
<script src="/counter.js" defer></script>
<script type="application/ld+json">${schema}</script>
${tracking}${page.bandeau ? '\n<link rel="stylesheet" href="/cnr-bandeau.css">' : ''}
</head>
<body class="${page.slug === 'home' ? 'nr home' : 'nr'}">
${nav}
${breadcrumb}
${hero}
<main id="conteudo">
  <div class="wrap content">
    ${page.sections.join('\n')}
    ${faqSection(page.faqs)}
    ${relatedSection(page.related)}
  </div>
</main>
${footer}
<script>
(function(){
  function bind(){
    document.querySelectorAll('a[href^="tel:"]').forEach(function(a){a.addEventListener('click',function(){if(window.trackTelClick)window.trackTelClick('${PHONE}');});});
    document.querySelectorAll('a[href*="wa.me/"]').forEach(function(a){a.addEventListener('click',function(){if(window.trackWhatsAppClick)window.trackWhatsAppClick('${page.slug}');});});
  }
  if(document.readyState==='loading'){document.addEventListener('DOMContentLoaded',bind);}else{bind();}
})();
</script>
<style>
:root{--brand:#0e7490;--brand-dark:#155e75;--ink:#17202a;--muted:#4b5563;--bg:#f5f7f9;--card:#fff;--line:#d7dee3;--wa:#15803d}
*{box-sizing:border-box}html{scroll-behavior:smooth}body{margin:0;font-family:Inter,system-ui,-apple-system,"Segoe UI",Roboto,Arial,sans-serif;background:var(--bg);color:var(--ink);line-height:1.65}
a{color:var(--brand);text-decoration-thickness:.08em;text-underline-offset:.15em}
.wrap{max-width:1080px;margin:0 auto;padding:0 1rem}
.site-header{background:var(--brand);color:#fff;position:sticky;top:0;z-index:50;box-shadow:0 2px 10px #0002}
.header-inner{display:flex;align-items:center;gap:1rem;min-height:72px;flex-wrap:wrap}
.brand{display:flex;align-items:center;gap:.65rem;color:#fff;text-decoration:none;font-weight:800;line-height:1.1}
.brand-mark{display:grid;place-items:center;width:40px;height:40px;border-radius:10px;background:#fff;color:var(--brand);font-size:.95rem}
.brand small{display:block;font-size:.7rem;font-weight:500;opacity:.9;margin-top:.15rem}
.site-header nav{display:flex;gap:.85rem;flex-wrap:wrap;font-size:.88rem;margin-left:auto}
.site-header nav a{color:#fff;text-decoration:none;opacity:.95}
.site-header nav a:hover{text-decoration:underline}
.header-phone{background:#fff;color:var(--brand);padding:.55rem .8rem;border-radius:8px;text-decoration:none;font-weight:800;font-size:.9rem;white-space:nowrap}
.breadcrumb{max-width:1080px;margin:1rem auto 0;padding:0 1rem;font-size:.85rem;color:var(--muted);display:flex;gap:.5rem;flex-wrap:wrap}
.breadcrumb a{color:var(--brand)}
.hero{background:linear-gradient(135deg,var(--brand),var(--brand-dark));color:#fff;padding:2.6rem 0 2rem}
.hero h1{font-size:clamp(1.9rem,5vw,3.1rem);line-height:1.12;margin:.35rem 0 1rem;max-width:900px}
.eyebrow{text-transform:uppercase;letter-spacing:.12em;font-size:.75rem;font-weight:800;opacity:.9;margin:0}
.answer{font-size:1.1rem;max-width:820px;margin:0 0 1.3rem}
.cta-row{display:flex;gap:.7rem;flex-wrap:wrap}
.button{display:inline-block;background:#fff;color:var(--brand);padding:.8rem 1rem;border-radius:8px;text-decoration:none;font-weight:800}
.button.whatsapp{background:var(--wa);color:#fff}
.trust{list-style:none;padding:0;margin:1.4rem 0 0;display:flex;gap:1rem;flex-wrap:wrap;font-size:.88rem}
.trust li::before{content:"✓";font-weight:900;margin-right:.35rem}
.content{padding:1.2rem 0 2rem}
.card{background:var(--card);border-radius:12px;padding:1.25rem;margin:1rem 0;box-shadow:0 2px 10px #0000000d}
.card h2{color:var(--brand-dark);font-size:1.35rem;line-height:1.25;margin:.1rem 0 .8rem}
.card h3{font-size:1.05rem;margin:1.1rem 0 .4rem}
.card p{margin:.55rem 0}
.card ul,.card ol{margin:.6rem 0 .8rem;padding-left:1.3rem}
.card li{margin:.3rem 0}
table{width:100%;border-collapse:collapse;margin:.8rem 0}
caption{text-align:left;font-weight:700;padding:.2rem 0 .5rem}
th,td{padding:.7rem;border:1px solid var(--line);text-align:left;vertical-align:top}
th{background:#eaf4f6}
.service-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:.8rem;margin:1rem 0}
.service-card{display:flex;flex-direction:column;gap:.25rem;background:#f0f9fb;border:1px solid #cfe7ec;border-radius:10px;padding:.9rem;text-decoration:none;color:var(--ink)}
.service-card strong{color:var(--brand-dark)}
.service-card span{font-size:.9rem;color:var(--muted)}
.service-card:hover{border-color:var(--brand)}
.faq h3{color:var(--brand-dark)}
.links{columns:2;column-gap:1.5rem}
.site-footer{background:#16232d;color:#fff;margin-top:2rem;padding:2rem 0 1rem}
.footer-grid{display:grid;grid-template-columns:1.2fr 1fr 1fr 1.2fr;gap:1.2rem}
.site-footer strong{display:block;margin-bottom:.5rem}
.site-footer p{margin:.35rem 0;font-size:.9rem;color:#d7e2e8}
.site-footer ul{list-style:none;padding:0;margin:0;font-size:.9rem}
.site-footer li{margin:.3rem 0}
.site-footer a{color:#fff}
.legal{border-top:1px solid #ffffff26;margin-top:1.2rem;padding-top:.8rem;font-size:.8rem;color:#b8c7d0}
.sticky-cta{display:none}
@media(max-width:820px){.footer-grid{grid-template-columns:1fr 1fr}.site-header nav{order:3;width:100%;margin-left:0;gap:.7rem}.header-phone{margin-left:auto}}
@media(max-width:640px){.header-inner{padding:.6rem 0}.brand small{display:none}.hero{padding:1.8rem 0 1.5rem}.card{padding:1rem}.links{columns:1}.footer-grid{grid-template-columns:1fr}.sticky-cta{display:flex;position:fixed;left:0;right:0;bottom:0;background:var(--brand);padding:.55rem;gap:.5rem;z-index:100}.sticky-cta a{flex:1;text-align:center;background:#fff;color:var(--brand);padding:.7rem;border-radius:8px;text-decoration:none;font-weight:800}.sticky-cta a.wa{background:var(--wa);color:#fff}body{padding-bottom:64px}th,td{font-size:.86rem;padding:.55rem}}
</style>${SITE_CSS}
</body>
</html>`;
}

const tracking = trackingFragments();
for (const page of pages) {
  fs.writeFileSync(path.join(PUBLIC, page.file), render(page, tracking).replace(/[ \t]+$/gm, '') + '\n');
  console.log(`WROTE ${page.path} -> client/public/${page.file}`);
}
