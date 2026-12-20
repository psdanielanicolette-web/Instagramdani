#!/usr/bin/env node
/*
 * Carruseles del feed: 9 láminas de 1080×1350 (tipográficas) a partir de feed/carruseles.json.
 *
 * Uso:
 *   node tools/carrusel.js                 # los 4 carruseles
 *   node tools/carrusel.js P02             # solo los que empiezan con ese id
 *
 * Salida: salida/<id>/lamina_01.png … lamina_09.png, lamina_01_original.png (portada con la
 * frase original de la hoja) y hoja_contacto.jpg (las 9 en grilla, para revisar de un vistazo).
 *
 * Sistema de color (pensado como el recorrido del método):
 *   1     portada, fondo del tablero del feed (rosado o blanco)
 *   2–7   escenas del día, blanco #FFFEFE (la experiencia fáctica)
 *   8     articulación, fondo de acento del eje (rosado en Ansiedad/Soledad, beige en Burnout/Identidad)
 *   9     cierre: la forma, en borgoña, mismo diseño que la tarjeta de firma
 * El borgoña #7D4F6A se reserva para la portada (el giro), la articulación y el cierre.
 */
const fs = require("fs");
const path = require("path");
const { chromium } = require("playwright");

const RAIZ = path.resolve(__dirname, "..");
const fuente = (f) => "data:font/woff2;base64," + fs.readFileSync(path.join(RAIZ, "video/public/fonts", f)).toString("base64");
const FONDOS = { blanco: "#FFFEFE", beige: "#EED3BB", rosado: "#F4D5DC" };
const W = 1080, H = 1350, M = 110;
const NEGRO = "#1A1A1A", GRIS = "#6B645D", BORGONA = "#7D4F6A";

// Comillas tipográficas y espacio duro antes de la última palabra (evita viudas).
const tipo = (s) =>
  s.replace(/"([^"]*)"/g, "“$1”").replace(/ — /g, "\u00A0— ").replace(/ (\S+)$/, "\u00A0$1")
   .replace(/(^|[\s.,])(\S{1,2}) /g, "$1$2\u00A0"); // palabras cortas (El, la, y, a) no quedan solas al final

const CSS = `
@font-face { font-family: "F"; src: url(${fuente("Fraunces-600.woff2")}) format("woff2"); font-weight: 600; }
@font-face { font-family: "F"; src: url(${fuente("Fraunces-500-italic.woff2")}) format("woff2"); font-style: italic; font-weight: 500; }
@font-face { font-family: "I"; src: url(${fuente("Inter-500.woff2")}) format("woff2"); font-weight: 500; }
html, body { margin: 0; width: ${W}px; height: ${H}px; overflow: hidden; }
body { position: relative; -webkit-font-smoothing: antialiased; }
.txt { position: absolute; left: ${M}px; width: ${W - 2 * M}px; top: 0; height: ${H - 220}px;
  display: flex; flex-direction: column; justify-content: center; text-align: left; }
.a, .b { text-wrap: balance; }
.a { font-family: "F"; font-weight: 600; color: ${NEGRO}; letter-spacing: -0.01em; }
.b { font-family: "F"; font-style: italic; font-weight: 500; letter-spacing: -0.005em; }
.pie { position: absolute; left: ${M}px; right: ${M}px; bottom: 92px; display: flex; align-items: center; justify-content: space-between; }
.prog { display: flex; gap: 8px; }
.prog i { display: block; width: 26px; height: 3px; border-radius: 2px; background: ${GRIS}; opacity: .25; }
.prog i.on { background: ${BORGONA}; opacity: .9; }
.usr { font-family: "I"; font-weight: 500; font-size: 24px; letter-spacing: .02em; color: ${GRIS}; }
.cierre { position: absolute; left: 120px; width: ${W - 240}px; top: 600px; transform: translateY(-50%); text-align: center; color: ${BORGONA}; }
.cierre .frase { font-family: "F"; font-style: italic; font-weight: 500; font-size: 70px; line-height: 1.32; }
.cierre .linea { width: 64px; height: 2px; background: ${BORGONA}; opacity: .55; margin: 56px auto 40px; }
.cierre .cta { font-family: "I"; font-weight: 500; font-size: 32px; letter-spacing: .01em; opacity: .85; margin-bottom: 22px; }
.cierre .usr2 { font-family: "I"; font-weight: 500; font-size: 44px; letter-spacing: .02em; }
`;

const pie = (n, usuario, conUsuario = true) =>
  `<div class="pie"><div class="prog">${Array.from({ length: 9 }, (_, i) => `<i class="${i + 1 === n ? "on" : ""}"></i>`).join("")}</div>${
    conUsuario ? `<div class="usr">${usuario}</div>` : ""}</div>`;

function lamina({ fondo, a, b, tam, colorB, n, usuario, sep = 0.5 }) {
  return `<!doctype html><html><head><meta charset="utf-8"><style>${CSS}</style></head>
<body style="background:${fondo}"><div class="txt">
<div class="a" style="font-size:${tam}px;line-height:1.24">${tipo(a)}</div>
<div class="b" style="font-size:${tam}px;line-height:1.28;color:${colorB};margin-top:${Math.round(tam * sep)}px">${tipo(b)}</div>
</div>${pie(n, usuario)}</body></html>`;
}

function cierre({ fondo, frase, cta, usuario }) {
  const [f1, f2] = frase.split(/(?<=\.) /);
  return `<!doctype html><html><head><meta charset="utf-8"><style>${CSS}</style></head>
<body style="background:${fondo}"><div class="cierre">
<div class="frase">${tipo(f1)}<br>${tipo(f2)}</div><div class="linea"></div>
<div class="cta">${cta}</div><div class="usr2">${usuario}</div></div>${pie(9, usuario, false)}</body></html>`;
}

async function foto(nav, html, out) {
  const p = await nav.newPage({ viewport: { width: W, height: H } });
  await p.setContent(html);
  await p.evaluate(() => document.fonts.ready);
  await p.screenshot({ path: out });
  await p.close();
}

async function hojaContacto(nav, archivos, titulo, out) {
  const img = (f) => "data:image/png;base64," + fs.readFileSync(f).toString("base64");
  const p = await nav.newPage({ viewport: { width: 1800, height: 2120 } });
  await p.setContent(`<html><body style="margin:0;background:#D9D6D0;font-family:sans-serif">
<div style="padding:30px 40px 0;font:600 30px sans-serif;color:#333">${titulo}</div>
<div style="display:grid;grid-template-columns:repeat(3,540px);gap:30px;padding:24px 45px">
${archivos.map((f, i) => `<div><img src="${img(f)}" style="width:540px;height:675px;display:block;box-shadow:0 2px 8px rgba(0,0,0,.15)">
<div style="font:500 20px sans-serif;color:#444;margin-top:4px">${i + 1}</div></div>`).join("")}</div></body></html>`);
  await p.screenshot({ path: out, type: "jpeg", quality: 88, fullPage: true });
  await p.close();
}

(async () => {
  const datos = JSON.parse(fs.readFileSync(path.join(RAIZ, "feed/carruseles.json"), "utf8"));
  const filtro = process.argv[2];
  const nav = await chromium.launch();
  for (const c of datos.carruseles) {
    if (filtro && !c.id.startsWith(filtro)) continue;
    const dir = path.join(RAIZ, "salida", c.id);
    fs.mkdirSync(dir, { recursive: true });
    const u = datos.usuario;
    const archivos = [];
    const out = (n, suf = "") => path.join(dir, `lamina_${String(n).padStart(2, "0")}${suf}.png`);

    // 1 · portada (y su alternativa con la frase original)
    for (const [p, suf, tam] of [[c.portada, "", 100], [c.portada_original, "_original", 84]]) {
      await foto(nav, lamina({ fondo: FONDOS[c.fondo_portada], a: p.a, b: p.b, tam, colorB: BORGONA, n: 1, usuario: u, sep: 0.3 }), out(1, suf));
    }
    archivos.push(out(1));

    // 2–8 · escenas (blanco) y articulación (acento)
    for (const [i, l] of c.laminas.entries()) {
      const n = i + 2, art = n === 8;
      await foto(nav, lamina({
        fondo: art ? FONDOS[c.acento] : FONDOS.blanco, a: l.a, b: l.b, tam: art ? 66 : 72,
        colorB: art ? BORGONA : NEGRO, n, usuario: u,
      }), out(n));
      archivos.push(out(n));
    }

    // 9 · cierre
    await foto(nav, cierre({ fondo: FONDOS[c.acento], frase: c.cierre, cta: datos.cta, usuario: u }), out(9));
    archivos.push(out(9));

    await hojaContacto(nav, archivos, `${c.id} · ${c.eje} · ${c.dia}`, path.join(dir, "hoja_contacto.jpg"));
    console.log(dir);
  }
  await nav.close();
})();
