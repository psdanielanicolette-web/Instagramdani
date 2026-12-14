#!/usr/bin/env node
/*
 * Capas de texto de la tarjeta de firma, para animarla palabra por palabra.
 *
 * Uso:
 *   node tools/capas_texto_firma.js "A veces el camino comienza mirando hacia adentro." "@miradainterna.cl" <carpeta>
 *
 * Misma maqueta que tools/tarjeta_firma.js (9:16, centro 900 px): Fraunces Itálica 500 84 px,
 * línea fina y @usuario en Inter 500 52 px, en borgoña. Escribe en <carpeta> un PNG
 * transparente 1080×1920 por palabra (p00.png, p01.png…), linea.png y usuario.png, y
 * capas.json con la caja de cada una (para ubicar la espiral detrás de la frase).
 */
const fs = require("fs");
const path = require("path");
const { chromium } = require("playwright");

const RAIZ = path.resolve(__dirname, "..");
const fuente = (f) => "data:font/woff2;base64," + fs.readFileSync(path.join(RAIZ, "video/public/fonts", f)).toString("base64");

function html(frase, usuario) {
  const palabras = frase.split(" ").map((p, i) => `<span class="w" id="p${String(i).padStart(2, "0")}">${p}</span>`).join(" ");
  return `<!doctype html><html><head><meta charset="utf-8"><style>
@font-face { font-family: "FrauncesI"; src: url(${fuente("Fraunces-500-italic.woff2")}) format("woff2"); font-style: italic; font-weight: 500; }
@font-face { font-family: "Inter"; src: url(${fuente("Inter-500.woff2")}) format("woff2"); font-weight: 500; }
html, body { margin: 0; width: 1080px; height: 1920px; background: transparent; }
.caja { position: absolute; left: 120px; width: 840px; top: 900px; transform: translateY(-50%); text-align: center; color: #7D4F6A; }
.frase { font-family: "FrauncesI", serif; font-style: italic; font-weight: 500; font-size: 84px; line-height: 1.32; letter-spacing: -0.005em; }
.linea { width: 64px; height: 2px; background: #7D4F6A; opacity: 0.55; margin: 63px auto 42px; }
.usuario { font-family: "Inter", sans-serif; font-weight: 500; font-size: 52px; letter-spacing: 0.02em; }
.oculto { visibility: hidden; }
</style></head><body><div class="caja"><div class="frase">${palabras}</div><div class="linea" id="linea"></div><div class="usuario" id="usuario">${usuario}</div></div></body></html>`;
}

(async () => {
  const [frase, usuario, salida] = process.argv.slice(2);
  fs.mkdirSync(salida, { recursive: true });
  const nav = await chromium.launch();
  const p = await nav.newPage({ viewport: { width: 1080, height: 1920 } });
  await p.setContent(html(frase, usuario));
  await p.evaluate(() => document.fonts.ready);
  const ids = await p.evaluate(() => [...document.querySelectorAll(".w")].map((e) => e.id).concat(["linea", "usuario"]));
  const cajas = {};
  for (const id of ids) {
    await p.evaluate((id) => {
      for (const e of document.querySelectorAll(".w, #linea, #usuario")) e.classList.toggle("oculto", e.id !== id);
    }, id);
    cajas[id] = await p.evaluate((id) => {
      const r = document.getElementById(id).getBoundingClientRect();
      return [r.left, r.top, r.right, r.bottom].map(Math.round);
    }, id);
    await p.screenshot({ path: path.join(salida, `${id}.png`), omitBackground: true });
  }
  const r = await p.evaluate(() => document.querySelector(".frase").getBoundingClientRect());
  cajas.frase = [r.left, r.top, r.right, r.bottom].map(Math.round);
  fs.writeFileSync(path.join(salida, "capas.json"), JSON.stringify(cajas, null, 1));
  await nav.close();
  console.log(Object.keys(cajas).length, "capas en", salida);
})();
