"""Tela Streamlit do Gerador da Imobiliária Saber.

A apresentação recupera a cara original do Gerador Saber V2 (título
forte, linha de métricas, botão grande, ajustes recolhidos, etiquetas
dos parâmetros, pauta ao lado da exportação e histórico), pedida de
volta por Diego em 2026-12-20 — com os números de verdade e o núcleo
novo por baixo.

Não tem molde próprio: chama src.gerador.gerar_md, a mesma função do
gerar.py, e mostra/baixa exatamente a mesma string. Nenhuma pauta é
montada nesta tela.

Rodar: streamlit run app.py
"""
import html
import time

import streamlit as st

from src.gerador import (agora_indaiatuba, carregar, contagem_honesta,
                         gerar_md, ler_historico, registrar, seed_agora)


def _hoje():
    # O servidor do Streamlit pode estar em UTC: à noite em Indaiatuba
    # a data de lá já seria amanhã.
    return agora_indaiatuba().date()


def _numero(n):
    return f"{n:,}".replace(",", ".")


# Configuração da página (a mesma do original)
st.set_page_config(
    page_title="Gerador da Imobiliária Saber | Blog de Indaiatuba",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="collapsed",
)


@st.cache_data
def _dados_e_contagem():
    dados = carregar()
    return dados, contagem_honesta(dados)


dados, combinacoes = _dados_e_contagem()

# Estado da sessão
st.session_state.setdefault("md", "")
st.session_state.setdefault("combinacao", None)
st.session_state.setdefault("geradas", 0)
st.session_state.setdefault("sessao", [])


def _gerar(seed, data, escolhas=None):
    """Único caminho de geração da tela: o núcleo, sem molde segundo.
    Conflito da trava vira aviso na tela e a pauta anterior fica."""
    try:
        md, combinacao = gerar_md(int(seed), data, ler_historico(), escolhas)
    except ValueError as erro:
        st.session_state["erro_escolha"] = str(erro); return
    st.session_state.pop("erro_escolha", None)
    st.session_state.update(md=md, combinacao=combinacao,
                            seed=int(seed), data=data)
    st.session_state["geradas"] += 1
    st.session_state["sessao"].insert(0, {
        "seed": int(seed), "data": data,
        "tema": combinacao["tema"]["titulo"],
        "bairro": combinacao["bairro"]["nome"],
        "formato": combinacao["formato"]["nome"],
    })


def _seed_nova():
    """Seed de agora, AAAAMMDDHHMMmmm (Diego, 2026-12-20), uma por
    clique. O formato não tem segundos: dois cliques no mesmo minuto
    e no mesmo milissegundo dariam o mesmo número, então espera o
    relógio andar até a seed ser diferente da pauta que está na tela."""
    while True:
        agora = agora_indaiatuba()
        seed = seed_agora(agora)
        if seed != st.session_state.get("seed"):
            return seed, agora.date().isoformat()
        time.sleep(0.002)


def _gerar_nova():
    seed, data = _seed_nova()
    _gerar(seed, data)


AUTOMATICO = "[Aleatório / Automático]"

def _gerar_escolhida():
    escolhas = {}
    for eixo in ("tema", "persona", "dor", "bairro", "formato", "tom"):
        valor = st.session_state.get(f"manual_{eixo}")
        if valor and valor != AUTOMATICO:
            escolhas[eixo] = valor
    # 0 (o padrão) = seed de agora, nova a cada clique. Número
    # digitado só para repetir de propósito uma pauta conhecida.
    seed = st.session_state.get("seed_escolhida") or _seed_nova()[0]
    _gerar(seed, st.session_state["data_escolhida"].isoformat(), escolhas)


# Como no original, a tela já abre com uma pauta. Gerar antes das
# métricas, e botão por on_click, para o contador nunca ficar um
# clique atrasado (defeito que o original também tinha).
if not st.session_state["md"]:
    _gerar_nova()

# Estilos: os do original, com acabamento (barra de cor, cartões de
# métrica, etiquetas que respiram e botão grande de verdade).
st.markdown("""
<style>
    .block-container { padding-top: 2.2rem; max-width: 1400px; }
    .main-title {
        font-size: 2.3rem; font-weight: 800; letter-spacing: -0.6px;
        line-height: 1.1; margin-bottom: 0.25rem;
    }
    .main-title .marca { color: #4F46E5; }
    .sub-title { font-size: 1.02rem; opacity: .68; margin-bottom: .35rem; }
    .regua {
        height: 4px; width: 92px; border-radius: 99px; margin: .55rem 0 1.3rem;
        background: linear-gradient(90deg, #4F46E5, #06B6D4);
    }
    div[data-testid="stMetric"] {
        border: 1px solid rgba(100,116,139,.28); border-radius: 12px;
        padding: .85rem 1rem .7rem; background: rgba(248,250,252,.55);
    }
    div[data-testid="stMetricValue"] { font-weight: 800; letter-spacing: -.4px; }
    .badge {
        display: inline-block; padding: .38rem .78rem; margin: .18rem .22rem .18rem 0;
        font-size: .84rem; font-weight: 600; border-radius: 99px;
        background-color: #F8FAFC; color: #334155; border: 1px solid #CBD5E1;
    }
    .badge-highlight {
        background-color: #EEF2FF; color: #4338CA; border: 1px solid #C7D2FE;
    }
    .badge-lugar {
        background-color: #ECFEFF; color: #155E75; border: 1px solid #A5F3FC;
    }
    .banco { font-size: .9rem; opacity: .72; margin: .45rem 0 .2rem; }
    div[data-testid="stButton"] button[kind="primary"] {
        font-weight: 800; letter-spacing: .2px; padding: .72rem 1rem;
        border-radius: 10px;
    }
    textarea { font-size: .9rem !important; line-height: 1.5 !important; }
</style>
""", unsafe_allow_html=True)

# Cabeçalho
st.markdown('<div class="main-title">⚡ Gerador da '
            '<span class="marca">Imobiliária Saber</span></div>',
            unsafe_allow_html=True)
st.markdown('<div class="sub-title">Pautas do blog de Indaiatuba sorteadas '
            'em Python, com trava de sentido — arquivo Markdown (.md) pronto '
            'para entregar a uma inteligência artificial</div>',
            unsafe_allow_html=True)
st.markdown('<div class="regua"></div>', unsafe_allow_html=True)

# Linha de métricas — número de verdade, sem bilhão inventado
duvidas = sum(1 for t in dados["temas"] if t.get("titulo_busca"))
col_m1, col_m2, col_m3, col_m4 = st.columns([1.35, 1, 1, 1])
with col_m1:
    st.metric(
        "Combinações que a trava permite",
        f"{combinacoes / 1_000_000:.2f} milhões".replace(".", ","),
        help=f"Total exato: {_numero(combinacoes)}. É a soma do que a trava "
             "de sentido realmente deixa sair, tema por tema — não o "
             "produto solto de todos os eixos. Combinação não é qualidade.",
    )
with col_m2:
    st.metric("Temas", len(dados["temas"]),
              help=f"{duvidas} de dúvida real de quem compra, com título do "
                   "jeito que a pessoa procura no Google. O resto é o banco "
                   "original de estilo de vida.")
with col_m3:
    st.metric("Bairros de moradia", len(dados["bairros"]),
              help="Área industrial e empresarial fica fora do sorteio. "
                   "Tema de condomínio fechado só sorteia condomínio fechado.")
with col_m4:
    st.metric("Pautas geradas na sessão", st.session_state["geradas"])

st.markdown(
    f'<div class="banco">Banco completo: <b>{len(dados["temas"])}</b> temas · '
    f'<b>{len(dados["personas"])}</b> pessoas · <b>{len(dados["dores"])}</b> dores · '
    f'<b>{len(dados["bairros"])}</b> bairros de moradia · '
    f'<b>{len(dados["formatos"])}</b> formatos de blog · '
    f'<b>{len(dados["tons"])}</b> tons de voz &nbsp;—&nbsp; '
    'datas reais, cartão do meio, lista viva de imóveis e captura no fim já '
    'vão dentro da pauta.</div>', unsafe_allow_html=True)

st.divider()

# Ação principal, como no original: um botão grande resolve
col_btn, col_aviso = st.columns([1.2, 2.8])
with col_btn:
    st.button("⚡ GERAR NOVA PAUTA (.MD)", type="primary",
              use_container_width=True, on_click=_gerar_nova)
with col_aviso:
    st.caption("🚀 Cada clique, uma seed nova: data + hora + milissegundo de "
               "Indaiatuba. A pauta daqui é letra por letra a mesma que a "
               "agente gera por dentro. O bairro sorteado é lugar para conferir na "
               "pesquisa, não prova de que ele tem o que o tema promete.")

# Ajustes recolhidos, como no original: escolha manual de cada eixo
# (Diego, 2026-12-20), com a trava mandando igual. Menu em automático
# sorteia; escolha que não combina vira aviso, nunca combinação forçada.
with st.expander("🛠️ Ajustes finos — escolher na mão (opcional)"):
    st.caption("Deixe no automático o que você quer sorteado. A trava de "
               "sentido continua mandando: se uma escolha não combinar com "
               "o tema, a tela avisa o conflito e não gera pauta forçada. "
               "O botão grande acima continua sendo sorteio total.")
    def _menu(coluna, eixo, rotulo, itens, chave, texto):
        with coluna:
            opcoes = [AUTOMATICO] + [i[chave] for i in itens]
            nomes = {i[chave]: texto(i) for i in itens}
            st.selectbox(rotulo, opcoes, key=f"manual_{eixo}",
                         format_func=lambda v: nomes.get(v, v))
    c1, c2 = st.columns(2)
    _menu(c1, "tema", "📌 Tema", dados["temas"], "id", lambda i: i["titulo"])
    _menu(c2, "persona", "👤 Pessoa", dados["personas"], "id", lambda i: i["nome"])
    c1, c2 = st.columns(2)
    _menu(c1, "dor", "⚠️ Dor", dados["dores"], "id", lambda i: i["resumo"])
    _menu(c2, "bairro", "🏡 Bairro", dados["bairros"], "nome",
          lambda i: f"{i['nome']} · {i.get('zona', '')}")
    c1, c2 = st.columns(2)
    _menu(c1, "formato", "📰 Formato", dados["formatos"], "id", lambda i: i["nome"])
    _menu(c2, "tom", "🎙️ Tom", dados["tons"], "id", lambda i: i["nome"])
    col_a1, col_a2, col_a3 = st.columns([1.2, 1, 1.2])
    with col_a1:
        st.number_input(
            "Seed (0 = nova a cada clique)", value=0, step=1, min_value=0,
            key="seed_escolhida",
            help="Deixe 0: cada clique usa data + hora + milissegundo de "
                 "Indaiatuba, AAAAMMDDHHMMmmm — 20/12/2026 às 09:12 e 123 "
                 "milissegundos vira 202612200912123. A seed usada aparece "
                 "nas etiquetas da pauta. Digite uma seed só para repetir "
                 "de propósito: mesma seed, mesma data, mesmo histórico e "
                 "mesmas escolhas dão sempre a mesma pauta.")
    with col_a2:
        st.date_input(
            "Data da pauta", value=_hoje(), key="data_escolhida",
            help="No fuso de Indaiatuba. A data de publicação do texto é o "
                 "dia real em que ele for ao ar; a pauta diz isso.")
    with col_a3:
        st.write("")
        st.button("⚡ Gerar com minhas escolhas", type="primary",
                  use_container_width=True, on_click=_gerar_escolhida)
    if st.session_state.get("erro_escolha"):
        st.error("⚠️ " + st.session_state["erro_escolha"])

comb = st.session_state["combinacao"]
md = st.session_state["md"]

# Parâmetros ativos em etiquetas, como no original
if comb:
    st.markdown("##### 🎯 Parâmetros ativos da pauta")
    e = html.escape
    st.markdown(f"""
    <div>
        <span class="badge badge-highlight">📌 Tema: {e(comb['tema']['titulo'])}</span>
        <span class="badge badge-highlight">👤 Pessoa: {e(comb['persona']['nome'])}</span>
        <span class="badge">⚠️ Dor: {e(comb['dor']['resumo'])}</span>
        <span class="badge badge-lugar">🏡 {e(comb['bairro']['nome'])} · {e(comb['bairro'].get('zona', ''))}</span>
        <span class="badge">📰 Formato: {e(comb['formato']['nome'])}</span>
        <span class="badge">🎙️ Tom: {e(comb['tom']['nome'])}</span>
        <span class="badge">🎲 Seed {st.session_state['seed']} · {st.session_state['data']}</span>
    </div>
    """, unsafe_allow_html=True)
    st.write("")

# Pauta ao lado da exportação, como no original
col_pauta, col_acoes = st.columns([4, 1.1])

with col_pauta:
    st.markdown("#### 📄 Pauta mestre para criação do texto do blog (.md)")
    aba_copiar, aba_ler = st.tabs(["📋 Pronta para copiar", "👁️ Ler formatada"])
    with aba_copiar:
        st.text_area("Pauta mestre", value=md, height=520,
                     label_visibility="collapsed",
                     key=f"pauta-{st.session_state['seed']}-{st.session_state['geradas']}")
    with aba_ler:
        st.markdown(md)

with col_acoes:
    st.markdown("#### 🚀 Exportação")
    nome = f"pauta-{st.session_state['data']}-seed-{st.session_state['seed']}"
    st.download_button("📥 Baixar pauta (.md)", md, file_name=f"{nome}.md",
                       mime="text/markdown", use_container_width=True)
    st.download_button("📄 Baixar pauta (.txt)", md, file_name=f"{nome}.txt",
                       mime="text/plain", use_container_width=True)

    st.divider()
    if st.button("✅ Registrar no histórico", use_container_width=True,
                 help="Tema + bairro registrados nunca sorteiam de novo."):
        try:
            registrar(comb, st.session_state["seed"], st.session_state["data"])
            st.success("Registrado. Este tema neste bairro não volta.")
        except ValueError as erro:
            st.error(str(erro))
    st.caption("Em hospedagem na nuvem, o histórico daqui pode sumir ao "
               "reiniciar. O que vale é o do repositório.")

    st.info("💡 **Como usar:** cole a pauta inteira na inteligência "
            "artificial de sua preferência. Ela já leva as regras de hoje — "
            "ficha com faixa de preço, termos do mercado, datas reais, cartão do "
            "meio, lista viva e captura no fim. Antes de publicar, confira "
            "as fontes e olhe a página gerada.")

# Histórico, como no original — o registrado e o desta sessão
st.divider()
with st.expander("📜 Histórico"):
    registrados = ler_historico()
    st.markdown(f"**Registrados, que não se repetem: {len(registrados)}**")
    for item in reversed(registrados[-20:]):
        st.markdown(f"- **{item.get('data', '')}** · seed {item.get('seed', '')} — "
                    f"*{item.get('tema', '')}* · {item.get('bairro', '')} · "
                    f"{item.get('formato', '')}")
    if not registrados:
        st.write("Nenhuma pauta registrada ainda.")
    if st.session_state["sessao"]:
        st.markdown("**Geradas nesta sessão** (só viram histórico se registrar)")
        for item in st.session_state["sessao"][:20]:
            st.markdown(f"- seed **{item['seed']}** · {item['data']} — "
                        f"*{item['tema']}* · {item['bairro']} · {item['formato']}")
