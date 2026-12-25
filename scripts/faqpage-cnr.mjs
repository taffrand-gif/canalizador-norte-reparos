// Rendu pur partagé : aucune écriture, aucune génération de page.
export function renderFaqCnr(page, version = '20261225') {
  const escapeHtml = (value) => value.replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const schema = {
    '@context': 'https://schema.org',
    '@type': 'FAQPage',
    mainEntity: page.faqs.map(({ question, answer }) => ({
      '@type': 'Question', name: question,
      acceptedAnswer: { '@type': 'Answer', text: answer },
    })),
  };
  const json = JSON.stringify(schema).replace(/[<>]/g, (c) => c === '<' ? '\\u003c' : '\\u003e');
  const script = `<script type="application/ld+json" data-cnr-faqpage="${version}">${json}</script>`;
  const details = page.faqs.map(({ question, answer }) => `<details><summary>${escapeHtml(question)}</summary><p>${escapeHtml(answer)}</p></details>`).join('');
  const section = `<section id="faq" class="cnr-faqpage" data-cnr-faqpage="${version}" aria-labelledby="cnr-faq-title"><h2 id="cnr-faq-title">Perguntas frequentes</h2>${details}</section>`;
  return { script, section, json };
}

// Lecture pure du TSX : aucun rendu navigateur, aucune exécution du prérendu complet.
export function materializeFaqComponents(tsx, catalog, version = '20261225') {
  let body = tsx;
  const jsonLds = [];
  for (const match of tsx.matchAll(/<FAQSection\b[^>]*faqs=\{faqCatalog\[['"]([^'"]+)['"]\]\.faqs\}[\s\S]*?\/>/g)) {
    const page = catalog.pages[match[1]];
    if (!page) throw new Error(`FAQ catalogue inconnu : ${match[1]}`);
    const rendered = renderFaqCnr(page, version);
    body = body.replace(match[0], rendered.section.replace(rendered.script, ''));
    jsonLds.push(rendered.json);
  }
  return { body, jsonLds };
}
