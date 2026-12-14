#!/usr/bin/env python3
"""Produce un reel de Dani de punta a punta con un solo comando (decisión del 13-12).

Uso:
  python3 tools/producir_reel.py reels/r3-soledad            # hasta la hoja de contacto (se detiene)
  python3 tools/producir_reel.py reels/r3-soledad --render   # además render 1080 + 720p
  python3 tools/producir_reel.py reels/r3-soledad --desde generar --render

Pasos (cada uno se salta si su resultado ya está al día):
  1. rostro      detecta el rostro de Dani en cada imagen de Canva (tools/encuadre.py) y
                 escribe los ojos que falten en recorte.json
  2. figuras     personas a color + objetos en line art (tools/figuras_canva.py)
  3. ojos        parches de ojos cerrados para el parpadeo (tools/ojos_cerrados.py)
  4. fondos      capas vivas de los fondos de Remotion (tools/capas_hf.py)
  5. generar     completa la tabla con la plantilla de marca (encuadre para historias,
                 cámara anclada al rostro, firma) y arma el proyecto HyperFrames
  6. revisar     zona segura + `hyperframes check`
  7. hoja        hoja de contacto con un cuadro por escena, el cierre y la firma
  ── PARADA: Daniela aprueba la hoja ──
  8. render      1080×1920 final + 720p de revisión, verificados con ffprobe

En reel.json, además de lo de siempre:
  "salida": "salida/P07-reel3-soledad", "nombre": "reel3_soledad", "carpeta_dani": "r3".
"""
import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import agregar_cierre  # noqa: E402
import encuadre  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
HF = ["npx", "--yes", "hyperframes@0.10.29"]
PASOS = ["rostro", "figuras", "ojos", "fondos", "generar", "revisar", "hoja", "render"]


def correr(cmd, cwd=RAIZ, **kw):
    print("  $", " ".join(str(c) for c in cmd))
    r = subprocess.run([str(c) for c in cmd], cwd=cwd, text=True, capture_output=True, **kw)
    if r.returncode != 0:
        print(r.stdout[-3000:], r.stderr[-3000:])
        sys.exit(f"✗ falló: {' '.join(str(c) for c in cmd)}")
    return r.stdout


def rel(p):
    p = Path(p)
    return p.relative_to(RAIZ) if p.is_relative_to(RAIZ) else p


def mas_nuevo(a, b):
    """True si a existe y es más nuevo que b (o b no existe)."""
    return Path(a).exists() and (not Path(b).exists() or Path(a).stat().st_mtime > Path(b).stat().st_mtime)


class Reel:
    def __init__(self, carpeta):
        self.dir = RAIZ / carpeta
        self.json = self.dir / "reel.json"
        self.cfg = json.loads(self.json.read_text())
        self.id = self.cfg["id"]
        self.n = self.id.replace("reel", "")
        self.recorte = RAIZ / self.cfg.get("detalles", f"{carpeta}/recorte.json")
        self.dani = RAIZ / "assets" / "dani" / self.cfg.get("carpeta_dani", f"r{self.n}")
        self.publico = RAIZ / "video" / "public" / "dani"
        self.hf = RAIZ / "hyperframes" / self.id
        self.salida = RAIZ / self.cfg.get("salida", f"salida/{self.id}")
        self.nombre = self.cfg.get("nombre", self.id)
        self.det = json.loads(self.recorte.read_text()) if self.recorte.exists() else {"imagenes": {}}
        self.imagenes = sorted({i.replace(".png", "") for e in self.cfg["escenas"] for i in e["dani"]["imagenes"]})
        self.rostros = {}

    # 1 ---------------------------------------------------------------
    def rostro(self):
        cambio = False
        for img in self.imagenes:
            canva = self.dani / f"{img}_canva.png"
            if not canva.exists():
                print(f"  · {img}: sin {canva.name} (se usa la imagen tal cual)")
                continue
            d = self.det["imagenes"].setdefault(img, {})
            r = encuadre.detectar_rostro(canva, self.dani / f"{img}.png", (d.get("gente") or [[]])[0])
            if r is None:
                print(f"  ⚠ {img}: no encontré el rostro; marca 'ojos' a mano en recorte.json")
                continue
            self.rostros[img] = r
            if "ojos" not in d:
                d["ojos"] = r["ojos"]
                cambio = True
                print(f"  · {img}: ojos detectados {r['ojos']} (confianza {r['confianza']})")
        if cambio:
            self.recorte.write_text(json.dumps(self.det, ensure_ascii=False))

    # 2 ---------------------------------------------------------------
    def figuras(self):
        falta = [i for i in self.imagenes if i in self.det["imagenes"]
                 and mas_nuevo(self.dani / f"{i}_canva.png", self.dani / f"{i}.png")]
        if not falta:
            print("  · figuras al día")
            return
        correr([sys.executable, "tools/figuras_canva.py", self.recorte, self.dani, self.publico, *falta])
        self.rostro()  # el tope de la cabeza se mide en la silueta nueva

    # 3 ---------------------------------------------------------------
    def ojos(self):
        falta = [i for i in self.imagenes if "ojos" in self.det["imagenes"].get(i, {})
                 and (mas_nuevo(self.recorte, self.publico / f"{i}_ojos.png")
                      or not (self.publico / f"{i}_ojos.png").exists())]
        if not falta:
            print("  · parpadeo al día")
            return
        correr([sys.executable, "tools/ojos_cerrados.py", self.recorte, self.dani, self.publico])

    # 4 ---------------------------------------------------------------
    def fondos(self):
        destino = self.hf / "assets" / "fondos"
        fuente = RAIZ / "hyperframes" / "capas_fondos"
        usados = {e["fondo"] for e in self.cfg["escenas"]}
        faltan = [f for f in usados if not (fuente / f"{f}_base.png").exists()]
        if faltan:
            sys.exit(f"✗ faltan las capas de Remotion de: {', '.join(faltan)} (exportar FondoCapa a {fuente})")
        if (destino / "capas.json").exists() and not any(
                mas_nuevo(p, destino / "capas.json") for p in fuente.glob("*.png")):
            print("  · fondos al día")
            return
        correr([sys.executable, "tools/capas_hf.py", fuente, destino])

    # 5 ---------------------------------------------------------------
    def generar(self):
        if not (self.hf / "package.json").exists():
            base = RAIZ / "hyperframes" / "reel3"
            self.hf.mkdir(parents=True, exist_ok=True)
            for f in ("hyperframes.json", "AGENTS.md", "CLAUDE.md", ".gitignore"):
                shutil.copy(base / f, self.hf / f)
            pk = json.loads((base / "package.json").read_text())
            pk["name"] = self.id
            (self.hf / "package.json").write_text(json.dumps(pk, indent=2))
            (self.hf / "meta.json").write_text(json.dumps({"id": self.id, "name": self.id}, indent=2))
        if not self.rostros:
            self.rostro()
        completo = encuadre.completar(self.cfg, self.det["imagenes"], self.rostros)
        self.completo = completo
        hf = completo
        f = completo.get("firma") or {}
        if f.get("modo") == "espiral":
            # HyperFrames arma el reel hasta el fundido; la tarjeta se pega después (tools/agregar_cierre.py)
            hf = json.loads(json.dumps(completo))
            fin = round(f["desde"] + agregar_cierre.FUNDIDO, 2)
            hf["duracion"] = fin
            hf.pop("firma")
            for e in hf["escenas"]:
                e["hasta"] = min(e["hasta"], fin)
            hf["escenas"] = [e for e in hf["escenas"] if e["desde"] < fin]
            hf["escenas"][-1]["hasta"] = fin
        tabla = self.dir / "reel.completo.json"
        tabla.write_text(json.dumps(hf, ensure_ascii=False, indent=1))
        correr([sys.executable, "tools/generar_reel_hf.py", tabla.relative_to(RAIZ), self.hf.relative_to(RAIZ)])

    # 6 ---------------------------------------------------------------
    def revisar(self):
        if not hasattr(self, "completo"):
            self.generar()
        avisos = encuadre.revisar_zona(self.completo, self.rostros)
        for a in avisos:
            print("  ⚠", a)
        if not avisos:
            print("  · zona segura: sin avisos")
        out = correr(HF + ["check"], cwd=self.hf)
        lineas = [l for l in out.splitlines() if "error" in l.lower() or "✓" in l or "passed" in l.lower()]
        print("  " + "\n  ".join(lineas[-6:]))

    # 7 ---------------------------------------------------------------
    def hoja(self):
        if not hasattr(self, "completo"):
            self.generar()
        c = self.completo
        marcas = []
        dueño = {}  # cada frase va a la escena con la que más se superpone

        def solape(e, f):
            return min(e["hasta"], f["hasta"]) - max(e["desde"], f["desde"])

        for f in c.get("frases", []):
            dueño.setdefault(max(c["escenas"], key=lambda e: solape(e, f))["id"], []).append(f)
        for e in c["escenas"]:
            frs = dueño.get(e["id"], [])
            t = (frs[0]["desde"] + frs[0]["hasta"]) / 2 if frs else (e["desde"] + e["hasta"]) / 2
            marcas.append((round(t, 2), e["id"] + ("" if frs else " · respiro")))
        if c.get("cierre"):
            marcas.append((round(c["cierre"]["desde"] + 2.2, 2), "cierre"))
        espiral = (c.get("firma") or {}).get("modo") == "espiral"
        if c.get("firma") and not espiral:
            marcas.append((round(c["duracion"] - 0.6, 2), "firma"))
        if espiral:
            marcas.append((round(c["firma"]["desde"] + 0.3, 2), "fundido a la tarjeta"))
        marcas.sort()
        tmp = self.hf / ".hyperframes" / "hoja"
        shutil.rmtree(tmp, ignore_errors=True)
        correr(HF + ["snapshot", "--at", ",".join(str(t) for t, _ in marcas), "--no-end", "-o", tmp], cwd=self.hf)
        from PIL import Image, ImageDraw
        cuadros = sorted(tmp.glob("frame-*.png"))
        if espiral:  # la tarjeta viene del cierre pre-renderizado
            t_tarjeta = agregar_cierre.LARGO - 1.0
            extra = tmp / "frame-99-tarjeta.png"
            correr(["ffmpeg", "-loglevel", "error", "-y", "-ss", str(t_tarjeta), "-i", agregar_cierre.CIERRE,
                    "-frames:v", "1", extra])
            cuadros.append(extra)
            marcas.append((round(c["firma"]["desde"] + t_tarjeta, 2), "cierre de marca"))
        col = 5
        filas = (len(cuadros) + col - 1) // col
        hoja = Image.new("RGB", (432 * col, 768 * filas), "white")
        for i, (f, (t, rot)) in enumerate(zip(cuadros, marcas)):
            im = Image.open(f).convert("RGB").resize((432, 768))
            d = ImageDraw.Draw(im)
            d.rectangle([0, 0, 432, 26], fill=(30, 30, 30))
            d.text((8, 7), f"{rot} · {t:.1f} s", fill="white")
            for y in encuadre.ZONA:  # zona segura de historias
                d.line([(0, y * 0.4), (432, y * 0.4)], fill=(200, 80, 80), width=1)
            hoja.paste(im, ((i % col) * 432, (i // col) * 768))
        self.salida.mkdir(parents=True, exist_ok=True)
        destino = self.salida / f"{self.nombre}_hoja_contacto.jpg"
        hoja.save(destino, quality=88)
        print(f"  · hoja de contacto: {rel(destino)}")
        print("\n── PARADA: revisar la hoja de contacto con Daniela antes de renderizar (--render) ──")

    # 8 ---------------------------------------------------------------
    def render(self):
        self.salida.mkdir(parents=True, exist_ok=True)
        final = self.salida / f"{self.nombre}_final_1080.mp4"
        rev = self.salida / f"{self.nombre}_final_720p.mp4"
        if not hasattr(self, "completo"):
            self.generar()
        f = self.completo.get("firma") or {}
        if f.get("modo") == "espiral":
            base = self.hf / "renders" / f"{self.nombre}_sin_cierre.mp4"
            base.parent.mkdir(parents=True, exist_ok=True)
            correr(HF + ["render", "-o", base], cwd=self.hf, timeout=3600)
            if not agregar_cierre.agregar(base, f["desde"], final, rev):
                sys.exit("✗ no se pudo pegar el cierre de marca")
        else:
            correr(HF + ["render", "-o", final], cwd=self.hf, timeout=3600)
            correr(["ffmpeg", "-loglevel", "error", "-y", "-i", final, "-vf", "scale=720:1280",
                    "-c:v", "libx264", "-crf", "22", "-an", rev])
        info = json.loads(correr(["ffprobe", "-v", "error", "-show_entries",
                                  "stream=codec_name,width,height,r_frame_rate:format=duration",
                                  "-of", "json", final]))
        v = info["streams"][0]
        dur = float(info["format"]["duration"])
        ok = v["width"] == 1080 and v["height"] == 1920 and v["r_frame_rate"] == "30/1" and abs(dur - self.completo["duracion"]) < 0.1
        print(f"  {'✓' if ok else '✗'} {final.name}: {v['codec_name']} {v['width']}×{v['height']} {v['r_frame_rate']} fps {dur:.2f} s")
        print(f"  · revisión: {rel(rev)}")
        if not ok:
            sys.exit("✗ el render no cumple 1080×1920 · 30 fps · duración del reel")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("carpeta")
    ap.add_argument("--desde", choices=PASOS, default="rostro")
    ap.add_argument("--render", action="store_true", help="seguir después de la hoja de contacto")
    a = ap.parse_args()
    reel = Reel(a.carpeta)
    pasos = PASOS[PASOS.index(a.desde):]
    if not a.render:
        pasos = [p for p in pasos if p != "render"]
    for p in pasos:
        print(f"\n[{PASOS.index(p) + 1}/8] {p}")
        getattr(reel, p)()
    print("\nlisto.")


if __name__ == "__main__":
    main()
