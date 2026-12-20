#!/usr/bin/env node
/*
 * Puentes · versión 2, según docs/marca/identidad-visual-referencia-rapida.md (Daniela, 20-12):
 *  - Paleta estricta: #FFFEFE · #EED3BB · #D7B18F · #3F4A3A · #000000.
 *  - Trazo uniforme en toda la pieza (un solo grosor), negro.
 *  - Esquemático y simple: nunca realista, nunca decorativo. Superficies en blanco.
 *  - Composición simétrica y estable; espacio en blanco generoso.
 *  - Cercanía: escena doméstica + halo de fondo suave y difuso (#EED3BB) que abraza sin dominar.
 * P6 y P12 llevan a @Dani tal como está en los Reels (decisión de Daniela, 20-12: Dani no cambia);
 * solo la escena que la rodea pasa al estilo de la marca.
 *
 * Uso: node tools/puente_v2.js   → salida/<id>/portada_v2.png
 */
const fs = require("fs");
const path = require("path");
const { chromium } = require("playwright");
const { fuente, tipo, RAIZ } = require("./puente.js");

const W = 1080, H = 1350, BLANCO = "#FFFEFE", BEIGE = "#EED3BB", MADERA = "#D7B18F", NEGRO = "#000000";
const T = `stroke="${NEGRO}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"`; // trazo único
const CX = W / 2;

// halo cálido, suave y difuso, detrás de la escena
const halo = (cy, rx, ry) => `
  <defs><radialGradient id="halo"><stop offset="0" stop-color="${BEIGE}" stop-opacity=".75"/>
  <stop offset=".6" stop-color="${BEIGE}" stop-opacity=".3"/><stop offset="1" stop-color="${BEIGE}" stop-opacity="0"/></radialGradient></defs>
  <ellipse cx="${CX}" cy="${cy}" rx="${rx}" ry="${ry}" fill="url(#halo)"/>`;

// ventana centrada, con cortinas simétricas (esquemáticas)
const ventana = (y, w, h) => {
  const x = CX - w / 2;
  return `
  <line x1="${x - 120}" y1="${y - 24}" x2="${x + w + 120}" y2="${y - 24}" ${T}/>
  <rect x="${x}" y="${y}" width="${w}" height="${h}" fill="${BLANCO}" ${T}/>
  <line x1="${CX}" y1="${y}" x2="${CX}" y2="${y + h}" ${T}/>
  <line x1="${x}" y1="${y + h * 0.5}" x2="${x + w}" y2="${y + h * 0.5}" ${T}/>
  <line x1="${x - 16}" y1="${y + h}" x2="${x + w + 16}" y2="${y + h}" ${T}/>
  <path d="M ${x - 100} ${y - 24} L ${x - 100} ${y + h + 90} L ${x - 30} ${y + h + 90} L ${x - 30} ${y - 24}" fill="${BLANCO}" ${T}/>
  <path d="M ${x + w + 100} ${y - 24} L ${x + w + 100} ${y + h + 90} L ${x + w + 30} ${y + h + 90} L ${x + w + 30} ${y - 24}" fill="${BLANCO}" ${T}/>`;
};
const suelo = (y) => `<line x1="${CX - 380}" y1="${y}" x2="${CX + 380}" y2="${y}" ${T}/>`;

// P9 · silla de frente, con un cuaderno pequeño sobre el asiento
const escenaSilla = () => {
  const piso = 1150;
  return `
  ${halo(880, 430, 380)}
  ${ventana(540, 300, 300)}
  ${suelo(piso)}
  <!-- silla de frente: respaldo alto con barrotes, asiento delgado -->
  <line x1="${CX - 86}" y1="870" x2="${CX - 86}" y2="${piso}" ${T}/>
  <line x1="${CX + 86}" y1="870" x2="${CX + 86}" y2="${piso}" ${T}/>
  <rect x="${CX - 96}" y="870" width="192" height="30" rx="6" fill="${BLANCO}" ${T}/>
  ${[-43, 0, 43].map((d) => `<line x1="${CX + d}" y1="900" x2="${CX + d}" y2="1030" ${T}/>`).join("")}
  <rect x="${CX - 112}" y="1030" width="224" height="22" fill="${BLANCO}" ${T}/>
  <line x1="${CX - 100}" y1="1052" x2="${CX - 100}" y2="${piso}" ${T}/>
  <line x1="${CX + 100}" y1="1052" x2="${CX + 100}" y2="${piso}" ${T}/>
  <line x1="${CX - 100}" y1="1105" x2="${CX + 100}" y2="1105" ${T}/>
  <!-- cuaderno pequeño, abierto -->
  <path d="M ${CX - 30} 1022 L ${CX} 1018 L ${CX + 30} 1022 L ${CX + 30} 1030 L ${CX} 1026 L ${CX - 30} 1030 Z" transform="translate(0 2)" fill="${BLANCO}" ${T}/>`;
};

// P3 · sillón de frente: el reposo que sí descansa
const escenaSillon = () => {
  const piso = 1150;
  return `
  ${halo(900, 440, 360)}
  ${ventana(540, 300, 300)}
  ${suelo(piso)}
  <!-- sillón de frente, esquemático -->
  <path d="M ${CX - 130} 1040 L ${CX - 130} 900 Q ${CX - 130} 870 ${CX - 100} 870 L ${CX + 100} 870 Q ${CX + 130} 870 ${CX + 130} 900 L ${CX + 130} 1040" fill="${BLANCO}" ${T}/>
  <rect x="${CX - 180}" y="980" width="60" height="140" rx="22" fill="${BLANCO}" ${T}/>
  <rect x="${CX + 120}" y="980" width="60" height="140" rx="22" fill="${BLANCO}" ${T}/>
  <rect x="${CX - 120}" y="1030" width="240" height="56" rx="10" fill="${BLANCO}" ${T}/>
  <line x1="${CX - 120}" y1="1086" x2="${CX + 120}" y2="1086" ${T}/>
  <line x1="${CX - 120}" y1="1120" x2="${CX + 120}" y2="1120" ${T}/>
  <line x1="${CX - 160}" y1="1120" x2="${CX - 160}" y2="${piso}" ${T}/>
  <line x1="${CX + 160}" y1="1120" x2="${CX + 160}" y2="${piso}" ${T}/>
  <!-- manta doblada sobre el respaldo: el único acento -->
  <path d="M ${CX - 60} 870 L ${CX + 60} 870 L ${CX + 54} 940 L ${CX - 54} 940 Z" fill="${BEIGE}" ${T}/>`;
};

// figura de Dani (PNG recortado) como imagen incrustada
const img = (rel) => "data:image/png;base64," + fs.readFileSync(path.join(RAIZ, rel)).toString("base64");
const figura = (rel, x, y, w, h, extra = "") =>
  `<image href="${img(rel)}" x="${x}" y="${y}" width="${w}" height="${h}" preserveAspectRatio="none" ${extra}/>`;

// P6 · Dani abre la cortina: la mano toma el borde interior de la cortina derecha
const escenaCortina = () => {
  const piso = 1150, alto = 560, k = alto / 936, ancho = 417 * k;
  const mano = [392 * k, 208 * k];
  const x = 720 - mano[0], y = piso - alto + 8;
  return `
  ${halo(880, 430, 380)}
  ${ventana(540, 300, 300)}
  ${suelo(piso)}
  ${figura("assets/dani/feed/p6_cortina_figura.png", x, y, ancho, alto)}`;
};

// P12 · Dani y su reflejo en el vidrio de una ventana alta, de un solo paño
const escenaReflejo = () => {
  const piso = 1150, vx = 560, vy = 560, vw = 240, vh = 470;
  const alto = 560, k = alto / 630, ancho = 189 * k;
  const ra = 300, rk = ra / 630, rw = 189 * rk; // reflejo, más chico (está más lejos)
  const rx = vx + vw / 2 - rw / 2, ry = vy + vh - ra - 24;
  return `
  ${halo(880, 440, 380)}
  <defs><clipPath id="vidrio"><rect x="${vx}" y="${vy + 70}" width="${vw}" height="${vh - 70}"/></clipPath></defs>
  <line x1="${vx - 110}" y1="${vy - 24}" x2="${vx + vw + 110}" y2="${vy - 24}" ${T}/>
  <rect x="${vx}" y="${vy}" width="${vw}" height="${vh}" fill="${BLANCO}" ${T}/>
  <g clip-path="url(#vidrio)" opacity=".3">${figura("assets/dani/feed/p12_reflejo_figura.png", rx, ry, rw, ra, `transform="translate(${2 * rx + rw} 0) scale(-1 1)"`)}</g>
  <line x1="${vx}" y1="${vy + 70}" x2="${vx + vw}" y2="${vy + 70}" ${T}/>
  <rect x="${vx}" y="${vy}" width="${vw}" height="${vh}" fill="none" ${T}/>
  <line x1="${vx - 16}" y1="${vy + vh}" x2="${vx + vw + 16}" y2="${vy + vh}" ${T}/>
  <path d="M ${vx + vw + 90} ${vy - 24} L ${vx + vw + 90} ${piso - 30} L ${vx + vw + 26} ${piso - 30} L ${vx + vw + 26} ${vy - 24}" fill="${BLANCO}" ${T}/>
  ${suelo(piso)}
  ${figura("assets/dani/feed/p12_reflejo_figura.png", 300, piso - alto + 8, ancho, alto)}`;
};

const PIEZAS = [
  { id: "P03-puente-ansiedad", escena: escenaSillon, a: "No es un fallo tuyo.", b: "" },
  { id: "P06-puente-burnout", escena: escenaCortina, a: "No volver a funcionar.", b: "Volver a estar." },
  { id: "P09-puente-soledad", escena: escenaSilla, a: "No salir de la soledad.", b: "Encontrarte en ella." },
  { id: "P12-puente-identidad", escena: escenaReflejo, a: "No reinventarte.", b: "Reconocerte." },
];

const html = (p) => `<!doctype html><html><head><meta charset="utf-8"><style>
@font-face { font-family: "F"; src: url(${fuente("Fraunces-600.woff2")}) format("woff2"); font-weight: 600; }
@font-face { font-family: "F"; src: url(${fuente("Fraunces-500-italic.woff2")}) format("woff2"); font-style: italic; font-weight: 500; }
html, body { margin: 0; width: ${W}px; height: ${H}px; overflow: hidden; background: ${BLANCO}; -webkit-font-smoothing: antialiased; }
svg { position: absolute; inset: 0; }
.txt { position: absolute; left: 140px; right: 140px; top: 190px; text-align: center; color: ${NEGRO}; }
.a, .b { font-family: "F"; font-size: 62px; line-height: 1.2; text-wrap: balance; }
.a { font-weight: 600; letter-spacing: -0.01em; }
.b { font-style: italic; font-weight: 500; margin-top: 6px; }
</style></head><body>
<svg width="${W}" height="${H}" viewBox="0 0 ${W} ${H}">${p.escena()}</svg>
<div class="txt"><div class="a">${tipo(p.a)}</div>${p.b ? `<div class="b">${tipo(p.b)}</div>` : ""}</div>
</body></html>`;

(async () => {
  const nav = await chromium.launch();
  for (const p of PIEZAS) {
    const pg = await nav.newPage({ viewport: { width: W, height: H } });
    await pg.setContent(html(p));
    await pg.evaluate(() => document.fonts.ready);
    const out = path.join(RAIZ, "salida", p.id, "portada_v2.png");
    await pg.screenshot({ path: out });
    await pg.close();
    console.log(out);
  }
  await nav.close();
})();
