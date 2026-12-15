#!/usr/bin/env python3
"""Voz en off de los reels con la voz de Daniela (clonada o grabada), frase por frase.

Pasos (cada uno es un subcomando):
  muestra    <audio>              limpia una grabación de Daniela y la deja como voz de referencia
  preparar   reels/rN-*           crea o actualiza reels/rN-*/voz.json desde las frases del reel.json
  generar    reels/rN-* [--solo 2,5] [--tomas 3]
                                  genera cada línea con la voz clonada, varias tomas, y elige
                                  la que mejor dice el texto y cabe en el tiempo de su frase
  grabacion  reels/rN-* <audio>   en vez de clonar: corta una grabación real frase por frase
  mezclar    reels/rN-*           arma la pista completa (-16 LUFS) y la pega al video del reel
  estado     reels/rN-*           tabla de líneas: texto, tiempo, toma, encaje y avisos

La tabla editable es reels/rN-*/voz.json: por línea se puede cambiar lo que se dice (`dice`),
la `velocidad`, la `intensidad`, el `retraso`, forzar una `toma` o marcar `aprobada`.
Una línea aprobada no se regenera. Lo que se escribe a mano manda.
"""
import argparse
import difflib
import json
import os
import re
import shutil
import subprocess
import sys
import unicodedata
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
VENV = Path(os.environ.get("VOZ_VENV", Path.home() / ".venv-voz"))
MUESTRA = "assets/voz/muestra_daniela.wav"
SR = 48000  # pista final

AJUSTES = {
    "intensidad": 0.4,      # exaggeration de Chatterbox: 0,3-0,5 = tono de sesión, sin dramatismo
    "pausa": 0.35,          # cfg_weight: más bajo = habla más lenta y con más pausas
    "temperatura": 0.75,
    "tomas": 3,
    "retraso": 0.15,        # la voz entra 0,15 s después que la primera palabra en pantalla
    "max_acelerar": 1.10,   # nunca acelerar más de 10 % (se nota)
    "lufs": -16.0,
    "semilla": 7,
}


# ── utilidades ─────────────────────────────────────────────────────────────
def rel(p):
    try:
        return str(Path(p).resolve().relative_to(RAIZ))
    except ValueError:
        return str(p)


def ff(*args):
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", *map(str, args)], check=True)


def duracion(p):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                          "-of", "csv=p=0", str(p)], capture_output=True, text=True, check=True)
    return float(out.stdout.strip())


def normal(t):
    t = unicodedata.normalize("NFD", t.lower())
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-zñ0-9 ]+", " ", t).split()


def parecido(a, b):
    return difflib.SequenceMatcher(None, normal(a), normal(b)).ratio()


def cercana(palabra, objetivo):
    """Si la palabra dicha se parece a una del texto ("quizás"/"quizá", "esta"/"esto"), cuenta como esa."""
    if palabra in objetivo:
        return palabra
    mejor = max(objetivo, key=lambda o: difflib.SequenceMatcher(None, palabra, o).ratio(), default=palabra)
    return mejor if len(palabra) > 2 and difflib.SequenceMatcher(None, palabra, mejor).ratio() >= 0.75 else palabra


def necesita_venv():
    """Los pasos pesados corren con el Python del motor de voz."""
    try:
        import chatterbox  # noqa: F401
        import faster_whisper  # noqa: F401
        return
    except ImportError:
        pass
    py = VENV / "bin" / "python"
    if not py.exists():
        sys.exit("✗ falta el motor de voz: corre  bash tools/voz/instalar_voz.sh")
    if Path(sys.prefix).resolve() != VENV.resolve():  # el venv enlaza al mismo binario: se compara el prefijo
        os.execv(str(py), [str(py), __file__, *sys.argv[1:]])


class Reel:
    def __init__(self, carpeta):
        self.dir = (RAIZ / carpeta).resolve()
        self.cfg = json.loads((self.dir / "reel.json").read_text())
        self.nombre = self.cfg.get("nombre", self.dir.name)
        self.salida = RAIZ / self.cfg.get("salida", f"salida/{self.cfg.get('id', self.dir.name)}")
        self.vozdir = self.salida / "voz"
        self.tabla = self.dir / "voz.json"

    def cargar(self):
        if not self.tabla.exists():
            sys.exit(f"✗ no existe {rel(self.tabla)}: corre primero  preparar {rel(self.dir)}")
        return json.loads(self.tabla.read_text())

    def guardar(self, v):
        self.tabla.write_text(json.dumps(v, ensure_ascii=False, indent=1) + "\n")


def escena_de(cfg, t):
    activas = [e for e in cfg.get("escenas", []) if e["desde"] <= t < e["hasta"]]
    return activas[-1]["id"] if activas else ""  # en un fundido, la escena que entra


def ajuste(v, linea, clave):
    val = linea.get(clave)
    return v["ajustes"][clave] if val is None else val


# ── muestra ────────────────────────────────────────────────────────────────
def cmd_muestra(a):
    src = Path(a.audio).resolve()
    destino = RAIZ / (a.destino or MUESTRA)
    destino.parent.mkdir(parents=True, exist_ok=True)
    tmp = destino.with_suffix(".tmp.wav")
    # mono 24 kHz, sin graves de ruido, con reducción de ruido suave, silencios largos fuera
    ff("-i", src, "-ac", 1, "-ar", 24000, "-af",
       "highpass=f=70,afftdn=nf=-25,"
       "silenceremove=start_periods=1:start_threshold=-45dB:"
       "stop_periods=-1:stop_duration=0.6:stop_threshold=-45dB,"
       "loudnorm=I=-18:TP=-2:LRA=7", tmp)
    d = duracion(tmp)
    ff("-i", tmp, "-t", min(d, a.max), destino)
    tmp.unlink()
    d = duracion(destino)
    print(f"✓ muestra de voz: {rel(destino)} ({d:.1f} s)")
    if d < 8:
        print("⚠ es corta: lo ideal son 10-20 s de habla continua, tranquila, sin música ni eco.")


# ── preparar ───────────────────────────────────────────────────────────────
def cmd_preparar(a):
    r = Reel(a.carpeta)
    cfg = r.cfg
    frases = [dict(f) for f in cfg.get("frases", [])]
    if cfg.get("cierre"):
        frases.append(dict(cfg["cierre"], cierre=True))
    fin = cfg.get("firma", {}).get("desde", cfg["duracion"])
    previa = json.loads(r.tabla.read_text()) if r.tabla.exists() else None
    clave = lambda t: " ".join(normal(t))  # un salto de línea o un espacio duro no cambia la frase
    viejas = {clave(l["pantalla"]): l for l in (previa or {}).get("lineas", [])}

    lineas = []
    for i, f in enumerate(frases):
        sig = frases[i + 1]["desde"] if i + 1 < len(frases) else fin
        limite = round(min(f.get("hasta", sig) + 0.6, sig) - 0.15, 2)
        nueva = {
            "n": i + 1,
            "escena": escena_de(cfg, f["desde"]),
            "pantalla": f["texto"],
            "dice": f["texto"],
            "desde": f["desde"],
            "limite": limite,
            "velocidad": 1.0,
            "intensidad": None,
            "retraso": None,
            "toma": None,
            "aprobada": False,
        }
        if f.get("cierre"):
            nueva["cierre"] = True
        vieja = viejas.get(clave(f["texto"]))
        if vieja:  # se conserva lo editado a mano; los tiempos vienen siempre del reel.json
            for k in ("dice", "velocidad", "intensidad", "retraso", "toma", "aprobada", "resultado"):
                if k in vieja:
                    nueva[k] = vieja[k]
        lineas.append(nueva)

    v = {
        "reel": r.nombre,
        "modo": (previa or {}).get("modo", "clon"),
        "muestra": (previa or {}).get("muestra", MUESTRA),
        "ajustes": {**AJUSTES, **(previa or {}).get("ajustes", {})},
        "lineas": lineas,
    }
    r.guardar(v)
    print(f"✓ {rel(r.tabla)}: {len(lineas)} líneas ({'actualizada' if previa else 'nueva'})")
    cmd_estado(a)


# ── generar (voz clonada) ──────────────────────────────────────────────────
_MODELOS = {}


def modelos():
    if not _MODELOS:
        import torch
        torch.set_num_threads(os.cpu_count() or 4)
        from chatterbox.mtl_tts import ChatterboxMultilingualTTS
        from faster_whisper import WhisperModel
        print("· cargando el motor de voz…")
        _MODELOS["tts"] = ChatterboxMultilingualTTS.from_pretrained(device="cpu")
        _MODELOS["asr"] = WhisperModel("small", device="cpu", compute_type="int8")
    return _MODELOS


def transcribir(wav):
    import librosa
    audio, _ = librosa.load(str(wav), sr=16000)
    segs, _ = modelos()["asr"].transcribe(audio, language="es", word_timestamps=True)
    return [(w.word.strip(), float(w.start), float(w.end)) for s in segs for w in s.words]


def recortar_silencio(wav):
    import librosa
    import soundfile as sf
    y, sr = librosa.load(str(wav), sr=None)
    y, _ = librosa.effects.trim(y, top_db=38)
    pad = int(0.04 * sr)
    import numpy as np
    y = np.pad(y, (pad, pad))
    sf.write(str(wav), y, sr)


def encajar(src, dst, linea, v):
    """Ajusta el tempo (con el tono intacto) para que la línea quepa en su ventana."""
    disponible = linea["limite"] - (linea["desde"] + ajuste(v, linea, "retraso"))
    d = duracion(src)
    factor = float(linea.get("velocidad") or 1.0)
    if d / factor > disponible:
        factor = min(d / disponible, v["ajustes"]["max_acelerar"])
    if abs(factor - 1) > 0.005:
        ff("-i", src, "-af", f"atempo={factor:.3f}", dst)
    else:
        shutil.copy(src, dst)
    final = duracion(dst)
    sobra = final - disponible
    return round(factor, 3), round(final, 2), round(max(sobra, 0), 2)


# ── habla chilena (15-12) ──────────────────────────────────────────────────
# El texto en pantalla es la lengua; lo que dice la voz es el habla: la forma en que Daniela,
# chilena, usa la lengua en situación. La voz clonada no lee el texto escrito: lee su pronunciación.
#   · /s/ antes de consonante se aspira hasta casi perderse: "estoy" → "ehtoy", "mismo" → "mihmo",
#     "más tarde" → "máh tarde". Antes de vocal se mantiene ("es así"), igual que al final de la frase.
#   · -ado → -ao: "atrasado" → "atrasao", "apretado" → "apretao" (registro cuidado, no el más coloquial:
#     -ido y -ada se mantienen).
# Una línea puede traer "pronuncia" escrito a mano: eso manda. "habla": "neutra" en ajustes lo apaga.
VOCALES = "aeiouáéíóúü"


def habla_chilena(texto):
    palabras = texto.split()
    out = []
    for k, p in enumerate(palabras):
        sig = palabras[k + 1] if k + 1 < len(palabras) else ""
        letra_sig = next((c.lower() for c in sig if c.isalpha()), "")
        # -ado al final de la palabra (con su puntuación detrás)
        p = re.sub(r"(?i)([a-záéíóú]{2,})ado(?=[^a-záéíóúñ]*$)", lambda m: m.group(1) + "ao", p)
        # la primera palabra de la frase no se aspira: al inicio el motor lee "Ehtoy" como "Ato y"
        # y "Eh" como una muletilla (prueba del 15-12)
        if k == 0:
            out.append(p)
            continue
        # s antes de consonante dentro de la palabra
        p = re.sub(r"(?i)s(?=[bcdfgjklmnpqrstvwxyzñ])", "h", p)
        # s final de palabra antes de una palabra que empieza con consonante (no al final de la frase)
        if letra_sig and letra_sig not in VOCALES and letra_sig != "h" and not re.search(r"[,.;:!?—–]$", p):
            p = re.sub(r"(?i)s$", "h", p)
        out.append(p)
    return " ".join(out)


def pronunciacion(v, l):
    if l.get("pronuncia"):
        return l["pronuncia"]
    return l["dice"] if v["ajustes"].get("habla", "chilena") == "neutra" else habla_chilena(l["dice"])


def lineas_pedidas(v, solo):
    if not solo:
        return [l for l in v["lineas"] if not l.get("aprobada")]
    ns = {int(x) for x in solo.split(",")}
    return [l for l in v["lineas"] if l["n"] in ns]


def cmd_generar(a):
    necesita_venv()
    import torch
    import torchaudio as ta
    r = Reel(a.carpeta)
    v = r.cargar()
    v["modo"] = "clon"
    muestra = RAIZ / v["muestra"]
    if not muestra.exists():
        sys.exit(f"✗ falta la muestra de voz {rel(muestra)}: corre  muestra <audio de Daniela>")
    r.vozdir.mkdir(parents=True, exist_ok=True)
    tomas = a.tomas or v["ajustes"]["tomas"]
    for l in lineas_pedidas(v, a.solo):
        clonar_linea(r, v, l, tomas)
        r.guardar(v)  # se guarda línea a línea: si se corta, no se pierde lo hecho
    cmd_estado(a)


def clonar_linea(r, v, l, tomas):
    """Genera la línea con la voz clonada, en habla chilena, y elige la mejor toma."""
    import torch
    import torchaudio as ta
    tts = modelos()["tts"]
    lee = pronunciacion(v, l)
    print(f"\n[{l['n']}] «{l['dice']}»  ({l['escena']}, {l['desde']}→{l['limite']} s)")
    if lee != l["dice"]:
        print(f"   habla: «{lee}»")
    candidatas = []
    for k in range(1, tomas + 1):
        torch.manual_seed(v["ajustes"]["semilla"] * 100 + l["n"] * 10 + k)
        wav = tts.generate(
            lee, language_id="es", audio_prompt_path=str(RAIZ / l.get("muestra", v["muestra"])),
            exaggeration=ajuste(v, l, "intensidad"), cfg_weight=ajuste(v, l, "pausa"),
            temperature=ajuste(v, l, "temperatura"))
        p = r.vozdir / f"l{l['n']:02d}_t{k}.wav"
        ta.save(str(p), wav, tts.sr)
        recortar_silencio(p)
        oido = " ".join(w for w, _, _ in transcribir(p))
        # se compara con el texto y con su pronunciación ("ehtoy" también es "estoy")
        nota = max(parecido(oido, l["dice"]), parecido(oido, lee))
        candidatas.append({"toma": k, "archivo": rel(p), "oido": oido, "clonada": True,
                           "parecido": round(nota, 2), "dur": round(duracion(p), 2)})
        print(f"   toma {k}: {nota:.0%} · {duracion(p):.1f} s · «{oido}»")
    l["resultado"] = elegir(r, v, l, candidatas)
    l["resultado"]["origen"] = "clonada"
    l["resultado"]["habla"] = lee
    return l["resultado"]


def elegir(r, v, l, candidatas):
    disponible = l["limite"] - (l["desde"] + ajuste(v, l, "retraso"))
    if l.get("toma"):
        mejor = next(c for c in candidatas if c["toma"] == l["toma"])
    else:  # 1) que diga bien el texto  2) que quepa sin acelerar  3) ritmo de sesión: ≈70 % de su ventana
        mejor = max(candidatas, key=lambda c: (round(c["parecido"], 1), -round(max(c["dur"] - disponible, 0), 1),
                                               -abs(c["dur"] - 0.7 * disponible)))
    fin = r.vozdir / f"l{l['n']:02d}.wav"
    factor, dur, sobra = encajar(RAIZ / mejor["archivo"], fin, l, v)
    avisos = []
    if mejor["parecido"] < 0.85:
        avisos.append(f"dijo «{mejor['oido']}»: escucha la toma o genera más")
    if sobra:
        avisos.append(f"no cabe: sobran {sobra} s → acorta 'dice', alarga la frase en reel.json o sube 'velocidad'")
    for t in avisos:
        print(f"   ⚠ {t}")
    return {"toma": mejor["toma"], "archivo": rel(fin), "duracion": dur, "acelerado": factor,
            "parecido": mejor["parecido"], "tomas": candidatas, "avisos": avisos}


# ── grabación real ─────────────────────────────────────────────────────────
def cmd_grabacion(a):
    necesita_venv()
    r = Reel(a.carpeta)
    v = r.cargar()
    v["modo"] = "grabacion"
    r.vozdir.mkdir(parents=True, exist_ok=True)
    limpia = r.vozdir / "grabacion_limpia.wav"
    ff("-i", Path(a.audio).resolve(), "-ac", 1, "-ar", SR, "-af",
       "highpass=f=70,afftdn=nf=-25,loudnorm=I=-18:TP=-2:LRA=7", limpia)
    palabras = transcribir(limpia)
    texto = [normal(w)[0] if normal(w) else "" for w, _, _ in palabras]
    print(f"· {len(palabras)} palabras transcritas")
    cursor = 0
    for l in v["lineas"]:
        objetivo = normal(l["dice"])
        n = len(objetivo)
        mejor = (0, None)
        # la última vez que dice la frase (si repitió por un error, vale la repetición)
        for i in range(cursor, len(palabras)):
            for largo in (n - 1, n, n + 1):
                j = i + max(largo, 1)
                if j > len(palabras):
                    continue
                nota = difflib.SequenceMatcher(None, [cercana(w, objetivo) for w in texto[i:j]], objetivo).ratio()
                if nota >= mejor[0] - 0.02 and nota > 0.6:
                    mejor = (nota, (i, j))
        if not mejor[1]:
            print(f"   ⚠ [{l['n']}] no encontré «{l['dice']}» en la grabación")
            l.pop("resultado", None)  # se clona más abajo
            continue
        i, j = mejor[1]
        # la primera palabra dicha distinta ("Quizás" por "Quizá") también es parte de la frase
        while i > cursor and objetivo and texto[i] != objetivo[0] and \
                difflib.SequenceMatcher(None, texto[i - 1], objetivo[0]).ratio() >= 0.75:
            i -= 1
        cursor = j
        ini, fin_t = max(palabras[i][1] - 0.06, 0), palabras[j - 1][2] + 0.18
        # habla de corrido: el corte no puede llevarse la palabra vecina ("lunes y" → "lunes")
        if i > 0:
            ini = max(ini, palabras[i - 1][2] + 0.02)
        if j < len(palabras):
            fin_t = min(fin_t, palabras[j][1] - 0.02)
        corte = r.vozdir / f"l{l['n']:02d}_grabada.wav"
        # -ss/-t antes de -i: el corte empieza en 0 y el fundido final cae al final del corte
        # (con -ss después de -i el filtro ve el tiempo de la grabación entera y silencia la frase)
        ff("-ss", f"{ini:.3f}", "-t", f"{fin_t - ini:.3f}", "-i", limpia,
           "-af", "afade=t=out:st=%.3f:d=0.08" % (fin_t - ini - 0.08), corte)
        cand = [{"toma": 1, "archivo": rel(corte), "oido": " ".join(w for w, _, _ in palabras[i:j]),
                 "parecido": round(mejor[0], 2), "dur": round(fin_t - ini, 2)}]
        print(f"[{l['n']}] {ini:.2f}→{fin_t:.2f} s · {mejor[0]:.0%} · «{cand[0]['oido']}»")
        l["resultado"] = elegir(r, v, dict(l, toma=1), cand)
        l["resultado"]["origen"] = "grabada"
    r.guardar(v)

    # Decisión de Daniela (15-12): si una frase no la dijo tal cual está en pantalla (o no está en la
    # grabación), se clona con su voz el texto exacto, en habla chilena, sin preguntarle.
    # Una línea "aprobada" o con "toma" fijada a mano no se toca.
    distintas = [l for l in v["lineas"] if not l.get("aprobada") and not l.get("toma")
                 and (not l.get("resultado") or l["resultado"].get("parecido", 0) < EXACTA)]
    if distintas and not a.sin_clonar:
        muestra = RAIZ / v["muestra"]
        if not muestra.exists():  # sin muestra guardada: se toma de esta misma grabación (mismo micrófono)
            print(f"\n· no hay muestra de voz: la saco de esta grabación → {rel(muestra)}")
            cmd_muestra(argparse.Namespace(audio=str(limpia), destino=v["muestra"], max=20))
        print(f"\n· {len(distintas)} frase(s) no coinciden con la pantalla: se clonan con su voz "
              f"({', '.join(str(l['n']) for l in distintas)})")
        for l in distintas:
            dicho = (l.get("resultado") or {}).get("tomas", [{}])[0].get("oido", "—")
            res = clonar_linea(r, v, l, v["ajustes"]["tomas"])
            res["grabada_decia"] = dicho
            igualar_volumen(RAIZ / res["archivo"])
            r.guardar(v)
    cmd_estado(a)


EXACTA = 0.95  # bajo esto, la frase grabada no dice lo que está en pantalla


def igualar_volumen(wav):
    """La línea clonada queda al mismo volumen que la grabación limpia (-18 LUFS)."""
    tmp = wav.with_suffix(".tmp.wav")
    ff("-i", wav, "-af", "loudnorm=I=-18:TP=-2:LRA=7", "-ar", SR, tmp)
    tmp.replace(wav)


# ── mezclar ────────────────────────────────────────────────────────────────
def cmd_mezclar(a):
    necesita_venv()
    import librosa
    import numpy as np
    import pyloudnorm as pyln
    import soundfile as sf
    r = Reel(a.carpeta)
    v = r.cargar()
    total = float(r.cfg["duracion"])
    pista = np.zeros(int(total * SR), dtype=np.float32)
    faltan, mudas = [], []
    for l in v["lineas"]:
        res = l.get("resultado")
        if not res or not (RAIZ / res["archivo"]).exists():
            faltan.append(l["n"])
            continue
        y, _ = librosa.load(str(RAIZ / res["archivo"]), sr=SR)
        nivel = 20 * np.log10(np.sqrt(np.mean(y ** 2)) + 1e-9)
        if nivel < -50:  # una frase en silencio es un error del corte, nunca algo que se mezcla
            mudas.append(f"{l['n']} ({nivel:.0f} dB)")
        i = int((l["desde"] + ajuste(v, l, "retraso")) * SR)
        y = y[: max(len(pista) - i, 0)]
        pista[i:i + len(y)] += y
    if faltan:
        print(f"⚠ líneas sin voz: {faltan}")
    if mudas:
        sys.exit(f"✗ estas líneas están en silencio: {', '.join(mudas)}. Vuelve a cortarlas o generarlas antes de mezclar.")
    medidor = pyln.Meter(SR)
    pista = pyln.normalize.loudness(pista, medidor.integrated_loudness(pista), v["ajustes"]["lufs"])
    pico = np.abs(pista).max()
    if pico > 0.89:  # techo ≈ -1 dBFS
        pista *= 0.89 / pico
    wav = r.vozdir / f"{r.nombre}_voz.wav"
    sf.write(str(wav), pista, SR)
    ff("-i", wav, "-b:a", "160k", r.vozdir / f"{r.nombre}_voz_escuchar.mp3")
    print(f"✓ pista de voz: {rel(wav)} ({total:.1f} s, {v['ajustes']['lufs']} LUFS)")
    if a.solo_audio:  # Daniela escucha primero; el video se mezcla cuando aprueba
        return

    for sufijo in ("1080", "720p"):
        video = Path(a.video) if (a.video and sufijo == "1080") else r.salida / f"{r.nombre}_final_{sufijo}.mp4"
        if not video.exists():
            print(f"· no hay video {rel(video)} todavía: renderiza el reel y vuelve a mezclar")
            continue
        out = r.salida / f"{r.nombre}_con_voz_{sufijo}.mp4"
        ff("-i", video, "-i", wav, "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy",
           "-c:a", "aac", "-b:a", "192k", "-ar", SR, "-t", f"{total:.3f}", "-movflags", "+faststart", out)
        print(f"✓ {rel(out)} ({duracion(out):.2f} s)")


# ── estado ─────────────────────────────────────────────────────────────────
def cmd_estado(a):
    r = Reel(a.carpeta)
    if not r.tabla.exists():
        sys.exit(f"✗ no existe {rel(r.tabla)}")
    v = json.loads(r.tabla.read_text())
    print(f"\n{v['reel']} · modo {v['modo']} · muestra {v['muestra']}")
    print(f"{'n':>2}  {'escena':<10} {'entra':>6} {'límite':>6} {'dur':>5} {'vel':>5} {'ok':>4}  dice")
    for l in v["lineas"]:
        res = l.get("resultado") or {}
        ok = "✓" if l.get("aprobada") else ("⚠" if res.get("avisos") else ("·" if res else "—"))
        print(f"{l['n']:>2}  {l['escena']:<10} {l['desde']:>6.2f} {l['limite']:>6.2f} "
              f"{res.get('duracion', 0):>5.2f} {res.get('acelerado', 1):>5.2f} {ok:>4}  {l['dice']}")
        for t in res.get("avisos", []):
            print(f"    ⚠ {t}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("muestra"); p.add_argument("audio"); p.add_argument("--destino"); p.add_argument("--max", type=float, default=20)
    p.set_defaults(f=cmd_muestra)
    p = sub.add_parser("preparar"); p.add_argument("carpeta"); p.set_defaults(f=cmd_preparar)
    p = sub.add_parser("generar"); p.add_argument("carpeta"); p.add_argument("--solo"); p.add_argument("--tomas", type=int)
    p.set_defaults(f=cmd_generar)
    p = sub.add_parser("grabacion"); p.add_argument("carpeta"); p.add_argument("audio")
    p.add_argument("--sin-clonar", action="store_true", help="no clonar las frases que no dijo tal cual")
    p.set_defaults(f=cmd_grabacion)
    p = sub.add_parser("mezclar"); p.add_argument("carpeta"); p.add_argument("--video")
    p.add_argument("--solo-audio", action="store_true", help="solo la pista y el MP3 de escucha, sin video"); p.set_defaults(f=cmd_mezclar)
    p = sub.add_parser("estado"); p.add_argument("carpeta"); p.set_defaults(f=cmd_estado)
    a = ap.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
