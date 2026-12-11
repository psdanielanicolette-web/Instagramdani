#!/usr/bin/env python3
"""Crea el parche de "ojos cerrados" de cada imagen de Dani, para el parpadeo.

Uso:
  python3 tools/ojos_cerrados.py reels/r3-soledad/recorte.json assets/dani/r3 video/public/dani

Lee en recorte.json, por imagen, "ojos": [[cx, cy, ancho, alto], ...] (píxeles de la
imagen de Canva). Para cada ojo rellena la zona con piel (inpainting) y dibuja la
línea del párpado cerrado. Guarda <nombre>_ojos.png (RGBA, mismo tamaño que la
imagen, transparente salvo los ojos). El generador lo funde encima de la pose en
cada parpadeo (≈0,16 s cada 3-5 s).
"""
import json
import os
import sys

import cv2
import numpy as np
from PIL import Image

PESTANA = (52, 36, 34)


def parche(rgb, ojos):
    h, w = rgb.shape[:2]
    mask = np.zeros((h, w), np.uint8)
    for cx, cy, ow, oh in ojos:
        cv2.ellipse(mask, (cx, cy), (int(ow * 0.72), int(oh * 0.78)), 0, 0, 360, 255, -1)
    piel = cv2.inpaint(rgb, mask, 7, cv2.INPAINT_TELEA)
    piel = cv2.GaussianBlur(piel, (0, 0), 1.2) * (mask[..., None] > 0) + piel * (mask[..., None] == 0)
    piel = piel.astype(np.uint8).copy()
    alfa = np.zeros((h, w), np.float32)
    for cx, cy, ow, oh in ojos:
        # párpado cerrado: arco suave hacia abajo, un poco más bajo que el centro del ojo
        y0 = cy + int(oh * 0.15)
        pts = []
        for i in range(21):
            q = i / 20
            x = cx - ow / 2 + q * ow
            y = y0 + np.sin(q * np.pi) * oh * 0.28
            pts.append((int(round(x)), int(round(y))))
        cv2.polylines(piel, [np.array(pts, np.int32)], False, PESTANA, 2, cv2.LINE_AA)
        # pestañas: tres trazos cortos en la mitad exterior
        lado = 1 if cx > np.mean([o[0] for o in ojos]) else -1
        for j, q in enumerate((0.62, 0.75, 0.88) if lado > 0 else (0.38, 0.25, 0.12)):
            x, y = pts[int(q * 20)]
            cv2.line(piel, (x, y), (x + lado * 3, y + 4), PESTANA, 1, cv2.LINE_AA)
        e = np.zeros((h, w), np.uint8)
        cv2.ellipse(e, (cx, cy), (int(ow * 0.75), int(oh * 0.95)), 0, 0, 360, 255, -1)
        alfa = np.maximum(alfa, cv2.GaussianBlur(e.astype(np.float32) / 255, (0, 0), 3))
    out = np.dstack([piel, (alfa * 255).astype(np.uint8)])
    return Image.fromarray(out, "RGBA")


def main():
    cfg = json.load(open(sys.argv[1]))["imagenes"]
    carpeta, destino = sys.argv[2], sys.argv[3]
    for nombre, c in cfg.items():
        if "ojos" not in c:
            continue
        rgb = np.array(Image.open(os.path.join(carpeta, f"{nombre}_canva.png")).convert("RGB"))
        p = parche(rgb, c["ojos"])
        for d in (carpeta, destino):
            p.save(os.path.join(d, f"{nombre}_ojos.png"))
        print("ok", nombre)


if __name__ == "__main__":
    main()
