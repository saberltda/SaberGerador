# Redesign SEO do SaberGerador — 2026-12-23

## Base da pesquisa

Este redesign nasce da pesquisa profunda de 2026-12-23 sobre o que
gera tráfego orgânico gigante em blogs imobiliários no mundo
(2025–2026) e como transferir isso para uma imobiliária local em
Indaiatuba/SP:

- Relatório completo: `~/workspace/research_notes/seo-blogs-imobiliarios-mundo-20261223-1231/report.md`
- O que manda neste documento é principalmente a **Frente C** do
  relatório (transferência para um blog local pequeno) e o **ranking
  C3** das 15 táticas, nesta ordem de impacto: (1) relatório de
  mercado recorrente com dados da própria carteira; (2) guias de
  bairro hiperlocais; (3) cluster pilar de compra e financiamento
  localizado; (4) calculadoras (produto, não post — fora deste
  gerador); (5) escrita GEO/AEO com resposta citável primeiro;
  (6) refresh sistemático do acervo; (7) links internos por desenho
  de cluster; (8) E-E-A-T visível com autor real; (9) páginas
  programáticas só onde há dado; (10) comparativos e rankings com
  dado; (15) governança anti-risco: pouco volume, revisão humana
  bloqueante, poda.

A linha editorial continua sendo a de
`~/workspace/saber-email/linha-editorial-blog.md` — este redesign não
contradiz nenhuma regra dela; ele muda COMO a pauta nasce.

## Diagnóstico do modelo antigo

Até 2026-12-22 o gerador sorteava temas de estilo de vida de um banco
único (`macro_temas.json`), e cada tema carregava o campo
`premissa_universal`: uma **conclusão pronta**, escrita no banco, que
a pauta entregava como "ideia por trás" do texto. Três problemas,
todos confirmados na prática (crise de qualidade de 2026-12-23):

1. **A conclusão vinha antes da pesquisa.** Tema sorteado já dizia o
   que concluir (ex.: a taxa de condomínio tratada como pagamento de
   lazer, quando o motivo nº 1 de quem paga condomínio fechado é a
   segurança). Nenhuma etapa do caminho tinha a tarefa de discordar
   do tema — e a conferência media fonte e formato, não a tese.
2. **O sorteio não tinha arquitetura de busca.** Sem cluster, sem
   pilar, sem intenção de busca declarada: saíam textos soltos de
   estilo de vida, que é justamente o conteúdo que a busca por IA
   resume sem citar ninguém e que não constrói autoridade tópica.
3. **Nada era bloqueante na entrada.** A pauta não exigia resposta
   direta citável, tabela de dados, links internos desenhados, autor
   responsável nem teste Who/How/Why — os formatos que a pesquisa
   mostra serem citados (resposta autocontida, tabela, comparativo,
   dado próprio datado) dependiam do humor de quem escrevia.

## A arquitetura nova

### Clusters (assets/taxonomy/clusters.json)

O sorteio sorteia o **cluster primeiro**, ponderado por
`random.Random` derivado da seed (determinístico: mesma seed + mesmo
arquivo = mesmo cluster), e dentro do cluster segue a regra dele:

| Cluster | Peso | Âncora | O que é |
|---|---|---|---|
| `guia_bairro` | 35 | o bairro | Guia definitivo de bairro, um por bairro (bairro que já tem guia no histórico é pulado). Cluster nº 1, como manda o ranking C3. |
| `compra_financiamento` | 30 | o satélite | Pilar "Comprar imóvel em Indaiatuba" + 8 satélites fechados (financiamento passo a passo; quanto preciso de entrada; usar FGTS na compra; ITBI e escritura em Indaiatuba; documentos para comprar; Minha Casa Minha Vida em Indaiatuba; comprar na planta ou pronto; custos totais da compra). Satélite já no histórico é pulado; mapa completo sem escolha manual é erro honesto. **YMYL: revisão humana obrigatória.** |
| `mercado_dados` | 20 | o tipo | Relatório, comparativo ou ranking com dado da carteira/CRM. A pauta traz o **bloqueio de dado** impresso: sem o dado, `STATUS: BLOQUEADO`. |
| `vida_cidade` | 10 | o tema | Os macro_temas de estilo de vida de hoje, com **todas as travas atuais intactas** (trava de sentido, persona, dor, bairro, escolha manual). É o caminho clássico de `sortear()`, sem mudança. |
| `lancamentos_obra` | 5 | o tema de obra | Notícia-dado de lançamento, avanço de obra ou entrega, sempre com fonte da empresa e registro quando for lançamento. |

Qualquer escolha manual (`--tema`, `--bairro` etc.) segue o caminho
clássico (cluster `vida_cidade`), com a trava e os erros honestos de
hoje. Nada é forçado em nenhum caminho.

### Fim das conclusões prontas

O campo `premissa_universal` foi **apagado dos 80 temas** de
`macro_temas.json` (conferido: nenhum tema mantém campo de
conclusão; os campos restantes são estruturais — título-ângulo,
categoria, grupos e travas). O MD gerado **nunca** imprime conclusão
de tema. No lugar, a seção 3 de toda pauta imprime:

- **Perguntas que o texto precisa responder** — por cluster (guia,
  satélite, tipo de mercado, tema de obra) e, em `vida_cidade`, pelos
  grupos do tema, sempre fechando com a pergunta da tese ("a tese é
  verdade na prática? qual é o motivo real nº 1 de quem compra?").
- **Dados que precisam ser buscados, com fonte e data** — checklist
  das fontes aceitas do cluster, para preencher na conferência. Dado
  sem fonte e sem data não entra no texto.

### Seções bloqueantes (seção 4A de toda pauta nova)

Nesta ordem, em todo MD novo:

- **(0) Cluster e intenção de busca** — cluster, âncora, pilar e a
  consulta real do comprador escrita por extenso.
- **(1) Resposta direta obrigatória** — slot vazio para 2 a 4 frases
  autocontidas com número + fonte + data. Sem esse bloco preenchido,
  **não publica**.
- **(2) Tabela de dados obrigatória** — especificação por cluster;
  linha sem fonte e sem data sai da tabela. Em `mercado_dados`, o
  bloqueio de dado vem impresso aqui.
- **(3) Links internos obrigatórios** — slots: pilar do cluster, 2
  textos irmãos, página do bairro quando houver.
- **(4) Convite de captura** — uma das `OPCOES_CAPTACAO` oficiais
  (que **não mudaram**), mapeada pelo cluster: guia mapeia pelo
  bairro (condomínio → "Casa em condomínio"; demais → "Casa em
  bairro aberto"), compra/financiamento mapeia pelo satélite,
  mercado usa "Casa em bairro aberto", lançamentos usam
  "Lançamento, ainda em obra", vida_cidade mantém a regra atual.
- **(5) Foto** — foto real do bairro/obra; banco de imagem só
  identificado como ilustrativo.
- **(6) Quem assina e quem revisa** — autor corretor responsável,
  revisor, fonte de cada número. Em cluster YMYL
  (`compra_financiamento`): **REVISÃO HUMANA OBRIGATÓRIA antes de
  publicar**, impresso na pauta.
- **(7) Teste Who/How/Why** — 3 linhas (quem fez, como foi feito com
  automação/IA declaradas, por que existe), escritas na conferência.

### Modo refresh

`gerar.py --refresh` (com `--refresh-de "<título>"` opcional) gera a
pauta de atualização de texto já publicado, com o roteiro: conferir
preço, taxa, lei e dados contra fonte do dia; escrever o que mudou
(o **diff**) antes de republicar; `updateDate` só com mudança real;
verificar links internos; texto fraco demais **não se republica** —
marca-se para consolidar com o texto mais forte do mesmo assunto.
Sem `--refresh-de`, o título é sorteado (pela seed) da fila
`assets/fila-refresh.json`; fila vazia e sem `--refresh-de` é erro
honesto que explica como alimentar a fila.

### Compatibilidade

`gerar.py` sem flags novas continua funcionando (a rotina da
madrugada chama assim) e `app.py` chama a mesma `gerar_md`, cuja
assinatura só ganhou parâmetros opcionais no fim. As seções novas
entram como acréscimo: o formato geral do MD (seções 1 a 7, molde da
seção 6, gates) é o mesmo.

## Cadência recomendada

- **2 textos novos + 2 atualizações (refresh) por semana** — a
  proporção mínima de refresh é 1 para cada 1 novo; o refresh é o
  ROI mais documentado de blog (pesquisa, Frente A1.5).
- **Relatório de mercado trimestral, sempre no mesmo endereço**
  (cluster `mercado_dados`, tipo relatório), alimentando o ranking
  de bairros e a pauta de imprensa local da edição.
- **Guia de bairro é o cluster nº 1** (peso 35): um guia por bairro
  onde a Imobiliária Saber realmente vende, evergreen e atualizado
  no refresh, nunca template com o nome trocado.
- Calculadoras e páginas programáticas por bairro são produto do
  site, não pauta deste gerador; entram quando houver dado
  suficiente por bairro (ranking C3, itens 4 e 9).

## Governança anti-risco

- **Pauta sem dado não entra:** `mercado_dados` bloqueia sem o dado
  da carteira/CRM; guia bloqueia sem a ficha; essencial sem fonte
  bloqueia em qualquer cluster (regras duras da seção 5 do MD).
- **Revisão humana bloqueante em YMYL:** dinheiro e lei só publicam
  com revisor humano conferindo número, regra e prazo contra a fonte
  primária do dia — impresso na pauta do cluster.
- **Poda trimestral:** na rodada do relatório trimestral, revisar o
  acervo: texto sem impressão e sem clique por 2 trimestres se
  consolida com o mais forte do assunto ou sai; canibalização (dois
  textos na mesma intenção) se resolve na consolidação do refresh.
- **Pouco volume de propósito:** conteúdo genérico em massa é o
  padrão que o Google pune (scaled content abuse, mar/2024 —
  pesquisa, Frente A2). O gerador prefere bloquear a completar com
  chute: erro honesto é comportamento correto, não falha.
- **Registro:** cada pauta registrada no histórico leva o
  `cluster_id`, para a conferência saber de que cluster cada texto
  nasceu.

## Decisões tomadas nesta implementação

- Os temas sintéticos de guia/satélite/tipo/tema de obra vivem em
  `clusters.json`, **não** em `macro_temas.json` — o banco de temas e
  as contagens dos testes antigos não mudam.
- O tipo "relatório" de `mercado_dados` **não é barrado pelo
  histórico**: relatório é recorrente por desenho (mesma página,
  edição nova). Comparativo e ranking seguem o mesmo sorteio de
  tipo; quem impede repetição vazia é o bloqueio de dado e o diff
  do refresh.
- A fila de refresh (`assets/fila-refresh.json`) é uma lista simples
  de títulos exatos já publicados (aceita também objetos com a chave
  "titulo"). Nasce vazia, de propósito: quem alimenta é a rotina,
  com títulos reais do blog.
- Reparo pré-existente: `app.py` tinha uma aspa de abertura faltando
  na linha 311 (o arquivo não compilava, no repositório e no local).
  A aspa foi restaurada nesta mesma entrega; nenhuma outra linha do
  `app.py` foi tocada.
