# Arquivo de bairros de Indaiatuba — Imobiliária Saber

Diego, 2026-12-20: cada bairro com documento, e em todo bairro o link
oficial da Prefeitura com o mapa:
https://www.indaiatuba.sp.gov.br/engenharia/mapas/loteamentos/

É o que separa texto que sabe de texto que manda conferir a rua.

## Onde fica

- `assets/bairros-arquivo.json` — um registro por bairro. É isto que o
  gerador lê (`src/gerador.py`, seção 3.1 da pauta).
- `atualizar_arquivo_bairros.py` — relê o catálogo do CRM, entra bairro
  novo como pendente, atualiza quantos imóveis ativos há em cada um e
  ordena a fila. Nunca apaga pesquisa feita.
- `assets/bairros.json` — continua sendo a lista do sorteio. Quando o
  documento provar que a zona estava errada, corrija lá também, com nota.

## Regras, sem exceção

1. **Só fato com fonte.** Prefeitura (mapas, lista de loteamentos,
   Imprensa Oficial, Educação, Saúde), Correios, SEE-SP, cartório.
   Anúncio de concorrente, portal de CEP e memória do modelo não são fonte.
2. **Sem documento, campo vazio** e item em `nao_confirmado`, escrito
   como "não confirmado na fonte consultada". Isso nunca é "não existe".
3. **Perto não é dentro.** Escola e posto de saúde só entram se a fonte
   provar que ficam no bairro. Distância e vizinho não se chutam.
4. **CEP de rua é CEP de rua.** Não existe CEP único inventado do bairro.
5. **Tipo aberto/fechado só com documento.** "Interesse social" no
   decreto não diz aberto nem fechado.
6. **Obra não é serviço funcionando.** Creche em obra entra como obra,
   com a previsão da Prefeitura e a data da fonte.
7. **Mapa:** a Prefeitura avisa que os mapas são meramente informativos
   e prevalece o Cartório de Registro de Imóveis. Todo texto do blog
   leva o link uma vez, com esse aviso em palavras simples. Bairro fora
   da lista recebe o link sem a afirmação de que o mapa dele está lá.
   Nunca copiar o mapa como imagem, nunca medir distância nele, nunca
   tirar dele escola, saúde ou CEP sem outra fonte.
8. **Parecido não é igual.** Dúvida de nome parecida se registra até
   documento ou decisão de Diego. Encerradas: Vila Alpes Suíços ×
   Jardim Alpes Suíços (vale o oficial, Jardim Alpes Suíços) e Jardim
   Santiago × Jardim Santhiago (Diego, 2026-12-22: é o mesmo bairro,
   vale a grafia oficial com H, Jardim Santhiago; a grafia antiga
   fica em `apelidos`) e Chácara Alvorada × Chácaras Alvorada
   (Diego, 2026-12-22: é o mesmo bairro; os dois registros foram
   unidos em Chacaras Alvorada, nome oficial da Prefeitura, e as
   duas grafias do catálogo ficam em `apelidos` e no
   `ALIAS_CATALOGO` do script de atualização).
9. Documento contradisse texto publicado ou anúncio nosso: avisar Diego.
   Anúncio não se corrige em silêncio por causa do arquivo.
10. **Link do mapa é o PDF direto (Diego, 2026-12-22):** o link do
    mapa de cada bairro, registrado em `mapa_oficial_url`, tem que ser
    o link direto do PDF do mapa oficial daquele loteamento na
    Prefeitura — o link que o cliente clica e o download do PDF já
    começa (os endereços `/download/<número>/` da página de mapas
    servem o PDF como anexo). Link da página de mapas, que depois
    leva ao mapa, não serve como link do bairro. Antes de gravar,
    conferir que o link abre mesmo o PDF daquele loteamento.
    Registro com o PDF do próprio loteamento leva `mapa_tipo:
    "bairro"`. **Bairro sem mapa próprio usa o mapa completo da
    cidade (Diego, 2026-12-22):** quem não está na página de mapas
    não tem PDF direto; nesse caso o campo guarda o link do mapa
    completo da cidade de Indaiatuba
    (https://www.indaiatuba.sp.gov.br/download/52649/, malha urbana,
    uso do solo), com `mapa_tipo: "cidade"` para ficar sempre
    distinguível — e a pauta do gerador diz que é o mapa completo da
    cidade, nunca o mapa do bairro. Registro novo do script de
    atualização já nasce assim; a pesquisa troca pelo PDF do bairro
    quando ele existe. O item "mapa próprio não confirmado" continua
    em `nao_confirmado` nesses registros. **Sem "ainda" na frase do
    mapa da cidade (Diego, 2026-12-22):** bairro sem mapa próprio é
    em geral bairro antigo, que provavelmente nunca terá mapa
    próprio na Prefeitura — a frase diz que o bairro não tem mapa
    disponível e pronto, sem dar a entender que o mapa vai chegar um
    dia. Vale para a página de bairros do blog e para a pauta do
    gerador (seção 3.1). **Frase curta do mapa da cidade (Diego,
    2026-12-22):** na página de bairros do blog e na pauta do
    gerador, o bairro sem mapa próprio mostra só a frase "Este
    bairro não tem mapa disponível na Prefeitura." e o link com o
    texto "Mapa completo da cidade", apontando para o PDF do mapa
    completo. Saiu a frase do meio ("O link abre o mapa completo
    da cidade de Indaiatuba.") e o "(Prefeitura)" do texto do
    link. Motivo: texto mais curto, decisão de Diego.

## Rotina

Cron `arquivo-bairros-indaiatuba`, dias úteis à tarde: 5 bairros por
dia, na ordem da fila (quem tem mais imóvel nosso primeiro). Fila do
catálogo acabou, segue pelos bairros de moradia do sorteio. Tudo
conferido, silêncio.

Depois de gravar: testes do gerador e subida ao GitHub
`saberltda/SaberGerador`, para o Streamlit e a madrugada lerem a mesma
ficha.

## Estado em 2026-12-20

88 nomes de bairro no catálogo ativo (141 imóveis), mais o Monte Verde.
68 estão na lista de loteamentos da Prefeitura; 20 não foram achados
naquela lista (Centro, Cidade Nova, Buru, Tombadouro, Monte Carmelo e
outros) — ausência na lista não é ausência do bairro.

O catálogo tem nome repetido em grafia diferente: Park Gran Reserve e
Loteamento Park Gran Reserve, London Park e Residencial London Park,
Jardim Montreal Residence e Montreal Residence, Chácara e Chácaras
Alvorada, Parque Villa e Vila dos Pinheiros, Cidade Nova e Cidade
Nova I. O arquivo guarda como está no catálogo; juntar é decisão de
cadastro, não do arquivo.

Atualização 2026-12-20 (lotes 3 e 4): 21 parciais, 68 pendentes, de 89.
Entraram Centro, Cidade Nova I, Jardim Barcelona, Jardim Bréscia,
Jardim Regina, Jardim Residencial Veneza, Jardim Santiago, Jardins do
Império, Núcleo Habitacional Brigadeiro Faria Lima e Parque Boa
Esperança. Centro e Cidade Nova I estão na Lista de Loteamentos
(BR CENTRO, BR CIDADE NOVA), mas não na página de mapas:
`nome_oficial_prefeitura` continua vazio para a pauta não afirmar mapa
que não foi achado. Santiago × Santhiago: a Imprensa Oficial de 2008
usa as duas grafias para o mesmo imóvel; dúvida mantida sem decreto.

Atualização 2026-12-21 (lote 5): 26 parciais, 67 pendentes, de 93.
Entraram Buru, Parque Residencial Indaiá, Parque da Grama, Quinta do
Lago e Residencial Evidências. Buru é bairro histórico amplo (BR BURU
na Lista, fora da página de mapas; escolas e UBS do Campo Bonito não
são dele). Parque Residencial Indaiá tem 3 escolas públicas e UBS
provadas dentro. Parque da Grama é loteamento isolado (leis de 2001 e
2010, áreas divergentes) com CEP por rua do Cadastro. Quinta do Lago
e Residencial Evidências: nenhum documento oficial consultado provou
aberto/fechado, decreto ou CEP — tipo ficou vazio, mesmo com o
sorteio dizendo condomínio fechado (sem prova de erro, sorteio não
foi mexido).

Atualização 2026-12-22 (lote 6): 32 parciais, 61 pendentes, de 93.
Entraram Residencial Milano, Vila Almeida, Vila Alpes Suíços, Vila
Sfeir, Villa VIC e Aqui Se Vive. Os cinco loteamentos têm CEP por rua
do Cadastro Imobiliário da Prefeitura (tabela de 01/06/2026) e leis
municipais antigas ou de denominação como prova de existência; nenhum
teve decreto de aprovação, tipo aberto/fechado, escola ou UBS dentro
provados. Vila Alpes Suíços: todas as fontes oficiais dizem "Jardim
Alpes Suíços" (Cadastro código 183) e nenhuma diz "Vila"; as ruas
coincidem com as do catálogo e a dúvida ficou registrada no registro,
sem fundir os nomes. Villa VIC: não consta na Lista, nos mapas nem no
Cadastro — é o nome dos condomínios habitacionais da VIC Engenharia
no programa Céu Azul Residencial (notícia oficial da Prefeitura de
03/06/2024, entrega no Conjunto Habitacional Residencial Veredas da
Conquista); entrou como parcial só com esses fatos e a dúvida
registrada, para Diego decidir o nome no cadastro. Detalhe em
`assets/bairros-arquivo/pesquisa-lote6.json`.

Atualização 2026-12-22 (decisão de Diego — Alpes Suíços): Diego
confirmou que Vila Alpes Suíços e Jardim Alpes Suíços são o mesmo
bairro; vale o nome oficial, Jardim Alpes Suíços. A dúvida de nome
foi encerrada no registro: "Vila Alpes Suíços" segue como nome do
catálogo (campo `bairro`), o nome oficial fica em
`nome_oficial_prefeitura`, a decisão está escrita em `duvida_nome`
e o item de identidade saiu do `nao_confirmado` (também no detalhe
do lote 6). A contagem não muda: 32 parciais, 61 pendentes, de 93.

Atualização 2026-12-22 (regra do mapa em PDF direto e lote 7):
40 parciais, 53 pendentes, de 93. Pela regra nova do item 10, os
32 bairros já pesquisados tiveram o link do mapa conferido um a um:
26 estavam com o link da página de mapas e foram corrigidos para o
PDF direto do loteamento (link aberto e conferido, um a um); 6 não
estão na página de mapas — Jardim Santiago (a página traz Jardim
Santhiago, não provado ser o mesmo), Centro, Buru, Cidade Nova I,
Núcleo Habitacional Brigadeiro Faria Lima e Villa VIC — e ficaram
com o campo do mapa vazio e o item em `nao_confirmado`. Entraram no
lote 7: Carlos Aldrovandi, Chácara Alvorada, Chácaras Alvorada,
Chácara Belvedere, Cidade Nova II, Jardim América, Jardim Beija
Flor e Jardim Bela Vista, já com o PDF direto de cada um. Carlos
Aldrovandi tem escola e UBS provadas dentro (EMEB Vera Tosca
Magnusson Belluomini e UBS Jd. Carlos Aldrovandi, os dois na área do
loteamento pelo Cadastro); Jardim América tem a EMEB Miyoji
Takahara dentro; Jardim Bela Vista tem creche e UBS dentro (Creche
Dom Paulo de Tarso Campos e UBS Jd. Bela Vista, na Rua Jorge Alves
Brown). Chácara Alvorada e Chácaras Alvorada são dois nomes do
catálogo para o mesmo loteamento oficial (CH ALVORADA, código 6 do
Cadastro): dúvida registrada nos dois, sem fundir. Cidade Nova II é
a Gleba 2 (Lista BR CIDADE NOVA GL 2, Cadastro código 35, leis de
1974/1979 com as ruas do bloco); não está na página de mapas, então
nome oficial e mapa ficam vazios, como na Cidade Nova I. Jardim
Bela Vista é o JD BELA VISTA (código 219), distinto do BR BELA
VISTA (código 510). Detalhe em
`assets/bairros-arquivo/pesquisa-lote7.json`. Pendentes e registros
novos do script de atualização ainda nascem com o link da página
como padrão, e a pauta do gerador (seção 3.1) ainda usa o link da
página: trocar isso é decisão de Diego.

Atualização 2026-12-22 (gerador trocado para o PDF direto): Diego
aprovou e o gerador foi trocado — a seção 3.1 usa o PDF direto do
mapa do bairro quando o arquivo o confirma, e registro novo do
script nasce sem link de mapa. Testes 17/17.

Atualização 2026-12-22 (decisões de Diego — Santhiago e mapa da
cidade): duas decisões aplicadas no mesmo dia. (1) Jardim Santiago
é Jardim Santhiago: Diego confirmou que é o mesmo bairro e que a
grafia oficial é com H. O registro passou a "Jardim Santhiago",
com "Jardim Santiago" em `apelidos`, nome oficial preenchido e o
PDF direto do loteamento (download/35156, arquivo
122-jardim-santhiago.pdf, conferido) em `mapa_oficial_url` com
`mapa_tipo: "bairro"`; a dúvida de nome virou registro da decisão,
com a evidência das Leis nº 3.309/1996 e nº 6.860/2018 (as duas
grafias para o mesmo imóvel, matrícula 40.778). O detalhe do lote
4 foi atualizado junto, como no caso Alpes Suíços. (2) Bairro sem
mapa próprio usa o mapa completo da cidade: Centro, Buru, Cidade
Nova I, Cidade Nova II, Núcleo Habitacional Brigadeiro Faria Lima
e Villa VIC receberam o link download/52649 com `mapa_tipo:
"cidade"`, e os 53 registros pendentes que guardavam o link da
página de mapas foram convertidos para o mesmo padrão. O gerador
(seção 3.1) ganhou a frase do mapa da cidade para esses bairros, e
o script de atualização nasce registros novos já com o mapa da
cidade. Estado: 34 registros com mapa do bairro, 59 com mapa da
cidade, de 93; a contagem de parciais e pendentes não muda (40
parciais, 53 pendentes).

Atualização 2026-12-22 (lote 8): 45 parciais, 48 pendentes, de 93.
Entraram no lote 8: Jardim Brasil, Jardim Casablanca, Jardim
Esplanada II, Jardim Hubert e Jardim Itamaracá — os 5 pelo Cadastro
Imobiliário da Prefeitura (tabela de 01/06/2026), com CEP por rua.
Jardim Brasil tem escola, creche e UBS provadas dentro (EMEB Dom
Ildefonso Stehle e Creche Prof.ª Dalva Coltro Denny, na Rua Tereza
Bonito; UBS Jd. Brasil, na Av. Luiz Carlos Prestes, 305) e decreto
de viela de 2010. Jardim Esplanada II tem a UBS Jardim Esplanada
dentro (Rua Pedro Donda, 171) e a sede da Prefeitura fica no bairro;
escola pública dentro não foi confirmada. Jardim Itamaracá tem
escola e UBS provadas dentro (EMEB Prof. João Emílio Angelieri, na
Rua Teotônio Vilela, 136; UBS Itamaracá, na Rua Romário Capossoli,
86). Jardim Hubert já existia em 2007 (Imprensa Oficial nº 431, de
14/11/2007); escola e saúde dentro não foram confirmadas, nem no
Jardim Casablanca. Tipo aberto/fechado e decreto de aprovação não
foram provados em nenhum dos 5: no Jardim Casablanca, a lista do
sorteio diz condomínio fechado, mas a página da SEMURB de Coleta
Domiciliar Urbana 2026 não traz o bairro entre os condomínios
fechados do programa — sem documento que prove erro, o
`assets/bairros.json` não foi alterado. Os 5 constam na página de
mapas da Prefeitura, mas o site não abriu no navegador nesta data e
o link direto do PDF de cada mapa não foi obtido: os 5 ficaram com
o mapa completo da cidade (`mapa_tipo: "cidade"`), com o item em
`nao_confirmado`. Detalhe em
`assets/bairros-arquivo/pesquisa-lote8.json`.

Atualização 2026-12-22 (unificação Alvorada — decisão de Diego):
44 parciais, 48 pendentes, de 92. Diego confirmou que Chácara
Alvorada e Chácaras Alvorada são o mesmo bairro e mandou juntar.
Nome oficial verificado em fonte primária: Chacaras Alvorada —
página de mapas da Prefeitura (item "Chacaras Alvorada", PDF
download/10931), Lista de Loteamentos (CH | ALVORADA) e Cadastro
Imobiliário (loteamento código 6, ALVORADA CH.). Nenhuma fonte
oficial traz o nome no singular; o singular só existe no catálogo
(código 24). Os dois registros viraram um só: códigos ativos 24 e
183 unidos, 2 imóveis ativos, e todos os dados confirmados dos
dois (que eram idênticos: 24 CEPs por rua, 5 fatos oficiais, mapa
do bairro) preservados sem perda. As duas grafias do catálogo
entram em `apelidos` e no `ALIAS_CATALOGO` do script de
atualização, para a grafia variante não recriar registro. Uma
divergência de acento fica registrada: as leis municipais nº
2.506/1989, nº 2.745/1991 e nº 3.996/2001 escrevem "Chácaras
Alvorada", com acento, enquanto a página de mapas da Prefeitura
escreve sem acento; vale a grafia da Prefeitura, que é a fonte do
campo `nome_oficial_prefeitura`, e a grafia das leis fica em
`apelidos` e nos fatos oficiais. Detalhe em
`assets/bairros-arquivo/pesquisa-alvorada-unificacao.json`.

Atualização 2026-12-23 (lote 9): 49 parciais, 95 pendentes, de 144.
O script de atualização expandiu o arquivo para 144 registros (o
catálogo cresceu). Entraram no lote 9 os 5 primeiros pendentes que
nunca tinham sido pesquisados: Campo Bonito, Jd. Morada do Sol,
Mato Dentro, Chacaras Alvorada e Jardim Siena — os parciais acima
deles na fila (Parque Barnabé, Park Gran Reserve, Jardim Bom
Sucesso e Jardim das Araras) são do lote 1, de 2026-12-20, e não
foram refeitos. Campo Bonito é o loteamento Parque Campo Bonito do
Cadastro (código 304, 22 CEPs por rua), com EMEB Maria Helena da
Costa e Silva e UBS do Campo Bonito provadas dentro; a Prefeitura o
localiza no bairro Buru, e a dúvida de nome ficou registrada.
Jd. Morada do Sol (Cadastro código 95) tem 3 escolas e 3 UBS
provadas dentro, com endereços da Educação e da Saúde da
Prefeitura; não consta na página de mapas, então ficou com o mapa
da cidade. Mato Dentro é bairro amplo (BR na Lista, Cadastro
código 503, 5 logradouros), com a Creche Vera Lúcia Tachinardi
Mizurini provada dentro; UBS em funcionamento dentro não foi
confirmada. Jardim Siena (Cadastro código 336) foi concluído em
2024 segundo a notícia oficial do IPTU 2025; só 3 ruas têm CEP na
tabela e o tipo aberto/fechado não foi provado — a lista de
condomínios fechados da SEMURB não o traz, o que sozinho não prova
que é aberto, e o sorteio não foi mexido. Chacaras Alvorada foi
reaplicado da pesquisa do lote 7 e da unificação de 2026-12-22,
porque a atualização do catálogo o recriou vazio como pendente.
O site da Prefeitura não abriu no navegador ao vivo nesta data
(conexão reiniciada), como no lote 8: os itens da página de mapas
foram conferidos na cópia da página e os links diretos dos PDFs de
Campo Bonito e Jardim Siena não foram obtidos, ficando o mapa
completo da cidade nos dois. Detalhe em
`assets/bairros-arquivo/pesquisa-lote9.json`.

Atualização 2026-12-24 (lote 10): 54 parciais, 90 pendentes, de 144.
Entraram Terra Magna, Vila Brizzola, Vila Paradiso, (Quadra V /
Lote 15) e Alto de Itaici — os 5 primeiros pendentes nunca
pesquisados na ordem do arquivo. Terra Magna e Jardim Vila
Paradiso tiveram o tipo provado pela página da SEMURB de Coleta
Domiciliar Urbana 2026 (os dois na lista de condomínios
residenciais fechados); Terra Magna não consta na Lista, nos
mapas nem no Cadastro, então nome oficial, decreto, ano e CEP
ficaram sem prova. Vila Brizzola tem 3 escolas públicas provadas
dentro (Creche Janette Vieira Vaqueiro, EMEB Maria João de Campos
e EMEB Sérgio Mário de Almeida) e 24 CEPs por rua do Cadastro
(código 28); saúde dentro não foi confirmada. Vila Paradiso é o
Jardim Vila Paradiso do Cadastro (código 203, 16 CEPs por rua) e
já existia na Lei nº 4.067/2001. Alto de Itaici é o Jardim
Residencial Alto de Itaici, com decreto de aprovação provado:
Decreto nº 9.166, de 29/12/2006 (citado no Decreto nº 10.330/2009,
Imprensa Oficial nº 529, de 31/07/2009), 8 CEPs por rua do
Cadastro (código 260) e tipo sem prova (a UBS de Itaici fica na
Vila Florença, só atende o bairro). Os PDFs diretos dos mapas de
Brizzola (download/58611), Paradiso (download/52581) e Alto de
Itaici (download/3475) foram abertos e conferidos. (Quadra V /
Lote 15) não é bairro: é quadra/lote gravado no campo bairro do
cód. 252, cujo título no CRM diz Jardim Casablanca (que já tem
registro próprio) — dúvida registrada no registro, nada corrigido
no cadastro, e Diego avisado no relatório do dia. Testes do
gerador 27/27. A subida ao GitHub saberltda/SaberGerador NÃO foi
feita: o conector custom.github-saberltda respondeu 401 na
leitura de prova (é o bloqueio já registrado da troca da chave
para a conta do blog, dps-maker); os arquivos estão gravados e
conferidos localmente, aguardando a resolução do lado saberltda.
Detalhe em `assets/bairros-arquivo/pesquisa-lote10.json`.

Atualização 2026-12-25 (lote 11): 59 parciais, 87 pendentes, de 146.
O script de atualização expandiu o arquivo para 146 registros.
Entraram Chácara Colinas de Indaiatuba, Chácara Recreio Campestre,
Jardim Amstalden, Jardim Juliana e Jardim Laguna — os 5 primeiros
pendentes nunca pesquisados na ordem do arquivo. Jardim Amstalden é
o Jardim Amstalden Residence das fontes oficiais (Cadastro código
241, 9 CEPs por rua) e o tipo condomínio residencial fechado foi
provado pela página da SEMURB de Coleta Domiciliar Urbana 2026, o
que confirma a zona do sorteio, sem alteração no assets/bairros.json.
Jardim Juliana tem 6 CEPs por rua do Cadastro (código 81). Jardim
Laguna tem 13 CEPs por rua (código 309) e a Creche Prof.ª Amélia
Augusta Pinto da Cunha provada dentro (Rua Betty Hass de Campos,
s/n, Termo de Colaboração nº 739/2024; operação escolar iniciada no
2º semestre de 2025); o Decreto nº 12.656/2016 é de cancelamento de
viela, não de aprovação. No Jardim Laguna, o sorteio diz condomínio
fechado e a lista de fechados da SEMURB não traz o bairro — sem
documento que prove erro, o sorteio não foi mexido. Chácara Colinas
de Indaiatuba e Chácara Recreio Campestre não aparecem com esse
nome em nenhuma fonte oficial: há loteamentos parecidos (Colinas
de Indaiatuba I e II, códigos 37 e 38; Recreio Campestre Jóia,
código 79, e Recreio Campestre Internacional de Viracopos) e, sem
endereço dos imóveis cód. 262 e 263 no CRM, não foi provado qual
deles é o do catálogo — dúvida registrada nos dois registros, sem
fundir nomes nem atribuir CEPs. Saúde pública dentro não foi
confirmada em nenhum dos 5. O site da Prefeitura não abriu no
navegador ao vivo nesta data (conexão reiniciada), como nos lotes
8 e 9: os PDFs diretos dos mapas de Amstalden Residence, Juliana e
Laguna não foram obtidos e os três ficaram com o mapa completo da
cidade, com o item em nao_confirmado. Testes do gerador 27/27. A
subida ao GitHub saberltda/SaberGerador NÃO foi feita: o conector
custom.github-saberltda respondeu que as credenciais não estão
disponíveis nesta sessão (403 da política do conector) e o conector
custom.github, que leu a conta saberltda com sucesso, é só de
leitura; a leitura de conferência mostrou o arquivo remoto ainda
na versão antiga. Os arquivos estão gravados e conferidos
localmente, aguardando a resolução do acesso. Detalhe em
`assets/bairros-arquivo/pesquisa-lote11.json`.

## Nota de Diego — 2026-12-25 (lote 11)
"Chácara Colinas de Indaiatuba" e "Chácara Recreio Campestre" **são bairros
diferentes** — não juntar um com o outro. A correspondência de cada nome com
os nomes oficiais parecidos (Colinas de Indaiatuba I/II; Recreio Campestre
Jóia/Internacional de Viracopos) segue **não confirmada** em fonte oficial;
os imóveis cód. 262 e 263 não têm endereço no CRM para desempatar.

Atualização 2026-12-28 (lote 12): 64 parciais, 82 pendentes, de 146.
Entraram Residencial London Park, Jardim Montreal Residence, Jardim
Morada do Sol, Jardim Morumbi e Jardim Park Gran Reserve — os 5
primeiros pendentes nunca pesquisados na ordem do arquivo. London
Park (Cadastro código 324, 17 CEPs por rua) e Park Gran Reserve
(Cadastro código 318, 28 CEPs por rua) tiveram o tipo condomínio
residencial fechado provado pela página da SEMURB de Coleta
Domiciliar Urbana 2026, confirmando a zona do sorteio, sem alteração
no assets/bairros.json. Os PDFs diretos dos mapas de London Park
(download/43753) e Montreal Residence (download/23235) foram abertos
e conferidos pelo título. Jardim Morada do Sol reaplicou a pesquisa
do lote 9 do registro "Jd. Morada do Sol" (mesmo loteamento, código
95: 138 CEPs, 3 escolas e 3 UBS provadas dentro) e Jardim Park Gran
Reserve reaplicou a do lote 1 do registro "Park Gran Reserve", com
os CEPs do Cadastro acrescentados. Jardim Morumbi tem a EMEB Prof.ª
Renata Guimarães Brandão Anadão provada dentro (Rua Antonio
Quinteiro, s/n; inaugurada em 20/03/2008) e 16 CEPs por rua (código
96); consta na página de mapas, mas o link direto do PDF não foi
obtido, então ficou com o mapa completo da cidade. Jardim Montreal
Residence: a SEMURB chama o local de "Cond." na tabela de
alterações da coleta, mas ele não consta na lista de condomínios
fechados integrados ao programa — sem documento que feche a prova,
o tipo ficou vazio e o sorteio não foi mexido. Decreto e ano de
aprovação não foram provados em nenhum dos 5 (os decretos achados
são de viela: nº 8.755/2006 no Morumbi e nº 14.850/2023 no Gran
Reserve). Saúde pública dentro não foi confirmada em London Park,
Montreal, Morumbi e Gran Reserve. Nomes repetidos do mesmo
loteamento seguem em registros separados (juntar é decisão de
cadastro). Nenhum documento contradisse texto publicado ou anúncio
nosso. Testes do gerador 27/27. Detalhe em
`assets/bairros-arquivo/pesquisa-lote12.json`.

Atualização 2026-12-29 (lote 13): 69 parciais, 77 pendentes, de 146.
Entraram Jardim Park Vista Real, Jardim Pau Preto, Jardim Pedroso,
Jardim Piemonte e Jardim Portal de Itaici — os 5 primeiros pendentes
nunca pesquisados na ordem do arquivo. Jardim Park Vista Real teve
decreto de aprovação e tipo provados pelo Decreto nº 14.533/2022
(Imprensa Oficial nº 2328, de 16/05/2022): loteamento residencial
fechado, 199 lotes residenciais, área de 174.583,16 m², matrícula
114.663, GRAPROHAB Certificado nº 07/2022; o bairro não consta na
lista do sorteio, então nada havia a corrigir no assets/bairros.json.
Jardim Portal de Itaici teve o tipo condomínio residencial fechado
provado pela página da SEMURB de Coleta Domiciliar Urbana 2026,
confirmando a zona do sorteio; o Decreto nº 8.975/2006 dele é de
cancelamento de viela, não de aprovação. Jardim Piemonte: o sorteio
diz condomínio fechado e a lista de fechados da SEMURB não traz o
bairro — sem documento que prove erro, o sorteio não foi mexido e o
tipo ficou vazio. Jardim Pau Preto tem a EMEB Prof.ª Sinésia Martini
provada dentro (Praça Votura, s/n) e 20 CEPs por rua do Cadastro
(código 107); a Escola Estadual Prof. Geraldo Enéas de Campos, que a
notícia da revitalização da Praça Votura coloca ao lado da praça,
não foi registrada como escola dentro porque a fonte consultada não
traz o endereço dela. O Cadastro traz ainda o código 545 com o nome
PAU PRETO e 2 logradouros, sem prova de que sejam do loteamento do
código 107: não foram atribuídos. Jardim Pedroso tem a UBS Integrada
Jardim Pedroso provada dentro (Rua Eurico Primo Venturine, 610, rua
do loteamento pelo Cadastro código 109) e 8 CEPs por rua. CEPs por
rua do Cadastro: Park Vista Real 7 (código 340; 3 logradouros sem
CEP na tabela), Piemonte 15 (código 317; o bloco começa na
denominação antiga 2) e Portal de Itaici 14 (código 226). Decreto e
ano de aprovação não foram provados em Pau Preto, Pedroso, Piemonte
e Portal de Itaici. Escola pública dentro não foi confirmada em
Park Vista Real, Pedroso, Piemonte e Portal de Itaici; saúde pública
dentro não foi confirmada em Park Vista Real, Pau Preto, Piemonte e
Portal de Itaici. O site da Prefeitura não abriu no navegador ao
vivo nesta data (conexão reiniciada), como nos lotes 8, 9 e 11: os
links diretos dos PDFs dos mapas dos 5 não foram obtidos e os 5
ficaram com o mapa completo da cidade, com o item em
nao_confirmado. Nenhum documento contradisse texto publicado ou
anúncio nosso. Testes do gerador 27/27. Detalhe em
`assets/bairros-arquivo/pesquisa-lote13.json`.

Atualização 2026-12-30 (lote 14): 74 parciais, 72 pendentes, de 146.
Entraram Jardim Residencial Alpnach, Jardim Residencial Belle Vista,
Jardim Residencial Di Itália, Jardim Residencial Dona Maria Cândida
e Jardim Residencial Helvétia Park I — os 5 primeiros pendentes nunca
pesquisados na ordem do arquivo. Os 5 constam na Lista de
Loteamentos e na página de mapas da Prefeitura. CEPs por rua do
Cadastro Imobiliário (tabela de 01/06/2026): Alpnach 10 (código
378), Belle Vista 7 (código 354, ruas só numeradas), Di Itália 8
(código 366; a Avenida Manoel Ruz Peres consta sem CEP) e Helvétia
Park I 20 (código 228). Jardim Residencial Dona Maria Cândida (cód.
302) reaplicou a pesquisa do lote 1 do registro sem acento (mesmo
loteamento: Decreto nº 14.337/2021, loteamento residencial fechado,
mapa do bairro download/55418), com os 20 CEPs por rua do Cadastro
(código 335) acrescentados; os registros seguem separados. Helvétia
Park I teve o tipo condomínio residencial fechado provado pela
página da SEMURB de Coleta Domiciliar Urbana 2026 ("Cond. Jd. Res.
Helvetia Park" na lista de fechados integrados, sem distinguir os
módulos I, II e III), confirmando a zona do sorteio; as leis de
denominação de ruas de 2008/2009 provam que o loteamento já
existia, mas decreto e ano de aprovação não foram provados.
Alpnach: a Lei nº 8.483, de 07/05/2026, denomina a Rua 07 do
loteamento. Tipo aberto/fechado e decreto/ano de aprovação não
foram provados em Alpnach, Belle Vista e Di Itália — nos três o
sorteio diz condomínio fechado e a lista de fechados da SEMURB não
traz os bairros; sem documento que prove erro, o
`assets/bairros.json` não foi alterado. Escola pública e saúde
pública dentro não foram confirmadas em nenhum dos 5. A página de
mapas traz o item "Jardim Residencial Belle Vista" duas vezes, sem
prova de que sejam glebas distintas: dúvida registrada no registro.
O site da Prefeitura não abriu no navegador ao vivo nesta data
(conexão reiniciada), como nos lotes 8, 9, 11 e 13: os links
diretos dos PDFs dos mapas de Alpnach, Belle Vista, Di Itália e
Helvétia Park I não foram obtidos e os 4 ficaram com o mapa
completo da cidade, com o item em `nao_confirmado`. Nenhum
documento contradisse texto publicado ou anúncio nosso. Testes do
gerador 27/27. Detalhe em
`assets/bairros-arquivo/pesquisa-lote14.json`.

Atualização 2026-12-31 (lote 15): 79 parciais, 67 pendentes, de 146.
Entraram Jardim Residencial Helvétia Park II, Jardim Residencial
Monte Carmelo, Jardim Residencial Ravello, Jardim Residencial Viena
e Jardim Santa Cruz — os 5 primeiros pendentes nunca pesquisados na
ordem do arquivo. CEPs por rua do Cadastro Imobiliário (tabela de
01/06/2026): Helvétia Park II 7 (código 259), Monte Carmelo 13
(código 379), Ravello 18 (código 368) e Viena 10 (código 302).
Monte Carmelo teve decreto e ano provados: Decreto nº 15.457, de
12/06/2025 (Imprensa Oficial nº 3292, de 26/06/2025), 1.051 lotes
(678 residenciais e 373 de uso misto), área de 372.820,00 m² no
bairro Campo Bonito, GRAPROHAB Certificado nº 414/2024; o decreto
não diz que o loteamento é fechado e a lista de fechados da SEMURB
não o traz — tipo ficou vazio e o sorteio não foi mexido. Monte
Carmelo não consta na página de mapas consultada, então o nome
oficial ficou vazio, como no Centro e na Cidade Nova I. Ravello
teve decreto, ano e tipo provados pelo Decreto nº 15.251, de
26/08/2024 (Imprensa Oficial nº 3028, de 30/08/2024): art. 5º diz
que o loteamento tem caráter residencial fechado, 710 lotes
residenciais, área de 597.241,09 m², GRAPROHAB Certificado nº
208/2024 — confirma a zona do sorteio. Helvétia Park II e Viena
tiveram o tipo condomínio residencial fechado provado pela página
da SEMURB de Coleta Domiciliar Urbana 2026 ("Cond. Jd. Res.
Helvetia Park", sem distinguir os módulos I, II e III, e "Cond.
Res. Viena"), confirmando a zona do sorteio; decreto e ano não
foram provados nos dois (no Viena, a planta do projeto urbanístico
de 16/04/2013, matrícula 91.462, prova o projeto, não o decreto).
Jardim Santa Cruz ficou sem CEP atribuído: o Cadastro traz os
códigos 45 (Vila Santa Cruz, 6 logradouros) e 161 (Santa Cruz/BR,
dezenas de logradouros) e nenhuma fonte oficial traz "Jardim Santa
Cruz" como nome de loteamento, embora notícias e atos oficiais da
Prefeitura usem o nome para o bairro — dúvida registrada no
registro, sem fundir nomes. Escola pública e saúde pública dentro
não foram confirmadas em nenhum dos 5 (a UBS Jardim Bela Vista
atende moradores do Viena, mas fica no Jardim Bela Vista). Os links
diretos dos PDFs dos mapas não foram obtidos nesta pesquisa e os
5 ficaram com o mapa completo da cidade, com o item em
`nao_confirmado`. Nenhum documento contradisse texto publicado ou
anúncio nosso e o `assets/bairros.json` não foi alterado. Testes
do gerador 27/27. Detalhe em
`assets/bairros-arquivo/pesquisa-lote15.json`.

## Junção do Santa Cruz (2026-12-31, decisão de Diego)

Diego decidiu: bairro antigo, ver nos Correios o nome certo e juntar
os dois. Consulta ao Busca CEP dos Correios em 2026-12-31: um único
bairro com "Santa Cruz" em Indaiatuba, "Jardim Santa Cruz", com 18
logradouros e CEPs de rua de 13344-000 a 13344-115 — as ruas Rosa
Casagrande Scachetti (13344-060) e Simão Stein (13344-075), que a
Prefeitura situa no Jardim Santa Cruz, constam nos Correios nesse
mesmo bairro. Os códigos 45 (Vila Santa Cruz) e 161 (Santa Cruz/BR
Santa Cruz) do Cadastro Imobiliário foram juntados no registro do
Jardim Santa Cruz, com o nome dos Correios e os 18 CEPs gravados rua
a rua. A dúvida de nome saiu de `nao_confirmado` e ficou registrada
resolvida em `duvida_nome`; seguem sem prova tipo, decreto, ano,
escola e saúde dentro. Testes do gerador 27/27. Detalhe em
`assets/bairros-arquivo/pesquisa-juncao-santa-cruz-2026-12-31.json`.

Atualização 2027-01-01 (lote 16): 84 parciais, 62 pendentes, de 146.
Entraram Jardim Umuarama, Jardim Veneza, Jardim Villa Sapezal, Jardim
Vista Verde e Jardim dos Colibris — os 5 primeiros pendentes nunca
pesquisados na ordem do arquivo. CEPs por rua do Cadastro Imobiliário
(tabela de 01/06/2026): Umuarama 8 (código 199; a Praça Romeu
Rodrigues Pedroso, com o CEP geral 13330-000, ficou fora da lista),
Villa Sapezal 9 (código 333), Vista Verde 9 (código 269) e Colibris
22 (código 278). Jardim Veneza ficou sem CEP atribuído: nenhuma
fonte oficial traz "Jardim Veneza" como loteamento — Lista, mapas e
Cadastro trazem só Jardim Residencial Veneza (código 295) e Jardim
Residencial Nova Veneza (código 311) — embora a Imprensa Oficial de
27/05/2025 (nº 3260) use "Jardim Veneza" como nome de bairro, com
imóveis na Rua Dirce Quitzau Deltreggia separados do Jardim
Residencial Nova Veneza; a dúvida ficou registrada no registro, sem
fundir nomes, e o imóvel cód. 207 não tem endereço no CRM para
desempatar. Villa Sapezal foi ligado ao loteamento oficial código
333 pelo endereço do cód. 179 no CRM (Rua José Torres Canário, 80,
CEP 13337-164, iguais aos do Cadastro). Vista Verde teve o tipo
condomínio residencial fechado provado pela página da SEMURB de
Coleta Domiciliar Urbana 2026 ("Cond. Jd. Vista Verde"); o bairro
não consta na lista do sorteio, então nada havia a corrigir no
`assets/bairros.json`. Colibris tem a EMEB Prof.ª Cleonice Lemos
Naressi provada dentro (Rua Tenente Coronel Nézio Rita de Toledo
Filho, s/n; atividades iniciadas em 2014). Umuarama já existia em
2008 (Imprensa Oficial nº 478, área institucional 02, matrícula
69.042) e Vista Verde teve a Rua 01 denominada pela Lei nº
7.997/2023 — nenhum dos dois é decreto de aprovação. Decreto e ano
de aprovação não foram provados em nenhum dos 5; tipo
aberto/fechado não foi provado em Umuarama, Veneza, Villa Sapezal e
Colibris (em Umuarama e Villa Sapezal a lista de fechados da SEMURB
não traz o bairro e, sem documento que prove erro, o sorteio não foi
mexido); saúde pública dentro não foi confirmada em nenhum dos 5 e
escola pública dentro só no Colibris. Os links diretos dos PDFs dos
mapas não foram obtidos nesta pesquisa e os 5 ficaram com o mapa
completo da cidade, com o item em `nao_confirmado`. Nenhum documento
contradisse texto publicado no blog ou anúncio nosso e o
`assets/bairros.json` não foi alterado. Detalhe em
`assets/bairros-arquivo/pesquisa-lote16.json`.

Correção 2027-01-01 (Jardim Umuarama — saúde dentro, apontamento de
Diego): Diego apontou que o Jardim Umuarama tem um PSF enorme, e o
lote 16 tinha registrado a saúde pública dentro do bairro como não
confirmada. Confirmado em fonte primária no mesmo dia: a UBS Jd.
Umuarama "Dr. Roberto Sfeir" fica na Rua Guayi, 124, dentro do
loteamento — página oficial da Prefeitura (segunda a sexta, das 7h
às 17h; telefone (19) 3894-2097) e CNES 3185125 (Centro de
Saúde/Unidade Básica, gestão municipal; ficha atualizada em
17/12/2026). A unidade foi inaugurada em 08/12/2023: prédio de
722,85 m², 8 consultórios médicos, 2 salas de odontologia,
farmácia e sala de vacina, investimento de R$ 3,3 milhões, para
atender uma região de mais de 20 mil pessoas (notícia oficial da
Prefeitura). O campo `saude_no_bairro` do registro foi preenchido,
o fato da inauguração entrou em `fatos_oficiais`, o item de saúde
saiu de `nao_confirmado` e o registro segue parcial (tipo, decreto,
ano, escola dentro e mapa próprio sem prova). A cópia do registro
no detalhe do lote 16 foi atualizada junto, com adendo em
`correcoes`. A contagem não muda: 84 parciais, 62 pendentes, de
146. Script `aplicar-correcao-umuarama.py`.
