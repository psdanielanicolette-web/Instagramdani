#!/usr/bin/env node
/*
 * Carruseles del feed · diseño "hilo" (propuesta más llamativa).
 *
 * Una sola línea borgoña atraviesa las 9 láminas sin cortarse (al deslizar se ve continua):
 * es la misma tensión / ausencia / distancia repartida en las escenas del día. En la lámina 8
 * ("no son cosas distintas") el hilo se junta y en la 9 se enrolla, de afuera hacia adentro, en
 * la espiral de la marca con el punto al centro: lo disperso tiene una forma.
 * Sin nudos ni enredos (iconografía prohibida): una línea serena, con ondas suaves.
 *
 * Uso:  node tools/carrusel_hilo.js [P02]
 * Salida: salida/<id>/hilo/lamina_01.png … lamina_09.png, panorama.jpg y hoja_contacto.jpg
 * Textos: feed/carruseles.json (los mismos del diseño sobrio, tools/carrusel.js).
 */
const fs = require("fs");
const path = require("path");
const { chromium } = require("playwright");

const RAIZ = path.resolve(__dirname, "..");
const fuente = (f) => "data:font/woff2;base64," + fs.readFileSync(path.join(RAIZ, "video/public/fonts", f)).toString("base64");
const W = 1080, H = 1350, M = 110, N = 9;
// Paleta definitiva (docs/marca/paleta.md, 20-12): blanco, beige, salvia, oliva y negro; predomina el blanco.
const NEGRO = "#000000", GRIS = "#3F4A3A", BORGONA = "#3F4A3A"; // el hilo y los acentos pasan a oliva
const COL = {
  blanco: "#FFFEFE", beige: "#EED3BB", beige_suave: "#F7EADF", salvia: "#A9BAA0",
};

const tipo = (s) =>
  s.replace(/"([^"]*)"/g, "“$1”").replace(/ — /g, "\u00A0— ").replace(/ (\S+)$/, "\u00A0$1")
   .replace(/(^|[\s.,])(\S{1,2}) /g, "$1$2\u00A0");

// Recorrido del hilo: puntos cada media lámina, siempre bajo el texto, unidos con una curva
// continua (Catmull-Rom → Bézier) para que no haya quiebres en el borde entre láminas.
const ALTURAS = [1060, 1150, 1010, 1160, 1040, 1180, 990, 1140, 1030, 1170, 1000, 1150, 1050, 1120, 1020, 1100, 1060];
function hilo() {
  const pts = [[-200, 1080]].concat(ALTURAS.map((y, k) => [k * W / 2, y]));
  const cx = 8 * W + W / 2, cy = 1050, R = 190, vueltas = 2.6;
  // (el último punto es el borde de la lámina 9; desde ahí entra a la espiral)
  let d = `M ${pts[0][0]} ${pts[0][1]}`;
  for (let k = 0; k < pts.length - 1; k++) {
    const p0 = pts[Math.max(0, k - 1)], p1 = pts[k], p2 = pts[k + 1], p3 = pts[Math.min(pts.length - 1, k + 2)];
    d += ` C ${p1[0] + (p2[0] - p0[0]) / 6} ${p1[1] + (p2[1] - p0[1]) / 6}, ${p2[0] - (p3[0] - p1[0]) / 6} ${p2[1] - (p3[1] - p1[1]) / 6}, ${p2[0]} ${p2[1]}`;
  }
  // entra a la espiral subiendo (tangente vertical), sin ángulo
  const [ax, ay] = pts[pts.length - 1], [bx, by] = pts[pts.length - 2];
  d += ` C ${ax + (ax - bx) / 3} ${ay + (ay - by) / 3}, ${cx - R} ${cy + 140}, ${cx - R} ${cy}`;
  const pasos = 300;
  for (let k = 1; k <= pasos; k++) {
    const t = k / pasos, th = Math.PI + t * vueltas * 2 * Math.PI, r = R * (1 - t) + 8 * t;
    d += ` L ${(cx + r * Math.cos(th)).toFixed(1)} ${(cy + r * Math.sin(th)).toFixed(1)}`;
  }
  return { d, cx, cy };
}

function pagina(c, datos) {
  const fondos = [c.fondo_portada];
  for (let n = 2; n <= 7; n++) fondos.push("blanco"); // predomina el blanco
  fondos.push("beige_suave", "beige_suave");
  const { d, cx, cy } = hilo();
  const u = datos.usuario;

  const caja = (n, a, b, tam, colorB, sep = 0.42) => `
<div class="txt" style="left:${(n - 1) * W + M}px">
  <div class="a" style="font-size:${tam}px">${tipo(a)}</div>
  <div class="b" style="font-size:${tam}px;color:${colorB};margin-top:${Math.round(tam * sep)}px">${tipo(b)}</div>
</div>`;

  let cajas = caja(1, c.portada.a, c.portada.b, 118, BORGONA, 0.22);
  c.laminas.forEach((l, i) => {
    const n = i + 2, art = n === 8;
    const largo = (l.a + l.b).length;
    cajas += caja(n, l.a, l.b, art ? (largo > 80 ? 70 : 78) : (largo > 75 ? 74 : 82), art ? BORGONA : NEGRO);
  });
  const [f1, f2] = c.cierre.split(/(?<=\.) /);
  cajas += `<div class="cierre" style="left:${8 * W + 110}px">
  <div class="frase">${tipo(f1)}<br>${tipo(f2)}</div>
  <div class="cta">${datos.cta}</div></div>
  <div class="usr2" style="left:${8 * W}px">${u}</div>`;

  const marcas = fondos.map((f, i) => `<div class="fondo" style="left:${i * W}px;background:${COL[f]}"></div>`).join("") +
    Array.from({ length: 8 }, (_, i) => `<div class="usr" style="left:${i * W + M}px">${u}</div>
      <div class="num" style="left:${i * W + W - M - 120}px">${String(i + 1).padStart(2, "0")}<span> / 09</span></div>`).join("");

  return `<!doctype html><html><head><meta charset="utf-8"><style>
@font-face { font-family: "F"; src: url(${fuente("Fraunces-600.woff2")}) format("woff2"); font-weight: 600; }
@font-face { font-family: "F"; src: url(${fuente("Fraunces-500-italic.woff2")}) format("woff2"); font-style: italic; font-weight: 500; }
@font-face { font-family: "I"; src: url(${fuente("Inter-500.woff2")}) format("woff2"); font-weight: 500; }
html, body { margin: 0; width: ${N * W}px; height: ${H}px; overflow: hidden; -webkit-font-smoothing: antialiased; }
.fondo { position: absolute; top: 0; width: ${W}px; height: ${H}px; }
svg { position: absolute; left: 0; top: 0; }
.txt { position: absolute; top: 170px; width: ${W - 2 * M}px; height: 720px; display: flex; flex-direction: column; justify-content: center; }
.a, .b { text-wrap: balance; }
.a { font-family: "F"; font-weight: 600; color: ${NEGRO}; letter-spacing: -0.015em; line-height: 1.16; }
.b { font-family: "F"; font-style: italic; font-weight: 500; letter-spacing: -0.01em; line-height: 1.2; }
.usr { position: absolute; top: 96px; font-family: "I"; font-weight: 500; font-size: 24px; letter-spacing: .03em; color: ${GRIS}; }
.num { position: absolute; top: 92px; width: 120px; text-align: right; font-family: "F"; font-style: italic; font-weight: 500; font-size: 30px; color: ${BORGONA}; }
.num span { font-family: "I"; font-style: normal; font-size: 20px; color: ${GRIS}; letter-spacing: .04em; }
.cierre { position: absolute; top: 250px; width: ${W - 220}px; text-align: center; color: ${BORGONA}; }
.cierre .frase { font-family: "F"; font-style: italic; font-weight: 500; font-size: 74px; line-height: 1.26; text-wrap: balance; }
.cierre .cta { font-family: "I"; font-weight: 500; font-size: 30px; letter-spacing: .01em; opacity: .85; margin-top: 54px; }
.usr2 { position: absolute; top: 1262px; width: ${W}px; text-align: center; font-family: "I"; font-weight: 500; font-size: 36px; letter-spacing: .03em; color: ${BORGONA}; }
</style></head><body>${marcas}
<svg width="${N * W}" height="${H}" viewBox="0 0 ${N * W} ${H}">
  <path d="${d}" fill="none" stroke="${BORGONA}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>
  <circle cx="${cx}" cy="${cy}" r="13" fill="${BORGONA}"/>
</svg>${cajas}</body></html>`;
}

async function hojaContacto(nav, archivos, titulo, out) {
  const img = (f) => "data:image/png;base64," + fs.readFileSync(f).toString("base64");
  const p = await nav.newPage({ viewport: { width: 1800, height: 2120 } });
  await p.setContent(`<html><body style="margin:0;background:#D9D6D0">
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
    const dir = path.join(RAIZ, "salida", c.id, "hilo");
    fs.mkdirSync(dir, { recursive: true });
    const p = await nav.newPage({ viewport: { width: N * W, height: H } });
    await p.setContent(pagina(c, datos));
    await p.evaluate(() => document.fonts.ready);
    const archivos = [];
    for (let i = 0; i < N; i++) {
      const out = path.join(dir, `lamina_${String(i + 1).padStart(2, "0")}.png`);
      await p.screenshot({ path: out, clip: { x: i * W, y: 0, width: W, height: H } });
      archivos.push(out);
    }
    await p.screenshot({ path: path.join(dir, "panorama.jpg"), type: "jpeg", quality: 80 });
    await p.close();
    await hojaContacto(nav, archivos, `${c.id} · diseño hilo`, path.join(dir, "hoja_contacto.jpg"));
    console.log(dir);
  }
  await nav.close();
})();
