import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from src.gerador import carregar, contagem_honesta, gerar_md, sortear

def test_dados_reais():
    d = carregar()
    assert (len(d["temas"]), len(d["personas"]), len(d["dores"]), len(d["bairros"])) == (80, 47, 57, 178)
    assert contagem_honesta(d) > 0

def test_mesma_seed_mesmo_md():
    assert gerar_md(20261220, "2026-12-20", [])[0] == gerar_md(20261220, "2026-12-20", [])[0]

def test_seeds_diferentes_variam():
    assert len({gerar_md(s, "2026-12-20", [])[0] for s in range(20)}) >= 15

def test_trava():
    for s in range(500):
        c = sortear(s, [])
        assert c["dor"]["id"] in c["tema"]["dores_permitidas"]
        if c["tema"]["id"] == "TEMA_53": assert c["persona"]["id"] == "PER_02"
        if c["tema"]["id"] == "TEMA_16": assert "Helvetia" in c["bairro"]["nome"]
        assert "Industrial" not in c["bairro"]["zona"]

def test_anti_repeticao():
    hist = []
    for s in range(60):
        c = sortear(1000 + s, hist)
        assert (c["tema"]["id"], c["bairro"]["nome"]) not in {(h["tema_id"], h["bairro"]) for h in hist}
        assert c["tema"]["id"] not in {h["tema_id"] for h in hist[-12:]}
        hist.append({"tema_id": c["tema"]["id"], "bairro": c["bairro"]["nome"]})

def test_regras_no_md():
    md = gerar_md(1, "2026-12-20", [])[0]
    for trecho in ["CRECI/SP 37538-J", "NUNCA no corpo", "imoveis:", "acessória: corte",
                   "procura no Google", "para quem NÃO serve", "seed 1"]:
        assert trecho.lower() in md.lower()
    assert "kit.com" not in md and "New Yorker" not in md

def test_padrao_atual_do_blog_no_md():
    # Diego, 2026-12-20: o MD ja nasce com cartao intermediario,
    # captura final e lista viva, no padrao atual. As pecas sao
    # automaticas do Astro; o MD entrega frontmatter, marcadores e
    # condicoes, nunca HTML/formulario colado (isso duplica cadastro).
    for seed in range(30):
        md, c = gerar_md(seed, "2026-12-20", [])
        for trecho in ["captacaoMeioRehypePlugin",
                       "2.500 caracteres", "28% e 72%", "semCaptacao",
                       "src/data/tabela-viva.json", "ImoveisDoTema",
                       "CaptacaoEmail", "Casa em bairro aberto",
                       "Lançamento, ainda em obra",
                       "publishDate: 2026-12-20", 'author: "Imobiliária Saber"',
                       "limite: 6", "ainda não está pronto para morar",
                       "saber.imb.br/imovel/<código>", "Para quem não serve"]:
            assert trecho in md, (seed, trecho)
        assert f'bairros: ["{c["bairro"]["nome"]}"]' in md
        assert "<script" not in md and "<form" not in md and "kit.com" not in md
        assert "550 mil" not in md and "encher a sua caixa" not in md

def test_mesma_saida_interno_e_streamlit():
    # app.py e gerar.py nao tem molde proprio: os dois chamam gerar_md.
    raiz = Path(__file__).resolve().parent.parent
    for nome in ("app.py", "gerar.py"):
        codigo = (raiz / nome).read_text(encoding="utf-8")
        assert "gerar_md" in codigo and "CARTAO-INTERMEDIARIO" not in codigo

def test_temas_de_duvida_real():
    d = carregar()
    novos = [t for t in d["temas"] if t["id"] >= "TEMA_63"]
    assert len(novos) == 18
    for t in novos:  # dúvida de quem compra só sorteia pessoa de verdade, com título de busca
        assert t["titulo_busca"] and "Indaiatuba" in t["titulo_busca"]
        assert set(t["personas_permitidas"]) <= {"PER_N01","PER_N02","PER_N03","PER_N04","PER_N05"}

def test_datas_reais_sem_regra_velha():
    for seed in range(20):
        md = gerar_md(seed, "2027-02-03", [])[0]
        for t in ["updateDate",
                  "ORIGINAL intacta", "Nunca data aleatória",
                  "fevereiro de 2027", "America/Sao_Paulo",
                  "Minha Casa Minha Vida não pagam IPTU"]:
            assert t in md, (seed, t)
        assert "preço de dezembro de 2026" not in md and "Data é permitida" not in md
    try:
        gerar_md(1, "03/02/2027", []); assert False
    except ValueError: pass

def test_opcoes_captacao_exatas_e_condominio_fechado():
    from src.gerador import OPCOES_CAPTACAO, _bairros_de
    # Primeira opcao virou "Casa em bairro aberto" (Diego, 2026-12-22;
    # nao existe mais opcao por faixa de preco).
    assert OPCOES_CAPTACAO == ("Casa em bairro aberto", "Apartamento",
        "Casa em condomínio", "Lote em condomínio", "Lançamento, ainda em obra")
    for seed in range(40):
        md = gerar_md(seed, "2026-12-20", [])[0]
        for i, o in enumerate(OPCOES_CAPTACAO, 1):
            assert f"{i}. {o}" in md
        assert "800" not in md and "Não crie" in md and "letra por letra" in md
    d = carregar()
    for t in d["temas"]:
        if t["id"] in ("TEMA_67", "TEMA_79"):
            bs = _bairros_de(t, d)
            assert bs and all(b["zona"].startswith("Condomínio Residencial Fechado") for b in bs)
            assert not any("Aberto" in b["zona"] for b in bs)
    # apartamento pode ficar em bairro aberto: nao entra na trava
    t68 = next(t for t in d["temas"] if t["id"] == "TEMA_68")
    assert any("Aberto" in b["zona"] for b in _bairros_de(t68, d))
    for s in range(2000):  # sorteio real nunca fura
        c = sortear(s, [])
        if c["tema"]["id"] in ("TEMA_67", "TEMA_79"):
            assert "Fechado" in c["bairro"]["zona"]

def test_escolha_manual_com_trava():
    d = carregar()
    # tema manual: resto sorteia dentro da trava (condominio fechado)
    c = sortear(7, [], d, {"tema": "TEMA_79"})
    assert c["tema"]["id"] == "TEMA_79" and "Fechado" in c["bairro"]["zona"]
    assert c["escolhas_manuais"] == {"tema": c["tema"]["titulo"]}
    # sem tema: pessoa/dor/bairro manuais filtram os temas que combinam
    for escolhas in ({"persona": "PER_02"}, {"dor": "DOR_55"},
                     {"bairro": "Altos da Bela Vista"},
                     {"formato": d["formatos"][0]["id"], "tom": d["tons"][0]["id"]}):
        c = sortear(3, [], d, escolhas)
        for eixo, valor in escolhas.items():
            assert (c[eixo]["nome"] if eixo == "bairro" else c[eixo]["id"]) == valor
        assert c["dor"]["id"] in c["tema"]["dores_permitidas"]
    # conflitos avisam, nunca forcam nem trocam escondido
    casos = [
        ({"tema": "TEMA_79", "bairro": "Altos da Bela Vista"}, [], "não combina"),
        ({"tema": "TEMA_53", "persona": "PER_N01"}, [], "não combina"),
        ({"tema": "TEMA_99"}, [], "Não achei"),
        ({"cor": "azul"}, [], "não existe"),
    ]
    c = sortear(7, [], d, {"tema": "TEMA_79"})
    casos.append(({"tema": "TEMA_79", "bairro": c["bairro"]["nome"]},
                  [{"tema_id": "TEMA_79", "bairro": c["bairro"]["nome"]}], "histórico"))
    for escolhas, hist, trecho in casos:
        try:
            sortear(1, hist, d, escolhas); assert False, escolhas
        except ValueError as e:
            assert trecho in str(e), str(e)
    # tema manual passa na frente de tema recente; MD diz o que foi manual
    hist = [{"tema_id": "TEMA_79", "bairro": "Outro lugar"}]
    md, c = gerar_md(5, "2026-12-20", hist, {"tema": "TEMA_79"})
    assert c["tema"]["id"] == "TEMA_79" and "Escolha manual:" in md
    assert "Escolha manual:" not in gerar_md(5, "2026-12-20", [])[0]
    # mesma saida: menus e CLI so passam escolhas ao nucleo
    raiz = Path(__file__).resolve().parent.parent
    assert "manual_" in (raiz / "app.py").read_text(encoding="utf-8")
    assert "escolhas" in (raiz / "gerar.py").read_text(encoding="utf-8")

def test_seed_agora_data_hora_milissegundo():
    # Diego, 2026-12-20: seed padrao AAAAMMDDHHMMmmm, America/Sao_Paulo,
    # nova a cada clique/execucao. Sem segundos, do jeito pedido.
    from datetime import datetime, timezone
    from zoneinfo import ZoneInfo
    from src.gerador import seed_agora
    sp = ZoneInfo("America/Sao_Paulo")
    assert seed_agora(datetime(2026, 12, 20, 9, 12, 34, 123456, tzinfo=sp)) == 202612200912123
    # milissegundo sempre com 3 algarismos (7 ms nao vira numero curto)
    assert seed_agora(datetime(2026, 12, 20, 9, 12, 0, 7000, tzinfo=sp)) == 202612200912007
    assert seed_agora(datetime(2026, 1, 2, 3, 4, 0, 0, tzinfo=sp)) == 202601020304000
    assert len(str(seed_agora(datetime(2026, 1, 2, 3, 4, tzinfo=sp)))) == 15
    # servidor em UTC: 12:12 UTC = 09:12 em Indaiatuba
    assert seed_agora(datetime(2026, 12, 20, 12, 12, 34, 123000, tzinfo=timezone.utc)) == 202612200912123
    # instantes diferentes no mesmo minuto, seeds diferentes
    assert len({seed_agora(datetime(2026, 12, 20, 9, 12, 0, ms * 1000, tzinfo=sp))
                for ms in range(0, 1000, 37)}) == len(range(0, 1000, 37))
    # fonte unica: tela e comando chamam seed_agora, ninguem monta a sua
    raiz = Path(__file__).resolve().parent.parent
    for nome in ("app.py", "gerar.py"):
        codigo = (raiz / nome).read_text(encoding="utf-8")
        assert "seed_agora" in codigo and '%Y%m%d")' not in codigo
    assert "SystemRandom" not in (raiz / "app.py").read_text(encoding="utf-8")


def test_higiene_pauta_para_ia():
    # Diego, 2026-12-20: a pauta e instrucao para IA, nao texto para ele.
    # Saida exata antes das entradas, passos na ordem, bloqueio sem artigo
    # parcial, regra em um lugar so e gates binarios.
    for seed in range(20):
        md = gerar_md(seed, "2026-12-20", [])[0]
        ordem = ["## 1. Saída exata", "## 2. Prioridade", "## 3. Entradas sorteadas",
                 "## 4. Execute nesta ordem", "## 5. Regras duras",
                 "## 6. Arquivo final", "## 7. Gates finais"]
        pos = [md.index(o) for o in ordem]
        assert pos == sorted(pos)
        for trecho in ["INSTRUÇÃO PARA IA", "STATUS: PRONTO_PARA_REVISÃO",
                       "STATUS: PRONTO_PARA_PUBLICAÇÃO", "STATUS: BLOQUEADO",
                       "Não entregue artigo parcial", "Memória do modelo não é fonte",
                       "Afirmação acessória: corte", "texto genérico com nome colado não passa",
                       "NÃO VERIFICADO", "não autoriza publicar",
                       "site:saber.imb.br/blog", "[[uma frase simples"]:
            assert trecho in md, (seed, trecho)
        # sem enfeite para pessoa nem regra contada duas vezes em prosa
        assert "Combinações que a trava" not in md and "CARTAO-INTERMEDIARIO" not in md
        assert md.count("Minha Casa Minha Vida não pagam IPTU") == 1
        assert md.count("Um convite de WhatsApp no total") == 1
        assert md.count("Nunca data aleatória") == 1
    # a aba de leitura formatada da tela continua, com a mesma string
    raiz = Path(__file__).resolve().parent.parent
    app = (raiz / "app.py").read_text(encoding="utf-8")
    assert "Ler formatada" in app and "st.markdown(md)" in app


def test_lista_diaria_tema_secoes_sem_apagar_com_zero():
    # Diego, 2026-12-20: lista refeita todo dia de manha; bairro com zero
    # hoje mostra o tema em outros bairros, com aviso do blog. O bloco
    # fica; apagar so sem lugar e sem tema honestos (L=nao e T=nao).
    import json, re
    from src.gerador import _tema_secoes_e_categoria
    d = carregar()
    temas = {t["id"]: t for t in d["temas"]}
    # defaults nos temas reais, um de cada familia
    esperado = {"TEMA_66": ["lotes"], "TEMA_67": ["lotes"],
                "TEMA_68": ["apartamentos"], "TEMA_75": ["apartamentos"],
                "TEMA_76": ["apartamentos"], "TEMA_79": ["casas-condominio"],
                "TEMA_63": ["casas", "apartamentos"],   # entrada
                "TEMA_80": ["casas", "apartamentos"],   # IPTU
                "TEMA_77": ["casas", "apartamentos"],   # permuta, nao lote
                "TEMA_72": ["casas"], "TEMA_70": ["casas"]}
    for tid, secoes in esperado.items():
        assert _tema_secoes_e_categoria(temas[tid])[0] == secoes, tid
    # todo tema do banco nasce com temaSecoes real, nunca vazio
    validas = {"casas-condominio", "casas", "apartamentos", "lotes", "outros"}
    for t in d["temas"]:
        secoes, _ = _tema_secoes_e_categoria(t)
        assert secoes and set(secoes) <= validas, t["id"]
    for seed in range(30):
        md, c = gerar_md(seed, "2026-12-20", [])
        # molde: bairro + temaSecoes do tema sorteado, e NUNCA secoes
        # (qualquer tipo futuro no bairro tem de aparecer)
        molde = md.split("```markdown")[1].split("```")[0]
        assert "\n  secoes:" not in molde
        linha = re.search(r"\n  temaSecoes: (\[.*\])\n", molde)
        assert linha and json.loads(linha.group(1)) == _tema_secoes_e_categoria(c["tema"])[0]
        for trecho in ["todo dia de manhã", "só\n  publica se mudou",
                       "manhã seguinte, não na hora", '"ao vivo na hora"',
                       "primário zero", "em outros bairros, com aviso claro na tela",
                       "sem fingir que é do bairro nem que fica perto",
                       "Sem\n  `bairros` ou sem `temaSecoes`, não há essa troca",
                       "não escreva aviso nem lista",
                       "Zero hoje não bloqueia e não apaga o bloco",
                       "critério binário", "`L` sim, `T` sim", "`L` sim, `T` não",
                       "`L` não, `T` sim", "`L=não e T=não`",
                       "quantidade de hoje nunca decide",
                       "estreita o primário", "Jardim Monte Verde",
                       "nunca invente apelido", "Nunca bairro vizinho",
                       "primário N=<número>", "hoje mostra: bairro|tema|vazia",
                       "zero hoje passa; removido só com",
                       "é a troca certa do blog, não"]:
            assert trecho in md, (seed, trecho)
        # a regra velha morreu, e nao sobrou em outra roupa
        assert "Sem imóvel honesto" not in md
        assert "apague o bloco `imoveis:` inteiro\n  e registre o motivo" not in md
        assert "ausência honesta" not in md
        # uma regra num lugar so
        assert md.count("manhã seguinte") == 1
        assert md.count("Zero hoje não bloqueia") == 1
        assert md.count("Jardim Monte Verde") == 1

def test_arquivo_bairros_e_mapa_oficial():
    # Diego, 2026-12-22: a pauta usa o PDF direto do mapa do bairro
    # quando o arquivo o confirma. Bairro sem mapa proprio usa o mapa
    # completo da cidade, dito como mapa da cidade inteira. Sem
    # registro no arquivo, nao entra link de mapa na secao 3.1.
    from src.gerador import (MAPA_CIDADE, MAPAS_PREFEITURA,
                             _mapa_da_cidade, _mapa_pdf_direto,
                             _secao_bairro, ficha_do_bairro)
    assert MAPAS_PREFEITURA == "https://www.indaiatuba.sp.gov.br/engenharia/mapas/loteamentos/"
    assert MAPA_CIDADE == "https://www.indaiatuba.sp.gov.br/download/52649/"
    f = ficha_do_bairro("Loteamento Residencial Monte Verde")
    assert f and f["nome_oficial_prefeitura"] and "Aberto" in f["tipo"]
    url_direta = _mapa_pdf_direto(f)
    assert url_direta == f["mapa_oficial_url"] and "/download/" in url_direta
    assert _mapa_da_cidade(f) is None
    secao_direta = _secao_bairro({"nome": "Loteamento Residencial Monte Verde"})
    assert (f"[PDF direto do mapa oficial da Prefeitura de Indaiatuba]"
            f"({url_direta})") in secao_direta
    assert f"]({MAPAS_PREFEITURA})" not in secao_direta
    # Jardim Santhiago (decisao de Diego, 2026-12-22): Santiago e
    # Santhiago sao o mesmo bairro, grafia oficial com H, e o mapa e o
    # PDF proprio do loteamento. A grafia antiga resolve pelo apelido.
    fs = ficha_do_bairro("Jardim Santhiago")
    assert fs["bairro"] == "Jardim Santhiago"
    assert ficha_do_bairro("Jardim Santiago")["bairro"] == "Jardim Santhiago"
    assert _mapa_pdf_direto(fs) == "https://www.indaiatuba.sp.gov.br/download/35156/"
    assert _mapa_da_cidade(fs) is None
    # Centro e Jardim Brasil nao tem mapa proprio: usam o mapa
    # completo da cidade, sem nunca virar "mapa do bairro".
    for nome in ("Centro", "Jardim Brasil"):
        ficha = ficha_do_bairro(nome)
        assert _mapa_pdf_direto(ficha) is None
        assert _mapa_da_cidade(ficha) == MAPA_CIDADE
        secao = _secao_bairro({"nome": nome})
        # Frase curta do mapa da cidade (Diego, 2026-12-22, texto
        # mais curto): so a frase de que nao tem mapa disponivel e o
        # link com o texto "Mapa completo da cidade".
        assert "Este bairro não tem mapa disponível na Prefeitura." in secao
        assert f"[Mapa completo da cidade]({MAPA_CIDADE})" in secao
        assert "mapa completo da cidade" in secao
        assert "não tem mapa próprio" in secao
        assert "PDF direto do mapa oficial" not in secao
        assert f"]({MAPAS_PREFEITURA})" not in secao
    # Bairro sem registro no arquivo: nenhum link de mapa.
    assert ficha_do_bairro("Bairro Que Nao Existe") is None
    assert _mapa_pdf_direto(ficha_do_bairro("Bairro Que Nao Existe")) is None
    assert _mapa_da_cidade(ficha_do_bairro("Bairro Que Nao Existe")) is None
    secao = _secao_bairro({"nome": "Bairro Que Nao Existe"})
    assert "não inclua link de mapa neste texto" in secao
    trecho_mapa = secao.rsplit("Mapa no artigo:", 1)[-1]
    assert "](" not in trecho_mapa and MAPAS_PREFEITURA not in trecho_mapa
    # O mapa da cidade nunca passa por mapa do bairro, e vice-versa.
    assert _mapa_pdf_direto({"mapa_oficial_url": MAPAS_PREFEITURA}) is None
    assert _mapa_pdf_direto({"mapa_oficial_url": MAPA_CIDADE}) is None
    assert _mapa_pdf_direto({"mapa_oficial_url": MAPA_CIDADE,
                             "mapa_tipo": "cidade"}) is None
    assert _mapa_pdf_direto({"mapa_oficial_url": None}) is None
    assert _mapa_pdf_direto(None) is None
    assert _mapa_da_cidade({"mapa_oficial_url": MAPA_CIDADE,
                            "mapa_tipo": "cidade"}) == MAPA_CIDADE
    assert _mapa_da_cidade({"mapa_oficial_url": MAPAS_PREFEITURA}) is None
    assert _mapa_da_cidade(None) is None
    # Registro novo do script nasce com o mapa completo da cidade,
    # marcado como mapa da cidade; a pesquisa troca pelo PDF do
    # bairro quando ele existe.
    from atualizar_arquivo_bairros import novo
    registro_novo = novo("Bairro Novo Para Teste")
    assert registro_novo["mapa_oficial_url"] == MAPA_CIDADE
    assert registro_novo["mapa_tipo"] == "cidade"
    for seed in range(40):
        md, c = gerar_md(seed, "2026-12-20", [])
        assert "### 3.1 Arquivo do bairro e mapa oficial" in md
        secao = md.split("### 3.1 Arquivo do bairro e mapa oficial", 1)[1]
        secao = secao.split("\n## 4. Execute nesta ordem", 1)[0]
        assert f"]({MAPAS_PREFEITURA})" not in secao
        ficha = ficha_do_bairro(c["bairro"]["nome"])
        url = _mapa_pdf_direto(ficha)
        cidade = _mapa_da_cidade(ficha)
        if url:
            assert f"]({url})" in secao
            assert "PDF direto do mapa oficial" in secao
            assert "Cartório de Registro de Imóveis" in secao
            assert "nunca meça distância" in secao
        elif cidade:
            assert f"]({cidade})" in secao
            assert "mapa completo da cidade" in secao
            assert "não tem mapa próprio" in secao
            assert "PDF direto do mapa oficial" not in secao
            assert "Cartório de Registro de Imóveis" in secao
            assert "nunca meça distância" in secao
        else:
            assert "não inclua link de mapa neste texto" in secao
            trecho_mapa = secao.rsplit("Mapa no artigo:", 1)[-1]
            assert "](" not in trecho_mapa


def test_linha_editorial_2026_12_21():
    # Diego, 2026-12-21, apos a auditoria da madrugada: ficha antes do
    # texto, um publico, termos do mercado intocaveis, faixa no corpo,
    # estrutura livre, teste da vergonha. A regra velha nao volta.
    for seed in range(20):
        md = gerar_md(seed, "2026-12-21", [])[0]
        for trecho in ["Ficha obrigatória", "Um texto, um público",
                       "Termos do mercado intocáveis", "condomínio fechado",
                       "faixa de preço real e datada", "Estrutura livre",
                       "Teste da vergonha", "experiência local declarada",
                       "Jardim Veneza e Jardim Nova Veneza são bairros vizinhos",
                       "no máximo 3 itens", "Fonte não é relevância"]:
            assert trecho in md, (seed, trecho)
        for velha in ["primeira casa, cansada", "cena que dói",
                      "O que conferir, com hora marcada",
                      "Para quem não serve` — sempre", "3 a 6 passos"]:
            assert velha not in md, (seed, velha)
