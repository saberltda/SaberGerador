# Gerador da Imobiliária Saber

Sorteia uma pauta para o blog, em Python de verdade, com seed.
A pauta é comando de escrita. Não é a postagem, não publica nada e
nada nela está conferido como fato.

## Rodar por dentro (agente)

    python3 gerar.py --saida saidas/pauta.md
    python3 gerar.py --seed 202612200912123 --data 2026-12-20 --saida saidas/pauta.md --registrar

Seed padrão (Diego, 2026-12-20): data + hora + milissegundo de
Indaiatuba (`America/Sao_Paulo`), `AAAAMMDDHHMMmmm` — 20/12/2026 às
09:12 e 123 milissegundos vira `202612200912123`. Cada clique na tela
e cada execução por dentro pedem uma nova a `src.gerador.seed_agora`,
fonte única. `--seed` (ou o campo da tela, que nasce em 0) só para
repetir de propósito uma pauta conhecida.

`--registrar` grava tema+bairro no `historico.json`. Sem ele, o
histórico não muda.

## Rodar a tela (Streamlit)

    pip install -r requirements.txt
    streamlit run app.py

A tela e a linha de comando chamam a mesma função,
`src.gerador.gerar_md`, e mostram/baixam a mesma string. Mesma seed,
mesma data e mesmo histórico dão o mesmo MD.

## Como a trava de sentido funciona

Sem aprendizado de máquina e sem palavra igual. Etiqueta escrita à mão:

1. Cada tema tem um grupo (família, trabalho, dinheiro, casa, natureza,
   esporte, segurança, sono/saúde, longevidade, comunidade).
2. Persona só entra se tiver esse grupo. Dor vem de lista de 2 a 4 por
   tema (`dores_permitidas`).
3. Tema fechado tem `personas_permitidas`: saúde mental dos médicos só
   sorteia médicos; hipismo só quem é do hipismo e só bairro com
   Helvetia no nome; Viracopos só quem viaja/trabalha com o aeroporto.
4. Bairro industrial tem `"moradia": false` e não sorteia.
5. Histórico: tema+bairro nunca repete; tema dos últimos 12 registros
   só volta se não houver outro.

Limite: bairro sorteado é lugar para conferir, não prova de que o
bairro combina com o tema. A pauta manda parar se não combinar.

## Dados

80 temas (62 de estilo de vida + 18 de dúvida real de quem compra:
dinheiro, lote, papéis e lançamento, TEMA_63 a TEMA_80, com título
do jeito que a pessoa procura no Google), 47 personas (42 originais
+ 5 de 2026-12-20, marcadas no campo `origem`), 57 dores (47 + 10
novas, DOR_48 a DOR_57), 182 bairros (178 de moradia), 4 formatos de
blog, 3 tons. `ancoras_saber.json`, `diferenciais_indaiatuba.json` e
`pilares_estilo_de_vida.json` ficaram no repositório, mas NÃO entram no
sorteio: têm frase pomposa e afirmação sem fonte (por exemplo,
segurança "comparável aos padrões europeus").

Títulos já publicados: se existir `titulos-publicados.txt` (um por
linha), a pauta avisa. Sem o arquivo, a pauta manda conferir o blog.

Testes: `tests/test_gerador.py` (pytest, ou chamando as funções).

## Padrão atual do blog dentro do MD (2026-12-20)

Toda pauta já entrega o esqueleto do arquivo final: frontmatter com
`imoveis:` (bairro sorteado, `temaSecoes` do assunto, sem `secoes`,
limite 6), cartão intermediário perto da metade e ordem final lista
viva → captura com as cinco opções. As três peças são automáticas do
blog Astro (`captacaoMeioRehypePlugin`, `ImoveisDoTema` lendo
`src/data/tabela-viva.json`, `CaptacaoEmail`); o MD nunca cola HTML,
formulário ou script, porque isso duplicaria o cadastro e mataria a
lista viva. Mesma função, mesma string, por dentro e no Streamlit.

## Escolha manual (2026-12-20)

Qualquer eixo pode vir escolhido na mão — tema, pessoa, dor, bairro,
formato, tom — e o resto sorteia. Na tela, menus em "Ajustes finos";
por dentro, `--tema TEMA_79 --bairro "nome exato"` e os outros eixos
pelo id. A trava manda igual: escolha que não combina (ou tema+bairro
já no histórico) para com aviso dizendo o conflito, nunca é forçada
nem trocada escondido. Tema manual passa na frente da regra de tema
recente. O MD diz o que foi manual. Mesma função e mesma string dos
dois lados.

## Higiene da pauta para IA (2026-12-20)

A pauta é instrução de execução para uma inteligência artificial, não
texto para pessoa. Ordem fixa: saída exata (pronto para revisão, pronto
para publicação ou bloqueado, sem artigo parcial), prioridade em caso
de conflito, entradas sorteadas marcadas como não fato, passos
(duplicidade, compatibilidade tema × lugar, fontes com decisão para
fonte que falta, título, texto, montagem), regras duras em um lugar só,
molde exato do arquivo e 8 gates binários. A aba "Ler formatada" da tela
continua para Diego ler, mostrando a mesma string.

## Lista diária e tema em outros bairros (2026-12-20)

Diego aprovou: a lista de imóveis do blog é refeita todo dia de manhã
por um programa e só publica se mudou; imóvel cadastrado hoje aparece
na manhã seguinte, não na hora, e a pauta proíbe prometer lista "ao
vivo na hora". Por isso o bloco `imoveis:` não se apaga mais quando o
bairro está com zero hoje: o imóvel que entrar depois aparece sozinho,
e hoje o blog sozinho mostra o `temaSecoes` em outros bairros, com
aviso claro na tela e título do tema, sem fingir que é do bairro nem
que fica perto. O molde vem sem `secoes` (qualquer tipo futuro no
bairro aparece) e com `temaSecoes` padrão: lote `["lotes"]`,
apartamento/lançamento `["apartamentos"]`, condomínio
`["casas-condominio"]`, dinheiro `["casas", "apartamentos"]`,
bairro/moradia genérica `["casas"]`. Apagar o bloco virou critério
binário na seção 6 da pauta: só sem lugar honesto e sem tema honesto
(`L=não e T=não`). A conferência relata primário N, `temaSecoes` e o
que a página deve mostrar hoje (`bairro|tema|vazia`); o gate da página
aceita a troca para o tema, com aviso, como `PASSA`.
