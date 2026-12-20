#!/usr/bin/env python3
"""Uso interno da agente. Mesma saída do Streamlit (src/gerador.py).

  python3 gerar.py --saida saidas/pauta.md
  python3 gerar.py --seed 202612200912123 --data 2026-12-20 --saida saidas/pauta.md --registrar

Sem --seed, a seed é a de agora: data + hora + milissegundo de
Indaiatuba, AAAAMMDDHHMMmmm (Diego, 2026-12-20). Cada execução, uma
nova. --seed só para repetir de propósito uma pauta conhecida.
Sem --registrar, só mostra/grava a pauta e não mexe no histórico.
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
a = p.parse_args()
seed = seed_agora(AGORA) if a.seed is None else (
    int(a.seed) if a.seed.lstrip("-").isdigit() else a.seed)
escolhas = {e: getattr(a, e) for e in ("tema","persona","dor","bairro","formato","tom") if getattr(a, e)}
try:
    md, combinacao = gerar_md(seed, a.data, ler_historico(), escolhas)
except ValueError as erro:
    sys.exit(f"⚠️ {erro}")
if a.saida:
    destino = Path(a.saida); destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(md, encoding="utf-8"); print(f"Gravado: {destino} · seed {seed}")
else:
    print(md)
if a.registrar:
    print("Histórico:", registrar(combinacao, seed, a.data))
