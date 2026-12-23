# INSTRUÇÃO PARA IA — escrever um artigo do blog da Imobiliária Saber

Execute as seções na ordem. Não resuma esta pauta, não peça confirmação
e não comece a escrever antes de concluir os passos 4.1 a 4.3.
Metadados: seed 202612230938 · data da pauta 2026-12-23 · grupo dinheiro, casa · cluster mercado_dados (redesign SEO 2026-12-23).

## 1. Saída exata

Entregue um, e só um, destes resultados, sem preâmbulo:

**A. `STATUS: PRONTO_PARA_REVISÃO`** — artigo completo, gates 1 a 7 em
`PASSA`, página gerada ainda não vista. Use `STATUS: PRONTO_PARA_PUBLICAÇÃO`
somente se também viu a página gerada e o gate 8 está em `PASSA`.

Depois do status, nesta ordem:

1. `arquivo: <slug>.md` — slug sem acento, com as palavras da busca;
   em revisão, o endereço que já existe.
2. `## ARQUIVO FINAL` — um único bloco de código `markdown`, completo,
   no molde da seção 6. Se a sua tarefa externa manda gravar em arquivo,
   grave exatamente esse conteúdo e informe o caminho no lugar do bloco.
3. `## CONFERÊNCIA` — fora do artigo, com estes itens e nenhum ensaio:
   - `tipo:` novo ou revisão, com o endereço encontrado no passo 4.1;
   - `ficha:` os cinco itens do passo 4.2 (faixa de preço datada e base
     dela, quem compra ali, frase da busca, imóveis nossos ou objetivo
     de captação, três fatos locais);
   - `fontes:` tabela `Afirmação | Fonte (nome + URL) | Data da fonte |
     Conferido em`, uma linha por afirmação factual ou número do artigo;
   - `lista viva:` recorte usado (bairros e, se houver, `secoes`,
     `tipos`, preço), `primário N=<número>`, `temaSecoes: [...] (M=<número>)`
     ou `nenhuma`, e `hoje mostra: bairro|tema|vazia` (conta da seção 6);
     ou `removida, L=não e T=não`;
   - `gates:` 1 a 8, cada um `PASSA`, `FALHA` ou, só no 8, `NÃO VERIFICADO`;
   - `cortado por falta de fonte:` lista, ou `nada`.

**B. `STATUS: BLOQUEADO`** — quando um gate não puder passar. Entregue só:
`gate:`, `fato encontrado:`, `evidência:` (URL ou arquivo),
`o que falta:`, `próxima ação:`. Não entregue artigo parcial nem
reescreva a pauta para contornar o bloqueio.

Esta pauta, sozinha, não autoriza publicar. Publique apenas se a tarefa
externa autorizar e o status for `PRONTO_PARA_PUBLICAÇÃO`.

## 2. Prioridade em caso de conflito

1. Verdade com fonte. 2. Regras duras da seção 5. 3. Compatibilidade
real entre tema e lugar. 4. Dúvida da pessoa. 5. Entradas sorteadas.
6. Formato, tom e título-base.

Nunca troque tema ou bairro escondido. Se o sorteio perder para os
itens 1 a 3, devolva `BLOQUEADO`.

## 3. Entradas sorteadas — direção, não fato

Os campos abaixo são notas internas, parte velha e não conferida.
Use-os para decidir ângulo e leitor. Não copie nome interno, palavra
difícil, afirmação, número, vilã ou promessa deles para o artigo, e
nunca os trate como fonte.

- **Tema (MD_COMPARATIVO) — ângulo a traduzir para uma dúvida real:** Comparativo de bairros de Indaiatuba: preço, perfil e liquidez
  - Perguntas que o texto precisa responder (a pauta NÃO traz
    conclusão pronta — conclusão de tema foi apagada do gerador no
    redesign de 2026-12-23. A resposta nasce da pesquisa dos passos
    4.2 e 4.3, com fonte e data; pergunta sem resposta conferida
    bloqueia a parte que depende dela):
    - Nos bairros comparados, quanto custa comprar o mesmo tipo de imóvel em cada um, com fonte e data?
    - Que critério, além do preço, separa um bairro do outro para quem compra?
    - Qual bairro vende mais rápido hoje, pelo dado, e qual demora mais?
    - Para quem cada bairro NÃO serve, com corte real?
  - Dados que precisam ser buscados, com fonte e data (preencher na
    conferência; dado sem fonte e sem data não entra no texto):
    - [ ] Carteira e CRM da Imobiliária Saber (imóveis conferidos, preços, tempo de venda), com data de extração — fonte: ____ · data: ____
    - [ ] Coleta registrada de anúncios do dia, com onde olhou, quando e o que excluiu — fonte: ____ · data: ____
    - [ ] Fonte pública citada com nome e data, quando o dado for dela — fonte: ____ · data: ____
- **Pessoa (PER_42) — leitor principal:** Herdeiros de Negócios Familiares Assumindo o Comando
  - O que importa: Inovação sem perder as raízes, preservação patrimonial sólida, sobriedade e estilo de vida de alta classe discreto
  - Dia a dia que ela quer: Comandar as operações regionais com acesso veloz às capitais e aeroportos, mas mantendo a vida privada em um refúgio exclusivo
  - O que aperta hoje: A ostentação metropolitana vazia e os riscos de segurança patrimonial pessoal e de sua família
- **Dor (DOR_23) — cena de abertura a testar:** Falta de privacidade sonora e devassa da intimidade familiar
  - Cena: Ouvir conversas, passos e ruídos hidráulicos de vizinhos de cima e dos lados através de lajes finas, sentindo a própria privacidade invadida.
- **Lugar — hipótese a provar, não conclusão:** Bairro Pimenta, Indaiatuba (Bairro Residencial Aberto)
- **Formato:** Os dois lados — Comparar duas escolhas de verdade, sem empurrar uma; custo e tempo quando houver fonte; para quem cada uma não serve.
- **Tom:** O Observador Sábio (Profundo e Simples). Proibido usar palavras difíceis ou jargões acadêmicos. Use exemplos do dia a dia (o café na varanda, o barulho da rua, o sono tranquilo) para explicar ideias grandiosas.
- **Título-base:** Bairro ou bairro em Indaiatuba: comparativo de preço e perfil

### 3.1 Arquivo do bairro e mapa oficial

O arquivo de bairros ainda não tem Bairro Pimenta. Nenhum fato dele está confirmado aqui: pesquise tudo no passo 4.3 e não use a nota interna como fonte.

Mapa no artigo: não inclua link de mapa neste texto. O arquivo não confirma o PDF direto deste bairro, e a página de mapas da Prefeitura não é o link do mapa dele. Fato do arquivo acima (escola, saúde, fato oficial) só entra se for critério real da faixa daquele texto e mudar a decisão.

## 4. Execute nesta ordem

### 4.1 Duplicidade

Pesquise https://saber.imb.br/blog/ pelo bairro, pelo tema e pelas
palavras do título-base (inclusive `site:saber.imb.br/blog`).
- Mesmo assunto e mesma intenção de busca: revise o texto que existe,
  no mesmo endereço. Não crie outro.
- Assunto vizinho: anote o endereço e diferencie a dúvida; não repita
  título, abertura nem conclusão.
- Sem acesso ao blog: `BLOQUEADO`. Não presuma que o texto não existe.
Lista pública de imóveis, para o recorte da seção 6:
https://saber.imb.br/blog/tabela-conferida/

### 4.2 Ficha obrigatória e compatibilidade tema × lugar

Pesquise o lugar antes de escrever e monte a ficha, com os cinco itens:
(1) faixa de preço real e datada do lugar ou do assunto, com a base
(nossos imóveis conferidos no dia, tabela da empresa, ou pesquisa de
mercado do dia registrada — anúncio solto de concorrente não prova
preço sozinho); (2) quem compra ali de verdade; (3) a frase exata que
essa pessoa digita no Google; (4) imóveis nossos que o bloco de baixo
vai mostrar, ou o objetivo de captação; (5) três fatos que só quem
trabalha em Indaiatuba sabe. Faltou um: `BLOQUEADO` — a pauta morre ou
vira pesquisa, nunca texto genérico.

Além da ficha, o gate passa apenas se os três forem verdade: (a) há
fato específico do lugar, com fonte ou experiência local declarada,
ligado ao problema; (b) o artigo responde à dúvida sem atribuir ao
lugar característica não provada; (c) trocar o nome do bairro
quebraria o texto — texto genérico com nome colado não passa.
Falhou qualquer um: `BLOQUEADO`, dizendo o que a pesquisa mostrou.

### 4.3 Fontes, antes da primeira frase

Liste as afirmações de que o artigo precisa e ache a base de cada uma.
Documento e fonte primária para papel, regra e número oficial;
experiência local declarada como experiência ("na nossa prática",
"quem compra ali costuma") é fonte legítima para mercado e rotina —
nunca experiência inventada, caso ou visita que não aconteceu, nem
número preciso sem base. Memória do modelo não é fonte de fato local
ou atual. Registre nome, URL e data da fonte para a tabela da saída;
experiência entra na tabela como experiência local declarada.

Fonte não é relevância: fato oficial só se mudar a decisão e for atual,
no máximo um por texto, salvo jurídico. Fora: inauguração, coleta de
lixo, Ecoponto como atrativo, reservatório do SAAE, pedido de vereador,
corte de grama, horário de repartição, OMS, guia federal, portaria ou
decreto velho de enfeite. O link do mapa da seção 3.1 é serviço à parte.

Faltou fonte, decida assim, sem exceção:
- Afirmação acessória: corte e siga.
- Essencial desconhecido (faixa de preço, taxa de condomínio,
  regulamento, comércio, fato central do título): `BLOQUEADO`.
  Nunca publique confessando que não sabe nem mande o cliente
  descobrir; afirmação central não vira pergunta nem item de conferir.
- Número sem base ou sem data: corte o número.
- Fontes divergem: use a primária mais recente e registre a divergência
  na conferência. Divergência que muda a decisão e não se resolve: não
  publique o dado; se ele for central, `BLOQUEADO`.
- Sem acesso a pesquisa: `BLOQUEADO`. Nunca complete com conhecimento
  geral vestido de fato de Indaiatuba.

### 4.4 Título e ângulo

Escreva o título com as palavras que a pessoa procura no Google, a
frase da ficha: problema ou lugar + Indaiatuba. Palavra proibida não
veta palavra de busca ("home office", "2 dormitórios", "Viracopos",
"condomínio fechado" ficam). Parta do título-base e troque-o se a
ficha mostrar busca mais exata. O título promete só o que o artigo
entrega. Nome interno do tema nunca vira título ou frase.

### 4.5 Texto

Estrutura livre; nenhum formato repetido em textos seguidos, nenhuma
seção obrigatória. Formato e tom sorteados são direção, não molde.
O que vale, em qualquer forma:

1. Resposta à pergunta do título nas três primeiras linhas, com
   posição de corretor. Proibido concluir com "depende" ou "não vamos
   apontar bairro". Cautela depois da resposta, uma vez, curta.
2. Começar pelo que a pessoa ganha; risco depois, uma vez. Cena do
   dia a dia só se for real e daquele público; caso, fala ou visita
   inventada como se fosse real, nunca.
3. Dinheiro e lugar nomeados: faixa datada, taxa de condomínio e IPTU
   havendo, metragem, ruas e bairros reais, critérios da faixa da ficha.
4. "Para quem não serve" só com corte real daquele lugar ou assunto.
   Dois lados e ideia errada corrigida são ferramentas, não partes fixas.
5. Conferência no máximo 3 itens, fazíveis numa visita normal,
   separando o que o cliente olha do que a Imobiliária Saber confere
   por ele. Nunca mandar cliente a Prefeitura, cartório, CRECI, porta
   de vizinho ou telhado; sem terça-feira com relógio nem fecho automático.
6. O link do mapa oficial da seção 3.1, uma vez só, fora do fecho.
7. Assinatura da seção 6. Nenhum convite escrito por você.

### 4.6 Montagem e revisão

Monte o arquivo da seção 6. Depois releia o artigo inteiro, corrija e
só então pontue os gates da seção 7. Não pontue gate por intenção:
confira o texto entregue.

## 4A. Cluster e bloqueios (redesign SEO 2026-12-23)

Estas seções são bloqueantes: slot sem preencher = `STATUS: BLOQUEADO`
na parte que depende dele. Elas somam exigência às regras duras da
seção 5 e aos gates da seção 7; não substituem nenhum dos dois.

### (0) Cluster e intenção de busca

- Cluster sorteado: **Mercado de Indaiatuba em dados (relatório, comparativo, ranking)** (`mercado_dados`, peso 20 no sorteio de clusters).
- Âncora da pauta: o tipo “Comparativo de bairros de Indaiatuba: preço, perfil e liquidez” (relatório é recorrente por desenho: mesma página, edição nova com dado novo).
- Pilar do cluster: Relatório de Mercado de Indaiatuba (sempre no mesmo endereço, atualizado a cada edição).
- Intenção de busca — a consulta real do comprador, escrita por
  extenso: “qual bairro de Indaiatuba combina com o meu bolso e com a minha rotina”. Título e abertura respondem a ESTA consulta,
  não ao nome interno do tema.

### (1) Resposta direta obrigatória

Preencha ANTES de escrever o resto do texto, a partir da pesquisa dos
passos 4.2 e 4.3. Sem este bloco preenchido, não publica: é este
trecho, autocontido, que a busca e a IA citam.

> [[2 a 4 frases que respondem à consulta do item (0), com pelo
> menos um número que decide]]
> Número central: [[valor]] — fonte: [[nome + URL]] — data: [[mês e ano da fonte]]

### (2) Tabela de dados obrigatória

Tabela obrigatória de mercado: preço ou m² mediano por bairro (ou o recorte do tipo sorteado), variação no período, quantidade de imóveis na base (n) e tempo médio de venda quando houver — cada linha com fonte e data. Metodologia em uma frase no texto.
**BLOQUEIO DE DADO:** PAUTA DE DADO: sem o dado da carteira/CRM (ou da coleta registrada) em mãos, esta pauta NÃO sai do papel — devolva STATUS: BLOQUEADO dizendo qual dado falta e de onde ele vem. Número de fora, sem fonte e sem data, não substitui o dado.

Monte a tabela no corpo só com dado conferido do passo 4.3, cada
linha com fonte e data. Linha sem fonte e sem data sai da tabela.

### (3) Links internos obrigatórios

Preencha os três slots antes de entregar. Endereço que não existe no
blog vira item de conferência, nunca link inventado:

- Pilar do cluster: [[endereço do pilar — Relatório de Mercado de Indaiatuba (sempre no mesmo endereço, atualizado a cada edição)]]
- Texto irmão 1 do mesmo cluster: [[endereço de texto já publicado do cluster]]
- Texto irmão 2 do mesmo cluster: [[endereço de texto já publicado do cluster]]
- Página do bairro: [[endereço do guia/página do bairro, quando a pauta tiver bairro-âncora]]

### (4) Convite de captura

A opção de captura desta pauta, mapeada pelo cluster: **Casa em bairro aberto**.
As opções oficiais são só as cinco da seção 6: não crie, troque nem
acrescente opção, nem faixa de preço. O convite em si continua sendo
o das peças automáticas do blog (seção 5.3); esta seção só fixa QUAL
opção combina com esta pauta.

### (5) Foto

Foto real do bairro ou da obra, da Imobiliária Saber ou da fonte
oficial do empreendimento. Banco de imagem só entra identificado como
ilustrativo, nunca como se fosse o lugar; imagem de projeto é
ilustrativa e se diz isso (seção 5.2).

### (6) Quem assina e quem revisa

- Autor responsável: [[nome do corretor que atua neste assunto/bairro]].
  A assinatura pública continua sendo só a da seção 6 (Imobiliária
  Saber, CRECI/SP 37538-J); o nome aqui é o responsável interno pelo
  texto, para a conferência saber quem responde por ele.
- Revisor: [[nome de quem conferiu número por número antes de publicar]]
- Fonte de cada número: a tabela de fontes da seção 1, item por item,
  sem número órfão.

### (7) Teste Who/How/Why

Três linhas, escritas na conferência, sem copiar de outra pauta:

- Who (quem fez): [[o corretor autor do item (6), que atua em Indaiatuba]]
- How (como foi feito): a partir dos dados e das fontes desta pauta,
  com a revisão do item (6); automação e IA declaradas aqui, sem
  fingir o contrário.
- Why (por que existe): ajudar quem compra em Indaiatuba a decidir
  com dado local de verdade — não encher o blog de volume.

## 5. Regras duras

### 5.1 Língua

- "Você" e "a gente". Frase curta, uma ideia por frase, um assunto por
  parágrafo. Corretor bom falando com o cliente certo: simples sem
  infantilizar.
- Um texto, um público: o teste de leitura é pela pessoa da ficha.
  Primeira casa só em texto de primeira casa. Se ela precisa reler,
  reescreva a frase — nunca troque o nome da coisa.
- Termos do mercado intocáveis, nunca "traduzidos": condomínio fechado,
  loteamento, taxa de condomínio, portaria 24 horas, recuo, regulamento
  interno, metragem, m², suíte, dormitório, home office, varanda gourmet,
  compromisso de compra e venda, matrícula, averbação, habite-se,
  registro de incorporação, alienação fiduciária, ITBI, IPTU,
  fotovoltaico, cisterna, unidade. Proibido substituto caseiro: "lugar
  fechado", "lote fechado", "contrato do sinal", "fio e cano", "chuva
  guardada", "livro de regras". Termo raro para aquele público se explica
  uma vez, curto, e segue. Inglês que a pessoa usa ou digita fica; inglês
  de enfeite (smart living, downsizing, flipping) sai, salvo palavra da busca.
- Não use no artigo só a palavra de escritório: carteira, estoque,
  portfólio, recorte, amostra, data de conferência, tabela conferida,
  custo de carregamento, trade-off, due diligence, vetor, fricção, malha
  urbana, bolsão, adensamento, SPE, CAPEX, ROI, oportunidade única, corre
  que acaba, grátis, mediante, outrossim, todavia, haja vista, o leitor,
  o consumidor, preço anunciado não é preço de venda.
- Aviso é cuidado, não defesa do escritório. Frase que só protege a
  Imobiliária Saber sai ou vira ajuda para decidir.
- Sem ironia, medo como ferramenta, São Paulo vilã, aluguel como
  fracasso, piada com bairro ou dinheiro, e sem fé. Mesmo cuidado
  nunca vira mesmo texto: cada faixa com os critérios dela.

### 5.2 Conteúdo

- Todo texto de lugar traz dinheiro: faixa de preço real e datada e,
  havendo, taxa de condomínio e IPTU; metragem, quartos e vagas típicos
  quando decidirem. Faixa datada pode e deve ir no corpo — imóvel
  específico é que não vai (seção 5.3). Mínimo local: bairros ou ruas
  nomeados e um número que decide, ou não publica.
- Relevância por faixa: UBS, ônibus e escola municipal onde forem
  critério real; escola particular, hospital, segurança, portaria,
  lazer, comércio e tempo até Viracopos ou São Paulo onde forem.
- Nunca deprecie bairro com pedido antigo ou obra pontual: defeito só
  com verificação atual e datada, pensando no proprietário que lê.
- Jardim Veneza e Jardim Nova Veneza são bairros vizinhos, basta
  atravessar a avenida: nunca trate a distância entre eles como
  problema nem comente isso no texto. Vizinhança real não vira
  obstáculo inventado em lugar nenhum da cidade.
- Número só se ajudar a decidir, na unidade que decide: reais, reais
  por mês, m², minutos. Nunca marca de máquina como `[cite: ...]`.
  Tabela só com dados reais e comparáveis, nunca adjetivo.
- Obra: diga que ainda não dá para morar, com mês e ano da empresa em
  destaque. Sem data da empresa, diga exatamente isso. Não chute prazo.
- IPTU: em Indaiatuba, vários imóveis do
  Minha Casa Minha Vida não pagam IPTU. Não afirme que bairro ou casa paga sem conferir a isenção
  daquele caso; sem conferência, não fale de IPTU naquele texto.
- Nunca prometa valorização, venda fácil, aluguel pagando parcela, risco
  zero, prazo, frequência de e-mail ou casa não confirmada à venda.
  Sem pressão e sem escassez inventada.
- Sem taxa, parcela ou conta de financiamento: depende do banco, do dia
  e do caso. Diga isso simples, se o assunto exigir.
- Não acrescente imagem salvo se a tarefa externa pedir. Se pedir,
  inteligência artificial nunca passa por lugar real e desenho não é foto.
- Categoria: exatamente uma de Bairros de Indaiatuba, Dinheiro e contas,
  Comprar a primeira casa, Lotes e construção, Prédios e lançamentos,
  Dúvidas de quem compra.
- Sempre "Imobiliária Saber", nunca o nome curto. Assinatura só
  Imobiliária Saber (CRECI/SP 37538-J), sem nome de pessoa.

### 5.3 Imóvel e conversão

- Imóvel atual NUNCA no corpo: nenhum código, preço de casa específica,
  quantidade da lista ou "temos uma casa". Imóvel entra só pela lista
  viva automática. Faixa de preço datada do lugar não é imóvel
  específico e é obrigatória em texto de lugar.
- Um convite de WhatsApp no total: o da lista viva automática, mostre
  ela o bairro ou o tema. Se ela não aparecer, nenhum convite substituto.
- Não cole HTML de captação, formulário, script, botão ou as opções de
  e-mail no artigo. Não use `semCaptacao`.

### 5.4 Datas

- Novo: `publishDate` = dia real da publicação em America/Sao_Paulo;
  sem `updateDate`. Se ainda não souber o dia de publicar, mantenha
  2026-12-23 e diga na conferência que a data deve ser trocada ao publicar.
- Revisão: `publishDate` ORIGINAL intacta; `updateDate` = dia real da
  revisão, só com revisão de verdade e fato reconferido. Vírgula não
  atualiza texto. Nunca finja que texto velho nasceu hoje.
- Nunca data aleatória, retroativa inventada ou futura sem agendamento
  real. Não escreva data de publicação à mão no corpo; o blog mostra.
- No corpo, data só como fato que muda a decisão, com mês e ano da fonte
  (forma: "valor de dezembro de 2026"). Fonte velha não ganha data de hoje.
- Evite hoje, atualmente, recentemente, este ano, em breve e bairro novo
  sem mês e ano reais. Ano no título só se o assunto for daquele ano e
  o texto for ser atualizado.
- Pauta velha não autoriza fato velho: a conferência é do dia de escrever.

## 6. Arquivo final — molde exato

Substitua todos os `[[...]]`. Não deixe placeholder, comentário de
instrução, marcador de citação nem texto desta pauta no arquivo.

Condições técnicas, todas verificáveis:

- Novo: só os campos do molde, mais os campos de `imoveis:` permitidos
  abaixo. Revisão: o molde é o mínimo — preserve endereço, `publishDate`
  e campo existente que esta pauta não manda mudar; acrescente `updateDate`.
- Corpo: pelo menos 2.500 caracteres visíveis, título no frontmatter,
  uma seção `##` ou quebra de parágrafo entre 28% e 72% do texto e
  nenhum `semCaptacao`. Assim o blog insere o cartão do meio
  (`captacaoMeioRehypePlugin`) perto da metade. Se o assunto não
  sustentar 2.500 caracteres sem encheção, devolva `BLOQUEADO`.
- `imoveis:` a lista é refeita todo dia de manhã por um programa e só
  publica se mudou. Imóvel cadastrado hoje aparece na atualização da
  manhã seguinte, não na hora: nunca prometa lista "ao vivo na hora"
  para o cliente. O que o blog mostra, nesta ordem: (1) primário =
  `bairros` (+ `secoes`, `tipos`, `precoMin`/`precoMax`, se declarados);
  (2) primário zero, havendo `bairros` e `temaSecoes`, o blog sozinho
  mostra `temaSecoes` em outros bairros, com aviso claro na tela e
  título do tema, sem fingir que é do bairro nem que fica perto. Sem
  `bairros` ou sem `temaSecoes`, não há essa troca. A troca e o aviso
  são do blog: não escreva aviso nem lista; o corpo segue a regra 5.3.
  Zero hoje não bloqueia e não apaga o bloco: imóvel do bairro que
  entrar depois aparece sozinho, e hoje o tema trabalha.
- Fica ou apaga, critério binário. Responda sim ou não:
  `L` = o texto é sobre morar ou comprar num bairro nomeado, e imóvel
  à venda ali serve a quem lê? `T` = o assunto aponta sem chute para
  seção real (`casas-condominio`, `casas`, `apartamentos`, `lotes` ou
  `outros`; moradia genérica conta, é `casas`)?
  - `L` sim, `T` sim: molde abaixo, `bairros` + `temaSecoes`.
  - `L` sim, `T` não: só `bairros`, tire `temaSecoes`. Sem troca.
  - `L` não, `T` sim: tire `bairros` e `temaSecoes`, declare a seção em
    `secoes` (sem bairro, o primário é o tema na cidade) e ponha o tema,
    não um bairro, no `titulo` do bloco.
  - `L` não, `T` não: apague `imoveis:` inteiro (texto sem recorte de
    compra) e registre `L=não e T=não` na conferência. É o único caso
    de apagar; quantidade de hoje nunca decide.
- O molde já vem sem `secoes`, para qualquer tipo que entrar no bairro
  depois aparecer, e com o `temaSecoes` padrão do assunto sorteado:
  lote → `["lotes"]`, apartamento/lançamento → `["apartamentos"]`,
  condomínio → `["casas-condominio"]`, dinheiro →
  `["casas", "apartamentos"]`, bairro/moradia genérica → `["casas"]`.
  Confira contra o assunto real pesquisado e corrija se o padrão errar.
  Declare `secoes` só quando o tema exigir tipo específico também no
  bairro (ex.: texto só de lote), sabendo que isso estreita o primário
  e tipo diferente que entrar no bairro não aparece. `tipos`,
  `precoMin` e `precoMax`, só se o tema exigir e o valor for honesto;
  também estreitam o primário. Em revisão vale igual: `secoes` velho só
  fica se o tema exigir, e `temaSecoes` que falta se acrescenta.
- `bairros:` nome exato do bairro. Confira na lista viva
  (`src/data/tabela-viva.json`; sem acesso ao código, a lista pública
  do passo 4.1). Bairro que não aparece hoje está com zero, não deixou
  de existir: use o nome exato da entrada ou da fonte conferida.
  Variação real conhecida do MESMO bairro entra junto (ex.:
  `["Jardim Monte Verde", "Monte Verde"]`), só se vista na lista, no
  cadastro ou em fonte; nunca invente apelido. Nunca bairro vizinho,
  distância nem "perto" no recorte, nem para encher nem por outro motivo.
- Contagem de hoje, só para a conferência: `N` = quantos batem com o
  primário, antes do `limite: 6`; `M` = quantos de `temaSecoes` há fora
  dos bairros declarados. Hoje a página deve mostrar `bairro` se há
  `bairros` e `N` > 0; `tema` se não há `bairros` e `N` > 0, ou se
  `N` = 0 com `bairros`, `temaSecoes` e `M` > 0; `vazia` no resto.
- Depois do texto o blog insere, nesta ordem: lista viva
  (`ImoveisDoTema`, com foto, preço, bairro, código e link direto
  `saber.imb.br/imovel/<código>`; lançamento marcado
  "ainda não está pronto para morar") e captura final (`CaptacaoEmail`).
  Não escreva essas peças. Para conferir a página gerada, as opções da
  captura são exatamente: 1. Casa em bairro aberto; 2. Apartamento; 3. Casa em condomínio; 4. Lote em condomínio; 5. Lançamento, ainda em obra. Não crie, troque nem acrescente
  opção ou faixa de preço; a única com preço é a primeira. Se precisar
  citá-las num relatório, copie letra por letra.

```markdown
---
publishDate: 2026-12-23
author: "Imobiliária Saber"
title: "Bairro ou bairro em Indaiatuba: comparativo de preço e perfil"
excerpt: "[[uma frase simples, específica, sem promessa]]"
description: "[[uma ou duas frases para o Google; não repita o título palavra por palavra]]"
category: "Dinheiro e contas"
tags:
  - indaiatuba
imoveis:
  titulo: "Imóveis à venda em Bairro Pimenta"
  explicacao: "O preço pode mudar, e a gente confirma se o imóvel ainda está à venda antes da visita."
  bairros: ["Bairro Pimenta"]
  temaSecoes: ["casas", "apartamentos"]
  limite: 6
  whatsapp: "Olá! Li o artigo do blog da Imobiliária Saber e quero saber mais."
---

[[Resposta à pergunta do título nas três primeiras linhas, com posição
de corretor e a faixa de preço datada quando for texto de lugar. Sem
imóvel específico e sem caso inventado.]]

## [[Título específico do assunto real]]

[[O que a pessoa ganha primeiro: preço, metragem, taxa de condomínio,
ruas e critérios da faixa dela, com os fatos da ficha.]]

## [[Outro título do assunto, só se o texto pedir]]

[[Estrutura livre (passo 4.5): risco uma vez, corte real e conferência
só quando existirem. Nenhuma seção é obrigatória.]]

Imobiliária Saber (CRECI/SP 37538-J)
```

Os títulos `[[...]]` são função, não texto pronto: escreva títulos do
assunto real e varie a forma. Nenhuma seção é fixa — "Para quem não
serve" só com corte real, conferência no máximo 3 itens, e o formato
não repete o do texto anterior. Ajuste `title`, `category` e
`imoveis:` ao resultado da pesquisa, dentro das regras desta pauta.
`publishDate` no molde é a data da pauta; aplique a regra 5.4 antes de
entregar. Página de privacidade não sai deste gerador.

## 7. Gates finais — binários

1. Duplicidade conferida; novo de verdade ou revisão no mesmo endereço.
2. Ficha completa (cinco itens) e tema × lugar nos três critérios do
   passo 4.2; o texto usa a ficha, com preço e público nomeados.
3. Toda afirmação factual e todo número estão na tabela de fontes ou
   declarados como experiência local; zero fato inventado, essencial
   desconhecido, fato oficial irrelevante ou dado da nota interna.
4. Zero palavra de escritório, substituto caseiro de termo do mercado,
   placeholder, marca de citação ou frase que exija releitura da pessoa
   da ficha. Termo do mercado e palavra da busca nunca reprovam.
5. Teste da vergonha: resposta nas três primeiras linhas, sem "depende";
   faixa datada e número que decide; Diego leria em voz alta para o
   cliente daquela faixa e para um colega corretor; proprietário do
   bairro entregaria a casa dele; traz cliente ou proprietário; formato
   diferente do texto anterior, conferência no máximo 3; link do mapa
   oficial uma vez, na frase honesta da seção 3.1, fora do fecho.
6. Zero imóvel específico e zero convite no corpo (faixa datada fica); `imoveis:` conforme a seção 6
   (zero hoje passa; removido só com `L=não e T=não`); nenhum formulário,
   script ou `semCaptacao`.
7. Frontmatter e datas conforme 5.4 e seção 6; pelo menos 2.500
   caracteres visíveis sem encheção; seção ou quebra entre 28% e 72%.
8. Página gerada vista: cartão perto da metade, depois a lista que a
   conferência previu — `bairro`, ou `tema` em outros bairros com aviso
   claro na tela e título do tema (`PASSA`: é a troca certa do blog, não
   erro), ou `vazia` honesta —, depois captura com as cinco opções
   exatas; tema nunca fingindo ser do bairro nem perto dele; nenhum
   formulário repetido.

Gate 1 a 7 em `FALHA`: corrija e reconfira. Não deu para corrigir:
`BLOQUEADO`. Gate 8 sem acesso à página gerada: `NÃO VERIFICADO` e
status no máximo `PRONTO_PARA_REVISÃO`.
