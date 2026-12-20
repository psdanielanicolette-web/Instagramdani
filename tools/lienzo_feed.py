#!/usr/bin/env python3
"""Lienzo de portadas del feed (Mes 1), como se ve en la grilla del perfil de Instagram.

Feed en ajedrez (decisión de Daniela, 20-12): impares en blanco, pares en un tono suave.
Cada pieza se recorta a 3:4 (el recorte de la grilla). Orden de la grilla: lo más nuevo
arriba a la izquierda (P12 P11 P10 / P9 P8 P7 / P6 P5 P4 / P3 P2 P1).

Uso: python3 tools/lienzo_feed.py
Salida: salida/lienzo/lienzo_feed_mes1.png (3240×5760, una celda de 1080×1440 por pieza)
        salida/lienzo/lienzo_feed_mes1_vista.jpg (vista liviana con separación tipo Instagram)
"""
from pathlib import Path
from PIL import Image

RAIZ = Path(__file__).resolve().parent.parent
S = RAIZ / "salida"
PIEZAS = {  # número de la publicación → portada que va a la grilla
    1: S / "P01-reel1-ansiedad/portada_grilla_3x4.png",
    2: S / "P02-carrusel-ansiedad/hilo/lamina_01.png",
    3: S / "P03-puente-ansiedad/portada_bn.png",
    4: S / "P04-reel2-burnout/portada_grilla_bn_3x4.png",
    5: S / "P05-carrusel-burnout/hilo/lamina_01.png",
    6: S / "P06-puente-burnout/portada_bn.png",
    7: S / "P07-reel3-soledad/portada_grilla_bn_3x4.png",
    8: S / "P08-carrusel-soledad/hilo/lamina_01.png",
    9: S / "P09-puente-soledad/portada_bn.png",
    10: S / "P10-reel4-identidad/portada_grilla_bn_3x4.png",
    11: S / "P11-carrusel-identidad/hilo/lamina_01.png",
    12: S / "P12-puente-identidad/portada_bn.png",
}
CW, CH = 1080, 1440


def a_3x4(im):
    w, h = im.size
    if abs(w / h - 3 / 4) > 0.01:  # 4:5 → recorte central a 3:4 (como la grilla)
        nw = round(h * 3 / 4)
        x = (w - nw) // 2
        im = im.crop((x, 0, x + nw, h))
    return im.resize((CW, CH), Image.LANCZOS)


def main():
    orden = [12, 11, 10, 9, 8, 7, 6, 5, 4, 3, 2, 1]
    lienzo = Image.new("RGB", (3 * CW, 4 * CH), "white")
    g = 12
    vista = Image.new("RGB", (3 * 540 + 2 * g, 4 * 720 + 3 * g), "#FFFFFF")
    for i, n in enumerate(orden):
        f, c = divmod(i, 3)
        im = a_3x4(Image.open(PIEZAS[n]).convert("RGB"))
        lienzo.paste(im, (c * CW, f * CH))
        vista.paste(im.resize((540, 720), Image.LANCZOS), (c * (540 + g), f * (720 + g)))
    out = S / "lienzo"
    out.mkdir(exist_ok=True)
    lienzo.save(out / "lienzo_feed_mes1.png")
    vista.save(out / "lienzo_feed_mes1_vista.jpg", quality=90)
    print(out / "lienzo_feed_mes1.png")


if __name__ == "__main__":
    main()
