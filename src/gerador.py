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

Redesign SEO (2026-12-23, pesquisa em
~/workspace/research_notes/seo-blogs-imobiliarios-mundo-20261223-1231/report.md):
o sorteio sorteia o CLUSTER primeiro (assets/taxonomy/clusters.json,
pesos 35/30/20/10/5), com random.Random derivado da seed. Os temas de
estilo de vida viraram o cluster vida_cidade (peso 10) e mantêm
EXATAMENTE o comportamento acima. Os temas NÃO têm mais conclusão
pronta (o campo premissa_universal foi apagado do banco): a pauta
entrega perguntas a responder e dados a buscar, nunca a resposta.
Toda pauta nova carrega as seções bloqueantes da seção 4A do MD
(resposta direta, tabela de dados, links internos, captura, foto,
autor/revisor, Who/How/Why). Escolha manual (qualquer eixo) segue o
caminho clássico de hoje, que é o cluster vida_cidade. Modo refresh:
gerar_md(..., refresh=True) devolve o roteiro de atualização de texto
já publicado, sem sortear pauta nova.
"""
import json
import random
import unicodedata
from datetime import date, datetime
from pathlib import Path
from urllib.parse import urlparse
from zoneinfo import ZoneInfo

BASE = Path(__file__).resolve().parent.parent
TAX = BASE / "assets" / "taxonomy"
HISTORICO = BASE / "historico.json"
TITULOS = BASE / "titulos-publicados.txt"  # opcional, um título por linha
TEMAS_RECENTES = 12  # evita repetir tema dos últimos 12 registros, se der

# As CINCO opções reais do formulário do blog/Kit (2026-12-20), fonte
# única. Nenhuma IA pode inventar, resumir, trocar ou acrescentar
# opção. Em 2026-12-22 Diego trocou a primeira: saiu a faixa de
# preço ("Casa até R$ 400 mil"), entrou "Casa em bairro aberto" —
# não existe mais opção por faixa de preço.
OPCOES_CAPTACAO = (
    "Casa em bairro aberto",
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


FILA_REFRESH = BASE / "assets" / "fila-refresh.json"


def carregar():
    return {
        "clusters": _ler(TAX / "clusters.json"),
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


# ------------------------------------------------------------------
# Redesign SEO 2026-12-23: sorteio por cluster.
#
# O sorteio sorteia o cluster primeiro (pesos de clusters.json) e
# dentro do cluster segue a regra dele. vida_cidade é o comportamento
# clássico de sortear() acima, sem nenhuma mudança. Os outros clusters
# montam um tema sintético (guia, satélite, tipo de mercado, tema de
# obra) que NÃO entra em macro_temas.json: vive em clusters.json.
# Nenhum tema, de nenhum cluster, carrega conclusão pronta.
# ------------------------------------------------------------------

def _clusters(dados):
    bruto = dados.get("clusters") or {}
    return {c["id"]: c for c in bruto.get("clusters", [])}


def sortear_cluster(seed, dados=None):
    """Cluster da pauta, ponderado pelos pesos de clusters.json.

    random.Random derivado só da seed: mesma seed + mesmo clusters.json
    = mesmo cluster, sempre (determinístico, como o resto do gerador)."""
    dados = dados or carregar()
    lista = (dados.get("clusters") or {}).get("clusters", [])
    ids = [c["id"] for c in lista]
    if not ids:
        raise ValueError("clusters.json está vazio ou sem clusters. "
                         "Nada foi sorteado: confira assets/taxonomy/clusters.json.")
    rng = random.Random(f"saber-cluster:{seed}")
    return rng.choices(ids, weights=[c["peso"] for c in lista], k=1)[0]


_GRUPOS_CLUSTER = {
    "guia_bairro": ["familia", "casa", "comunidade"],
    "compra_financiamento": ["dinheiro", "casa"],
    "mercado_dados": ["dinheiro", "casa"],
    "lancamentos_obra": ["casa", "dinheiro"],
}


def _combinacao_cluster(cluster_id, seed, historico, dados):
    """Combinação de um cluster que não é vida_cidade.

    Âncoras: guia_bairro ancora no bairro (um guia por bairro; bairro
    que já tem guia no histórico é pulado). compra_financiamento
    ancora no satélite do mapa fechado (satélite já no histórico é
    pulado; mapa completo sem --tema é erro honesto, nunca tema
    inventado). mercado_dados sorteia o tipo (relatório é recorrente
    por desenho — mesma página atualizada —, então o tipo não é
    barrado pelo histórico). lancamentos_obra sorteia o tema de obra
    (já no histórico é pulado). Pessoa, dor, formato e tom saem dos
    bancos de hoje, pelos grupos do cluster."""
    cluster = _clusters(dados)[cluster_id]
    historico = historico or []
    rng = random.Random(f"saber:{seed}:{cluster_id}")
    pares = {(h["tema_id"], h["bairro"]) for h in historico}
    ids_hist = {h["tema_id"] for h in historico}
    item = None

    if cluster_id == "guia_bairro":
        candidatos = [b for b in dados["bairros"]
                      if ("GUIA_BAIRRO", b["nome"]) not in pares]
        if not candidatos:
            raise ValueError("Todos os bairros com moradia já têm guia no "
                             "histórico. Nada foi forçado: revise o histórico "
                             "ou atualize o guia que já existe (modo refresh).")
        bairro = rng.choice(candidatos)
        tema = {"id": "GUIA_BAIRRO",
                "titulo": f"Guia do bairro {bairro['nome']}",
                "titulo_busca": f"Morar em {bairro['nome']}, Indaiatuba: guia completo do bairro",
                "categoria": "cluster guia_bairro", "grupos": _GRUPOS_CLUSTER[cluster_id]}
        ancora = f"o bairro {bairro['nome']} (guia definitivo; um guia por bairro)"
    elif cluster_id == "compra_financiamento":
        livres = [s for s in cluster["satelites"] if s["id"] not in ids_hist]
        if not livres:
            raise ValueError("Todos os satélites do cluster de compra e "
                             "financiamento já estão no histórico: o mapa está "
                             "completo. Nada foi inventado: atualize um satélite "
                             "(modo refresh) ou revise o histórico.")
        item = rng.choice(livres)
        tema = {"id": item["id"], "titulo": item["titulo"],
                "titulo_busca": item.get("titulo_busca", ""),
                "categoria": "cluster compra_financiamento",
                "grupos": _GRUPOS_CLUSTER[cluster_id]}
        bairro = None
        ancora = f"o satélite “{item['titulo']}”, do mapa fechado do cluster"
    elif cluster_id == "mercado_dados":
        item = rng.choice(cluster["tipos"])
        tema = {"id": item["id"], "titulo": item["titulo"],
                "titulo_busca": item.get("titulo_busca", ""),
                "categoria": "cluster mercado_dados",
                "grupos": _GRUPOS_CLUSTER[cluster_id]}
        bairro = None
        ancora = (f"o tipo “{item['titulo']}” (relatório é recorrente por "
                  "desenho: mesma página, edição nova com dado novo)")
    elif cluster_id == "lancamentos_obra":
        livres = [s for s in cluster["temas_obra"] if s["id"] not in ids_hist]
        if not livres:
            raise ValueError("Todos os temas de obra já estão no histórico. "
                             "Nada foi forçado: atualize um texto de obra "
                             "(modo refresh) ou revise o histórico.")
        item = rng.choice(livres)
        tema = {"id": item["id"], "titulo": item["titulo"],
                "titulo_busca": item.get("titulo_busca", ""),
                "categoria": "cluster lancamentos_obra",
                "grupos": _GRUPOS_CLUSTER[cluster_id]}
        bairro = None
        ancora = f"o tema de obra “{item['titulo']}”"
    else:
        raise ValueError(f"Cluster sem regra de combinação: {cluster_id!r}.")

    if bairro is None:
        livres = [b for b in dados["bairros"] if (tema["id"], b["nome"]) not in pares]
        bairro = rng.choice(livres or dados["bairros"])

    personas = _personas_de(tema, dados)
    dores = _dores_de(tema, dados)
    if not personas or not dores:
        raise ValueError(f"O cluster {cluster_id} ficou sem pessoa ou sem dor "
                         "pelos grupos dele. Nada foi forçado: revise os "
                         "grupos do cluster em clusters.json.")
    return {
        "tema": tema,
        "persona": rng.choice(personas),
        "dor": rng.choice(dores),
        "bairro": bairro,
        "formato": rng.choice(dados["formatos"]),
        "tom": rng.choice(dados["tons"]),
        "escolhas_manuais": {},
        "item_cluster": item,
        "ancora_cluster": ancora,
    }


def _captacao_do_cluster(cluster_id, cluster, combinacao):
    """A opção de captura (uma das OPCOES_CAPTACAO) mapeada pelo cluster.

    guia_bairro mapeia pelo bairro: condomínio (fechado ou de chácaras)
    vira “Casa em condomínio”; o resto, “Casa em bairro aberto”.
    compra_financiamento mapeia pelo satélite. mercado_dados e
    lancamentos_obra trazem a opção fixa do cluster. vida_cidade
    devolve None: vale a regra atual da seção 6, sem mudança."""
    regra = cluster.get("captacao")
    if regra == "pelo_bairro" or cluster_id == "guia_bairro":
        zona = combinacao["bairro"].get("zona", "")
        return "Casa em condomínio" if zona.startswith("Condomínio") else "Casa em bairro aberto"
    if regra == "pelo_satelite":
        opcao = (combinacao.get("item_cluster") or {}).get("captacao")
        return opcao if opcao in OPCOES_CAPTACAO else None
    if regra in OPCOES_CAPTACAO:
        return regra
    return None


def _perguntas_do_cluster(cluster_id, cluster, combinacao):
    """As perguntas que o texto precisa responder, por cluster/grupo.

    A pauta NÃO traz conclusão de tema (o campo de conclusão pronta foi
    apagado do banco em 2026-12-23): traz a pergunta. A resposta nasce
    da pesquisa dos passos 4.2 e 4.3, com fonte e data."""
    item = combinacao.get("item_cluster") or {}
    if cluster_id == "guia_bairro":
        nome = combinacao["bairro"]["nome"]
        return [q.replace("{bairro}", nome) for q in cluster.get("perguntas", [])]
    if item.get("perguntas"):
        return list(item["perguntas"])
    if cluster_id == "vida_cidade":
        banco = cluster.get("perguntas_por_grupo", {})
        perguntas = []
        for g in combinacao["tema"].get("grupos", []):
            perguntas += banco.get(g, [])
        perguntas.append(
            f"A dúvida real por trás de “{combinacao['tema']['titulo']}”, nas "
            "palavras de quem compra em Indaiatuba, é qual — e o texto a "
            "responde nas três primeiras linhas?")
        perguntas.append(
            "A tese do texto é verdade na prática? Qual é o motivo real nº 1 "
            "de quem compra este tipo de imóvel — ele é o centro do texto?")
        return perguntas
    return list(cluster.get("perguntas", []))


def _consulta_do_cluster(cluster_id, cluster, combinacao):
    item = combinacao.get("item_cluster") or {}
    consulta = item.get("consulta") or cluster.get("consulta", "")
    return consulta.replace("{bairro}", combinacao["bairro"]["nome"])


def _secao_cluster(cluster_id, cluster, combinacao, perguntas):
    """Seção 4A do MD: os bloqueios do redesign, na ordem (0) a (7).

    Bloqueante quer dizer: slot sem preencher devolve STATUS:
    BLOQUEADO na parte que depende dele. As seções somam exigência;
    não substituem as regras duras da seção 5 nem os gates da seção 7."""
    consulta = _consulta_do_cluster(cluster_id, cluster, combinacao)
    opcao = _captacao_do_cluster(cluster_id, cluster, combinacao)
    if opcao:
        linha_captacao = (f"A opção de captura desta pauta, mapeada pelo "
                          f"cluster: **{opcao}**.")
    else:
        linha_captacao = ("Nesta pauta vale a regra atual: a opção é a que "
                          "combina com o tema e com o recorte da seção 6, "
                          "escolhida da lista oficial abaixo, sem inventar opção.")
    bloqueio = cluster.get("bloqueio_dado")
    linha_bloqueio = f"\n**BLOQUEIO DE DADO:** {bloqueio}\n" if bloqueio else ""
    ymyl = cluster.get("ymyl")
    linha_ymyl = (
        "\n- **REVISÃO HUMANA OBRIGATÓRIA antes de publicar**: este cluster "
        "é tema de dinheiro e de lei (YMYL). Nenhum texto dele publica só "
        "com revisão da IA; o revisor humano confere cada número, cada "
        "regra e cada prazo contra a fonte primária do dia."
        if ymyl else "")
    return f"""## 4A. Cluster e bloqueios (redesign SEO 2026-12-23)

Estas seções são bloqueantes: slot sem preencher = `STATUS: BLOQUEADO`
na parte que depende dele. Elas somam exigência às regras duras da
seção 5 e aos gates da seção 7; não substituem nenhum dos dois.

### (0) Cluster e intenção de busca

- Cluster sorteado: **{cluster["nome"]}** (`{cluster_id}`, peso {cluster["peso"]} no sorteio de clusters).
- Âncora da pauta: {combinacao.get("ancora_cluster", "o tema sorteado, pelas regras de hoje")}.
- Pilar do cluster: {cluster["pilar"]}.
- Intenção de busca — a consulta real do comprador, escrita por
  extenso: “{consulta}”. Título e abertura respondem a ESTA consulta,
  não ao nome interno do tema.

### (1) Resposta direta obrigatória

Preencha ANTES de escrever o resto do texto, a partir da pesquisa dos
passos 4.2 e 4.3. Sem este bloco preenchido, não publica: é este
trecho, autocontido, que a busca e a IA citam.

> [[2 a 4 frases que respondem à consulta do item (0), com pelo
> menos um número que decide]]
> Número central: [[valor]] — fonte: [[nome + URL]] — data: [[mês e ano da fonte]]

### (2) Tabela de dados obrigatória

{cluster["tabela_dados"]}{linha_bloqueio}
Monte a tabela no corpo só com dado conferido do passo 4.3, cada
linha com fonte e data. Linha sem fonte e sem data sai da tabela.

### (3) Links internos obrigatórios

Preencha os três slots antes de entregar. Endereço que não existe no
blog vira item de conferência, nunca link inventado:

- Pilar do cluster: [[endereço do pilar — {cluster["pilar"]}]]
- Texto irmão 1 do mesmo cluster: [[endereço de texto já publicado do cluster]]
- Texto irmão 2 do mesmo cluster: [[endereço de texto já publicado do cluster]]
- Página do bairro: [[endereço do guia/página do bairro, quando a pauta tiver bairro-âncora]]

### (4) Convite de captura

{linha_captacao}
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
  sem número órfão.{linha_ymyl}

### (7) Teste Who/How/Why

Três linhas, escritas na conferência, sem copiar de outra pauta:

- Who (quem fez): [[o corretor autor do item (6), que atua em Indaiatuba]]
- How (como foi feito): a partir dos dados e das fontes desta pauta,
  com a revisão do item (6); automação e IA declaradas aqui, sem
  fingir o contrário.
- Why (por que existe): ajudar quem compra em Indaiatuba a decidir
  com dado local de verdade — não encher o blog de volume.
"""


def _md_refresh(seed, data, refresh_de=None):
    """Pauta de refresh: roteiro de atualização de texto já publicado.

    Título vem de --refresh-de ou, sem ele, do sorteio (pela seed) da
    fila assets/fila-refresh.json (lista de títulos exatos já
    publicados; item pode ser texto ou objeto com a chave "titulo").
    Fila vazia e sem --refresh-de: erro honesto, nada é sorteado."""
    titulo = (refresh_de or "").strip() or None
    origem = "título passado por --refresh-de"
    if titulo is None:
        fila = _ler(FILA_REFRESH) if FILA_REFRESH.exists() else []
        titulos = []
        for item in fila:
            t = item if isinstance(item, str) else (item or {}).get("titulo")
            if t and str(t).strip():
                titulos.append(str(t).strip())
        if not titulos:
            raise ValueError(
                "Modo refresh sem título: a fila assets/fila-refresh.json "
                "está vazia e nenhum --refresh-de foi passado. Alimente a "
                "fila com os títulos exatos dos textos já publicados (um "
                "item por título) ou rode com --refresh-de \"<título>\". "
                "Nada foi sorteado.")
        titulo = random.Random(f"saber-refresh:{seed}").choice(titulos)
        origem = "sorteado da fila assets/fila-refresh.json, pela seed da pauta"
    md = f"""# INSTRUÇÃO PARA IA — REFRESH de artigo do blog da Imobiliária Saber

Metadados: seed {seed} · data da pauta {data} · modo refresh (redesign
SEO 2026-12-23). Texto a atualizar: **{titulo}** ({origem}).

Refresh não é texto novo: é o MESMO texto, no MESMO endereço,
reconferido contra o dia de hoje. Execute o roteiro na ordem. A saída
segue o formato da seção 1 das pautas novas (status, arquivo,
conferência com fontes e gates), com o arquivo no endereço que já
existe.

## Roteiro de refresh

1. **Ache e leia o texto inteiro** no blog (https://saber.imb.br/blog/),
   no endereço que já existe. Sem acesso ao texto atual: `STATUS:
   BLOQUEADO`. Não reescreva de memória nem presuma o conteúdo.
2. **Confira, um por um, contra fonte do dia:** faixa de preço e todo
   número do texto; taxa de condomínio e IPTU citados; lei, regra e
   programa citados (FGTS, Minha Casa Minha Vida, ITBI, regra de
   banco); data de entrega e estágio de obra; nomes de rua, bairro e
   serviço. Cada item conferido entra na tabela de fontes com nome,
   URL e data da fonte.
3. **Escreva o que mudou (o diff) ANTES de republicar:** lista
   `antes → depois`, uma linha por mudança, na conferência. Diff
   vazio não é refresh: se nada mudou de fato, devolva `STATUS:
   BLOQUEADO` com o motivo "sem mudança real" e NÃO mexa no texto
   nem na data.
4. **Data só com mudança real:** mantenha o `publishDate` ORIGINAL e
   acrescente `updateDate` com o dia real deste refresh, somente
   havendo mudança de fato reconferida (regra 5.4 das pautas novas).
   Trocar a data sem mudar o conteúdo é proibido.
5. **Verifique os links internos:** pilar do cluster, textos irmãos
   e página do bairro, quando houver. Link quebrado se corrige para
   o endereço real ou sai do texto; link para texto que não existe
   mais não fica.
6. **Confira as seções bloqueantes (seção 4A das pautas novas):** a
   resposta direta continua verdadeira e datada? A tabela de dados
   está com os números de hoje? A foto continua sendo do lugar?
   Preencha o que estiver faltando, com fonte e data.
7. **Texto fraco demais não se republica:** se a tese estiver errada
   na prática, o essencial estiver sem fonte ou o assunto já estiver
   melhor coberto por outro texto do blog, NÃO republique este.
   Marque-o para **consolidar** com o texto mais forte do mesmo
   assunto (um endereço só sobrevive; o outro sai pela rotina do
   blog) e devolva `STATUS: BLOQUEADO` com a proposta de consolidação:
   qual texto fica, qual sai e o que se aproveita do que sai.
8. **Releia o artigo inteiro** depois das mudanças e pontue os gates
   da linha editorial (teste da vergonha) antes de entregar, como
   numa pauta nova. Gate em `FALHA` sem correção possível: `STATUS:
   BLOQUEADO`, sem republicar.
"""
    return md, {"refresh": True, "titulo": titulo, "seed": seed, "data": data}


MESES = ["janeiro","fevereiro","março","abril","maio","junho","julho",
         "agosto","setembro","outubro","novembro","dezembro"]

def _data_real(data):
    try:
        return date.fromisoformat(str(data))
    except ValueError:
        raise ValueError(f"Data inválida: {data!r}. Use AAAA-MM-DD real, no fuso de Indaiatuba.")

def _tema_secoes_e_categoria(t):
    """Defaults de `temaSecoes` (Diego, 2026-12-20) e da categoria.

    `temaSecoes` é só o tema que o blog mostra em outros bairros quando
    o bairro está com zero hoje; nunca vira `secoes`, que estreitaria o
    bairro. Permuta vem antes de lote porque o tema de permuta cita lote
    e apartamento como exemplo de troca, não como assunto.
    """
    texto = f"{t['titulo']} {t.get('titulo_busca', '')}".lower()
    if "permuta" in texto:
        return ["casas", "apartamentos"], "Dinheiro e contas"
    if any(k in texto for k in ("lote", "terreno", "construir")):
        return ["lotes"], "Lotes e construção"
    if any(k in texto for k in ("lançamento", "lancamento", "em obra", "entrega futura", "incorporação", "incorporacao", "apartamento", "prédio", "predio")):
        return ["apartamentos"], "Prédios e lançamentos"
    if "condomínio" in texto or "condominio" in texto:
        return ["casas-condominio"], "Dúvidas de quem compra"
    if any(k in texto for k in ("entrada", "custo", "iptu", "dinheiro", "preço", "preco")):
        return ["casas", "apartamentos"], "Dinheiro e contas"
    return ["casas"], "Bairros de Indaiatuba"  # bairro / moradia genérica


def _arquivo_final(t, b, titulo_base, data):
    """Molde técnico do arquivo final (padrão vivo do blog, 2026-12-20).

    Cartão do meio, lista viva e captura do fim são peças automáticas do
    Astro, nunca HTML colado: colar duplicaria o cadastro, envelheceria
    o texto e quebraria a lista viva.
    """
    tema_secoes, categoria = _tema_secoes_e_categoria(t)
    q = lambda s: json.dumps(s, ensure_ascii=False)
    opcoes = "; ".join(f"{n}. {o}" for n, o in enumerate(OPCOES_CAPTACAO, 1))
    return f'''## 6. Arquivo final — molde exato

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
  captura são exatamente: {opcoes}. Não crie, troque nem acrescente
  opção ou faixa de preço; a única com preço é a primeira. Se precisar
  citá-las num relatório, copie letra por letra.

```markdown
---
publishDate: {data}
author: "Imobiliária Saber"
title: {q(titulo_base)}
excerpt: "[[uma frase simples, específica, sem promessa]]"
description: "[[uma ou duas frases para o Google; não repita o título palavra por palavra]]"
category: {q(categoria)}
tags:
  - indaiatuba
imoveis:
  titulo: {q("Imóveis à venda em " + b["nome"])}
  explicacao: "O preço pode mudar, e a gente confirma se o imóvel ainda está à venda antes da visita."
  bairros: [{q(b["nome"])}]
  temaSecoes: {json.dumps(tema_secoes)}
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
'''


MAPAS_PREFEITURA = "https://www.indaiatuba.sp.gov.br/engenharia/mapas/loteamentos/"

# Mapa completo da cidade (malha urbana, uso do solo), PDF direto da
# Prefeitura. Decisão de Diego, 2026-12-22: bairro sem mapa próprio na
# página de mapas usa este link, sempre dito como mapa da cidade
# inteira, nunca como mapa do bairro.
MAPA_CIDADE = "https://www.indaiatuba.sp.gov.br/download/52649/"


def _normalizar(s):
    return "".join(c for c in unicodedata.normalize("NFKD", s or "")
                   if not unicodedata.combining(c)).lower().strip()


def ficha_do_bairro(nome):
    """Registro do arquivo de bairros (Diego, 2026-12-20), ou None.

    Só fato com fonte entra no arquivo; campo vazio é `nao_confirmado`.
    Casamento por nome, apelido registrado ou nome oficial — sem acento
    e sem caixa, nunca por parecido."""
    caminho = BASE / "assets" / "bairros-arquivo.json"
    if not caminho.exists():
        return None
    alvo = _normalizar(nome)
    for b in _ler(caminho)["bairros"]:
        nomes = [b["bairro"], b.get("nome_oficial_prefeitura")] + b.get("apelidos", [])
        if alvo in {_normalizar(n) for n in nomes if n}:
            return b
    return None


def _mapa_pdf_direto(ficha):
    """URL do PDF direto do mapa DO BAIRRO, ou None.

    Regra 10 do arquivo de bairros (Diego, 2026-12-22): só vale o link
    oficial da Prefeitura em `/download/<número>/`, que abre o PDF do
    loteamento. Campo vazio e o endereço da página de mapas não são o
    link do mapa do bairro. O mapa completo da cidade (MAPA_CIDADE,
    mapa_tipo 'cidade') também não é o mapa do bairro: ele tem função
    própria, `_mapa_da_cidade`."""
    if not ficha:
        return None
    url = ficha.get("mapa_oficial_url")
    if not isinstance(url, str):
        return None
    url = url.strip()
    if url == MAPA_CIDADE or ficha.get("mapa_tipo") == "cidade":
        return None
    partes = urlparse(url)
    if partes.scheme != "https":
        return None
    if partes.netloc not in {"www.indaiatuba.sp.gov.br", "indaiatuba.sp.gov.br"}:
        return None
    if not partes.path.startswith("/download/"):
        return None
    return url


def _mapa_da_cidade(ficha):
    """URL do mapa completo da cidade para este bairro, ou None.

    Decisão de Diego, 2026-12-22: bairro sem mapa próprio na página de
    mapas usa o link do mapa completo da cidade, gravado no registro
    com mapa_tipo 'cidade'. Só vale quando o campo traz exatamente
    MAPA_CIDADE; qualquer outro valor não vira link da cidade."""
    if not ficha:
        return None
    url = ficha.get("mapa_oficial_url")
    if not isinstance(url, str):
        return None
    if url.strip() != MAPA_CIDADE:
        return None
    return MAPA_CIDADE


def _secao_bairro(b):
    """Ficha + mapa oficial, em um lugar só da pauta.

    Diego, 2026-12-22: havendo PDF direto confirmado, a frase do artigo
    usa esse link. Sem PDF próprio, mas com registro no arquivo, a
    frase é a curta: diz que o bairro não tem mapa disponível na
    Prefeitura e o link, com o texto "Mapa completo da cidade", abre
    o mapa completo da cidade (texto mais curto, Diego, 2026-12-22).
    Sem registro, a pauta não aponta para a página de mapas
    nem inclui link de mapa para esse bairro. Na frase do mapa da
    cidade, nada de "ainda": bairro sem mapa próprio é em geral
    bairro antigo, que provavelmente nunca terá mapa próprio na
    Prefeitura (Diego, 2026-12-22)."""
    f = ficha_do_bairro(b["nome"])
    mapa_pdf = _mapa_pdf_direto(f)
    mapa_cidade = _mapa_da_cidade(f)
    linhas = ["### 3.1 Arquivo do bairro e mapa oficial", ""]
    if f is None:
        linhas.append(f"O arquivo de bairros ainda não tem {b['nome']}. "
                      "Nenhum fato dele está confirmado aqui: pesquise tudo "
                      "no passo 4.3 e não use a nota interna como fonte.")
        oficial = None
    else:
        oficial = f.get("nome_oficial_prefeitura")
        linhas.append("Fatos já conferidos, com fonte. Pode usar citando a "
                      "fonte; reconfira se a data importar. O que está em "
                      "não confirmado NÃO se afirma: ou você acha documento "
                      "no passo 4.3, ou vira item de conferir, ou sai.")
        if oficial:
            linhas.append(f"- Nome na lista de loteamentos da Prefeitura: {oficial}")
        if f.get("tipo"):
            linhas.append(f"- Tipo: {f['tipo']} (fonte: {f.get('tipo_fonte')})")
        if f.get("decreto_aprovacao") or f.get("ano"):
            linhas.append(f"- Aprovação do loteamento: {f.get('decreto_aprovacao')} "
                          f"· ano {f.get('ano')}")
        for rotulo, chave in (("CEPs", "ceps"), ("Escola pública no bairro", "escolas_no_bairro"),
                              ("Saúde pública no bairro", "saude_no_bairro"),
                              ("Fato oficial", "fatos_oficiais")):
            for item in f.get(chave) or []:
                linhas.append(f"- {rotulo}: {json.dumps(item, ensure_ascii=False)}")
        for fonte in f.get("fontes") or []:
            linhas.append(f"- Fonte do arquivo: {fonte.get('nome')} — {fonte.get('url')}")
        if f.get("duvida_nome"):
            linhas.append(f"- Dúvida de nome, não resolva no chute: {f['duvida_nome']}")
        if f.get("nao_confirmado"):
            linhas.append("- Não confirmado: " + ", ".join(f["nao_confirmado"]))
        if f.get("conferido_em"):
            linhas.append(f"- Arquivo conferido em {f['conferido_em']}.")
    if mapa_pdf:
        nome_oficial = f", com o nome {oficial}" if oficial else ""
        frase = (f'"O mapa oficial do loteamento está no [PDF direto do mapa '
                 f'oficial da Prefeitura de Indaiatuba]({mapa_pdf})'
                 f'{nome_oficial}."')
        linhas += ["",
                   "Mapa no artigo, obrigatório e uma vez só, em frase simples no "
                   "corpo (não é convite, não conta como imóvel): " + frase +
                   " Acrescente, com palavras do dia a dia, o aviso da própria "
                   "Prefeitura: o mapa é para consultar, e o papel que vale é o "
                   "do Cartório de Registro de Imóveis. É serviço, não é o "
                   "assunto nem o fecho do texto, e não substitui preço nem "
                   "opinião. Fato do arquivo acima (escola, saúde, fato oficial) "
                   "só entra se for critério real da faixa daquele texto e "
                   "mudar a decisão. Nunca copie o mapa como "
                   "imagem, nunca meça distância nele e nunca tire dele escola, "
                   "posto de saúde ou CEP sem outra fonte."]
    elif mapa_cidade:
        frase = (f'"Este bairro não tem mapa disponível na Prefeitura. '
                 f'[Mapa completo da cidade]({mapa_cidade})"')
        linhas += ["",
                   "Mapa no artigo, obrigatório e uma vez só, em frase simples no "
                   "corpo (não é convite, não conta como imóvel): " + frase +
                   " Frase curta de propósito (Diego, 2026-12-22, texto "
                   "mais curto, no lugar da frase comprida anterior): ela "
                   "diz que o bairro não tem mapa disponível e o link, com "
                   "o texto \"Mapa completo da cidade\", abre o PDF do "
                   "mapa completo da cidade. Este bairro não tem mapa "
                   "próprio na página de mapas da Prefeitura: nunca dê a "
                   "entender que o link é o mapa do bairro. "
                   "Nada de \"ainda\" nessa frase: são justamente os "
                   "bairros mais antigos, que provavelmente nunca terão "
                   "mapa próprio na Prefeitura (Diego, 2026-12-22). "
                   "Acrescente o aviso da própria Prefeitura: o mapa é para "
                   "consultar, e o papel que vale é o do Cartório de "
                   "Registro de Imóveis. É serviço, não é o assunto nem o "
                   "fecho do texto, e não substitui preço nem opinião. "
                   "Fato do arquivo acima (escola, saúde, fato oficial) "
                   "só entra se for critério real da faixa daquele texto e "
                   "mudar a decisão. Nunca copie o mapa como "
                   "imagem, nunca meça distância nele e nunca tire dele escola, "
                   "posto de saúde ou CEP sem outra fonte."]
    else:
        linhas += ["",
                   "Mapa no artigo: não inclua link de mapa neste texto. "
                   "O arquivo não confirma o PDF direto deste bairro, e a "
                   "página de mapas da Prefeitura não é o link do mapa dele. "
                   "Fato do arquivo acima (escola, saúde, fato oficial) "
                   "só entra se for critério real da faixa daquele texto e "
                   "mudar a decisão."]
    return "\n".join(linhas) + "\n"


def gerar_md(seed, data, historico=None, escolhas=None, refresh=False,
             refresh_de=None):
    """A pauta/comando completo. É a única saída do sistema.

    Higiene para IA (Diego, 2026-12-20): a pauta é instrução de execução,
    não texto para pessoa ler. Ordem fixa — saída, prioridade, entradas,
    passos, regras duras, molde, gates — imperativo, uma regra em um
    lugar só e critério binário onde dá. A aba formatada da tela continua
    existindo para Diego ler; ela mostra esta mesma string.

    Redesign 2026-12-23: sem escolhas manuais, o cluster é sorteado
    primeiro (sortear_cluster) e a pauta ganha a seção 4A com os
    bloqueios do cluster. Com qualquer escolha manual, vale o caminho
    clássico (cluster vida_cidade), sem mudar uma letra do
    comportamento anterior. refresh=True devolve o roteiro de refresh
    (ver _md_refresh) e nenhuma pauta nova é sorteada.
    """
    d_data = _data_real(data)
    mes_ano = f"{MESES[d_data.month-1]} de {d_data.year}"
    dados = carregar()
    if refresh:
        return _md_refresh(seed, data, refresh_de)
    historico = historico or []
    if escolhas:
        c = sortear(seed, historico, dados, escolhas)
        cluster_id = "vida_cidade"
    else:
        cluster_id = sortear_cluster(seed, dados)
        if cluster_id == "vida_cidade":
            c = sortear(seed, historico, dados, None)
        else:
            c = _combinacao_cluster(cluster_id, seed, historico, dados)
    c["cluster_id"] = cluster_id
    cluster = _clusters(dados)[cluster_id]
    perguntas = _perguntas_do_cluster(cluster_id, cluster, c)
    bloco_perguntas = "\n".join(f"    - {q}" for q in perguntas)
    bloco_dados = "\n".join(
        f"    - [ ] {fonte} — fonte: ____ · data: ____"
        for fonte in cluster.get("fontes_de_dado", []))
    secao_cluster = _secao_cluster(cluster_id, cluster, c, perguntas)
    t, p, d, b, f, tom = (c[k] for k in ("tema", "persona", "dor", "bairro", "formato", "tom"))
    titulo_base = t.get("titulo_busca") or f"Morar em {b['nome']}, Indaiatuba: o que conferir antes de comprar"
    manuais = c.get("escolhas_manuais") or {}
    linha_manual = ("- Escolha manual: " + "; ".join(
        f"{_NOME_EIXO[e]} “{v}”" for e, v in manuais.items())
        + ". O resto foi sorteado. A trava de sentido é a mesma.\n") if manuais else ""
    titulos = titulos_publicados()
    lista_local = (f" Se tiver acesso ao repositório, consulte também "
                   f"`titulos-publicados.txt` ({len(titulos)} títulos)."
                   if titulos else "")
    md = f"""# INSTRUÇÃO PARA IA — escrever um artigo do blog da Imobiliária Saber

Execute as seções na ordem. Não resuma esta pauta, não peça confirmação
e não comece a escrever antes de concluir os passos 4.1 a 4.3.
Metadados: seed {seed} · data da pauta {data} · grupo {", ".join(t["grupos"])} · cluster {cluster_id} (redesign SEO 2026-12-23).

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

{linha_manual}- **Tema ({t["id"]}) — ângulo a traduzir para uma dúvida real:** {t["titulo"]}
  - Perguntas que o texto precisa responder (a pauta NÃO traz
    conclusão pronta — conclusão de tema foi apagada do gerador no
    redesign de 2026-12-23. A resposta nasce da pesquisa dos passos
    4.2 e 4.3, com fonte e data; pergunta sem resposta conferida
    bloqueia a parte que depende dela):
{bloco_perguntas}
  - Dados que precisam ser buscados, com fonte e data (preencher na
    conferência; dado sem fonte e sem data não entra no texto):
{bloco_dados}
- **Pessoa ({p["id"]}) — leitor principal:** {p["nome"]}
  - O que importa: {p["valores_centrais"]}
  - Dia a dia que ela quer: {p["rotina_desejada"]}
  - O que aperta hoje: {p["conflito_com_metropole"]}
- **Dor ({d["id"]}) — cena de abertura a testar:** {d["resumo"]}
  - Cena: {d["gatilho_emocional"]}
- **Lugar — hipótese a provar, não conclusão:** {b["nome"]}, Indaiatuba ({b["zona"]})
- **Formato:** {f["nome"]} — {f["estrutura_editorial"]}
- **Tom:** {tom["nome"]}. {tom["diretriz_estilo"]}
- **Título-base:** {titulo_base}

{_secao_bairro(b)}
## 4. Execute nesta ordem

### 4.1 Duplicidade

Pesquise https://saber.imb.br/blog/ pelo bairro, pelo tema e pelas
palavras do título-base (inclusive `site:saber.imb.br/blog`).{lista_local}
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

{secao_cluster}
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
  {data} e diga na conferência que a data deve ser trocada ao publicar.
- Revisão: `publishDate` ORIGINAL intacta; `updateDate` = dia real da
  revisão, só com revisão de verdade e fato reconferido. Vírgula não
  atualiza texto. Nunca finja que texto velho nasceu hoje.
- Nunca data aleatória, retroativa inventada ou futura sem agendamento
  real. Não escreva data de publicação à mão no corpo; o blog mostra.
- No corpo, data só como fato que muda a decisão, com mês e ano da fonte
  (forma: "valor de {mes_ano}"). Fonte velha não ganha data de hoje.
- Evite hoje, atualmente, recentemente, este ano, em breve e bairro novo
  sem mês e ano reais. Ano no título só se o assunto for daquele ano e
  o texto for ser atualizado.
- Pauta velha não autoriza fato velho: a conferência é do dia de escrever.

{_arquivo_final(t, b, titulo_base, data)}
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
"""
    return md, c

def registrar(combinacao, seed, data, caminho=HISTORICO):
    caminho = Path(caminho)
    hist = ler_historico(caminho)
    registro = {
        "data": data, "seed": seed,
        "cluster_id": combinacao.get("cluster_id"),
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
