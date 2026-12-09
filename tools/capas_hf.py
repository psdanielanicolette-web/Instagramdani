"""Recorta las capas vivas de los fondos exportados desde Remotion (FondoCapa).

Uso:  python3 tools/capas_hf.py <carpeta_capas> <carpeta_salida>

En <carpeta_capas> hay, por fondo, <fondo>_base.png (quieto) y <fondo>_<tipo>.png
(el fondo con un solo elemento vivo: cortina, planta, sol, pano). Por diferencia
contra la base se obtiene cada elemento con transparencia y su caja.
Escribe en <carpeta_salida>: <fondo>_base.png, <fondo>_<tipo>.png (recortado) y capas.json.
"""
import json
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image


def main(src: str, dst: str) -> None:
    src_p, dst_p = Path(src), Path(dst)
    dst_p.mkdir(parents=True, exist_ok=True)
    info: dict = {}
    for base in sorted(p for p in src_p.glob("*_base.png") if not p.name.startswith("primerplano")):
        fondo = base.name[: -len("_base.png")]
        b = np.asarray(Image.open(base).convert("RGB")).astype(np.int16)
        Image.open(base).convert("RGB").save(dst_p / f"{fondo}_base.png")
        info[fondo] = {"base": f"{fondo}_base.png", "vivos": []}
        for capa in sorted(src_p.glob(f"{fondo}_*.png")):
            tipo = capa.stem[len(fondo) + 1 :]
            if tipo == "base":
                continue
            c = np.asarray(Image.open(capa).convert("RGB")).astype(np.int16)
            d = np.abs(c - b).max(axis=2).astype(np.float32)
            if tipo == "sol":
                alpha = np.clip(d / max(1.0, np.percentile(d[d > 1], 95) if (d > 1).any() else 1.0), 0, 1)
                alpha = cv2.GaussianBlur(alpha, (0, 0), 2)
            else:
                m = (d > 6).astype(np.uint8) * 255
                m = cv2.dilate(m, np.ones((5, 5), np.uint8))
                alpha = cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), 0.8)
            ys, xs = np.where(alpha > 0.02)
            if not len(xs):
                continue
            x0, y0, x1, y1 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
            rgba = np.dstack([c.astype(np.uint8), (alpha * 255).astype(np.uint8)])[y0:y1, x0:x1]
            Image.fromarray(rgba, "RGBA").save(dst_p / f"{fondo}_{tipo}.png")
            info[fondo]["vivos"].append(
                {"tipo": tipo, "png": f"{fondo}_{tipo}.png", "x": int(x0), "y": int(y0), "w": int(x1 - x0), "h": int(y1 - y0)}
            )
    for pp in src_p.glob("primerplano*.png"):
        Image.open(pp).convert("RGBA").save(dst_p / pp.name)
    (dst_p / "capas.json").write_text(json.dumps(info, indent=2))
    print(json.dumps({k: [v["tipo"] for v in i["vivos"]] for k, i in info.items()}))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
