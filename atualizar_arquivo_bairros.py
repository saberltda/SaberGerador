"""Arquivo de bairros de Indaiatuba (Diego, 2026-12-20).

Um registro por bairro, só fato com fonte. Campo sem documento fica
vazio e entra em `nao_confirmado` — nunca chute, nunca escola "perto"
como se fosse do bairro, nunca CEP único inventado.

Este script (uso interno) relê o catálogo do CRM, acrescenta bairro
novo do catálogo como pendente e atualiza quantos imóveis ativos há
hoje em cada um, SEM apagar pesquisa já feita. Sem CRM (Streamlit),
não faz nada: a tela só lê `assets/bairros-arquivo.json`.

Mapa oficial: a Prefeitura publica os mapas dos loteamentos em
https://www.indaiatuba.sp.gov.br/engenharia/mapas/loteamentos/
com o aviso de que são meramente informativos e prevalece o Cartório
de Registro de Imóveis (conferido em 2026-12-20). `nome_oficial_prefeitura`
só entra quando o nome está naquela lista; parecido não é igual.

Pela regra 10 (Diego, 2026-12-22), registro novo nasce com o mapa
completo da cidade em `mapa_oficial_url`, marcado com
`mapa_tipo: "cidade"` — bairro sem mapa próprio usa o mapa da cidade
inteira, sempre distinguível do mapa do bairro. A pesquisa troca o
campo pelo PDF direto `/download/<número>/` daquele loteamento,
conferido, e marca `mapa_tipo: "bairro"`. A página de mapas nunca é
valor do campo.
"""
import json
import sqlite3
from pathlib import Path

BASE = Path(__file__).resolve().parent
ARQUIVO = BASE / "assets" / "bairros-arquivo.json"
CRM = BASE.parent / "saber-crm" / "saber.db"
MAPAS = "https://www.indaiatuba.sp.gov.br/engenharia/mapas/loteamentos/"
# Mapa completo da cidade (malha urbana, uso do solo), PDF direto.
# Decisão de Diego, 2026-12-22: bairro sem mapa próprio usa este link,
# gravado com mapa_tipo "cidade".
MAPA_CIDADE = "https://www.indaiatuba.sp.gov.br/download/52649/"
AVISO_MAPA = ("Mapas meramente informativos; prevalecem as informações "
              "do Cartório de Registro de Imóveis (aviso da Prefeitura).")

# Nome no catálogo -> nome EXATO na lista de loteamentos da Prefeitura
# (lida em 2026-12-20). Ausente aqui = não achado naquela lista naquele
# dia; não quer dizer que o bairro não exista.
PREFEITURA = {
    "Parque Barnabé": "Parque Barnabé",
    "Park Gran Reserve": "Loteamento Park Gran Reserve",
    "Loteamento Park Gran Reserve": "Loteamento Park Gran Reserve",
    "Jardim Bom Sucesso": "Jardim Bom Sucesso",
    "Jardim das Araras": "Jardim das Araras",
    "Jardim Park Meraki": "Jardim Park Meraki",
    "Parque Villa dos Pinheiros": "Parque Villa dos Pinheiros",
    "Parque Vila dos Pinheiros": "Parque Villa dos Pinheiros",
    "Jardim Residencial Dona Maria Candida": "Jardim Residencial Dona Maria Candida",
    "Jardim Residencial Dona Maria José": "Jardim Residencial Dona Maria José",
    "Jardim Residencial Nova Veneza": "Jardim Residencial Nova Veneza",
    "Vila Homero": "Vila Homero",
    "Jardim Barcelona": "Jardim Barcelona",
    "Jardim Bréscia": "Jardim Brescia",
    "Jardim Regina": "Jardim Regina",
    "Jardim Residencial Veneza": "Jardim Residencial Veneza",
    "Jardins do Império": "Jardins do Império",
    "Parque Boa Esperança": "Parque Boa Esperança",
    "Parque Residencial Indaiá": "Parque Residencial Indaia",
    "Parque da Grama": "Parque da Grama",
    "Quinta do Lago": "Loteamento Quinta do Lago",
    "Residencial Evidências": "Residencial Evidências",
    "Residencial Milano": "Jardim Residencial Milano",
    "Vila Almeida": "Vila Almeida",
    "Vila Sfeir": "Vila Sfeir",
    "Aqui Se Vive": "Loteamento Aquisevive",
    "Carlos Aldrovandi": "Núcleo Res Prof Dr Carlos Aldrovandi",
    "Chácara Alvorada": "Chacaras Alvorada",
    "Chácaras Alvorada": "Chacaras Alvorada",
    "Chácara Belvedere": "Chácaras Belvedere",
    "Jardim América": "Jardim América",
    "Jardim Bela Vista": "Jardim Bela Vista",
    "Jardim Brasil": "Jardim Brasil",
    "Jardim Casablanca": "Jardim CasaBlanca",
    "Jardim Esplanada II": "Jardim Esplanada II",
    "Jardim Hubert": "Jardim Hubert",
    "Jardim Itamaracá": "Jardim Itamaracá",
    "Jardim Laguna": "Jardim Laguna",
    "Jardim Montreal Residence": "Jardim Montreal Residence",
    "Montreal Residence": "Jardim Montreal Residence",
    "Jardim Park Real": "Jardim Park Real",
    "Jardim Park Vista Real": "Jardim Park Vista Real",
    "Jardim Pedroso": "Jardim Pedroso",
    "Jardim Piemonte": "Jardim Piemonte",
    "Jardim Residencial Alpnach": "Jardim Residencial Alpnach",
    "Jardim Residencial Di Itália": "Jardim Residencial di Itália",
    "Jardim Residencial Helvétia Park I": "Jardim Residencial Helvetia Park I",
    "Jardim Residencial Helvétia Park II": "Jardim Residencial Helvetia Park II",
    "Jardim Residencial Ravello": "Jardim Residencial Ravello",
    "Jardim Residencial Viena": "Jardim Residencial Viena",
    "Jardim Santhiago": "Jardim Santhiago",
    "Jardim Turim": "Jardim Turim",
    "Jardim Umuarama": "Jardim Umuarama",
    "Jardim Villa Sapezal": "Villa Sapezal",
    "Jardim Vista Verde": "Jardim Vista Verde",
    "Jardim dos Colibris": "Jardim dos Colibris",
    "Jardim dos Tucanos": "Jardim dos Tucanos",
    "Lagos de Shanadu": "Loteamento Lagos do Shanadú",
    "Lauro Bueno de Camargo": "Jardim Lauro Bueno de Camargo",
    "London Park": "Jardim Residencial London Park",
    "Residencial London Park": "Jardim Residencial London Park",
    "Parque Campo Bonito": "Parque Campo Bonito",
    "Reserva Petrus": "Reserva Petrus",
    "Residencial Reserva da Colina": "Loteamento Reserva da Colina",
    "Terras de Itaici": "Loteamento Terras de Itaici",
    "Vale do Sol": "Loteamento Vale do Sol",
    "Vila Brizzola": "Vila Brizzola",
    "Vila Costa e Silva": "Vila Pres.Costa e Silva",
    "Vila Todos os Santos": "Vila Todos os Santos",
    "Loteamento Residencial Monte Verde": "Loteamento Residencial Monte Verde",
}

# Grafia antiga no catálogo -> nome oficial já decidido por Diego.
# Sem isto, o script criaria um registro novo para a grafia velha.
ALIAS_CATALOGO = {
    "Jardim Santiago": "Jardim Santhiago",
    "Chácara Alvorada": "Chacaras Alvorada",
    "Chácaras Alvorada": "Chacaras Alvorada",
}

# Parecido na lista da Prefeitura, mas NÃO provado que é o mesmo lugar.
DUVIDA = {
    "Vila Alpes Suíços": "A Prefeitura lista 'Jardim Alpes Suiços'; conferir se é o mesmo.",
    "Jardim Santa Cruz": "A Prefeitura lista 'Vila Santa Cruz'; conferir se é o mesmo.",
    "Vila Maria Helena": "A Prefeitura lista 'Vila Maria Elena'; conferir grafia.",
    "Jardim Veneza": "Não confundir com Jardim Residencial Veneza nem Nova Veneza.",
    "Jardim Morada do Sol": "Não confundir com Jardim do Sol nem Jardim Portal do Sol.",
}

CAMPOS = ["tipo", "decreto_aprovacao", "ano", "ceps", "escolas_no_bairro",
          "saude_no_bairro", "fatos_oficiais"]


def novo(bairro, ativos=0, codigos=None):
    return {
        "bairro": bairro,
        "apelidos": [],
        "nome_oficial_prefeitura": PREFEITURA.get(bairro),
        "mapa_oficial_url": MAPA_CIDADE,
        "mapa_tipo": "cidade",
        "mapa_aviso": AVISO_MAPA,
        "duvida_nome": DUVIDA.get(bairro),
        "tipo": None, "tipo_fonte": None,
        "decreto_aprovacao": None, "ano": None,
        "ceps": [], "escolas_no_bairro": [], "saude_no_bairro": [],
        "fatos_oficiais": [], "fontes": [],
        "nao_confirmado": list(CAMPOS),
        "estado": "pendente",
        "imoveis_ativos": ativos, "codigos_ativos": codigos or [],
        "conferido_em": None,
    }


def carregar():
    if ARQUIVO.exists():
        return json.loads(ARQUIVO.read_text(encoding="utf-8"))
    return {"mapa_oficial_url": MAPAS, "mapa_aviso": AVISO_MAPA,
            "lista_prefeitura_conferida_em": "2026-12-20", "bairros": []}


def atualizar():
    dados = carregar()
    por_nome = {b["bairro"]: b for b in dados["bairros"]}
    if CRM.exists():
        c = sqlite3.connect(f"file:{CRM}?mode=ro", uri=True)
        catalogo = {}
        for bairro, codigo in c.execute(
                "select bairro,codigo from imoveis where status='ativo' and bairro is not null"):
            nome = bairro.strip()
            nome = ALIAS_CATALOGO.get(nome, nome)
            catalogo.setdefault(nome, []).append(codigo)
        for bairro, codigos in catalogo.items():
            if bairro not in por_nome:
                por_nome[bairro] = novo(bairro)
                dados["bairros"].append(por_nome[bairro])
            por_nome[bairro]["imoveis_ativos"] = len(codigos)
            por_nome[bairro]["codigos_ativos"] = sorted(codigos)
        for bairro, b in por_nome.items():
            if bairro not in catalogo:
                b["imoveis_ativos"], b["codigos_ativos"] = 0, []
    # Fila: quem tem mais imóvel nosso primeiro; empate, ordem do nome.
    dados["bairros"].sort(key=lambda b: (-b["imoveis_ativos"], b["bairro"]))
    ARQUIVO.write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n",
                       encoding="utf-8")
    pendentes = [b for b in dados["bairros"] if b["estado"] != "conferido"]
    print(f"{len(dados['bairros'])} bairros, {len(pendentes)} por conferir, "
          f"{sum(bool(b['nome_oficial_prefeitura']) for b in dados['bairros'])} "
          "com nome na lista da Prefeitura")
    return dados


if __name__ == "__main__":
    atualizar()
