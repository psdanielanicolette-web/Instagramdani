"""Genera un proyecto HyperFrames completo a partir de la tabla de un reel (reel.json).

Uso:  python3 tools/generar_reel_hf.py reels/r2-burnout/reel.json hyperframes/reel2v

Necesita en <salida>/assets/fondos/ las capas de los fondos (tools/capas_hf.py) y toma
las imágenes de Dani de video/public/dani/. Escribe:
  index.html               raíz: una escena por host + la capa de textos
  compositions/<id>.html   cada escena: fondo, elementos vivos, Dani, vapor, cámara, velo
  compositions/textos.html frases palabra por palabra, cierre, franja blanca e intro
Todo lo visible es función del tiempo (contrato HyperFrames).
"""
import json
import shutil
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent

COMUN_JS = r"""
const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
const io3 = (x) => (x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2);
const io2 = (x) => (x < 0.5 ? 2 * x * x : 1 - Math.pow(-2 * x + 2, 2) / 2);
const kk = (t, a, b) => clamp((t - a) / (b - a), 0, 1);
function claves(t, ks) {
  if (t <= ks[0].t) return ks[0];
  for (let i = 1; i < ks.length; i++) {
    if (t <= ks[i].t) {
      const p = io3(kk(t, ks[i - 1].t, ks[i].t));
      const a = ks[i - 1], b = ks[i];
      return { x: a.x + (b.x - a.x) * p, y: a.y + (b.y - a.y) * p, z: a.z + (b.z - a.z) * p };
    }
  }
  return ks[ks.length - 1];
}
"""


def escena_html(e: dict, cfg: dict, capas: dict) -> str:
    sid = e["id"]
    fondo = capas[e["fondo"]]
    vivos = sorted(fondo["vivos"], key=lambda v: ["sol", "cortina", "planta", "pano"].index(v["tipo"]))
    d = e["dani"]
    capas_dani = [d["imagenes"][0]] + [d["imagenes"][c["a"]] for c in d["cambios"]]
    imgs_vivos = "\n".join(
        f'<img id="{sid}-v{i}" class="{sid}-l" src="assets/fondos/{v["png"]}" alt="" '
        f'style="left:{v["x"]}px;top:{v["y"]}px;width:{v["w"]}px;height:{v["h"]}px" />'
        for i, v in enumerate(vivos)
    )
    imgs_dani = "\n".join(
        f'<img id="{sid}-d{i}" src="assets/dani/{src}" alt="" />' for i, src in enumerate(capas_dani)
    )
    haz = ""
    if e.get("haz"):
        haz = f"""<svg class="{sid}-l" style="left:0;top:0" width="1080" height="1920" viewBox="0 0 1080 1920">
  <defs><linearGradient id="{sid}-hg" x1="1" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#FBF0DC" stop-opacity="0.95"/><stop offset="1" stop-color="#FBF0DC" stop-opacity="0.15"/>
  </linearGradient><filter id="{sid}-hb"><feGaussianBlur stdDeviation="10"/></filter></defs>
  <polygon id="{sid}-haz" points="{e['haz']['puntos']}" fill="url(#{sid}-hg)" filter="url(#{sid}-hb)"/>
</svg>"""
    pp_src = e.get("primerplano")
    if pp_src is True:
        pp_src = "primerplano.png"
    pp = f'<img class="{sid}-l" src="assets/fondos/{pp_src}" alt="" style="left:0;top:0;width:1080px;height:1920px" />' if pp_src else ""
    vapores = "".join(f'<polyline id="{sid}-vap{i}" fill="none" stroke="url(#{sid}-vg)" stroke-linecap="round" />' for i in range(len(e["vapor"])))
    data = {
        "desde": e["desde"], "hasta": e["hasta"], "entrada": e["entrada"], "salida": e["salida"],
        "camara": e["camara"], "deriva": e.get("deriva", 4), "cambios": d["cambios"],
        "k": d["k"], "x": d["x"], "y": d["y"], "respira": d["respira"],
        "vivos": [v["tipo"] for v in vivos], "vapor": e["vapor"], "haz": e.get("haz"), "velo": cfg["velo"],
    }
    dur = round(e["hasta"] - e["desde"], 3)
    return f"""<template>
  <style>
    #root {{ position: absolute; inset: 0; overflow: hidden; }}
    #{sid}-wrap {{ position: absolute; inset: 0; }}
    #{sid}-cam {{ position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; transform-origin: 0 0; }}
    .{sid}-l {{ position: absolute; display: block; }}
    #{sid}-dani {{ position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; transform-origin: 50% 100%; }}
    #{sid}-dani img {{ position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; }}
    #{sid}-velo {{ position: absolute; inset: 0; background: #eadccb; mix-blend-mode: multiply; opacity: 0; }}
  </style>
  <div id="root" data-composition-id="{sid}" data-width="1080" data-height="1920">
    <div id="{sid}-wrap">
      <div id="{sid}-cam">
        <img class="{sid}-l" src="assets/fondos/{fondo['base']}" alt="" style="left:0;top:0;width:1080px;height:1920px" />
        {haz}
        {imgs_vivos}
        <div id="{sid}-dani">
          {imgs_dani}
        </div>
        {pp}
        <svg class="{sid}-l" style="left:0;top:0" width="1080" height="1920" viewBox="0 0 1080 1920">
          <defs><linearGradient id="{sid}-vg" x1="0" y1="1" x2="0" y2="0">
            <stop offset="0" stop-color="#2D2825" stop-opacity="0.6"/><stop offset="1" stop-color="#2D2825" stop-opacity="0"/>
          </linearGradient></defs>
          {vapores}
        </svg>
      </div>
      <div id="{sid}-velo"></div>
    </div>
  </div>
  <script>
    (() => {{
      const E = {json.dumps(data)};
      const $ = (id) => document.getElementById(id);
      {COMUN_JS}
      function render(tl) {{
        const t = tl + E.desde; // tiempo absoluto del reel
        // fundidos de entrada y salida, coordinados con el texto
        let o = 1;
        if (E.entrada > 0) o = Math.min(o, kk(t, E.desde, E.desde + E.entrada));
        if (E.salida > 0) o = Math.min(o, 1 - kk(t, E.hasta - E.salida, E.hasta));
        $("{sid}-wrap").style.opacity = o;
        // cámara lenta con deriva leve
        const c = claves(t, E.camara);
        const z = Math.min(1.3, c.z);
        const tx = clamp(540 - c.x * z, 1080 - 1080 * z, 0) + Math.sin(t * 0.7) * E.deriva;
        const ty = clamp(960 - c.y * z, 1920 - 1920 * z, 0) + Math.cos(t * 0.53) * E.deriva * 0.6;
        $("{sid}-cam").style.transform = `translate(${{tx}}px, ${{ty}}px) scale(${{z * 1.012}})`;
        // Dani: cambios de pose con fundido + respiración
        let ultima = 0;
        const ps = E.cambios.map((cb) => kk(t, cb.t, cb.t + (cb.dur || 0.9)));
        ps.forEach((p, i) => {{ if (p >= 1) ultima = i + 1; }});
        $("{sid}-d0").style.opacity = ultima === 0 ? 1 : 0;
        ps.forEach((p, i) => {{ $(`{sid}-d${{i + 1}}`).style.opacity = i + 1 < ultima ? 0 : p; }});
        const r = E.respira ? 1 + 0.0045 * Math.sin((t / 4.2) * Math.PI * 2) : 1;
        $("{sid}-dani").style.transform = `translate(${{E.x}}px, ${{E.y}}px) scale(${{E.k}}) scaleY(${{r}})`;
        // elementos vivos del fondo
        E.vivos.forEach((tipo, i) => {{
          const el = $(`{sid}-v${{i}}`);
          if (tipo === "cortina") {{
            el.style.transformOrigin = "50% 0%";
            el.style.transform = `skewX(${{1.4 * Math.sin((2 * Math.PI * t) / 6.5 + i) + 0.4 * Math.sin((2 * Math.PI * t) / 3.1)}}deg)`;
          }} else if (tipo === "planta") {{
            el.style.transformOrigin = "50% 100%";
            el.style.transform = `skewX(${{1.2 * Math.sin((2 * Math.PI * t) / 6 + i)}}deg)`;
          }} else if (tipo === "pano") {{
            el.style.transformOrigin = "50% 0%";
            el.style.transform = `rotate(${{3 * Math.sin((2 * Math.PI * t) / 5.5)}}deg)`;
          }} else if (tipo === "sol") {{
            el.style.opacity = 0.93 + 0.07 * Math.sin((2 * Math.PI * t) / 6.5);
          }}
        }});
        if (E.haz) {{
          const v = E.haz.viaje;
          const dx = v ? v[2] * kk(t, v[0], v[1]) : 0;
          const h = $("{sid}-haz");
          h.setAttribute("transform", `translate(${{dx}},0)`);
          h.setAttribute("opacity", (E.haz.intensidad * (1 + 0.05 * Math.sin((2 * Math.PI * t) / 6.5))).toFixed(3));
        }}
        // vapor: un hilo ondulado que sube
        E.vapor.forEach((vp, i) => {{
          const el = $(`{sid}-vap${{i}}`);
          if (t < vp.desde) {{ el.setAttribute("points", ""); return; }}
          const s = vp.escala, alto = 150 * s, pts = [];
          for (let j = 0; j <= 24; j++) {{
            const q = j / 24;
            pts.push(`${{(vp.x + Math.sin(q * 7 - t * 1.6) * 7 * s * (0.3 + q)).toFixed(1)}},${{(vp.y - q * alto).toFixed(1)}}`);
          }}
          el.setAttribute("points", pts.join(" "));
          el.setAttribute("stroke-width", 2 * s);
          el.setAttribute("opacity", (0.85 + 0.15 * Math.sin(t * 0.9)).toFixed(3));
        }});
        // veladura cálida: apagón, mundo interno y cierre (nunca gris)
        const V = E.velo;
        const ap = t < V.apagon[1] ? kk(t, V.apagon[0], V.apagon[1]) : 1 - kk(t, V.apagon[1], V.apagon[2]);
        const vi = kk(t, V.interno[0], V.interno[1]);
        const vc = kk(t, V.cierre[0], V.cierre[1]);
        $("{sid}-velo").style.opacity = Math.max(0.3 * ap, 0.2 * vi + 0.12 * vc).toFixed(3);
      }}
      const tl = gsap.timeline({{ paused: true }});
      const reloj = {{ t: 0 }};
      tl.to(reloj, {{ t: {dur}, duration: {dur}, ease: "none", onUpdate: () => render(reloj.t) }}, 0);
      render(0);
      window.__timelines["{sid}"] = tl;
    }})();
  </script>
</template>
"""


def textos_html(cfg: dict) -> str:
    frases = cfg["frases"]
    cierre = cfg["cierre"]
    dur = cfg["duracion"]
    divs = []
    for i, f in enumerate(frases):
        palabras = "".join(f'<span class="p">{w}</span>' for w in f["texto"].split())
        divs.append(
            f'<div id="tx-f{i}" class="clip tx-frase" data-start="{f["desde"]}" data-duration="{round(f["hasta"] - f["desde"], 3)}" data-track-index="1"><div class="in">{palabras}</div></div>'
        )
    pc = "".join(f'<span class="p">{w}</span>' for w in cierre["texto"].split())
    divs.append(
        f'<div id="tx-cierre" class="clip tx-frase tx-cierre" data-start="{cierre["desde"]}" data-duration="{round(dur - cierre["desde"], 3)}" data-track-index="1"><div class="in">{pc}</div></div>'
    )
    anim = []
    for i, f in enumerate(frases):
        anim.append(f'tl.fromTo("#tx-f{i} .p", {{opacity: 0, y: 18}}, {{opacity: 1, y: 0, duration: 0.65, ease: "power3.out", stagger: 0.12}}, {f["desde"]});')
        anim.append(f'tl.fromTo("#tx-f{i} .in", {{opacity: 1}}, {{opacity: 0, duration: 0.8, ease: "power1.in"}}, {round(f["hasta"] - 0.8, 3)});')
    anim.append(f'tl.fromTo("#tx-cierre .p", {{opacity: 0, y: 18}}, {{opacity: 1, y: 0, duration: 0.65, ease: "power3.out", stagger: 0.12}}, {cierre["desde"]});')
    intro = (RAIZ / "tools" / "plantillas_hf" / "intro.html").read_text()
    return f"""<template>
  <style>
    @font-face {{ font-family: "Fraunces"; src: url("assets/fonts/Fraunces-600.woff2") format("woff2"); font-weight: 600; }}
    #root {{ position: absolute; inset: 0; pointer-events: none; }}
    #tx-blanco {{ position: absolute; left: 0; top: 0; width: 1080px; height: 820px;
      background: linear-gradient(to bottom, #fffefe 0px, #fffefe 600px, rgba(255,254,254,0) 800px); }}
    .tx-frase {{ position: absolute; left: 92px; top: 300px; width: 800px; font-family: "Fraunces", serif; font-weight: 600;
      font-size: 76px; line-height: 1.4; color: #1a1a1a; text-align: left; }}
    .tx-cierre {{ color: #7d4f6a; }}
    .tx-frase .p {{ display: inline-block; margin-right: 0.25em; opacity: 0; }}
  </style>
  <div id="root" data-composition-id="textos" data-width="1080" data-height="1920">
    <div id="tx-blanco"></div>
    {''.join(divs)}
    {intro}
  </div>
  <script>
    (() => {{
      const tl = gsap.timeline({{ paused: true }});
      {chr(10).join('      ' + a for a in anim)}
      window.__intro && window.__intro(tl);
      window.__timelines["textos"] = tl;
    }})();
  </script>
</template>
"""


def index_html(cfg: dict) -> str:
    hosts = []
    for i, e in enumerate(cfg["escenas"]):
        dur = round(e["hasta"] - e["desde"], 3)
        hosts.append(
            f'<div id="{e["id"]}" data-composition-id="{e["id"]}" data-composition-src="compositions/{e["id"]}.html" '
            f'data-start="{e["desde"]}" data-duration="{dur}" data-track-index="{i % 2}" data-track-kind="graphics" '
            f'data-width="1080" data-height="1920" style="z-index:{i + 1}"></div>'
        )
    hosts.append(
        f'<div id="textos" data-composition-id="textos" data-composition-src="compositions/textos.html" data-start="0" '
        f'data-duration="{cfg["duracion"]}" data-track-index="2" data-track-kind="graphics" data-width="1080" data-height="1920" style="z-index:50"></div>'
    )
    return f"""<!doctype html>
<html lang="es">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: 1080px; height: 1920px; overflow: hidden; background: #fffefe; }}
    </style>
  </head>
  <body>
    <!-- {cfg['titulo']} · generado por tools/generar_reel_hf.py desde la tabla del reel -->
    <div id="root" data-composition-id="main" data-start="0" data-duration="{cfg['duracion']}" data-width="1080" data-height="1920">
      {chr(10).join('      ' + h for h in hosts)}
    </div>
    <script>
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
"""


def main(cfg_path: str, out: str) -> None:
    cfg = json.loads(Path(cfg_path).read_text())
    o = Path(out)
    (o / "compositions").mkdir(parents=True, exist_ok=True)
    (o / "assets" / "dani").mkdir(parents=True, exist_ok=True)
    (o / "assets" / "fonts").mkdir(parents=True, exist_ok=True)
    capas = json.loads((o / "assets" / "fondos" / "capas.json").read_text())
    usadas = {img for e in cfg["escenas"] for img in e["dani"]["imagenes"]}
    for img in usadas:
        shutil.copy(RAIZ / "video" / "public" / "dani" / img, o / "assets" / "dani" / img)
    shutil.copy(RAIZ / "video" / "public" / "fonts" / "Fraunces-600.woff2", o / "assets" / "fonts" / "Fraunces-600.woff2")
    for e in cfg["escenas"]:
        (o / "compositions" / f"{e['id']}.html").write_text(escena_html(e, cfg, capas))
    (o / "compositions" / "textos.html").write_text(textos_html(cfg))
    (o / "index.html").write_text(index_html(cfg))
    print("proyecto HyperFrames:", o, "·", len(cfg["escenas"]), "escenas ·", len(cfg["frases"]), "frases")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
