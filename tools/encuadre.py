#!/usr/bin/env python3
"""Encuadre automático de los reels de Dani (decisiones del 11-12 y 13-12).

Tres funciones que antes se hacían a mano:

1. detectar_rostro(): encuentra el rostro de Dani en la imagen de Canva (detector YuNet,
   gratis y local: tools/modelos/yunet.onnx, licencia MIT de opencv_zoo) y devuelve
   los ojos [[cx, cy, ancho, alto], ...] para el parpadeo, el centro del rostro y el tope
   de la cabeza (medido en la silueta ya separada).
2. completar(): rellena la tabla del reel (reel.json) con los valores de la plantilla de
   marca. Todo lo que el reel.json ya trae se respeta tal cual; solo se calcula lo que falta:
   - encuadre de Dani para historias (rostro centrado, cabeza a ≈800 px): k, x, y;
   - cámara: ancla en el rostro y escenas que alternan acercarse/alejarse con paso lateral;
   - entradas, salidas, deriva, paralaje, velo y tarjeta de firma.
3. revisar_zona(): avisa si la cabeza entra a la franja del texto o si el rostro queda
   fuera de la zona segura de las historias (250-1580 px).

Uso suelto (informe del encuadre):  python3 tools/encuadre.py reels/r3-soledad/reel.json
"""
import copy
import json
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

RAIZ = Path(__file__).resolve().parent.parent
MODELO = RAIZ / "tools" / "modelos" / "yunet.onnx"

# ---- plantilla de marca (CLAUDE.md) ----
W, H = 1080, 1920
CABEZA_Y = 800            # tope de la cabeza en pantalla
TEXTO_TOP = 300           # franja del texto
LINEA_TEXTO = 76 * 1.4    # interlineado
CHARS_LINEA = 21          # ≈ caracteres por línea (800 px de ancho, Fraunces 600 76 px)
ZONA = (250, 1580)        # zona segura de las historias
Z_CON_TEXTO = 1.15
Z_SIN_TEXTO = 1.28
FUNDIDO = 0.8
# cierre de marca (14-12): tarjeta rosada clara con la espiral del Reel 1 y la frase de firma,
# pre-renderizada (assets/firma/cierre_firma_espiral.mp4) y pegada al final con un fundido de 0,6 s
FIRMA = {"modo": "espiral", "texto": "A veces el camino comienza mirando hacia adentro. @miradainterna.cl"}
CIERRE_LARGO = 6.8


# ---------------------------------------------------------------- rostro
def detectar_rostro(canva_png, silueta_png=None, pista=None):
    """Rostro de Dani en la imagen de Canva. pista: puntos (x, y) que caen sobre Dani
    (el primer grupo de "gente" en recorte.json); sin pista se toma el rostro más grande."""
    im = cv2.imread(str(canva_png))
    if im is None:
        raise FileNotFoundError(canva_png)
    h, w = im.shape[:2]
    det = cv2.FaceDetectorYN.create(str(MODELO), "", (w, h), 0.5)
    _, caras = det.detect(im)
    if caras is None or not len(caras):
        return None

    def dentro(f):
        x, y, bw, bh = f[:4]
        return sum(1 for px, py in (pista or []) if x - bw * 0.3 <= px <= x + bw * 1.3 and y - bh * 0.3 <= py <= y + bh * 1.6)

    f = max(caras, key=lambda f: (dentro(f), f[2] * f[3] * f[14]))
    ojos = sorted([(float(f[4]), float(f[5])), (float(f[6]), float(f[7]))])
    d = float(np.hypot(ojos[1][0] - ojos[0][0], ojos[1][1] - ojos[0][1]))
    ow = round(0.55 * d)
    oh = round(0.45 * ow)
    res = {
        "ojos": [[round(x), round(y), ow, oh] for x, y in ojos],
        "rostro": [round((ojos[0][0] + ojos[1][0]) / 2), round((ojos[0][1] + ojos[1][1]) / 2)],
        "caja": [int(v) for v in f[:4]],
        "confianza": round(float(f[14]), 2),
    }
    # tope de la cabeza: primera fila con silueta sobre la franja central del rostro
    tope = None
    if silueta_png and Path(silueta_png).exists():
        a = np.asarray(Image.open(silueta_png).convert("RGBA"))[..., 3]
        x0, x1 = int(f[0] + f[2] * 0.25), int(f[0] + f[2] * 0.75)
        col = (a[:, x0:x1] > 128).mean(axis=1)
        ys = np.where(col > 0.15)[0]
        ys = ys[ys < f[1] + f[3] / 2]
        if len(ys):
            tope = int(ys.min())
    res["tope"] = tope if tope is not None else int(f[1] - 0.45 * f[3])
    res["ancho"] = w
    return res


def encuadre_historias(rostro, centrar=True):
    """k, x, y para que el rostro quede centrado y la cabeza a ≈800 px, sin bordes a la vista."""
    s = W / rostro["ancho"]
    u, v = rostro["rostro"]
    d = abs(u * s - W / 2) if centrar else 0
    k = 1 / (1 - d / (W / 2))
    x = -(u * s - W / 2) * k if centrar else 0
    y = CABEZA_Y - H - (rostro["tope"] * s - H) * k
    fx = W / 2 + (u * s - W / 2) * k + x
    fy = H + (v * s - H) * k + y
    tope_pantalla = H + (rostro["tope"] * s - H) * k + y
    return {"k": round(k, 3), "x": round(x, 1), "y": round(y, 1),
            "rostro_pantalla": [round(fx), round(fy)], "tope_pantalla": round(tope_pantalla)}


def a_pantalla(rostro, dani, punto):
    s = W / rostro["ancho"]
    u, v = punto
    return (W / 2 + (u * s - W / 2) * dani["k"] + dani["x"], H + (v * s - H) * dani["k"] + dani["y"])


# ---------------------------------------------------------------- plantilla
def _hay_texto(cfg, a, b):
    for fr in cfg.get("frases", []):
        if fr["desde"] < b and fr["hasta"] > a:
            return True
    c = cfg.get("cierre")
    return bool(c and c["desde"] < b)


def completar(cfg, detalles, rostros):
    """Devuelve una copia de cfg con todo lo que falta calculado. rostros: {imagen: detectar_rostro()}."""
    cfg = copy.deepcopy(cfg)
    cfg.setdefault("fundido", FUNDIDO)
    escenas = cfg["escenas"]
    dur = cfg.setdefault("duracion", escenas[-1]["hasta"])
    velo = cfg.setdefault("velo", {})
    velo.setdefault("apagon", [-3, -2, -1])
    if "cierre" in cfg:
        velo.setdefault("cierre", [round(cfg["cierre"]["desde"] - 0.6, 2), round(cfg["cierre"]["desde"] + 0.8, 2)])
        if cfg.get("frases"):
            ult = cfg["frases"][-1]["desde"]
            velo.setdefault("interno", [round(ult - 0.1, 2), round(ult + 1.9, 2)])
    if "firma" in cfg or cfg.get("firma_por_defecto", True):
        f = cfg.setdefault("firma", {})
        for k, v in FIRMA.items():
            f.setdefault(k, v)
        if f["modo"] == "espiral":
            # "desde" = inicio del fundido a la tarjeta; el reel dura desde + 6,8 s
            f.setdefault("desde", round(dur - CIERRE_LARGO, 2))
        else:
            f.setdefault("desde", round(dur - 3.4, 2))

    sentido = 1  # 1 = acercarse, -1 = alejarse (alternan)
    for i, e in enumerate(escenas):
        e.setdefault("entrada", 0 if i == 0 else FUNDIDO)
        e.setdefault("salida", 0 if i == len(escenas) - 1 else FUNDIDO)
        e.setdefault("deriva", 6)
        e.setdefault("vapor", [])
        e.setdefault("primerplano", False)
        d = e["dani"]
        d.setdefault("cambios", [])
        d.setdefault("respira", True)
        img = d["imagenes"][0].replace(".png", "")
        r = rostros.get(img)
        if "k" not in d:
            if r is None:
                d.update(k=1.0, x=0, y=0)
            else:
                lay = encuadre_historias(r, d.get("centrar", True))
                d.update(k=lay["k"], x=lay["x"], y=lay["y"])
        if isinstance(e.get("camara"), list):
            for c in e["camara"]:
                if "ax" not in c and r is not None:
                    c["ax"], c["ay"] = (round(v) for v in a_pantalla(r, d, r["rostro"]))
                c.setdefault("px", 0)
                c.setdefault("py", 0)
            continue
        # cámara automática: "acercar" | "alejar" | ausente (alterna)
        mov = e.get("camara")
        if mov == "alejar":
            sentido = -1
        elif mov == "acercar":
            sentido = 1
        zoom = cfg.get("zoom", {})  # por reel: {"texto": 1.22, "libre": 1.30} (tope 1,30)
        zmax = min(1.30, zoom.get("texto", Z_CON_TEXTO)) if _hay_texto(cfg, e["desde"], e["hasta"]) \
            else min(1.30, zoom.get("libre", Z_SIN_TEXTO))
        ax, ay = (round(v) for v in a_pantalla(r, d, r["rostro"])) if r else (540, 1150)
        lado = 22 if i % 2 == 0 else -22
        z0, z1 = (1.0, zmax) if sentido > 0 else (zmax, 1.0)
        fin = e["hasta"] - (0 if i == len(escenas) - 1 else 0.4)
        e["camara"] = [
            {"t": e["desde"], "z": z0, "ax": ax, "ay": ay, "px": lado, "py": 0},
            {"t": round(fin, 2), "z": z1, "ax": ax, "ay": ay, "px": -lado, "py": 0},
        ]
        sentido = -sentido
    return cfg


# ---------------------------------------------------------------- zona segura
def _lineas(texto):
    n, actual = 1, 0
    for p in texto.replace(" ", "_").split(" "):
        if actual and actual + 1 + len(p) > CHARS_LINEA:
            n, actual = n + 1, len(p)
        else:
            actual += (1 if actual else 0) + len(p)
    return n


def revisar_zona(cfg, rostros):
    avisos = []
    textos = [(f["desde"], f["hasta"], f["texto"]) for f in cfg.get("frases", [])]
    if cfg.get("cierre"):
        textos.append((cfg["cierre"]["desde"], cfg["duracion"], cfg["cierre"]["texto"]))
    for e in cfg["escenas"]:
        d = e["dani"]
        r = rostros.get(d["imagenes"][0].replace(".png", ""))
        if r is None or not isinstance(e.get("camara"), list):
            continue
        fx, fy = a_pantalla(r, d, r["rostro"])
        _, ty = a_pantalla(r, d, (r["rostro"][0], r["tope"]))
        for c in e["camara"]:
            z = c["z"]
            sx = c["ax"] * (1 - z) + c.get("px", 0) + fx * z
            sy = c["ay"] * (1 - z) + c.get("py", 0) + fy * z
            st = c["ay"] * (1 - z) + c.get("py", 0) + ty * z
            if not (ZONA[0] <= sy <= ZONA[1]):
                avisos.append(f"{e['id']} t={c['t']}: rostro en y={sy:.0f}, fuera de la zona segura {ZONA}")
            if abs(sx - W / 2) > 140 and d.get("centrar", True):
                avisos.append(f"{e['id']} t={c['t']}: rostro descentrado (x={sx:.0f})")
            for a, b, tx in textos:
                if a <= c["t"] + 0.5 and b >= c["t"] - 0.5 and e["desde"] <= c["t"] <= e["hasta"]:
                    base = TEXTO_TOP + _lineas(tx) * LINEA_TEXTO
                    if st < base - 10:
                        avisos.append(f"{e['id']} t={c['t']}: la cabeza (y={st:.0f}) entra en el texto «{tx[:28]}…» (termina en {base:.0f})")
    return avisos


def rostros_de(cfg, detalles, carpeta_canva, carpeta_silueta):
    res = {}
    for img in {i.replace(".png", "") for e in cfg["escenas"] for i in e["dani"]["imagenes"]}:
        canva = Path(carpeta_canva) / f"{img}_canva.png"
        if not canva.exists():
            continue
        pista = (detalles.get(img, {}).get("gente") or [[]])[0]
        r = detectar_rostro(canva, Path(carpeta_silueta) / f"{img}.png", pista)
        if r:
            res[img] = r
    return res


if __name__ == "__main__":
    cfg = json.loads(Path(sys.argv[1]).read_text())
    det = json.loads((RAIZ / cfg["detalles"]).read_text())["imagenes"] if cfg.get("detalles") else {}
    carpeta = RAIZ / "assets" / "dani" / cfg.get("carpeta_dani", "r" + cfg["id"].lstrip("reel"))
    rs = rostros_de(cfg, det, carpeta, carpeta)
    for n, r in sorted(rs.items()):
        print(n, "ojos", r["ojos"], "tope", r["tope"], "→", encuadre_historias(r))
    full = completar(cfg, det, rs)
    for a in revisar_zona(full, rs) or ["zona segura: sin avisos"]:
        print("·", a)
