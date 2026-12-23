# Testes do redesign SEO de 2026-12-23 (clusters, fim das conclusões
# prontas, seções bloqueantes 4A e modo refresh). Os 17 testes antigos
# ficam intactos em test_gerador.py.
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from src.gerador import carregar, gerar_md, sortear_cluster

RAIZ = Path(__file__).resolve().parent.parent
CLUSTERS = ("guia_bairro", "compra_financiamento", "mercado_dados",
            "vida_cidade", "lancamentos_obra")


def _seed_do_cluster(alvo, limite=400):
    for s in range(limite):
        if sortear_cluster(s) == alvo:
            return s
    raise AssertionError(f"nenhuma seed sorteou {alvo}")


def test_clusters_arquivo_pesos_e_ymyl():
    bruto = json.loads((RAIZ / "assets" / "taxonomy" / "clusters.json")
                       .read_text(encoding="utf-8"))
    mapa = {c["id"]: c for c in bruto["clusters"]}
    assert set(mapa) == set(CLUSTERS)
    assert {c["peso"] for c in mapa.values()} == {35, 30, 20, 10, 5}
    assert sum(c["peso"] for c in mapa.values()) == 100
    assert mapa["guia_bairro"]["peso"] == 35
    assert mapa["compra_financiamento"]["ymyl"] is True
    assert len(mapa["compra_financiamento"]["satelites"]) == 8
    for c in mapa.values():  # todo cluster declara o mínimo do redesign
        for chave in ("peso", "template_estrutura", "fontes_de_dado",
                      "tabela_dados", "captacao", "pilar"):
            assert chave in c, (c["id"], chave)
        assert c["captacao"]  # mapeamento de captura declarado
    assert "BLOQUEADO" in mapa["mercado_dados"]["bloqueio_dado"]


def test_sorteio_cluster_deterministico_e_ponderado():
    for s in range(50):  # mesma seed, mesmo cluster, sempre
        assert sortear_cluster(s) == sortear_cluster(s)
        assert sortear_cluster(str(s)) == sortear_cluster(str(s))
    contagem = {c: 0 for c in CLUSTERS}
    for s in range(400):
        contagem[sortear_cluster(s)] += 1
    assert all(n > 0 for n in contagem.values()), contagem  # todos saem
    # guia (35) é o mais frequente; lançamentos (5), o mais raro
    assert contagem["guia_bairro"] == max(contagem.values())
    assert contagem["lancamentos_obra"] == min(contagem.values())


def test_sem_conclusao_pronta_no_banco_nem_no_md():
    temas = json.loads((RAIZ / "assets" / "taxonomy" / "macro_temas.json")
                       .read_text(encoding="utf-8"))
    assert len(temas) == 80
    assert all("premissa_universal" not in t for t in temas)
    for s in range(60):
        md = gerar_md(s, "2026-12-23", [])[0]
        assert "premissa_universal" not in md
        assert "Ideia por trás" not in md
        assert "Perguntas que o texto precisa responder" in md
        assert "Dados que precisam ser buscados, com fonte e data" in md


def test_md_secoes_bloqueantes_em_todos_os_clusters():
    for cluster in CLUSTERS:
        md, c = gerar_md(_seed_do_cluster(cluster), "2026-12-23", [])
        assert c["cluster_id"] == cluster
        for trecho in ["## 4A. Cluster e bloqueios",
                       "### (0) Cluster e intenção de busca",
                       "### (1) Resposta direta obrigatória",
                       "Sem este bloco preenchido, não publica",
                       "### (2) Tabela de dados obrigatória",
                       "### (3) Links internos obrigatórios",
                       "### (4) Convite de captura",
                       "### (5) Foto",
                       "identificado como",
                       "### (6) Quem assina e quem revisa",
                       "### (7) Teste Who/How/Why",
                       "Who (quem fez)", "How (como foi feito)", "Why (por que existe)"]:
            assert trecho in md, (cluster, trecho)


def test_ymyl_revisao_humana_obrigatoria():
    md, c = gerar_md(_seed_do_cluster("compra_financiamento"), "2026-12-23", [])
    assert "REVISÃO HUMANA OBRIGATÓRIA antes de publicar" in md
    assert c["tema"]["id"].startswith("CF_")
    for cluster in ("guia_bairro", "mercado_dados", "vida_cidade", "lancamentos_obra"):
        md2 = gerar_md(_seed_do_cluster(cluster), "2026-12-23", [])[0]
        assert "REVISÃO HUMANA OBRIGATÓRIA" not in md2, cluster


def test_mercado_dados_traz_bloqueio_de_dado():
    md, c = gerar_md(_seed_do_cluster("mercado_dados"), "2026-12-23", [])
    assert c["tema"]["id"].startswith("MD_")
    assert "BLOQUEIO DE DADO" in md
    assert "sem o dado da carteira/CRM" in md
    assert "STATUS: BLOQUEADO" in md


def test_guia_bairro_ancora_no_bairro():
    md, c = gerar_md(_seed_do_cluster("guia_bairro"), "2026-12-23", [])
    assert c["tema"]["id"] == "GUIA_BAIRRO"
    assert c["bairro"]["nome"] in c["tema"]["titulo"]
    assert "guia definitivo" in md.lower()


def test_satelite_no_historico_e_pulado():
    d = carregar()
    mapa = {c["id"]: c for c in d["clusters"]["clusters"]}
    satelites = mapa["compra_financiamento"]["satelites"]
    seed = _seed_do_cluster("compra_financiamento")
    _, c1 = gerar_md(seed, "2026-12-23", [])
    hist = [{"tema_id": c1["tema"]["id"], "bairro": "Qualquer"}]
    _, c2 = gerar_md(seed, "2026-12-23", hist)
    assert c2["tema"]["id"] != c1["tema"]["id"]
    # mapa completo no histórico: erro honesto, nunca tema inventado
    hist_tudo = [{"tema_id": s["id"], "bairro": "Qualquer"} for s in satelites]
    try:
        gerar_md(seed, "2026-12-23", hist_tudo)
        raise AssertionError("devia ter levantado erro honesto")
    except ValueError as e:
        assert "mapa" in str(e).lower()


def test_refresh_roteiro_e_erro_honesto():
    md, c = gerar_md(7, "2026-12-23", [], refresh=True,
                     refresh_de="Morar em Indaiatuba: o guia")
    assert c["refresh"] is True and c["titulo"] == "Morar em Indaiatuba: o guia"
    for trecho in ["REFRESH", "Escreva o que mudou (o diff)",
                   "antes → depois", "sem mudança real",
                   "publishDate", "updateDate",
                   "Verifique os links internos", "consolidar",
                   "NÃO republique", "STATUS: BLOQUEADO"]:
        assert trecho in md, trecho
    # fila vazia (arquivo nasce []) e sem --refresh-de: erro honesto
    fila = json.loads((RAIZ / "assets" / "fila-refresh.json").read_text(encoding="utf-8"))
    if not fila:
        try:
            gerar_md(7, "2026-12-23", [], refresh=True)
            raise AssertionError("devia ter levantado erro honesto da fila vazia")
        except ValueError as e:
            assert "fila-refresh" in str(e) and "--refresh-de" in str(e)


def test_escolha_manual_continua_classica():
    # qualquer escolha manual segue o caminho de hoje (vida_cidade),
    # com a trava e o aviso de escolha manual de sempre
    md, c = gerar_md(5, "2026-12-23", [], {"tema": "TEMA_79"})
    assert c["cluster_id"] == "vida_cidade" and c["tema"]["id"] == "TEMA_79"
    assert "Escolha manual:" in md
