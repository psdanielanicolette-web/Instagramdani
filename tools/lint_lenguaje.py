#!/usr/bin/env python3
"""Lint de lenguaje de Teo.

Marca expresiones que suelen traicionar el modelo fenomenológico
(wellness, TCC, coaching, psicología positiva, promesas de eliminar síntomas).
NO decide nada: solo alerta. Teo evalúa cada alerta en contexto.

Uso:  python3 tools/lint_lenguaje.py <archivo> [<archivo> ...]
Para agregar términos: edita tools/terminos_alerta.txt
"""
import re
import sys
import unicodedata
from pathlib import Path

TERMINOS = Path(__file__).with_name("terminos_alerta.txt")


def normalizar(texto: str) -> str:
    texto = unicodedata.normalize("NFD", texto.lower())
    return "".join(c for c in texto if unicodedata.category(c) != "Mn")


def cargar_reglas():
    reglas, categoria = [], "general"
    for linea in TERMINOS.read_text(encoding="utf-8").splitlines():
        linea = linea.strip()
        if not linea or linea.startswith("#"):
            continue
        if linea.startswith("[") and linea.endswith("]"):
            categoria = linea[1:-1]
            continue
        patron, _, motivo = linea.partition(" | ")
        reglas.append((categoria, re.compile(normalizar(patron.strip())), motivo.strip()))
    return reglas


def revisar(ruta: Path, reglas):
    alertas = []
    for n, linea in enumerate(ruta.read_text(encoding="utf-8").splitlines(), 1):
        norm = normalizar(linea)
        for categoria, patron, motivo in reglas:
            if patron.search(norm):
                alertas.append((n, categoria, motivo, linea.strip()))
    return alertas


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    reglas = cargar_reglas()
    total = 0
    for arg in sys.argv[1:]:
        ruta = Path(arg)
        alertas = revisar(ruta, reglas)
        total += len(alertas)
        print(f"== {ruta} · {len(alertas)} alerta(s)")
        for n, categoria, motivo, linea in alertas:
            print(f"  L{n} [{categoria}] {motivo}\n      » {linea[:140]}")
    if total == 0:
        print("Sin alertas de lenguaje. (Eso no significa que la pieza esté validada.)")


if __name__ == "__main__":
    main()
