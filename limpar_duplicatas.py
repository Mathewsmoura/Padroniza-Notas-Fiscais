"""
Limpa duplicatas '_(N).pdf' que sejam identicas ao arquivo original.
Roda manualmente quando quiser limpar a pasta Notas Fiscais.

Uso: python limpar_duplicatas.py
"""

import hashlib
import re
from pathlib import Path

PASTA = Path.home() / "Documents" / "Notas Fiscais"


def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(8192), b""):
            h.update(c)
    return h.hexdigest()


def main():
    duplicatas = []
    for arq in PASTA.glob("*_(*).pdf"):
        base = re.sub(r"_\(\d+\)\.pdf$", ".pdf", arq.name)
        original = PASTA / base
        if original.exists() and arq.stat().st_size == original.stat().st_size:
            if md5(arq) == md5(original):
                duplicatas.append(arq)
                print(f"DUPLICATA: {arq.name}  ==  {original.name}")

    if not duplicatas:
        print("Nenhuma duplicata identica encontrada.")
        return

    print(f"\nTotal: {len(duplicatas)} duplicata(s) encontrada(s).")
    resp = input("Deletar todas? [s/N]: ").strip().lower()
    if resp == "s":
        for d in duplicatas:
            try:
                d.unlink()
                print(f"  deletado: {d.name}")
            except Exception as e:
                print(f"  ERRO ao deletar {d.name}: {e}")
    else:
        print("Cancelado.")


if __name__ == "__main__":
    main()
