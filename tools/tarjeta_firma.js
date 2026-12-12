#!/usr/bin/env node
/*
 * Tarjetas de firma de la marca: frase final en Fraunces Itálica + @usuario en Inter.
 *
 * Uso:
 *   node tools/tarjeta_firma.js "A veces el camino comienza mirando hacia adentro." "@miradainterna.cl" salida/firma
 *
 * Genera PNG en 1080×1920 (cierre de reel e historias) y 1080×1350 (feed), con los
 * tres fondos de la marca: blanco #FFFEFE, beige #EED3BB y rosado #F4D5DC. Texto en
 * borgoña #7D4F6A. Usa espacio duro ( ) en la frase para controlar los cortes.
 */
const fs = require("fs");
const path = require("path");
const { chromium } = require("playwright");

const RAIZ = path.resolve(__dirname, "..");
const fuente = (f) => "data:font/woff2;base64," + fs.readFileSync(path.join(RAIZ, "video/public/fonts", f)).toString("base64");

const FONDOS = { blanco: "#FFFEFE", beige: "#EED3BB", rosado: "#F4D5DC" };
const FORMATOS = {
  "9x16": { w: 1080, h: 1920, tam: 84, centro: 900 }, // centro dentro de la zona segura (250–1580 px)
  "4x5": { w: 1080, h: 1350, tam: 76, centro: 640 },
};

function html(frase, usuario, fondo, f) {
  return `<!doctype html><html><head><meta charset="utf-8"><style>
@font-face { font-family: "FrauncesI"; src: url(${fuente("Fraunces-500-italic.woff2")}) format("woff2"); font-style: italic; font-weight: 500; }
@font-face { font-family: "Inter"; src: url(${fuente("Inter-500.woff2")}) format("woff2"); font-weight: 500; }
html, body { margin: 0; width: ${f.w}px; height: ${f.h}px; background: ${fondo}; }
.caja { position: absolute; left: 120px; width: ${f.w - 240}px; top: ${f.centro}px; transform: translateY(-50%);
  text-align: center; color: #7D4F6A; }
.frase { font-family: "FrauncesI", serif; font-style: italic; font-weight: 500; font-size: ${f.tam}px; line-height: 1.32;
  letter-spacing: -0.005em; }
.linea { width: 64px; height: 2px; background: #7D4F6A; opacity: 0.55; margin: ${Math.round(f.tam * 0.75)}px auto ${Math.round(f.tam * 0.5)}px; }
.usuario { font-family: "Inter", sans-serif; font-weight: 500; font-size: 40px; letter-spacing: 0.02em; }
</style></head><body><div class="caja"><div class="frase">${frase}</div><div class="linea"></div><div class="usuario">${usuario}</div></div></body></html>`;
}

(async () => {
  const [frase, usuario, salida] = process.argv.slice(2);
  fs.mkdirSync(salida, { recursive: true });
  const nav = await chromium.launch();
  for (const [nf, f] of Object.entries(FORMATOS)) {
    for (const [nc, c] of Object.entries(FONDOS)) {
      const p = await nav.newPage({ viewport: { width: f.w, height: f.h } });
      await p.setContent(html(frase, usuario, c, f));
      await p.evaluate(() => document.fonts.ready);
      const out = path.join(salida, `firma_${nf}_${nc}.png`);
      await p.screenshot({ path: out });
      await p.close();
      console.log(out);
    }
  }
  await nav.close();
})();
