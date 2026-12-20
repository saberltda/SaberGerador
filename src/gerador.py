"""Núcleo único do Gerador da Imobiliária Saber (reforma 2026-12-20).

A agente (gerar.py, na linha de comando) e a tela (app.py, Streamlit)
chamam ESTA função e mostram/gravam a MESMA string. Não existe segundo
molde de saída em lugar nenhum.

Sorteio: random.Random(seed), Python de verdade. Mesma seed + mesma data
+ mesmo histórico = mesmo MD, letra por letra.

Trava de sentido (simples, sem aprendizado de máquina):
1. Cada tema tem UM grupo (familia, trabalho, dinheiro, casa, natureza,
   esporte, seguranca, sono_saude, longevidade, comunidade), escrito
   à mão no JSON.
2. Persona só entra se tiver esse grupo. Dor vem de lista escrita à
   mão por tema (`dores_permitidas`, 2 a 4), porque grupo sozinho
   ainda juntava assuntos vizinhos mas diferentes.
3. Tema de profissão/assunto fechado tem `personas_permitidas`
   (ex.: saúde mental dos médicos só sorteia médicos; hipismo só quem
   é do hipismo/pets, e só bairro com Helvetia no nome).
4. Dor fechada tem `temas_permitidos` (ex.: aeroporto só no tema
   Viracopos).
5. Bairro industrial/empresarial tem "moradia": false e não sorteia.
6. Tema de casa/lote em condomínio tem "bairro_tipo":
   "condominio_fechado" e só sorteia lugar cuja zona é condomínio
   residencial fechado. Bairro aberto nunca entra nesses temas
   (Diego, 2026-12-20). Taxa de condomínio de APARTAMENTO não é
   esse caso: prédio pode ficar em bairro aberto.
Se nada sobrar, levanta erro honesto. Nunca completa com item solto.

Escolha manual (Diego, 2026-12-20): qualquer eixo pode vir escolhido
(tema, persona, dor, bairro, formato, tom) e o resto sorteia. A trava
manda igual: escolha que não combina levanta ValueError dizendo o
conflito, nunca é trocada escondido nem forçada. Tema manual passa na
frente da regra de tema recente (foi a pessoa que pediu), mas
tema+bairro já no histórico continua proibido.

Limite honesto: o bairro sorteado é lugar para CONFERIR, não prova de
que o bairro tem o que o tema promete. O MD manda parar se a pesquisa
mostrar que não combina.
"""
import json
import random
from datetime import date, datetime
from pathlib import Path
from zoneinfo import ZoneInfo

BASE = Path(__file__).resolve().parent.parent
TAX = BASE / "assets" / "taxonomy"
HISTORICO = BASE / "historico.json"
TITULOS = BASE / "titulos-publicados.txt"  # opcional, um título por linha
TEMAS_RECENTES = 12  # evita repetir tema dos últimos 12 registros, se der

# As CINCO opções reais do formulário do blog/Kit (2026-12-20), fonte
# única. Não existe opção por faixa de preço além da primeira, e
# nenhuma IA pode inventar, resumir, trocar ou acrescentar opção.
OPCOES_CAPTACAO = (
    "Casa até R$ 400 mil",
    "Apartamento",
    "Casa em condomínio",
    "Lote em condomínio",
    "Lançamento, ainda em obra",
)


FUSO = ZoneInfo("America/Sao_Paulo")


def agora_indaiatuba():
    """Agora no fuso de Indaiatuba (o Streamlit pode rodar em UTC)."""
    return datetime.now(FUSO)


def seed_agora(agora=None):
    """Seed padrão (Diego, 2026-12-20): data + hora + milissegundo,
    AAAAMMDDHHMMmmm — ex.: 20/12/2026 às 09:12 e 123 milissegundos
    vira 202612200912123. Fonte única: tela e linha de comando chamam
    esta função a cada clique/execução, então cada pauta nasce com
    seed nova. Não tem segundos, do jeito pedido; quem chama em
    sequência (a tela) confere que não repetiu a anterior.
    `agora` com fuso é convertido para America/Sao_Paulo; sem fuso,
    é lido como hora de Indaiatuba."""
    agora = agora_indaiatuba() if agora is None else agora
    if agora.tzinfo is not None:
        agora = agora.astimezone(FUSO)
    return int(f"{agora:%Y%m%d%H%M}{agora.microsecond // 1000:03d}")


def _ler(caminho):
    return json.loads(Path(caminho).read_text(encoding="utf-8"))


def carregar():
    return {
        "temas": _ler(TAX / "macro_temas.json"),
        "personas": _ler(TAX / "personas.json"),
        "dores": _ler(TAX / "dores_metropolitanas.json"),
        "bairros": [b for b in _ler(BASE / "assets" / "bairros.json") if b.get("moradia", True)],
        "formatos": _ler(TAX / "formatos_conteudo.json"),
        "tons": _ler(TAX / "tons_de_voz.json"),
    }


def ler_historico(caminho=HISTORICO):
    caminho = Path(caminho)
    return _ler(caminho) if caminho.exists() else []


def titulos_publicados():
    """Substitui o scanner.py velho (feed de Blogger, import quebrado,
    ninguém chamava). Se o arquivo local existir, os títulos entram no
    MD como aviso de não repetir; sem arquivo, o MD manda conferir o
    blog antes de escrever. Sem rede, sem chute."""
    if not TITULOS.exists():
        return []
    return [l.strip() for l in TITULOS.read_text(encoding="utf-8").splitlines() if l.strip()]


def _personas_de(tema, dados):
    permitidas = tema.get("personas_permitidas")
    if permitidas:  # lista fechada manda; grupo não reabre a porta
        return [p for p in dados["personas"] if p["id"] in permitidas]
    return [p for p in dados["personas"] if set(p["grupos"]) & set(tema["grupos"])]


def _dores_de(tema, dados):
    # Lista escrita à mão por tema (2 a 4 dores). Grupo sozinho deixava
    # "saúde respiratória da criança" cair com "logística da escola"
    # no primeiro teste, seed 20261220, 2026-12-20. Consertado na trava,
    # sem trocar a seed.
    permitidas = tema.get("dores_permitidas")
    if permitidas:
        return [d for d in dados["dores"] if d["id"] in permitidas]
    return [d for d in dados["dores"] if set(d["grupos"]) & set(tema["grupos"])]


def _bairros_de(tema, dados):
    trecho = tema.get("bairros_contem")
    bairros = [b for b in dados["bairros"] if not trecho or trecho in b["nome"]]
    if tema.get("bairro_tipo") == "condominio_fechado":
        # Só condomínio residencial fechado (não bairro aberto, não
        # chácara, não centro). A zona vem escrita à mão em bairros.json.
        bairros = [b for b in bairros
                   if b.get("zona", "").startswith("Condomínio Residencial Fechado")]
    return bairros


def contagem_honesta(dados=None):
    """Combinações que a trava realmente deixa sair (não o produto solto
    de todos os eixos, e sem mínimo inventado para eixo vazio)."""
    dados = dados or carregar()
    return sum(len(_personas_de(t, dados)) * len(_dores_de(t, dados))
               * len(_bairros_de(t, dados)) * len(dados["formatos"]) * len(dados["tons"])
               for t in dados["temas"])


EIXOS = ("tema", "persona", "dor", "bairro", "formato", "tom")
_NOME_EIXO = {"tema": "o tema", "persona": "a pessoa", "dor": "a dor",
              "bairro": "o bairro", "formato": "o formato", "tom": "o tom"}


def _rotulo(eixo, item):
    return item.get("titulo") or item.get("nome") or item.get("resumo") or item.get("id", "")


def _resolver_escolhas(escolhas, dados):
    """Ids (bairro: nome) -> itens. Eixo vazio/None = automático."""
    escolhas = {k: v for k, v in (escolhas or {}).items() if v}
    sobrando = set(escolhas) - set(EIXOS)
    if sobrando:
        raise ValueError(f"Eixo que não existe: {', '.join(sorted(sobrando))}. "
                         f"Os eixos são: {', '.join(EIXOS)}.")
    fontes = {"tema": (dados["temas"], "id"), "persona": (dados["personas"], "id"),
              "dor": (dados["dores"], "id"), "bairro": (dados["bairros"], "nome"),
              "formato": (dados["formatos"], "id"), "tom": (dados["tons"], "id")}
    resolvidas = {}
    for eixo, valor in escolhas.items():
        itens, chave = fontes[eixo]
        item = next((i for i in itens if i[chave] == valor), None)
        if item is None:
            raise ValueError(f"Não achei {_NOME_EIXO[eixo]} {valor!r} no banco. "
                             "Confira a escolha ou deixe no automático.")
        resolvidas[eixo] = item
    return resolvidas


def sortear(seed, historico=None, dados=None, escolhas=None):
    dados = dados or carregar()
    historico = historico or []
    rng = random.Random(seed)
    pares = {(h["tema_id"], h["bairro"]) for h in historico}
    recentes = {h["tema_id"] for h in historico[-TEMAS_RECENTES:]}
    m = _resolver_escolhas(escolhas, dados)

    def bairros_livres(t):
        return [b for b in _bairros_de(t, dados) if (t["id"], b["nome"]) not in pares]

    def combina(t):
        if "persona" in m and m["persona"] not in _personas_de(t, dados): return False
        if "dor" in m and m["dor"] not in _dores_de(t, dados): return False
        if "bairro" in m:
            return m["bairro"] in bairros_livres(t)
        return bool(_personas_de(t, dados) and _dores_de(t, dados) and bairros_livres(t))

    if "tema" in m:
        tema = m["tema"]
        # Aviso de conflito um por um, com nome, para a pessoa saber o que trocar.
        for eixo, permitidos in (("persona", _personas_de(tema, dados)),
                                 ("dor", _dores_de(tema, dados)),
                                 ("bairro", _bairros_de(tema, dados))):
            if eixo in m and m[eixo] not in permitidos:
                raise ValueError(
                    f"Conflito com a trava de sentido: {_NOME_EIXO[eixo]} "
                    f"“{_rotulo(eixo, m[eixo])}” não combina com o tema "
                    f"“{tema['titulo']}”. Troque {_NOME_EIXO[eixo]}, troque o tema, "
                    f"ou deixe {_NOME_EIXO[eixo]} no automático. Nada foi forçado.")
        if "bairro" in m and (tema["id"], m["bairro"]["nome"]) in pares:
            raise ValueError(f"Conflito com o histórico: o tema “{tema['titulo']}” "
                             f"neste lugar ({m['bairro']['nome']}) já foi registrado "
                             "e não se repete. Troque o bairro ou o tema.")
        if not combina(tema):
            raise ValueError(f"O tema “{tema['titulo']}” não tem combinação livre "
                             "com a trava e o histórico. Troque o tema ou revise o histórico.")
    else:
        temas = [t for t in dados["temas"] if combina(t)]
        if not temas:
            if m:
                ditas = "; ".join(f"{_NOME_EIXO[e]} “{_rotulo(e, i)}”" for e, i in m.items()
                                  if e in ("persona", "dor", "bairro"))
                raise ValueError(f"Conflito com a trava de sentido: nenhum tema combina "
                                 f"ao mesmo tempo com {ditas} (e o histórico). "
                                 "Solte uma das escolhas para o automático. Nada foi forçado.")
            raise ValueError("Nenhum tema sobrou com a trava e o histórico. "
                             "Não inventei combinação: revise o histórico ou os dados.")
        sem_recente = [t for t in temas if t["id"] not in recentes]
        tema = rng.choice(sem_recente or temas)  # tema+bairro nunca repete; tema recente só se não houver outro
    return {
        "tema": tema,
        "persona": m.get("persona") or rng.choice(_personas_de(tema, dados)),
        "dor": m.get("dor") or rng.choice(_dores_de(tema, dados)),
        "bairro": m.get("bairro") or rng.choice(bairros_livres(tema)),
        "formato": m.get("formato") or rng.choice(dados["formatos"]),
        "tom": m.get("tom") or rng.choice(dados["tons"]),
        "escolhas_manuais": {e: _rotulo(e, i) for e, i in m.items()},
    }


MESES = ["janeiro","fevereiro","março","abril","maio","junho","julho",
         "agosto","setembro","outubro","novembro","dezembro"]

def _data_real(data):
    try:
        return date.fromisoformat(str(data))
    except ValueError:
        raise ValueError(f"Data inválida: {data!r}. Use AAAA-MM-DD real, no fuso de Indaiatuba.")

def _regra_de_datas(data):
    d = _data_real(data); mes_ano = f"{MESES[d.month-1]} de {d.year}"
    return f"""## Datas — padrão atual, não o velho

Acabou a regra antiga de texto sem data e postagem em ordem aleatória.
Hoje a data é real, fica no blog e ajuda o Google a saber o que é novo
e o que foi revisado. Data errada para parecer novo é mentira e não entra.

- **Texto novo:** `publishDate` é o dia em que ele REALMENTE for
  publicado, em Indaiatuba (America/Sao_Paulo). O esqueleto vem com a
  data desta pauta ({data}) só como ponto de partida: publicou em outro
  dia, troque pelo dia real. Sem `updateDate` no nascimento.
- **Texto que já existe e foi revisado:** mesmo endereço, `publishDate`
  ORIGINAL intacta e `updateDate` com o dia real da revisão. Nunca
  apague a data original nem finja que texto velho nasceu hoje.
  `updateDate` só muda com revisão de verdade e fato reconferido;
  conserto de vírgula não vira texto atualizado.
- Nunca data aleatória, retroativa inventada ou futura (futura só se
  houver agendamento real no blog). Não escreva data à mão no começo
  do corpo: quem mostra publicação/atualização é o blog, pelo frontmatter.
- **Data dentro do texto só quando é fato e muda a decisão.** Número
  que envelhece leva mês e ano DA FONTE (exemplo de forma, não de fato:
  "valor de {mes_ano}"); fonte mais velha não ganha data de hoje.
  Obra: mês e ano que a empresa deu; sem data, escreva que a empresa
  ainda não deu a data. Nunca chute prazo.
- Evite palavra que envelhece sem âncora: hoje, atualmente, recentemente,
  este ano, em breve, bairro novo. Se importar, diga mês e ano reais.
- Ano no título só se o assunto for mesmo daquele ano e a gente for
  atualizar o texto. Ano colado só para o Google envelhece o artigo.
- Pauta velha não autoriza fato velho: pesquisou depois, a conferência
  é do dia de escrever, e as datas do frontmatter seguem as regras acima.
"""

def _padrao_blog(t, b, titulo_base, data):
    """Esqueleto do arquivo final, no padrão vivo do blog (2026-12-20).

    Verdade técnica: cartão do meio, lista viva e captura do fim NÃO são
    HTML colado no artigo. No blog Astro eles são peças automáticas:
    captacaoMeioRehypePlugin põe o cartão intermediário perto da metade,
    ImoveisDoTema lê src/data/tabela-viva.json pelo frontmatter `imoveis:`
    e CaptacaoEmail fecha a página. Colar formulário/script no MD
    duplicaria o cadastro, envelheceria o texto e quebraria a lista viva.
    Por isso a pauta já entrega frontmatter, marcadores e condições que
    fazem as três peças aparecerem — igual por dentro e no Streamlit.
    """
    texto = f"{t['titulo']} {t.get('titulo_busca', '')}".lower()
    if any(k in texto for k in ("lote", "terreno", "construir")):
        secoes, categoria = ["lotes"], "Lotes e construção"
    elif any(k in texto for k in ("lançamento", "lancamento", "em obra", "entrega futura", "incorporação", "incorporacao", "apartamento", "prédio", "predio")):
        secoes, categoria = ["apartamentos"], "Prédios e lançamentos"
    elif "condomínio" in texto or "condominio" in texto:
        secoes, categoria = ["casas-condominio"], "Dúvidas de quem compra"
    elif any(k in texto for k in ("entrada", "custo", "iptu", "dinheiro", "preço", "preco", "permuta")):
        secoes, categoria = [], "Dinheiro e contas"
    else:
        secoes, categoria = [], "Bairros de Indaiatuba"
    q = lambda s: json.dumps(s, ensure_ascii=False)
    linha_secoes = f"\n  secoes: {json.dumps(secoes)}" if secoes else ""
    opcoes = "\n".join(f"   {n}. {o}" for n, o in enumerate(OPCOES_CAPTACAO, 1))
    return f'''## Arquivo final obrigatório — cartão do meio, lista viva e captura do fim

A postagem nasce deste esqueleto. Não entregue só texto corrido.

**Como as três peças nascem (padrão atual do blog, não improvise):**

1. **Cartão intermediário, perto da metade:** é automático do blog
   (`captacaoMeioRehypePlugin`). Ele aparece quando o artigo tem pelo
   menos 2.500 caracteres visíveis, título no frontmatter, uma seção
   `##` ou quebra de parágrafo entre 28% e 72% do texto e NENHUM
   `semCaptacao`. Escreva para cumprir isso: seções de verdade, uma
   perto da metade, nunca cartão grudado no formulário do fim.
   O cartão diz, com o número vivo da lista (nunca número cravado no
   artigo): "[número de hoje] imóveis em Indaiatuba. Quais são para
   você?" — a pessoa marca o que procura, a gente separa com foto,
   bairro e preço. Botão: "Quero ver os meus imóveis". Sem ideia
   negativa, sem "grátis", sem promessa de frequência.
2. **Lista viva de imóveis, depois do texto:** vem só do frontmatter
   `imoveis:` abaixo. O blog lê a mesma lista completa
   (`src/data/tabela-viva.json`): foto, preço, bairro, código e link
   direto `saber.imb.br/imovel/<código>`. Vendeu e saiu da lista, sai
   do artigo sozinho. Lançamento sai marcado
   "ainda não está pronto para morar", com a data quando a empresa deu.
   Um convite só de
   WhatsApp, o deste bloco. Nenhum imóvel, código, preço ou quantidade
   escrito à mão no corpo.
3. **Captura de e-mail no final:** é automática (`CaptacaoEmail`,
   depois da lista viva). Em "O que você procura?" existem EXATAMENTE
   estas cinco opções, com estas palavras, e nenhuma outra:
{opcoes}
   Botão "Quero ver os meus imóveis". NÃO invente opção, NÃO crie
   faixa de preço, NÃO resuma, NÃO troque palavra e NÃO acrescente
   sexta opção — a única opção com preço é a primeira. As opções nem
   precisam ser escritas no corpo do artigo: quem mostra é o blog.
   Se algum texto, resumo ou relatório precisar citá-las, copie as
   cinco acima letra por letra. Nunca cole formulário, script de
   captura ou opção velha no MD: formulário repetido quebra o cadastro.

**Conferência do recorte, antes de publicar:** o bairro sorteado já vem
preenchido abaixo, mas o nome precisa ser igual ao nome na lista viva.
Confira. Se não houver imóvel honesto desse tema/lugar, deixe o bloco
dizer a verdade ou tire `imoveis:` e registre o motivo — nunca encha
com bairro vizinho, distância inventada ou imóvel de outro tema.
`secoes` aceita só: casas-condominio, casas, apartamentos, lotes,
outros. `tipos`, `precoMin` e `precoMax` só entram se o tema realmente
pedir e o dado for honesto.

```markdown
---
publishDate: {data}  # texto novo: dia REAL da publicação; revisão: manter a original e acrescentar updateDate: <dia real da revisão>
author: "Imobiliária Saber"
title: {q(titulo_base)}
excerpt: "[uma frase simples e forte, depois da pesquisa]"
description: "[descrição limpa para o Google, depois da pesquisa]"
category: {q(categoria)}
tags:
  - indaiatuba
imoveis:
  titulo: {q("Imóveis à venda em " + b["nome"])}
  explicacao: "O preço pode mudar, e a gente confirma se o imóvel ainda está à venda antes da visita."
  bairros: [{q(b["nome"])}]{linha_secoes}
  limite: 6
  whatsapp: "Olá! Li o artigo do blog da Imobiliária Saber e quero saber mais."
---

[Abertura: a cena que dói, em palavras simples. Sem imóvel específico.]

## [Primeira seção: o problema de verdade]

[Texto conferido em fonte.]

## [Seção perto da metade: os dois lados]

<!-- CARTAO-INTERMEDIARIO: automático do blog, perto da metade.
     Não colar HTML nem formulário aqui. Este comentário é só marcador
     de conferência e sai do arquivo final se atrapalhar. -->

[Continue. Artigo com pelo menos 2.500 caracteres visíveis.]

## Para quem não serve

[Sem exceção.]

## O que conferir, com hora marcada

[Passos que a pessoa consegue fazer.]

Imobiliária Saber (CRECI/SP 37538-J)

<!-- DEPOIS DO TEXTO, AUTOMÁTICO E NESTA ORDEM:
     1) LISTA VIVA pelo frontmatter imoveis: (ImoveisDoTema)
     2) CAPTURA FINAL com as cinco opções (CaptacaoEmail)
     Não escrever imóvel, formulário nem script abaixo desta linha. -->
```

No arquivo publicado, os comentários podem sair; o que não pode sair é
o frontmatter `imoveis:` conferido, a estrutura que faz o cartão do
meio aparecer e a ausência de `semCaptacao`. Página de privacidade é
a única exceção, e ela não sai deste gerador.
'''


def gerar_md(seed, data, historico=None, escolhas=None):
    """A pauta/comando completo. É a única saída do sistema."""
    dados = carregar()
    c = sortear(seed, historico, dados, escolhas)
    t, p, d, b, f, tom = (c[k] for k in ("tema", "persona", "dor", "bairro", "formato", "tom"))
    titulo_base = t.get("titulo_busca") or f"Morar em {b['nome']}, Indaiatuba: o que conferir antes de comprar"
    manuais = c.get("escolhas_manuais") or {}
    linha_manual = ("- Escolha manual: " + "; ".join(
        f"{_NOME_EIXO[e]} “{v}”" for e, v in manuais.items())
        + ". O resto foi sorteado, com a mesma trava de sentido.\n") if manuais else ""
    titulos = titulos_publicados()
    aviso_titulos = (
        "Títulos já publicados estão em titulos-publicados.txt ("
        f"{len(titulos)}). Se este assunto já existe, atualize o texto velho; não faça outro igual."
        if titulos else
        "Não há lista local de títulos publicados. Antes de escrever, confira no blog se este assunto já existe; se já existe, atualize o texto velho, não faça outro igual.")
    md = f"""# Pauta sorteada — blog da Imobiliária Saber

- Seed: {seed} (sorteio em Python; mesma seed, mesma data e mesmo histórico dão esta mesma pauta)
- Data da pauta: {data}
{linha_manual}- Grupo da trava de sentido: {", ".join(t["grupos"])}
- Combinações que a trava deixa sair hoje: {f'{contagem_honesta(dados):,}'.replace(',', '.')} (conta real dos dados; combinação não é qualidade)

Isto é pauta e comando de escrita. Não é a postagem, e nada aqui está conferido como fato.

## O que saiu no sorteio

Todos os campos abaixo são nota interna de trabalho, parte velha e NÃO conferida: tema, pessoa, dor e tom. Não copie a língua nem a afirmação deles para a postagem (palavra difícil, São Paulo vilã, valorização, número). Eles só dizem para quem pensar.

- **Tema interno ({t["id"]}):** {t["titulo"]}
  - Ideia por trás (nota velha, NÃO conferida; não copie afirmação de saúde, segurança ou número daqui): {t["premissa_universal"]}
  - Este nome de tema é nota de trabalho, com palavra difícil. Ele NUNCA vira título nem frase da postagem. Traduza para a dúvida real da pessoa.
- **Para quem ({p["id"]}):** {p["nome"]}
  - O que importa para essa pessoa: {p["valores_centrais"]}
  - Dia a dia que ela quer: {p["rotina_desejada"]}
  - O que aperta hoje: {p["conflito_com_metropole"]}
- **Dor ({d["id"]}):** {d["resumo"]}
  - Cena: {d["gatilho_emocional"]}
- **Lugar para conferir:** {b["nome"]}, Indaiatuba ({b["zona"]})
  - O sorteio NÃO prova que este lugar tem o que o tema promete. Pesquise primeiro. Se o lugar não combina com o tema, pare, registre o motivo e não force o texto nem troque o bairro escondido.
- **Formato:** {f["nome"]} — {f["estrutura_editorial"]}
- **Tom:** {tom["nome"]}. {tom["diretriz_estilo"]}

## Título

Título do jeito que a pessoa procura no Google: o problema dela, não poesia.
Base segura, para ajustar depois da pesquisa (nunca o nome interno do tema):

> {titulo_base}

Se a pesquisa mostrar dúvida mais exata, use a dúvida exata, com Indaiatuba ou o bairro no título.

{_regra_de_datas(data)}
{_padrao_blog(t, b, titulo_base, data)}
## Regras da casa (linha editorial atual, revisada em 19/12/2026)

- Linguagem simples ao máximo: frase curta, palavra do dia a dia, uma ideia por frase. Teste: pessoa simples, comprando a primeira casa, cansada do trabalho, lendo no celular, entende de primeira? Se precisa reler, reescreva.
- Fato só com fonte conferida no dia de escrever, dita do jeito que a pessoa entende. Sem fonte, corte. Número sem fonte, corte. Afirmação de saúde, segurança ou distância sem fonte, corte. Quando não sabe, escreva que não sabe.
- Datas seguem a seção "Datas" acima, sem exceção: real no frontmatter, no corpo só quando é fato que muda a decisão, sem carimbo de escritório em toda frase.
- Imóvel atual NUNCA no corpo do texto: nada de código, preço de casa específica ou "temos uma casa". Imóvel vai só no bloco automático de baixo, declarado no frontmatter `imoveis:` (titulo, explicacao, bairros, secoes, tipos, precoMin, precoMax, limite), honesto e com o nome do bairro igual ao da lista viva. Se o bloco ficar vazio, diga isso no relatório; não invente distância, bairro vizinho nem imóvel.
- Comece com a cena que dói, corrija uma ideia errada sem dar lição, mostre os dois lados, diga para quem NÃO serve (sem exceção), termine com o que conferir, com hora marcada e passo que a pessoa consegue fazer.
- Sem frase de escritório e sem palavra da lista proibida da linha editorial (carteira, liquidez, tipologia, metragem, checklist, tabela conferida, preço anunciado não é preço de venda e as outras). Palavra técnica só se a pessoa encontra na vida real, com a explicação colada na mesma frase.
- Sem "grátis", sem promessa de valorização, de venda fácil, de prazo ou de frequência de e-mail, sem pressão, sem taxa, parcela ou conta de financiamento no texto.
- Um convite só de WhatsApp: o da lista viva. Não empilhe convite e não cole formulário nem script de captura no texto; cartão intermediário, lista viva e captura final são as peças automáticas do esqueleto acima.
- Foto feita por inteligência artificial nunca passa por rua, bairro ou casa real. Se for ilustração, diga que é ilustração.
- Prédio ou loteamento em obra: deixe claro que ainda não dá para morar, com mês e ano quando a empresa deu a data; sem data, diga que a empresa ainda não deu.
- IPTU em bairro popular: em Indaiatuba, vários imóveis do Minha Casa Minha Vida não pagam IPTU. Não afirme que bairro ou casa paga sem conferir a isenção daquele caso; sem conferência, não fale de IPTU naquele texto.
- 2.500 caracteres é condição do cartão do meio, não cota de encheção: assunto que não sustenta não ganha parágrafo inventado para bater tamanho.
- São Paulo não é vilã, aluguel não é fracasso, bairro popular merece o mesmo carinho, fé não aparece no texto.
- Categoria, uma destas: Bairros de Indaiatuba. Dinheiro e contas. Comprar a primeira casa. Lotes e construção. Prédios e lançamentos. Dúvidas de quem compra.
- Assinatura só Imobiliária Saber (CRECI/SP 37538-J), sem nome de pessoa. Sempre "Imobiliária Saber", nunca o nome curto.
- {aviso_titulos}

## Antes de publicar, conferir

1. Li como a pessoa da primeira casa, no celular. Entendi de primeira?
2. Todo fato e todo número têm fonte conferida?
3. O lugar sorteado combina de verdade, ou eu forcei?
4. Disse para quem não serve? Tem o que conferir, que a pessoa consegue fazer?
5. Imóvel só na lista viva, nenhum no corpo? Recorte conferido na lista, sem encher?
6. Vi na página gerada, nesta ordem: cartão perto da metade, lista viva (ou a verdade, sem imóvel), captura final com as cinco opções EXATAS da pauta, nenhuma inventada nem faixa de preço nova? Sem formulário repetido e sem `semCaptacao`?
7. Datas reais? Novo com publishDate do dia da publicação; revisão com a original intacta e updateDate do dia da revisão? Nenhuma data futura, aleatória ou fato velho com data de hoje?
8. Eu falaria assim, sentado na frente dela?

Se uma resposta for não, não publica ainda.
"""
    return md, c


def registrar(combinacao, seed, data, caminho=HISTORICO):
    caminho = Path(caminho)
    hist = ler_historico(caminho)
    registro = {
        "data": data, "seed": seed,
        "tema_id": combinacao["tema"]["id"], "tema": combinacao["tema"]["titulo"],
        "persona_id": combinacao["persona"]["id"], "persona": combinacao["persona"]["nome"],
        "dor_id": combinacao["dor"]["id"], "dor": combinacao["dor"]["resumo"],
        "bairro": combinacao["bairro"]["nome"],
        "formato": combinacao["formato"]["nome"], "tom": combinacao["tom"]["nome"],
    }
    if any(h["tema_id"] == registro["tema_id"] and h["bairro"] == registro["bairro"] for h in hist):
        raise ValueError(f"Tema+bairro já está no histórico: {registro['tema_id']} + {registro['bairro']}")
    hist.append(registro)
    caminho.write_text(json.dumps(hist, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return registro
