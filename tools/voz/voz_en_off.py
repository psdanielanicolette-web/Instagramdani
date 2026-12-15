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
    "intensidad": 0.45,     # exaggeration de Chatterbox: 0,3-0,5 = tono de sesión, sin dramatismo
    "pausa": 0.6,           # cfg_weight: más alto = sigue más el acento de la muestra y habla más rápido
    "temperatura": 0.75,
    "tomas": 6,
    "retraso": 0.15,        # la voz entra 0,15 s después que la primera palabra en pantalla
    "max_acelerar": 1.10,   # para hacerla caber: nunca más de 10 % (se nota)
    "lufs": -16.0,
    "semilla": 7,
    "igualar_ritmo": True,   # la toma clonada habla a las sílabas por segundo de Daniela (habla chilena: rápida)
    "pausa_max": 0.22,       # pausas internas del clon más largas que esto se acortan (el clon se detiene de más)
    "igualar_timbre": False, # probado el 15-12: igualar la ecualización bajaba el parecido 2-3 puntos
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
        # "es" escrito "eh" se lee como muletilla ("No, eh, que…"; prueba del 15-12): las palabras
        # de dos letras quedan como están
        if len(re.sub(r"[^a-záéíóúñ]", "", p.lower())) <= 2:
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


# ── voz chilena: que la frase clonada no se distinga de sus frases reales ───
def silabas(texto):
    """Sílabas aproximadas en español: grupos de vocales (alcanza para medir el ritmo)."""
    return max(len(re.findall(r"[aeiouáéíóúü]+", " ".join(normal(texto)))), 1)


def clips_reales(r, v, excluir=()):
    """Frases de Daniela grabadas de verdad en este reel (sus cortes), menos las que se rehacen."""
    clips = []
    for l in v["lineas"]:
        p = r.vozdir / f"l{l['n']:02d}_grabada.wav"
        res = l.get("resultado") or {}
        if l["n"] in excluir or not p.exists() or res.get("parecido", 0) < 0.85:
            continue
        clips.append((p, (res.get("tomas") or [{}])[0].get("oido") or l["dice"]))
    return clips


def armar_muestra_reel(r, reales):
    """El motor toma el acento y la entonación de los primeros 6 s de la muestra y el timbre de 10 s:
    esos segundos son sus frases reales de este mismo reel, en orden, con pausas cortas."""
    import numpy as np
    import librosa
    import soundfile as sf
    partes, total = [], 0.0
    for p, _ in reales:
        y, _ = librosa.load(str(p), sr=24000)
        partes += [y, np.zeros(int(0.25 * 24000), dtype=np.float32)]
        total += len(y) / 24000 + 0.25
        if total >= 10.5:
            break
    destino = RAIZ / "assets" / "voz" / f"muestra_{r.nombre}.wav"
    destino.parent.mkdir(parents=True, exist_ok=True)
    sf.write(str(destino), np.concatenate(partes)[: int(10.5 * 24000)], 24000)
    return destino


def perfil_voz(reales, tts):
    """Su ritmo (sílabas/s), su huella de voz y su ecualización promedio en este reel."""
    import numpy as np
    import librosa
    ritmos, audios = [], []
    for item in reales:
        p, texto = item if isinstance(item, tuple) else (item, None)
        y, _ = librosa.load(str(p), sr=24000)
        audios.append(y)
        if texto:
            y_t, _ = librosa.effects.trim(y, top_db=38)
            ritmos.append(silabas(texto) / max(len(y_t) / 24000, 0.3))
    todo = np.concatenate(audios)
    huella = tts.ve.embeds_from_wavs([librosa.resample(todo, orig_sr=24000, target_sr=16000)], sample_rate=16000)
    return {"ritmo": float(np.median(ritmos)) if ritmos else 0.0,
            "huella": huella.mean(axis=0) / np.linalg.norm(huella.mean(axis=0)),
            "espectro": espectro_medio(todo)}


def espectro_medio(y):
    import numpy as np
    import librosa
    S = np.abs(librosa.stft(y, n_fft=2048, hop_length=512)) ** 2
    activos = S.sum(axis=0) > np.percentile(S.sum(axis=0), 40)  # solo donde habla
    return np.sqrt(S[:, activos].mean(axis=1) + 1e-12)


def similitud(p, perfil, tts):
    import numpy as np
    import librosa
    y, _ = librosa.load(str(p), sr=16000)
    e = tts.ve.embeds_from_wavs([y], sample_rate=16000).mean(axis=0)
    return float(np.dot(e / np.linalg.norm(e), perfil["huella"]))


def igualar(p, linea, v, perfil):
    """Ritmo y ecualización de Daniela sobre la toma clonada (el tono no cambia)."""
    import numpy as np
    import librosa
    import soundfile as sf
    import scipy.ndimage as nd
    y, sr = librosa.load(str(p), sr=24000)
    if v["ajustes"].get("igualar_timbre", True):
        corr = perfil["espectro"] / espectro_medio(y)
        corr = nd.uniform_filter1d(corr, 24)                       # curva suave, sin coloraciones
        corr = np.clip(corr / np.median(corr), 10 ** (-6 / 20), 10 ** (6 / 20))  # ±6 dB como máximo
        D = librosa.stft(y, n_fft=2048, hop_length=512)
        y = librosa.istft(D * corr[:, None], hop_length=512, length=len(y))
    sf.write(str(p), y, sr)
    pmax = v["ajustes"].get("pausa_max", 0.22)
    if pmax:  # el clon deja silencios largos entre palabras; ella habla de corrido
        tmp = p.with_suffix(".pausas.wav")
        ff("-i", p, "-af", f"silenceremove=stop_periods=-1:stop_duration={pmax}:stop_threshold=-42dB:stop_silence={pmax}", tmp)
        tmp.replace(p)
    if v["ajustes"].get("igualar_ritmo", True) and perfil["ritmo"]:
        propio = silabas(linea.get("pronuncia") or linea["dice"]) / max(duracion(p) - 0.08, 0.3)
        factor = float(np.clip(perfil["ritmo"] / propio, 0.9, 1.3))
        if abs(factor - 1) > 0.02:
            tmp = p.with_suffix(".ritmo.wav")
            ff("-i", p, "-af", f"atempo={factor:.3f}", tmp)
            tmp.replace(p)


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
    pedidas = lineas_pedidas(v, a.solo)
    ctx = contexto_clon(r, v, {l["n"] for l in pedidas}, a.muestra_reel)
    for l in pedidas:
        clonar_linea(r, v, l, tomas, ctx)
        r.guardar(v)  # se guarda línea a línea: si se corta, no se pierde lo hecho
    cmd_estado(a)


def contexto_clon(r, v, excluir=(), muestra_reel=False):
    """Motor, muestra y perfil de su voz (ritmo, timbre) para clonar las líneas de un reel."""
    tts = modelos()["tts"]
    reales = clips_reales(r, v, excluir=excluir)
    # probado el 15-12: una muestra continua (su lectura de corrido) da más parecido (≈90 %) que unir
    # frases sueltas del reel (≈84 %); por eso la del reel es solo una opción
    if reales and muestra_reel:
        muestra_rel = armar_muestra_reel(r, reales)
        print(f"· muestra del propio reel: {rel(muestra_rel)} ({len(reales)} frases reales de Daniela)")
    else:
        muestra_rel = RAIZ / v["muestra"]
    perfil = perfil_voz(reales or [muestra_rel], tts)
    print(f"· su ritmo en este reel: {perfil['ritmo']:.1f} sílabas por segundo")
    return {"tts": tts, "muestra": muestra_rel, "perfil": perfil}


def clonar_linea(r, v, l, tomas, ctx):
    """Genera la línea con su voz clonada, en habla chilena y a su ritmo, y elige la mejor toma."""
    import torch
    import torchaudio as ta
    tts, perfil = ctx["tts"], ctx["perfil"]
    lee = pronunciacion(v, l)
    print(f"\n[{l['n']}] «{l['dice']}»  ({l['escena']}, {l['desde']}→{l['limite']} s)")
    if lee != l["dice"]:
        print(f"   habla: «{lee}»")
    candidatas = []
    for k in range(1, tomas + 1):
        torch.manual_seed(v["ajustes"]["semilla"] * 100 + l["n"] * 10 + k)
        wav = tts.generate(
            lee, language_id="es",
            audio_prompt_path=str(RAIZ / l["muestra"]) if l.get("muestra") else str(ctx["muestra"]),
            exaggeration=ajuste(v, l, "intensidad"), cfg_weight=ajuste(v, l, "pausa"),
            temperature=ajuste(v, l, "temperatura"))
        p = r.vozdir / f"l{l['n']:02d}_t{k}.wav"
        ta.save(str(p), wav, tts.sr)
        recortar_silencio(p)
        igualar(p, l, v, perfil)
        oido = " ".join(w for w, _, _ in transcribir(p))
        # se compara con el texto y con su pronunciación ("ehtoy" también es "estoy")
        nota = max(parecido(oido, l["dice"]), parecido(oido, lee))
        sim = similitud(p, perfil, tts)
        ritmo = silabas(l["dice"]) / max(duracion(p) - 0.08, 0.3)
        candidatas.append({"toma": k, "archivo": rel(p), "oido": oido, "clonada": True, "parecido": round(nota, 2),
                           "voz": round(sim, 3), "ritmo": round(ritmo, 1), "ritmo_ella": round(perfil["ritmo"], 1),
                           "dur": round(duracion(p), 2)})
        print(f"   toma {k}: texto {nota:.0%} · su voz {sim:.0%} · {ritmo:.1f} síl/s · {duracion(p):.1f} s · «{oido}»")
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
                                               round(c.get("voz", 0), 2) - 0.05 * abs(c.get("ritmo", 0) - c.get("ritmo_ella", 0)),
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
        ctx = contexto_clon(r, v, excluir={l["n"] for l in distintas})
        for l in distintas:
            dicho = (l.get("resultado") or {}).get("tomas", [{}])[0].get("oido", "—")
            res = clonar_linea(r, v, l, v["ajustes"]["tomas"], ctx)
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
        if abs(duracion(video) - total) > 0.1:  # video de otra versión de los tiempos: la voz quedaría corrida
            print(f"· {rel(video)} dura {duracion(video):.1f} s y el reel {total:.1f} s: renderiza con los tiempos nuevos y vuelve a mezclar")
            continue
        out = r.salida / f"{r.nombre}_con_voz_{sufijo}.mp4"
        ff("-i", video, "-i", wav, "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy",
           "-c:a", "aac", "-b:a", "192k", "-ar", SR, "-t", f"{total:.3f}", "-movflags", "+faststart", out)
        print(f"✓ {rel(out)} ({duracion(out):.2f} s)")


# ── compactar: frases en pantalla al ritmo de su voz ──────────────────────
def _mapa(puntos):
    """Función de tiempo por tramos: los puntos (viejo, nuevo) se unen con rectas."""
    puntos = sorted(set(puntos))
    def f(t):
        if t <= puntos[0][0]:
            return t - puntos[0][0] + puntos[0][1]
        for (a0, b0), (a1, b1) in zip(puntos, puntos[1:]):
            if t <= a1:
                return b0 + (t - a0) * (b1 - b0) / (a1 - a0) if a1 > a0 else b1
        return t - puntos[-1][0] + puntos[-1][1]
    return f


def cmd_compactar(a):
    """Cada frase queda en pantalla lo que dura su voz más lo justo para leerla; el respiro, la intro
    y el cierre de marca conservan su largo. Todo lo demás del reel se corre en la misma proporción."""
    r = Reel(a.carpeta)
    v = r.cargar()
    cfg = json.loads((r.dir / "reel.json").read_text())
    frases = cfg["frases"]
    cierre = cfg.get("cierre")
    firma = cfg.get("firma") or {}
    largo_firma = cfg["duracion"] - firma["desde"] if firma.get("desde") else 0
    voz = {l["pantalla"]: (l.get("resultado") or {}).get("duracion") for l in v["lineas"]}
    clave = lambda t: " ".join(normal(t))
    voz = {clave(k): d for k, d in voz.items()}

    def en_pantalla(texto, d, minimo):
        palabras = len(texto.split())
        lectura = 0.12 * (palabras - 1) + 0.65 + 0.28 * palabras + 0.5   # entra palabra a palabra + leerla
        con_voz = (0.15 + d + 0.9) if d else lectura                      # la voz termina antes del fundido
        return round(max(lectura, con_voz, minimo), 1)

    puntos, t, nuevas = [(0.0, 0.0)], frases[0]["desde"], []
    for i, f in enumerate(frases):
        if i:
            hueco = f["desde"] - frases[i - 1]["hasta"]
            t += min(hueco, a.respiro) if hueco > 1.5 else a.hueco     # respiro sin texto: se conserva
        dur = en_pantalla(f["texto"], voz.get(clave(f["texto"])), 2.0)
        puntos += [(f["desde"], round(t, 2)), (f["hasta"], round(t + dur, 2))]
        nuevas.append((f["texto"], f["desde"], f["hasta"], round(t, 2), round(t + dur, 2)))
        t += dur
    if cierre:
        t += a.hueco + 0.2
        puntos.append((cierre["desde"], round(t, 2)))
        dc = en_pantalla(cierre["texto"], voz.get(clave(cierre["texto"])), 3.4) + 0.5
        fin_cierre_viejo = firma.get("desde", cfg["duracion"])
        nuevas.append((cierre["texto"], cierre["desde"], fin_cierre_viejo, round(t, 2), round(t + dc, 2)))
        t += dc
    if firma.get("desde"):
        puntos.append((firma["desde"], round(t, 2)))
    total = round(round((t + largo_firma) * 30) / 30, 2)  # en cuadros exactos (30 fps)
    puntos.append((cfg["duracion"], total))
    f = _mapa(puntos)
    m = lambda x: round(f(x), 2)

    print(f"\n{r.nombre}: {cfg['duracion']:.1f} s → {total:.1f} s")
    print(f"{'frase':<48} {'antes':>11}   {'ahora':>11}")
    for texto, d0, h0, d1, h1 in nuevas:
        print(f"{texto[:47]:<48} {d0:5.1f}-{h0:5.1f}   {d1:5.1f}-{h1:5.1f}")
    if not a.aplicar:
        print("(propuesta: con --aplicar se escribe en reel.json y voz.json)")
        return total

    for fr in frases:
        fr["desde"], fr["hasta"] = m(fr["desde"]), m(fr["hasta"])
    if cierre:
        cierre["desde"] = m(cierre["desde"])
    if firma.get("desde"):
        firma["desde"] = m(firma["desde"])
    esc = cfg["escenas"]
    viejas = [(e["desde"], e["hasta"]) for e in esc]
    for k, e in enumerate(esc):
        d0, h0 = viejas[k]
        e["desde"] = m(d0) if k == 0 or viejas[k - 1][1] <= d0 else None
        if k + 1 < len(esc) and viejas[k + 1][0] < h0:   # fundido entre escenas: se conserva su largo
            c, ov = (h0 + viejas[k + 1][0]) / 2, h0 - viejas[k + 1][0]
            e["hasta"] = round(f(c) + ov / 2, 2)
            esc[k + 1]["_desde"] = round(f(c) - ov / 2, 2)
        else:
            e["hasta"] = m(h0)
        if e["desde"] is None:
            e["desde"] = e.pop("_desde")
        e.pop("_desde", None)
        for cam in e.get("camara") or []:
            if isinstance(cam, dict) and "t" in cam:
                cam["t"] = m(cam["t"])
        for cb in (e.get("dani") or {}).get("cambios", []):
            if isinstance(cb, dict) and "t" in cb:
                cb["t"] = m(cb["t"])
    for nombre, tiempos in (cfg.get("velo") or {}).items():
        if len(tiempos) == 2 and min(tiempos) >= 0:   # una veladura conserva su largo, centrada donde caía
            c, largo = f(sum(tiempos) / 2), tiempos[1] - tiempos[0]
            cfg["velo"][nombre] = [round(c - largo / 2, 2), round(c + largo / 2, 2)]
        else:
            cfg["velo"][nombre] = [m(x) if x >= 0 else x for x in tiempos]
    cfg["duracion"] = total
    cfg["_agil"] = f"tiempos compactados al ritmo de la voz de Daniela (15-12): antes {puntos[-1][0]} s"
    (r.dir / "reel.json").write_text(json.dumps(cfg, ensure_ascii=False, indent=1) + "\n")
    print(f"✓ reel.json actualizado ({total:.1f} s)")
    cmd_preparar(a)
    return total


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
    p.add_argument("--muestra-reel", action="store_true", help="usar como muestra sus frases reales del reel unidas")
    p.set_defaults(f=cmd_generar)
    p = sub.add_parser("grabacion"); p.add_argument("carpeta"); p.add_argument("audio")
    p.add_argument("--sin-clonar", action="store_true", help="no clonar las frases que no dijo tal cual")
    p.set_defaults(f=cmd_grabacion)
    p = sub.add_parser("mezclar"); p.add_argument("carpeta"); p.add_argument("--video")
    p.add_argument("--solo-audio", action="store_true", help="solo la pista y el MP3 de escucha, sin video"); p.set_defaults(f=cmd_mezclar)
    p = sub.add_parser("compactar"); p.add_argument("carpeta"); p.add_argument("--aplicar", action="store_true")
    p.add_argument("--hueco", type=float, default=0.35, help="pausa entre frases seguidas (s)")
    p.add_argument("--respiro", type=float, default=3.5, help="largo máximo del respiro sin texto (s)")
    p.set_defaults(f=cmd_compactar)
    p = sub.add_parser("estado"); p.add_argument("carpeta"); p.set_defaults(f=cmd_estado)
    a = ap.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
