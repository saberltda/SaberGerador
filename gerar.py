#!/usr/bin/env python3
"""Uso interno da agente. Mesma saída do Streamlit (src/gerador.py).

  python3 gerar.py --saida saidas/pauta.md
  python3 gerar.py --seed 202612200912123 --data 2026-12-20 --saida saidas/pauta.md --registrar

Sem --seed, a seed é a de agora: data + hora + milissegundo de
Indaiatuba, AAAAMMDDHHMMmmm (Diego, 2026-12-20). Cada execução, uma
nova. --seed só para repetir de propósito uma pauta conhecida.
Sem --registrar, só mostra/grava a pauta e não mexe no histórico.

Redesign 2026-12-23: sem flags novas, o cluster é sorteado primeiro
(ver src/gerador.py). Modo refresh (atualizar texto já publicado):

  python3 gerar.py --refresh --refresh-de "Título exato do texto"
  python3 gerar.py --refresh   (sorteia da fila assets/fila-refresh.json;
                                fila vazia e sem --refresh-de = erro honesto)
"""
import argparse, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from src.gerador import agora_indaiatuba, gerar_md, ler_historico, registrar, seed_agora

# Um instante só para seed e data: perto da meia-noite os dois não
# podem cair em dias diferentes.
AGORA = agora_indaiatuba()

p = argparse.ArgumentParser()
p.add_argument("--seed", help="número ou texto, só para repetir uma pauta; "
               "sem isto, seed de agora AAAAMMDDHHMMmmm. Fica registrada no MD")
p.add_argument("--data", default=AGORA.date().isoformat())
p.add_argument("--saida", help="arquivo .md; sem isto, imprime na tela")
for eixo, ajuda in [("tema","id, ex. TEMA_79"),("persona","id, ex. PER_N01"),
        ("dor","id, ex. DOR_55"),("bairro","nome exato do bairro"),
        ("formato","id do formato"),("tom","id do tom")]:
    p.add_argument(f"--{eixo}", help=f"escolha manual ({ajuda}); sem isto, sorteia. "
                   "Conflito com a trava para com aviso, nunca forca")
p.add_argument("--registrar", action="store_true", help="grava tema+bairro no historico.json")
p.add_argument("--refresh", action="store_true",
               help="modo refresh: roteiro de atualização de texto já publicado, "
                    "sem sortear pauta nova (redesign 2026-12-23)")
p.add_argument("--refresh-de", metavar="TÍTULO",
               help="título exato do texto a atualizar; sem isto, o refresh "
                    "sorteia da fila assets/fila-refresh.json")
a = p.parse_args()
seed = seed_agora(AGORA) if a.seed is None else (
    int(a.seed) if a.seed.lstrip("-").isdigit() else a.seed)
escolhas = {e: getattr(a, e) for e in ("tema","persona","dor","bairro","formato","tom") if getattr(a, e)}
try:
    md, combinacao = gerar_md(seed, a.data, ler_historico(), escolhas,
                              refresh=a.refresh, refresh_de=a.refresh_de)
except ValueError as erro:
    sys.exit(f"⚠️ {erro}")
if a.saida:
    destino = Path(a.saida); destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(md, encoding="utf-8"); print(f"Gravado: {destino} · seed {seed}")
else:
    print(md)
if a.registrar:
    if combinacao.get("refresh"):
        print("Refresh não entra no histórico de pautas novas; nada registrado.")
    else:
        print("Histórico:", registrar(combinacao, seed, a.data))
