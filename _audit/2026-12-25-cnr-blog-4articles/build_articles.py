#!/usr/bin/env python3
"""Build the four scoped CNR articles using the existing static blog shell."""
from pathlib import Path
import argparse, html, json, re

ROOT = Path(__file__).resolve().parents[2]
DOMAIN = 'https://canalizador-norte-reparos.pt'
DATE = '2026-12-25'

ARTICLES = [
{
 'slug': 'desentupir-cano-casa',
 'title': 'Desentupir cano: o que fazer antes de chamar | Norte Reparos',
 'description': 'Desentupir cano em casa começa por identificar o ponto afetado e evitar movimentos arriscados. Veja o diagnóstico e quando pedir ajuda.',
 'faq_title': 'Perguntas sobre canos entupidos em casa',
 'body': '''
 <p>Um cano entupido pode atrasar a utilização de uma torneira, uma máquina ou um ralo. O primeiro passo é perceber onde a água deixa de escoar. Um problema limitado ao lava-loiça pede uma abordagem diferente de uma descarga que regurgita em vários pontos. Resolver um entupimento em casa começa por reunir essa informação, não por despejar vários produtos.</p>
 <p>Norte Reparos trabalha em canalização em Trás-os-Montes. A avaliação de uma obstrução inclui o ponto de entrada, o tipo de água e as tentativas já realizadas. Este guia explica o que pode fazer antes de contactar a nossa equipa e quais são os limites das soluções domésticas.</p>
 <div class="info-box"><strong>Antes de qualquer intervenção profissional:</strong> orçamento por escrito antes de qualquer intervenção, sem surpresas na fatura. As situações de diagnóstico não urgente podem ser descritas para avaliar a necessidade de inspeção.</div>
 <h2>1. Comece por identificar onde a água não escoa</h2>
 <p>Abra a torneira em causa e observe se a água fica parada, se desce devagar ou se volta a subir depois de parar a alimentação. Confirme se o problema continua com a torneira aberta numa pequena quantidade. Se o escoamento melhorar ao reduzir o caudal, pode existir uma restrição parcial, sem estar completamente bloqueado.</p>
 <h3>Uma abertura ou toda a instalação?</h3>
 <p>Teste apenas as aberturas relacionadas com o problema. Uma torneira de lavatório lenta, com as outras aberturas normais, aponta para a torneira, o flexível ou o sifão desse ponto. Uma redução em várias torneiras pode indicar a alimentação comum. Quando o problema aparece apenas no escoamento, os pontos alimentados pelo mesmo ramal também precisam de ser considerados.</p>
 <p>Não aumente a pressão para ver se o bloqueio desaparece. Uma vedação antiga ou uma ligação frágil pode começar a perder água. Mantenha a torneira fechada enquanto organiza a avaliação e evite usar máquinas naquela zona até compreender o alcance da obstrução.</p>
 <h2>2. O que pode fazer com segurança</h2>
 <p>As soluções abaixo servem para casos simples e acessíveis. Não são um tratamento para qualquer canalização. Se o entupimento ocorre depois de uma descarga, afecta a rede de esgoto ou se repete sem explicação, a origem pode estar fora da parte visível da instalação.</p>
 <h3>Num lava-loiça: verifique o sifão e a ligação da máquina</h3>
 <p>Coloque um recipiente sob o sifão para recolher a água. Desligue a máquina de lavar loiça da corrente antes de mexer nas ligações e feche a alimentação. Se o tubo for de rosca e estiver acessível, retire a água acumulada com cuidado. Pode haver uma obstrução na curva ou no ramal da máquina.</p>
 <p>Depois da limpeza, volte a montar todas as vedações e ligações e abra a torneira devagar. Verifique a existência de escorridos na junta. Não aperte uma peça plástica de forma excessiva e não use uma ferramenta improvisada que danifique a rosca. Se a peça estiver presa, deteriorada ou colada, pare e peça avaliação.</p>
 <h3>Num ralo: retire apenas o que está acessível</h3>
 <p>Use luvas e, se necessário, pinça as fibras e resíduos que ficam no topo do ralo. Não retire a grelha se estiver encaixada ou aparafusada de forma que não conhece. Água quente e detergente da loiça podem ajudar a amolecer pequenas quantidades de gordura. Escoe devagar e observe a reacção antes de acrescentar mais água.</p>
 <p>Não misture soda cáustica com vinagre, desinfectante ou outro produto. Os vapores podem ser perigosos e a mistura dificulta a intervenção. Não abra sifões numa casa de banho com pavimento escorregadio nem tente desapertar peças enterradas. O objectivo aqui é diagnosticar, não abrir a rede à força.</p>
 <h2>3. Sinais de que já precisa de ajuda</h2>
 <p>Contacte a nossa equipa se a água volta por outro ralo, a descarga deixa de funcionar ou o pavimento começa a acumular água. Água escura, odores persistentes e escoamento lento em toda a casa são informação importante. Guarde fotografias sem expor pessoas ou documentos e indique se houve obras recentes.</p>
 <p>Se existir uma descarga ou uma ligação a perder água, feche a alimentação do ponto se conseguir fazê-lo em segurança. Não desmonte a canalização nem introduza equipamento que agite águas residuais. Para transbordo imediato, procure ajuda sem continuar a testar: pode consultar <a href="/servicos">os serviços de canalização da Norte Reparos</a>. Uma descrição bem preparada também ajuda quem tiver de atender a situação.</p>
 <h2>4. O que perguntamos ao telefone</h2>
 <p>Indique que abertura está entupida, se a água está limpa ou suja, há quanto tempo o problema apareceu e se existem outros pontos afectados. Refira se foi uma tentativa isolada ou uma obstrução recorrente. Se houve utilização de produtos, diga quais foram, sem os juntar nem voltar a despejar.</p>
 <p>Uma fotografia do sifão acessível ou da ligação da máquina pode ajudar a organizar a informação. Não envie imagens de fugas perigosas ao tentar posicionar o telefone. A avaliação remota só é adequada quando a descrição e as fotografias permitem uma estimativa séria. O orçamento final depende do diagnóstico e da intervenção efectivamente necessária.</p>
 <p>Se já existirem várias aberturas paradas, diga isso logo no início. Não são necessárias tentativas adicionais para justificar um contacto. A localização e a situação operacional são confirmadas ao telefone, sem uma promessa de chegada baseada apenas na dificuldade descrita.</p>
 <h2>5. Como a nossa equipa procura a origem</h2>
 <p>Começamos por confirmar o ponto de entrada e o comportamento da instalação. Um acesso de inspeção pode permitir observar parte do percurso. Quando é pertinente, utilizamos câmara endoscópica para perceber se existe acumulação, objecto ou uma condição da própria canalização. A imagem ajuda a escolher a abordagem, mas não substitui a avaliação do contexto.</p>
 <p>Para canais com obstrução confirmada, a equipa pode utilizar máquina de desentupimento ou desobstrução por alta pressão, apenas quando tecnicamente indicado e conforme as condições da instalação. A alta pressão não é um método de deteção de fugas. Também não é adequada a todos os materiais ou a todos os bloqueios.</p>
 <p>Se for necessário retirar um objecto, desmontar um sifão ou abrir um acesso, explicamos o que está previsto. O tratamento de resíduos e as precauções de acesso fazem parte da intervenção. A origem e a solução proposta devem ser coerentes: um bloqueio no ramal não se corrige necessariamente pela simples limpeza da grelha do ralo.</p>
 <p>Depois do trabalho, verificamos o escoamento nos pontos pertinentes e comunicamos as limitações encontradas. Quando fica uma recomendação de utilização, explicamos o motivo. A disponibilidade dos equipamentos não é uma promessa de que todos serão usados nem de que o entupimento voltará a ocorrer.</p>
 <h2>6. Evitar que a mesma obstrução volte</h2>
 <p>Deixe arrefecer gorduras de cozinha antes de as colocar no lixo, em recipiente adequado. Não guarde grandes restos de comida no sifão nem utilize o lava-loiça como recipiente para acumulação. Mantenha o filtro em bom estado e retire resíduos regularmente. Isso reduz a quantidade de material que chega à canalização.</p>
 <p>Se o problema regressar sempre no mesmo ponto, assinale quando acontece e se coincide com o uso de uma máquina. Repetir desentupimentos sem conhecer a causa pode atrasar a correcção da instalação. Na análise do histórico, pode consultar <a href="/desentupimentos">os serviços de desentupimento da Norte Reparos</a>. Para o procedimento acessível de um ralo de duche, veja <a href="/tuto/como-desentupir-ralo-duche">o guia de limpeza do ralo de duche</a>.</p>
 <p>Um entupimento não é, por si só, uma prova de fuga. Se existir humidade ou consumo não explicado, essa avaliação precisa de ser separada. O <a href="/arranjo-fugas-agua">diagnóstico de fugas de água</a> procura a origem da perda. Antes de misturar as duas hipóteses, confirme os sinais e descreva-os à equipa.</p>
 ''',
 'faqs': [
  ('Devo despejar produtos para ver se o cano resolve?', 'Não é necessário. Para um bloqueio acessível, pode retirar resíduos e verificar o sifão com segurança. Não misture químicos e não continue a testar uma instalação que devolve água.'),
  ('Posso usar a máquina de lavar loiça com o escoamento lento?', 'Evite utilizá-la até perceber a causa. A máquina pode acumular água no seu ramal e agravar o problema. Verifique também a ligação e o estado do flexível antes de retomar a utilização.'),
  ('Quando um entupimento passa a ser urgente?', 'Quando existe transbordo, água suja a entrar em outros pontos ou uma ligação a perder água. Afaste as pessoas dessa zona e procure ajuda. A descrição da situação ajuda a encaminhar o pedido.'),
  ('O que devo enviar para pedir uma estimativa?', 'Envie uma descrição dos pontos afectados e, se forem seguros de obter, fotografias da ligação visível. Indique o que já tentou sem voltar a manipular produtos ou canalizações.')
 ]
},
{
 'slug': 'sanita-entupida-causas-ajuda',
 'title': 'Sanita entupida: causas e quando pedir apoio | Norte Reparos',
 'description': 'Uma sanita entupida exige primeiros passos simples e seguros. Saiba reconhecer as causas, preparar o contacto e entender a intervenção profissional.',
 'faq_title': 'Perguntas frequentes sobre uma sanita entupida',
 'body': '''
 <p>Uma sanita entupida pode deixar a casa de banho fora de uso. Antes de repetir descargas, é preciso confirmar se a água sobe, se apenas escoa devagar ou se existem outros pontos afectados. O tipo de comportamento ajuda a distinguir uma obstrução local de uma restrição mais adiante no ramal.</p>
 <p>A Norte Reparos presta serviços de canalização em Trás-os-Montes. A avaliação de uma sanita entupida considera o funcionamento da descarga, os objectos que podem ter entrado e a possibilidade de o problema atingir outros equipamentos. Comece por proteger a casa de banho e recolher informação útil para a nossa equipa.</p>
 <div class="info-box"><strong>Antes da intervenção:</strong> a nossa equipa explica o diagnóstico e apresenta orçamento por escrito antes de qualquer intervenção, sem surpresas na fatura.</div>
 <h2>1. Primeiros passos numa sanita entupida</h2>
 <p>Pare de descarregar quando a água estiver perto da borda. Confirme se existe uma válvula de alimentação acessível e feche-a se for necessário para impedir que o autoclismo continue a encher. Se já houver transbordo, mantenha distância e proteja o acesso à casa de banho.</p>
 <h3>Proteja a casa antes de tentar limpar</h3>
 <p>Coloque um recipiente largo ou panos debaixo das zonas onde existe risco de escorrer. Lave as mãos depois de qualquer contacto e mantenha os utensílios fora da cozinha. Não utilize a sanita como destino de águas sujas recolhidas. Se estiver num edifício, evite continuar a usar equipamentos que devolvem água para o chão.</p>
 <p>Se a água atingir um aparelho eléctrico, não entre na zona nem utilize tomadas próximas. Peça ajuda adequada e informe a equipa de assistência da existência de água. Não tente tirar um objecto introduzindo as mãos na ligação de escoamento: é um local não acessível e perigoso.</p>
 <h2>2. Causas frequentes e sinais distintos</h2>
 <h3>Resíduos e objectos que não se desfazem</h3>
 <p>Papel em quantidade excessiva, toalhitas húmidas, pensos, cotonetes e pequenos objectos podem criar uma obstrução. Mesmo um produto anunciado como biodegradável pode permanecer intacto durante a passagem pela instalação. A designação do produto não garante que seja adequado àquela sanita.</p>
 <p>Um objecto sólido provoca muitas vezes um bloqueio súbito. Se sabe que algo foi introduzido, diga-o ao profissional. Não tente expulsá-lo com pressão improvisada nem usar uma sanita com bloqueio repetido. A identificação do material altera a escolha da abordagem.</p>
 <h3>Calcário e redução gradual do escoamento</h3>
 <p>Uma sanita que esvazia cada vez mais devagar pode ter acumulação de minerais no percurso ou no sifão integrado. Este sinal é diferente de uma descarga que funciona normalmente e de repente deixa de escoar. O histórico ajuda a distinguir acumulação de um objecto recente.</p>
 <p>Não assuma que toda a demora resulta de calcário. Um objecto parcialmente solto ou um problema na ligação também pode produzir o mesmo sintoma. O diagnóstico precisa de observar a instalação, não apenas o aspecto interior da bacia.</p>
 <h3>Problema na ligação ou no ramal comum</h3>
 <p>Se o lavatório e o ralo de duche também devolvem água quando descarrega a sanita, a obstrução pode estar adiante da ligação individual. O problema pode afectar um ramal comum do edifício. Não retira a sanita nem desmonta peças para tentar confirmar esta hipótese.</p>
 <p>Numa instalação antiga, alterações de traçado ou uma ligação degradada podem contribuir para o problema. Não é possível definir a causa só pela idade do edifício. Registe quando o episódio começou e se houve obras, equipamentos novos ou outros serviços afectados.</p>
 <h2>3. A ventosa doméstica: o que fazer e quando parar</h2>
 <p>Para um bloqueio simples, uma ventosa de borracha própria para sanita pode ajudar. Aguarde até a água assentar num nível que permita trabalhar sem transbordar. Coloque a ventosa sobre a saída da bacia e verifique se a borracha forma uma vedação adequada.</p>
 <p>Faça movimentos controlados de compressão e tracção, sem força excessiva sobre a porcelana. Mantenha as outras aberturas da casa de banho tapadas se estiverem a libertar água e houver uma obstrução comum. Se houver líquido, odores ou uma vedação fraca, interrompa a tentativa.</p>
 <p>Depois de libertar a ventosa, deixe a água assentar antes de verificar o escoamento. Não junte água para testar enquanto ainda está próxima da borda. Se a água continuar a subir, não repita descargas em série e não partilhe o utensílio antes de o lavar.</p>
 <h3>O que não fazer numa sanita entupida</h3>
 <p>Não despeje ácido, soda cáustica ou misturas de produtos sem instruções adequadas à sanita e à canalização. Não introduza arame, cabides ou varões improvisados: podem riscar a superfície e danificar o percurso interno. Uma mangueira doméstica também pode empurrar resíduos e provocar escorridos.</p>
 <p>Se a tentativa simples não resolver, pare. Não é necessário continuar durante muito tempo nem insistir em várias técnicas. O bloqueio pode estar inacessível e requerer equipamento adequado, sem que isso seja uma falha de quem utilizou a sanita.</p>
 <h2>4. O que dizer quando contacta a nossa equipa</h2>
 <p>Informe se a água escoa devagar ou volta a subir. Refira se já houve transbordo e se existem outros pontos parados. Indique se a sanita é de ligação acessível ou de encastrar e se o pavimento ou a parede estão a ficar húmidos. Não desmonte peças para responder a estas perguntas.</p>
 <p>Quando for seguro, junte uma fotografia do nível de água e de um acesso de inspeção já existente. Não introduza a câmara do telefone na ligação de resíduos. Guarde as embalagens dos produtos usados, sem os misturar, para transmitir o nome se a nossa equipa precisar dessa informação.</p>
 <p>Atendimento telefónico 24h/24, 7 dias por semana. A disponibilidade e a janela de chegada são confirmadas por telefone, conforme a localização e a situação operacional. A urgência, se houver, deve ser descrita desde o início, sem esperar que a tentativa doméstica seja concluída.</p>
 <h2>5. O que faz o profissional numa sanita entupida</h2>
 <p>A nossa equipa confirma o comportamento do escoamento e verifica o estado do acesso. Pode ser necessário desmontar a sanita para chegar à ligação ou retirar um objecto. Uma câmara endoscópica pode ajudar a inspeccionar a canalização quando existe um acesso adequado; não substitui o acesso necessário para retirar uma peça obstruída.</p>
 <p>Máquina de desentupimento e alta pressão podem ser utilizadas conforme o diagnóstico e as condições das canalizações. A alta pressão é para desobstrução de canalizações, não para deteção de fugas. A escolha depende do material, do percurso e do objecto envolvido.</p>
 <p>Antes de mexer na sanita, explicamos a abordagem e as possíveis consequências de desmontagem. Se existir uma fuga na ligação, essa condição deve ser tratada separadamente. Proteger a porcelana é importante, mas não pode impedir o acesso necessário à causa.</p>
 <p>No final, a equipa verifica o funcionamento nos pontos pertinentes e indica o que deve deixar de ser enviado pela sanita. Um objecto removido não prova que o problema não se repetirá. O fabricante pode aplicar condições próprias às peças e equipamentos; qualquer informação sobre peças deve ser confirmada no caso concreto.</p>
 <h2>6. Quando pedir ajuda imediata e manter a rotina segura</h2>
 <p>Procure ajuda imediata quando a água transborda, quando o escoamento de resíduos entra noutros locais ou quando há risco de contacto com instalações eléctricas. Nesses casos, não continue a mexer na sanita e avise a equipa da situação. Para consultar a oferta de canalização, veja <a href="/servicos">os serviços da Norte Reparos</a>; um transbordo deve ser descrito como urgência logo no contacto.</p>
 <p>Se a descarga está apenas lenta, observe se existe um acesso de inspeção no autoclismo. Pode consultar <a href="/tuto/como-desentupir-sanita">o guia de desentupimento de sanita</a> para os passos acessíveis. Não siga procedimentos que exijam desmontar a sanita ou mexer na prumada.</p>
 <p>O serviço geral de <a href="/desentupimentos">desentupimentos e limpeza de canalizações</a> pode ser indicado quando existe obstrução confirmada. Se a água aparece por baixo da ligação, sem existir apenas entupimento, peça <a href="/arranjo-fugas-agua">avaliação de fugas de água</a>. Os serviços têm diagnósticos distintos e não devem ser apresentados como equivalentes.</p>
 ''',
 'faqs': [
  ('Devo repetir a descarga se a sanita não escoa?', 'Não. Uma descarga adicional pode provocar transbordo. Deixe a água assentar e procure ajuda se o escoamento continuar bloqueado ou se a água subir.'),
  ('As toalhitas biodegradáveis podem ir para a sanita?', 'Evite-as. Podem obstruir o percurso mesmo que estejam anunciadas como biodegradáveis. O papel próprio para sanita em quantidade moderada é uma opção mais adequada à utilização normal.'),
  ('Uma ventosa serve para qualquer entupimento?', 'Serve para tentativas simples e com segurança. Não resolve todas as obstruções nem deve ser forçada contra a porcelana. Se a água subir ou houver transbordo, interrompa e peça ajuda.'),
  ('Posso utilizar produtos químicos antes de chamar a equipa?', 'Não é um passo necessário. Produtos inadequados ou misturados podem criar perigo e dificultar a avaliação. Prefira preparar uma descrição da situação e pedir indicações.'),
  ('A sanita pode ter um problema de fuga em vez de entupimento?', 'Sim. Uma ligação que perde água precisa de diagnóstico próprio. Uma obstrução afecta o escoamento; uma perda pode aparecer na base ou no pavimento. Descreva os dois sinais se estiverem presentes.')
 ]
},
{
 'slug': 'deteccao-fugas-sinais-metodos',
 'title': 'Deteção de fugas de água: sinais e métodos | Norte Reparos',
 'description': 'A deteção de fugas de água começa pelos sinais em casa e um diagnóstico bem preparado. Saiba o que observar, o que enviar e como decorre a avaliação.',
 'faq_title': 'Perguntas frequentes sobre deteção de fugas',
 'body': '''
 <p>A deteção de fugas de água procura a origem de uma perda que não deve ser confundida com condensação, humidade de superfície ou uma ligação mal vedada. Um contador em movimento com as torneiras fechadas pode ajudar a organizar o diagnóstico, mas não identifica sozinho o ponto responsável.</p>
 <p>A Norte Reparos concentra este serviço em diagnóstico especializado de fugas e infiltrações em Trás-os-Montes. A avaliação deve começar pelo histórico, pelos pontos afectados e pela instalação existente. Este guia explica os sinais observáveis, os testes acessíveis e as perguntas que ajudam a preparar a intervenção.</p>
 <div class="info-box"><strong>Diagnóstico com informação clara:</strong> a nossa equipa apresenta orçamento por escrito antes de qualquer intervenção, sem surpresas na fatura. Se houver uma fuga activa, indique-a logo no contacto.</div>
 <h2>1. Separar fuga, humidade e condensação</h2>
 <p>Uma mancha pode ter origem numa canalização, numa junta de cobertura ou em água que chegou ao local por outro caminho. Condensação resulta muitas vezes de diferença de temperatura e presença de vapor. A aparência da mancha, sozinha, não permite concluir a causa.</p>
 <h3>Observe quando o sinal aparece</h3>
 <p>Registe se a mancha cresce depois de utilizar o duche, se aparece com chuva ou se surge sem relação aparente com o uso. Uma variação ajuda a estabelecer uma hipótese, mas vários sinais podem coexistir. Não retire revestimentos nem abra tectos para confirmar uma suposição.</p>
 <p>Se existir bolor, deterioração de materiais ou odores, a ventilação e a humidade devem ser consideradas sem abandonar a pesquisa da origem. Uma superfície seca depois de algum tempo não elimina a hipótese de fuga numa canalização enterrada ou que apenas perde em certas condições de utilização.</p>
 <h2>2. Sinais que justificam uma avaliação de fugas</h2>
 <h3>Consumo de água sem utilização conhecida</h3>
 <p>Compare leituras do contador com um intervalo real de observação. Feche as torneiras, confirme que nenhuma máquina está em funcionamento e veja se o indicador de escoamento continua a mexer. Se não conseguir ver o indicador, compare as leituras final e inicial.</p>
 <p>O contador não substitui uma inspeção. Pode existir uma perda intermitente, um aparelho com ciclo próprio ou uma dificuldade de leitura. Não deduza a localização a partir do valor da factura e não contacte a entidade fornecedora com a afirmação de uma fuga já comprovada.</p>
 <h3>Manchas que aumentam, escorridos ou pavimento húmido</h3>
 <p>Anote se o escorrido se repete no mesmo local e se existe diferença de temperatura perceptível. Fotografe a extensão e a evolução num contexto seguro, sem subir a locais frágeis ou aceder a caixas eléctricas. Não meça a humidade com aparelhos alimentados por uma tomada que possa estar exposta à água.</p>
 <p>Uma ligação visível com gotas pode ser avaliada com mais facilidade do que uma perda dentro de um revestimento. Mesmo assim, a origem do escorrido pode estar acima ou adiante do ponto onde aparece. A deslocação da água ao longo da estrutura é uma razão para preparar um diagnóstico completo.</p>
 <h2>3. O que pode verificar em segurança antes de chamar</h2>
 <p>O cliente pode recolher informação útil, mas não precisa desmontar a instalação. Confirme o estado dos acessos visíveis e identifique a válvula geral. Se existir uma fuga numa abertura isolada, feche a válvula dessa abertura apenas se o comando for acessível e seguro.</p>
 <h3>Isolar um ponto não é reparar uma fuga</h3>
 <p>Uma válvula fechada pode reduzir a alimentação de um aparelho sem interromper a casa inteira. Confirme no manual do equipamento que o comando pertinente está identificado. Não force um manípulo preso, não desaperte tubos e não feche uma ligação que também serve outros aparelhos.</p>
 <p>Se a água se aproximar de uma tomada ou de um quadro eléctrico, mantenha distância. Só interrompa a alimentação eléctrica quando for possível fazê-lo sem contacto com água e sem risco. O isolamento deve ser feito de forma segura; não é uma tarefa para improvisar perto de uma instalação molhada.</p>
 <h3>Guarde uma descrição da evolução</h3>
 <p>Indique a data em que o sinal apareceu, se houve alteração no consumo e quais as aberturas envolvidas. Pode fotografar uma mancha seca ou o contador sem incluir documentos pessoais. Evite expor o rosto, os dados do titular ou informação da factura no envio de imagens.</p>
 <p>Se já houve tentativa de reparação, refira o que foi feito e qual a reacção. Não retome uma intervenção que deixou a instalação aberta. A informação do histórico pode ser mais útil do que uma descrição genérica de uma parede húmida.</p>
 <h2>4. Como preparar o contacto telefónico</h2>
 <p>Explique se existe perda contínua ou apenas em determinados momentos. Diga se a mancha se espalha e quais os equipamentos alimentados pela instalação. Para diagnóstico não urgente, o pedido pode ser preparado com fotografias úteis e uma descrição técnica da localização.</p>
 <p>Uma estimativa remota só é possível quando a descrição e as imagens permitem uma avaliação séria. O valor é indicativo, cada situação difere e o orçamento final depende do diagnóstico e da intervenção efectiva. Não é necessário tentar resolver todos os sinais antes de pedir apoio.</p>
 <p>Atendimento telefónico 24h/24, 7 dias por semana. A localização e a situação operacional confirmam a disponibilidade e a janela de chegada por telefone. Se existir fuga activa com risco imediato, o pedido deve ser encaminhado pela via de urgência adequada, não como uma simples consulta de manutenção.</p>
 <h2>5. Métodos de deteção: quando têm utilidade</h2>
 <p>O método é escolhido depois de entender a instalação. Não existe uma técnica universal que seja adequada a qualquer local e material. A equipa pode combinar observação, leituras e inspeção visual, sem prometer o uso de todos os meios disponíveis.</p>
 <h3>Deteção acústica de fugas de água</h3>
 <p>A equipa utiliza localização acústica de fugas de água com ROLeak Aqua 3 Plus da Rothenberger e microfone de solo, quando adequado à instalação. O método procura sinais acústicos relacionados com uma perda de água. A decisão de aplicar este método depende do tipo de canalização e do contexto.</p>
 <p>A técnica não é uma garantia de localização exacta nem elimina automaticamente a necessidade de um acesso. Também não identifica todos os materiais, profundidades ou situações. Não publicamos precisões medidas: a utilidade do resultado deve ser explicada no caso concreto.</p>
 <h3>Humidade, câmara endoscópica e fluoresceína</h3>
 <p>Um detector de humidade pode ajudar a delimitar a extensão de uma zona afectada. Uma câmara endoscópica permite inspeccionar partes da canalização acessíveis. A fluoresceína, com observação por luz UV quando pertinente, pode ajudar em alguns circuitos fechados; não é um método universal nem se aplica indistintamente a qualquer percurso aberto.</p>
 <p>Uma câmara térmica pode contribuir quando existem diferenças de temperatura relacionadas com a humidade ou a perda. Estes métodos fornecem informação, não um resultado absoluto. O diagnóstico deve respeitar as condições da casa e não obrigar a abrir revestimentos apenas para experimentar uma técnica.</p>
 <h2>6. O que a avaliação procura e o que pode resultar</h2>
 <p>A equipa relaciona os pontos afectados com a instalação e identifica as hipóteses que devem ser testadas. A abordagem procura reduzir aberturas desnecessárias. Alguns acessos podem ser indispensáveis para confirmar a origem, observar uma ligação ou efectuar a correcção.</p>
 <p>Se for necessário intervir, a proposta explica a localização a verificar e o motivo do acesso. Uma deteção de origem e uma reparação podem ser etapas diferentes. Não é razoável assumir que toda a pesquisa termina sem tocar em materiais ou que toda a canalização está acessível por câmara.</p>
 <p>A Norte Reparos pode preparar relatório escrito da deteção, que pode apresentar à sua seguradora. Esse documento não é uma promessa de aceitação ou de cobertura do pedido. Para compreender os cuidados a ter em casas antigas, veja o <a href="/blog/vistoria-canalizacao-compra-casa">guia de vistoria da canalização antes de comprar casa</a>.</p>
 <p>Uma mancha na parede pode resultar de uma ligação a perder ou de água que percorreu outro percurso. Pode consultar o <a href="/blog/infiltracao-parede-origem">guia sobre a origem da humidade na parede</a> para organizar os sinais, sem abrir revestimentos. A observação da evolução deve acompanhar a avaliação da instalação, e não ser confundida com a confirmação da origem.</p>
 <p>Consulte o <a href="/detecao-fugas-agua">serviço de deteção de fugas de água</a> para avaliar a pesquisa de origem. Quando a instalação está sem perdas e a questão é a pressão de utilização, há uma avaliação diferente. O <a href="/arranjo-fugas-agua">trabalho de reparação de fugas de água</a> é apresentado separadamente da pesquisa da origem.</p>
 <p>Depois da avaliação, confirme as conclusões, as limitações e as próximas opções. Guarde a descrição escrita e evite repetir desmontagens sem a consultar. Se um sinal desaparecer, mantenha o registo da evolução: uma redução de consumo é informação, não uma certeza de que a causa deixou de existir.</p>
 ''',
 'faqs': [
  ('O contador a mexer prova que existe uma fuga?', 'Pode indicar uma perda, mas é necessário excluir máquinas, aparelhos e erros de leitura. Uma avaliação compara as condições de utilização antes de concluir a origem.'),
  ('Devo abrir a parede para encontrar a fuga?', 'Não por iniciativa própria. Reúna fotografias e a descrição do consumo. Uma eventual abertura deve ser avaliada e explicada pela equipa profissional, conforme a instalação.'),
  ('Todas as fugas são encontradas por método acústico?', 'Não. A técnica depende do contexto e das condições da instalação. Pode ser necessário combinar outros sinais ou confirmar um acesso antes de indicar uma origem.'),
  ('A fluoresceína serve para qualquer canalização?', 'Não. Só pode ser considerada quando pertinente ao circuito e ao diagnóstico. Uma técnica não deve ser apresentada como solução universal para todas as instalações.'),
  ('Um relatório de deteção garante o pagamento do seguro?', 'Não. É um documento técnico para apresentar à seguradora, cuja análise e decisão são próprias. A preparação do relatório não promete aceitação, reembolso ou cobertura.'),
  ('Posso pedir avaliação sem haver água visível?', 'Sim. Um consumo anormal ou uma mancha recorrente pode justificar avaliação. Descreva quando aparece e quais os equipamentos utilizados. Sem sinal identificado, informe a equipa para ajustar o pedido.')
 ]
},
{
 'slug': 'pressao-agua-baixa-casa-solucoes',
 'title': 'Pressão de água baixa em casa: causas | Norte Reparos',
 'description': 'Pressão de água baixa em casa pode ter várias causas. Aprenda a distinguir o escoamento, verificar pontos acessíveis e preparar uma avaliação adequada.',
 'faq_title': 'Perguntas frequentes sobre pressão de água baixa',
 'body': '''
 <p>A pressão de água baixa em casa nem sempre corresponde a uma falha na rede ou à necessidade de substituir uma bomba. Uma torneira pode perder caudal por um filtro sujo, um flexível dobrado ou uma válvula parcialmente fechada. Observar vários pontos evita começar uma intervenção a partir de uma hipótese demasiado estreita.</p>
 <p>A Norte Reparos avalia canalizações em Trás-os-Montes e procura relacionar os sintomas com a alimentação, os equipamentos e a utilização de cada ponto. Antes de alterar uma instalação, o cliente pode recolher informação e realizar verificações simples que não exijam desmontar aparelhos ou mexer na rede pública.</p>
 <div class="info-box"><strong>Pressão insuficiente em vários pontos?</strong> a nossa equipa avalia a causa e apresenta orçamento por escrito antes de qualquer intervenção, sem surpresas na fatura. Uma solução só deve ser proposta depois de conhecer a instalação.</div>
 <h2>1. Pressão e caudal não são a mesma coisa</h2>
 <p>O escoamento que observa numa torneira resulta de várias condições. Uma abertura com água fraca pode ter uma restrição própria, enquanto outras torneiras funcionam normalmente. Uma descarga lenta pode resultar de um mecanismo ou de uma obstrução no ponto, sem provar que toda a rede tem pressão baixa.</p>
 <h3>Compare pontos com utilizações equivalentes</h3>
 <p>Abra primeiro uma torneira fria e observe o escoamento. Depois repita noutro ponto quando a casa estiver sem máquinas em funcionamento. Não altere a válvula geral para testar nem abra vários pontos durante muito tempo. Se não existir alimentação de água, o problema pode ser abastecimento, não falta de pressão.</p>
 <p>O comportamento de água quente depende também do equipamento de aquecimento e do circuito próprio. Uma redução só no lado quente não deve ser explicada automaticamente como falta de pressão geral. Registe onde o sintoma aparece e se coincide com um duche, uma descarga ou o funcionamento de uma máquina.</p>
 <h2>2. Causas frequentes numa torneira ou num duche</h2>
 <h3>Arejador, filtro ou saída parcialmente bloqueada</h3>
 <p>A saída da torneira pode acumular minerais ou resíduos. Um filtro no flexível também pode ficar restrito. Verifique primeiro o que é acessível pelo exterior, sem forçar peças que precisam de chave. Limpe apenas componentes que conhece e que podem ser retirados conforme as instruções do fabricante.</p>
 <p>Num chuveiro, a cabeça e a sua ligação podem explicar um escoamento fraco. Não retire uma peça encastrada nem mexa num equipamento que está alimentado. Se a torneira melhora depois de limpar um filtro acessível, o ponto foi corrigido; isso não prova que todas as aberturas teriam o mesmo defeito.</p>
 <h3>Flexível dobrado ou válvula de alimentação parcial</h3>
 <p>Confirme se a ligação flexível está dobrada atrás de um móvel ou de uma máquina. Uma curva demasiado apertada pode reduzir a passagem sem provocar uma fuga visível. Não puxe o tubo para o desdobrar de forma brusca nem mova uma máquina ligada à corrente.</p>
 <p>Uma válvula de alimentação pode estar fechada por engano. Confirme que pertence ao ponto afectado e não ao edifício inteiro. Abra-a devagar se for possível fazê-lo em segurança e observe a ligação. Um manípulo preso deve ser avaliado, não forçado com alicate improvisado.</p>
 <h2>3. Quando a redução afecta toda a casa</h2>
 <h3>Válvula geral, abastecimento ou restrição comum</h3>
 <p>Se várias torneiras e máquinas ficam fracas em simultâneo, confirme a validade da última factura ou o aviso do fornecedor de água. Não desmonte o contador. A falta de abastecimento deve ser reportada à entidade responsável, sem admitir que a instalação particular já está confirmada como causa.</p>
 <p>Se existe água mas o escoamento é limitado em toda a casa, uma válvula ou uma restrição comum pode contribuir. O histórico de obras e o momento de início ajudam a avaliar. Não aumente a alimentação nem tente compensar o problema com vários pontos abertos ao mesmo tempo.</p>
 <h3>Bomba, depósito ou autoclismo individual</h3>
 <p>Numa casa com bomba, o comportamento pode depender de um depósito, de um pressostato ou de outra condição própria. Se a alimentação eléctrica estiver interrompida, siga o manual do fabricante. Não retire a cobertura nem entre em contacto com cabos para tentar perceber o funcionamento.</p>
 <p>Um autoclismo lento pode ter uma válvula ou uma regulação próprias. Consulte as instruções do aparelho e não altere o mecanismo sem conhecer os limites. Uma descarga fraca não autoriza a conclusão de que a canalização da casa inteira está subdimensionada.</p>
 <h2>4. Testes simples que não exigem desmontagem</h2>
 <p>Observe uma torneira com a válvula do ponto completamente aberta, se estiver acessível. Compare o resultado com outro ponto, sem máquinas a funcionar e sem alterar a rede. Anote se o caudal diminui ao abrir mais do que um aparelho ou se é sempre fraco.</p>
 <p>Pode observar um manómetro já incorporado na instalação, mas não precisa adquiri-lo ou improvisar uma ligação para recolher leituras. A interpretação depende do equipamento. Sem instruções próprias e uma instalação acessível, não existe um valor universal que permita concluir que a pressão é baixa.</p>
 <h3>O que registar para o contacto</h3>
 <p>Indique os pontos afectados, o momento em que o sintoma começou e se existe água fria em quantidade normal. Refira a presença de bomba ou depósito e o comportamento depois de uma interrupção. Não é necessário retirar revestimentos para recolher esta informação.</p>
 <p>Fotografias de uma saída e de um comando visível podem ajudar a avaliar o contexto. Não fotografar o interior de um aparelho aberto ou uma ligação eléctrica exposta. Uma imagem da falta de escoamento tem pouco valor sem saber em que ponto foi obtida e em que condições.</p>
 <h2>5. Como preparar uma avaliação profissional</h2>
 <p>Atendimento telefónico 24h/24, 7 dias por semana. Ao contactar a nossa equipa, explique se existe só uma torneira fraca ou se o problema afecta a casa inteira. Diga se há alimentação, se existe um depósito e se o aparelho tem um aviso próprio. A localização e a situação operacional são confirmadas por telefone.</p>
 <p>Uma estimativa remota pode ser indicativa quando as fotografias e a descrição permitem uma avaliação séria. Cada situação difere, e o orçamento final depende do diagnóstico e da intervenção efectiva. A existência de um sintoma não permite escolher de imediato uma bomba ou um acessório.</p>
 <p>Para conhecer o enquadramento do serviço, consulte a <a href="/aumento-pressao-agua-casa">avaliação de pressão de água em casa</a>. Para a pesquisa de uma perda, veja a <a href="/como-aumentar-pressao-agua">informação sobre as soluções de abastecimento</a>, que tem uma finalidade diferente de um escoamento bloqueado. Não confunda uma fuga com uma restrição: a primeira perde água, a segunda limita a passagem.</p>
 <h2>6. O que a nossa equipa avalia e pode corrigir</h2>
 <p>A equipa confirma os pontos afectados e observa as ligações acessíveis. O diagnóstico procura distinguir uma restrição local, a válvula de alimentação, o traçado e as condições do equipamento. Se existir uma bomba, são analisadas as condições do sistema com as instruções pertinentes.</p>
 <p>Pode ser indicado limpar ou substituir um componente acessível. Numa rede, pode ser necessário corrigir uma restrição ou avaliar uma alteração de abastecimento. Se for proposta uma solução com bomba, a nossa equipa explica a razão e o que está incluído. Não há uma solução única para todas as casas.</p>
 <p>Antes da intervenção, fica claro o que vai ser verificado e o que pode resultar da avaliação. Se um equipamento estiver a perder água ou um ponto tiver um entupimento confirmado, a proposta é separada. Uma descarga fraca não deve gerar um orçamento de substituição total da canalização sem diagnóstico que o justifique.</p>
 <p>No final, teste os pontos pertinentes com a nossa equipa presente ou conforme as indicações dadas. Guarde a informação dos componentes alterados e as condições de utilização. O <a href="/tuto/como-verificar-pressao-agua">guia de verificação da pressão de água</a> ajuda a preparar observações futuras, sem tornar necessário abrir a instalação.</p>
 <p>Se a fraqueza regressar, registe o ponto, a hora e o aparelho que estava em uso. Não faça alterações sucessivas nos comandos. Uma descrição precisa permite separar uma limitação pontual de um sintoma recorrente e ajuda a escolher a avaliação adequada.</p>
 ''',
 'faqs': [
  ('Uma torneira fraca significa que a pressão da casa é baixa?', 'Não necessariamente. O problema pode estar no arejador, no filtro, no flexível ou na válvula daquele ponto. A comparação com outras aberturas ajuda a distinguir a origem.'),
  ('Posso aumentar a bomba para resolver o problema?', 'Não ajuste a bomba sem seguir o manual e conhecer o sistema. Uma restrição ou uma alimentação insuficiente pode não ser corrigida pelo aumento do comando, e o equipamento pode ter limites próprios.'),
  ('Qual é a pressão adequada em casa?', 'Depende da instalação e dos equipamentos. As instruções do fabricante são a referência para cada aparelho. Uma leitura isolada sem contexto não permite escolher uma correcção.'),
  ('Se só a água quente está fraca, é falta de pressão geral?', 'Pode existir uma condição própria do equipamento ou do circuito quente. Confirme primeiro o escoamento de água fria. Não desmonte o equipamento para tirar essa conclusão.'),
  ('Uma fuga pode causar pressão baixa?', 'Sim, uma perda pode afectar o comportamento da alimentação, mas o diagnóstico depende de outros sinais e da instalação. Verifique se existe água no chão, consumo anormal ou uma ligação a perder.'),
  ('Devo desmontar uma torneira para verificar a causa?', 'Comece por verificações exteriores e pelo manual da peça. Não force componentes nem abra uma ligação sem conseguir fechar a alimentação em segurança. Uma restrição pode ser avaliada pela equipa.')
 ]
}
]

TEL = '+351928484451'
WA = 'https://wa.me/351928484451?text=Ol%C3%A1%2C%20preciso%20de%20avaliar%20uma%20situa%C3%A7%C3%A3o%20de%20canaliza%C3%A7%C3%A3o.'
STYLE = '''
*{box-sizing:border-box}body{margin:0;background:#f3f5f7;color:#262d33;font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Arial,sans-serif;line-height:1.7}main{max-width:820px;margin:32px auto;padding:40px;background:#fff;border-radius:14px}h1{font-size:2rem;line-height:1.25;color:#144865;margin:0 0 18px}h2{font-size:1.5rem;line-height:1.3;color:#144865;margin:2rem 0 .8rem}h3{font-size:1.15rem;line-height:1.4;color:#253f54;margin:1.5rem 0 .65rem}p{margin:0 0 1rem}a{color:#1E5F8C;text-underline-offset:3px}.blog-meta{font-size:.9rem;color:#56606b;margin-bottom:2rem;padding-bottom:1rem;border-bottom:2px solid #1E5F8C}.blog-breadcrumbs{max-width:820px;margin:20px auto 0;font-size:.9rem;padding:0 8px}.info-box{background:#eef5fa;border-left:4px solid #1E5F8C;padding:1rem;margin:1.5rem 0}.warning-box{background:#fff4d6;border-left:4px solid #ba7100;padding:1rem;margin:1.5rem 0}.cta-box{background:#144865;color:#fff;padding:1.5rem;border-radius:8px;margin:2rem 0;text-align:center}.cta-box h2{color:#fff;font-size:1.3rem}.cta-button{display:inline-block;padding:10px 20px;border-radius:6px;background:#fff;color:#144865;font-weight:700;text-decoration:none}.cta-wa{display:inline-block;padding:10px 0;color:#fff;font-weight:700}.faq-item{margin-bottom:1rem}.faq-item p{color:#3d4851}.footer-note{border-top:1px solid #ddd;margin-top:2rem;padding-top:1rem;font-size:.9rem;color:#56606b}@media(max-width:768px){body{padding-bottom:88px}main{margin:18px 10px;padding:24px 18px}h1{font-size:1.65rem}h2{font-size:1.35rem}.blog-breadcrumbs{font-size:.8rem}}#rgpd-banner-cnr button{min-height:44px}#rgpd-banner-cnr a{min-height:44px;display:inline-block}.article-page .sticky-cta a{min-height:44px}
'''

def jsonld(value):
    return json.dumps(value, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c')

def shell():
    p=(ROOT/'client/public/blog/index.html').read_text()
    consent=re.search(r'<script data-rgpd-marker="RGPD-t_639f45fd-2026-08-29-consent-default-denied">.*?</script>', p, re.S).group(0)
    telemetry=re.search(r'<!-- GA4[^\n]*-->\n<script>.*?</script>',p,re.S).group(0)
    banner=re.search(r'<script data-rgpd-marker="RGPD-t_639f45fd-BANNER-cnr-v1">.*?</script>',p,re.S).group(0)
    stack=re.search(r'<script data-cta-stack="v1">.*?</script>',p,re.S).group(0)
    return consent,telemetry,banner,stack

def build(article):
    slug=article['slug']; canonical=f'{DOMAIN}/blog/{slug}'
    url=f'{canonical}.html'; title=article['title']; desc=article['description']
    assert len(title)<=60 and title.endswith(' | Norte Reparos'),(slug,len(title))
    assert 80<=len(desc)<=155,(slug,len(desc))
    consent,telemetry,banner,stack=shell()
    faq=article['faqs']; assert 4<=len(faq)<=6
    faq_html=''.join(f'<div class="faq-item"><h3>{html.escape(q)}</h3><p>{html.escape(a)}</p></div>' for q,a in faq)
    faq_schema={'@context':'https://schema.org','@type':'FAQPage','mainEntity':[{'@type':'Question','name':q,'acceptedAnswer':{'@type':'Answer','text':a}} for q,a in faq]}
    org={'@type':'Organization','name':'Norte Reparos','url':DOMAIN}
    article_schema={'@context':'https://schema.org','@type':'Article','headline':title,'description':desc,'datePublished':DATE,'dateModified':DATE,'inLanguage':'pt-PT','mainEntityOfPage':{'@type':'WebPage','@id':canonical},'author':org,'publisher':org,'image':f'{DOMAIN}/og-image.png'}
    crumbs={'@context':'https://schema.org','@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':1,'name':'Início','item':DOMAIN+'/'},{'@type':'ListItem','position':2,'name':'Blog','item':DOMAIN+'/blog/'},{'@type':'ListItem','position':3,'name':title.removesuffix(' | Norte Reparos'),'item':canonical}]}
    etitle=html.escape(title,quote=True); edesc=html.escape(desc,quote=True)
    head=f'''<!doctype html><html lang="pt-PT"><head>{consent}{telemetry}<meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0"><title>{etitle}</title><meta name="description" content="{edesc}"><link rel="canonical" href="{canonical}"><meta name="robots" content="index,follow"><meta property="og:type" content="article"><meta property="og:locale" content="pt_PT"><meta property="og:site_name" content="Norte Reparos"><meta property="og:title" content="{etitle}"><meta property="og:description" content="{edesc}"><meta property="og:url" content="{canonical}"><meta property="og:image" content="{DOMAIN}/og-image.png"><meta property="og:image:alt" content="Norte Reparos — canalização em Trás-os-Montes"><meta property="article:published_time" content="{DATE}"><meta property="article:modified_time" content="{DATE}"><link rel="stylesheet" href="/styles.css"><style>{STYLE}</style><script type="application/ld+json">{jsonld(article_schema)}</script><script type="application/ld+json">{jsonld(faq_schema)}</script><script type="application/ld+json">{jsonld(crumbs)}</script></head>'''
    body=f'''<body><nav class="blog-breadcrumbs" aria-label="Caminho de navegação"><a href="/">Início</a> › <a href="/blog">Blog</a> › <span aria-current="page">Guia prático</span></nav><main class="article-page"><header><h1>{html.escape(title.removesuffix(' | Norte Reparos'))}</h1><div class="blog-meta"><span>Publicado em <time datetime="{DATE}">25 de dezembro de 2026</time></span><br><span>Autor: Norte Reparos</span></div></header><article>{article['body']}<section aria-labelledby="faq-title"><h2 id="faq-title">{html.escape(article['faq_title'])}</h2>{faq_html}</section><aside class="cta-box"><h2>Precisa de ajuda com a instalação?</h2><p>Atendimento telefónico 24h/24, 7 dias por semana. A disponibilidade é confirmada conforme a localização e a situação operacional.</p><a class="cta-button" href="tel:{TEL}">Contacte a Norte Reparos: 928 484 451</a><br><a class="cta-wa" href="{WA}">Enviar uma descrição por WhatsApp</a></aside><p class="footer-note">Norte Reparos — informação prática de canalização em Trás-os-Montes. As soluções domésticas descritas não substituem uma avaliação quando existem sinais de fuga, transbordo ou deterioração da instalação.</p></article></main><div class="sticky-cta"><a href="tel:{TEL}">Ligar</a><a class="wa" href="{WA}">WhatsApp</a></div>{banner}{stack}</body></html>\n'''
    return head+body

def main():
    parser=argparse.ArgumentParser(); parser.add_argument('--slug',action='append',choices=[a['slug'] for a in ARTICLES]); args=parser.parse_args()
    for a in ARTICLES:
        if args.slug and a['slug'] not in args.slug: continue
        target=ROOT/'client/public/blog'/f"{a['slug']}.html"; target.write_text(build(a)); print(f"BUILT {target.relative_to(ROOT)} title={len(a['title'])} description={len(a['description'])}")

if __name__=='__main__': main()
