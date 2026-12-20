"""Tela Streamlit do Gerador da Imobiliária Saber.

Não tem molde próprio: chama src.gerador.gerar_md, a mesma função do
gerar.py, e mostra/baixa exatamente a mesma string.
Rodar: streamlit run app.py
"""
from datetime import datetime
from zoneinfo import ZoneInfo
def _hoje():  # servidor do Streamlit pode estar em UTC: a noite em Indaiatuba viraria amanhã
    return datetime.now(ZoneInfo("America/Sao_Paulo")).date()
import streamlit as st
from src.gerador import carregar, contagem_honesta, gerar_md, ler_historico, registrar

st.set_page_config(page_title="Gerador da Imobiliária Saber", layout="wide")
st.title("Gerador da Imobiliária Saber")
st.caption("Sorteio em Python, com seed. A pauta daqui é a mesma que a agente gera por dentro.")

dados = carregar()
st.write(f"Temas: {len(dados['temas'])} · Pessoas: {len(dados['personas'])} · "
         f"Dores: {len(dados['dores'])} · Bairros de moradia: {len(dados['bairros'])} · "
         f"Formatos: {len(dados['formatos'])} · Tons: {len(dados['tons'])}")
st.write(f"Combinações que a trava de sentido deixa sair: {contagem_honesta(dados):,}".replace(",", "."))
st.caption("Combinação não é qualidade. O bairro sorteado é lugar para conferir, não prova.")

seed = st.number_input("Seed (mesma seed, mesma data e mesmo histórico = mesma pauta)",
                       value=int(_hoje().strftime("%Y%m%d")), step=1)
data = st.date_input("Data da pauta", value=_hoje()).isoformat()

if st.button("Sortear pauta", type="primary"):
    md, combinacao = gerar_md(int(seed), data, ler_historico())
    st.session_state["md"], st.session_state["combinacao"] = md, combinacao
    st.session_state["seed"], st.session_state["data"] = int(seed), data

if "md" in st.session_state:
    st.markdown(st.session_state["md"])
    st.download_button("Baixar esta pauta (.md)", st.session_state["md"],
                       file_name=f"pauta-{st.session_state['data']}-seed-{st.session_state['seed']}.md",
                       mime="text/markdown")
    if st.button("Registrar no histórico (não repetir tema+bairro)"):
        try:
            registrar(st.session_state["combinacao"], st.session_state["seed"], st.session_state["data"])
            st.success("Registrado no historico.json deste computador/servidor.")
        except ValueError as e:
            st.error(str(e))
    st.caption("Aviso: em hospedagem na nuvem, o historico.json pode sumir ao reiniciar. "
               "O histórico que vale é o do repositório/computador da Imobiliária Saber.")
