#!/usr/bin/env python3
"""Fotografías de bodegón para las portadas del feed (estilo editorial, sin personas).

Genera con Gemini (imagen) cada foto de feed/portadas_feed.json → assets/feed/fotos/<id>.png
Uso: python3 tools/foto_portada.py [P04]   (sin argumento: las que falten; con id: la rehace)
"""
import base64, json, sys, urllib.request
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
import os
MODELO = os.environ.get("MODELO_IMAGEN", "gemini-3.1-flash-image")
ESTILO = ("Minimalist editorial still-life photograph for a clinical psychologist's Instagram. "
          "Soft natural daylight, calm and stable symmetric composition, generous negative space. "
          "Palette strictly warm white (#FFFEFE), sand beige (#EED3BB) and light oak (#D7B18F), "
          "with at most one small deep olive green (#3F4A3A) accent. Matte textures, soft shadows, "
          "high-end interior magazine look. No people, no hands, no text, no letters, no logos, "
          "no faces, no religious or spiritual objects, nothing dramatic.")


def generar(pid, escena, salida):
    cuerpo = {"contents": [{"parts": [{"text": f"{escena}\n\n{ESTILO}"}]}],
              "generationConfig": {"responseModalities": ["IMAGE"], "imageConfig": {"aspectRatio": "4:5"}}}
    req = urllib.request.Request(
        f"https://generativelanguage.googleapis.com/v1beta/models/{MODELO}:generateContent",
        data=json.dumps(cuerpo).encode(), headers={"Content-Type": "application/json", "x-goog-api-key": "x"})
    d = json.load(urllib.request.urlopen(req, timeout=300))
    for p in d["candidates"][0]["content"]["parts"]:
        if "inlineData" in p:
            salida.write_bytes(base64.b64decode(p["inlineData"]["data"]))
            print(pid, "→", salida)
            return
    print(pid, "sin imagen:", str(d)[:300])


def main():
    datos = json.loads((RAIZ / "feed/portadas_feed.json").read_text())
    filtro = sys.argv[1] if len(sys.argv) > 1 else None
    for p in datos["portadas"]:
        if "foto" not in p or (filtro and not p["id"].startswith(filtro)):
            continue
        salida = RAIZ / p["foto"]["archivo"]
        if salida.exists() and not filtro:
            continue
        generar(p["id"], p["foto"]["escena"], salida)


if __name__ == "__main__":
    main()
