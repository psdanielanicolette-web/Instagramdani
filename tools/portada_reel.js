#!/usr/bin/env node
/*
 * Portadas de los Reels para la grilla del feed (P1, P4, P7, P10), en 1080×1920.
 * Todo lo importante cae dentro del recorte que muestra la grilla del perfil (3:4: y 240–1680).
 * Frase corta arriba (top 300, como en los Reels): negro + giro en itálica borgoña.
 *  - P1: cuadro del Reel 1 (@Dani quieta en la silla) → "foto".
 *  - P4, P7, P10: line art propio sin Dani (ella aparece solo en P1, P6 y P12).
 *
 * Uso:  node tools/portada_reel.js [P04]
 * Salida: salida/<id>/portada_reel_1080x1920.png y portada_grilla_3x4.png (vista de la grilla)
 * Textos: feed/portadas_reels.json
 */
const fs = require("fs");
const path = require("path");
const { chromium } = require("playwright");
const P = require("./puente.js");
const { L, L2, LT, MADERA, TEXTIL, ROSA, OLIVA, PARED, FONDOS, RAIZ, W } = P;
const H = 1920;
const BN = P.MODO.bn; // --bn: blanco y negro con 2 objetos de color, fondo en ajedrez

// ---------- P4 · Burnout · cama deshecha con luz: un espacio vivido y vacío de presencia ----------
const escenaCama = () => {
  const pisoY = 1480;
  return `
  ${P.piso(pisoY, H)}
  <g transform="translate(${W},0) scale(-1,1)">${P.sol(W - 380, 720, 290, 440, pisoY, 560)}</g>
  ${P.ventana(90, 720, 290, 440)}
  ${P.cortina(372, 698, 104, 640)}
  <!-- alfombra -->
  <!--C--><path d="M 250 1500 L 900 1500 L 950 1600 L 200 1600 Z" fill="${ROSA}" ${L}/><!--/C-->
  <!-- cama: respaldo a la derecha, pie a la izquierda (agrandada desde el pie del respaldo) -->
  <g transform="translate(1060 1472) scale(1.3) translate(-1060 -1472)">
    <!--C--><path d="M 1000 1470 L 1000 1080 Q 1000 1040 1040 1040 L 1060 1040 L 1060 1470" fill="${MADERA}" ${L}/><!--/C-->
    <!--C--><rect x="482" y="1336" width="530" height="60" rx="6" fill="${MADERA}" ${L}/><!--/C-->
    <!--C--><rect x="496" y="1396" width="16" height="76" rx="5" fill="${MADERA}" ${L2}/><!--/C-->
    <!--C--><rect x="980" y="1396" width="16" height="76" rx="5" fill="${MADERA}" ${L2}/><!--/C-->
    <!--C--><rect x="470" y="1230" width="34" height="240" rx="10" fill="${MADERA}" ${L}/><!--/C-->
    <rect x="504" y="1282" width="496" height="58" rx="10" fill="#FFFEFE" ${L}/>
    <!-- almohadas: una corrida, la otra caída -->
    <path d="M 846 1226 Q 840 1196 878 1194 L 968 1196 Q 996 1200 994 1232 L 990 1286 L 852 1286 Z" fill="#FFFEFE" ${L}/>
    <path d="M 760 1268 Q 770 1232 812 1236 L 878 1250 Q 900 1262 888 1290 L 770 1292 Z" fill="${TEXTIL}" ${L}/>
    <!-- plumón revuelto, con la forma de alguien que ya no está -->
    <path d="M 500 1300 C 540 1226, 612 1252, 650 1234 C 700 1210, 742 1262, 792 1242 C 820 1232, 846 1262, 862 1292
             L 870 1340 C 850 1372, 800 1420, 760 1426 C 700 1434, 640 1418, 590 1430 C 550 1440, 512 1424, 494 1400 Z"
      fill="#FFFEFE" ${L}/>
    <path d="M 560 1262 Q 600 1320 590 1410 M 690 1236 Q 720 1300 700 1420 M 800 1256 Q 812 1300 790 1352" fill="none" ${L2} opacity=".7"/>
    <path d="M 540 1300 Q 640 1290 760 1300" fill="none" ${L2} opacity=".45"/>
  </g>
  <!-- zapatillas a los pies de la cama -->
  <path d="M 300 1556 q 0 -18 22 -18 l 46 0 q 14 0 14 14 l 0 8 z" fill="${TEXTIL}" ${L2}/>
  <path d="M 340 1572 q 0 -18 22 -18 l 46 0 q 14 0 14 14 l 0 8 z" fill="${TEXTIL}" ${L2}/>
  ${P.planta(170, pisoY - 92, 1)}`;
};

// ---------- P7 · Soledad · la mesa vista desde el umbral: compañía vista desde la distancia ----------
// Nunca una mujer sola: aquí no hay nadie; la mesa servida para varios y las sillas corridas.
const escenaUmbral = () => {
  const pisoY = 1470, cx = 540, ty = 1250;
  const silla = (x, y, s = 1, espejo = false) => `
    <g transform="translate(${x},${y}) scale(${espejo ? -s : s},${s})">
      <rect x="-8" y="-190" width="14" height="300" rx="5" fill="${MADERA}" ${L}/>
      <rect x="-8" y="-190" width="74" height="26" rx="8" fill="${MADERA}" ${L}/>
      <path d="M -14 0 L 92 0 L 104 22 L -24 22 Z" fill="${MADERA}" ${L}/>
      <rect x="86" y="22" width="12" height="88" rx="4" fill="${MADERA}" ${L2}/>
      <rect x="-18" y="22" width="12" height="88" rx="4" fill="${MADERA}" ${L2}/>
    </g>`;
  return `
  ${P.piso(pisoY, H)}
  <!-- luz cálida de la lámpara -->
  <defs><radialGradient id="lamp" cx="50%" cy="50%" r="50%">
    <stop offset="0" stop-color="#FBEBCF" stop-opacity=".95"/><stop offset="1" stop-color="#FBEBCF" stop-opacity="0"/>
  </radialGradient></defs>
  <ellipse cx="${cx}" cy="${ty - 60}" rx="470" ry="420" fill="url(#lamp)"/>
  <!-- cuadro en la pared del fondo -->
  <rect x="${cx - 90}" y="820" width="180" height="130" fill="${MADERA}" ${L}/>
  <rect x="${cx - 78}" y="832" width="156" height="106" fill="#FFFEFE" ${L2}/>
  <path d="M ${cx - 66} 926 L ${cx - 20} 880 L ${cx + 10} 906 L ${cx + 36} 884 L ${cx + 66} 926" fill="none" ${L2}/>
  <!-- lámpara colgante -->
  <line x1="${cx}" y1="660" x2="${cx}" y2="1010" ${L}/>
  <!--C--><path d="M ${cx - 70} 1070 L ${cx + 70} 1070 L ${cx + 34} 1010 L ${cx - 34} 1010 Z" fill="${ROSA}" ${L}/><!--/C-->
  <!-- silla del fondo (solo respaldo) -->
  <rect x="${cx - 60}" y="1110" width="120" height="24" rx="8" fill="${MADERA}" ${L}/>
  <rect x="${cx - 56}" y="1110" width="12" height="150" fill="${MADERA}" ${L2}/>
  <rect x="${cx + 44}" y="1110" width="12" height="150" fill="${MADERA}" ${L2}/>
  <!-- mesa con mantel, servida para varios -->
  <path d="M ${cx - 290} ${ty} L ${cx + 290} ${ty} L ${cx + 300} ${ty + 120} Q ${cx + 200} ${ty + 136}, ${cx + 100} ${ty + 124} Q ${cx} ${ty + 138}, ${cx - 100} ${ty + 124} Q ${cx - 200} ${ty + 136}, ${cx - 300} ${ty + 120} Z" fill="#FFFEFE" ${L}/>
  <ellipse cx="${cx}" cy="${ty}" rx="290" ry="46" fill="${TEXTIL}" ${L}/>
  <rect x="${cx - 250}" y="${ty + 128}" width="16" height="${pisoY - ty - 118}" fill="${MADERA}" ${L2}/>
  <rect x="${cx + 234}" y="${ty + 128}" width="16" height="${pisoY - ty - 118}" fill="${MADERA}" ${L2}/>
  ${[[-190, 8], [-70, -14], [70, -14], [190, 8], [0, 22]].map(([dx, dy]) => `
    <ellipse cx="${cx + dx}" cy="${ty + dy}" rx="44" ry="11" fill="#FFFEFE" ${L2}/>
    <path d="M ${cx + dx + 44} ${ty + dy - 34} l 4 28 l 12 0 l 4 -28 z" fill="#FFFEFE" ${L2}/>`).join("")}
  <!-- vela encendida al centro -->
  <rect x="${cx - 7}" y="${ty - 46}" width="14" height="40" rx="3" fill="#FFFEFE" ${L2}/>
  <path d="M ${cx} ${ty - 68} q 9 12 0 20 q -9 -8 0 -20 z" fill="#F6C77E" stroke="#E2A55A" stroke-width="1.5"/>
  <!-- sillas corridas hacia atrás, como recién dejadas -->
  ${silla(cx - 400, ty + 120, 1.05)}
  ${silla(cx + 400, ty + 120, 1.05, true)}
  ${P.planta(980, pisoY - 92, 0.9)}
  <!-- el umbral: marco de la puerta en primer plano -->
  <path d="M 0 600 L 96 600 L 96 ${H} L 0 ${H} Z M ${W} 600 L ${W - 96} 600 L ${W - 96} ${H} L ${W} ${H} Z" fill="#E3E1DA"/>
  <!--C--><rect x="96" y="600" width="44" height="${H - 600}" fill="${MADERA}" ${L}/><!--/C-->
  <!--C--><rect x="${W - 140}" y="600" width="44" height="${H - 600}" fill="${MADERA}" ${L}/><!--/C-->
  <line x1="140" y1="${pisoY + 230}" x2="${W - 140}" y2="${pisoY + 230}" ${L} opacity=".6"/>`;
};

// ---------- P10 · Identidad · agenda llena y taza: definida por fuera, en blanco ante lo propio ----------
// Vista desde arriba: la agenda llena de compromisos (sin letras: solo trazos), notas, el teléfono boca abajo y la taza.
const escenaAgenda = () => {
  const renglones = (x, y, n, ancho, sep = 30) => Array.from({ length: n }, (_, i) => {
    const w = ancho * (0.55 + 0.45 * ((i * 37) % 10) / 10);
    return `<line x1="${x}" y1="${y + i * sep}" x2="${x + w}" y2="${y + i * sep}" stroke="${LT}" stroke-width="3" stroke-linecap="round" opacity=".55"/>`;
  }).join("");
  return `
  <rect x="0" y="600" width="${W}" height="${H - 600}" fill="#E9D3BC"/>
  ${[700, 900, 1140, 1400, 1660].map((y, i) => `<path d="M 0 ${y} C 300 ${y + 14}, 700 ${y - 10}, ${W} ${y + 8}" fill="none" stroke="${LT}" stroke-width="1.3" opacity=".25"/>`).join("")}
  <defs><filter id="bl"><feGaussianBlur stdDeviation="14"/></filter></defs>
  <polygon points="620,600 1080,600 1080,1000 260,1720 -40,1720" fill="#FBEBCF" opacity=".55" filter="url(#bl)"/>
  <!-- agenda abierta -->
  <g transform="rotate(-5 470 1180)">
    <!--C--><rect x="96" y="830" width="760" height="700" rx="14" fill="${OLIVA}" ${L}/><!--/C-->
    <rect x="110" y="842" width="364" height="676" rx="6" fill="#FFFEFE" ${L2}/>
    <rect x="478" y="842" width="364" height="676" rx="6" fill="#FFFEFE" ${L2}/>
    <line x1="476" y1="842" x2="476" y2="1518" ${L}/>
    ${[0, 1, 2, 3, 4].map((i) => `<line x1="128" y1="${900 + i * 124}" x2="456" y2="${900 + i * 124}" ${L2} opacity=".5"/><line x1="496" y1="${900 + i * 124}" x2="824" y2="${900 + i * 124}" ${L2} opacity=".5"/>`).join("")}
    ${[0, 1, 2, 3, 4].map((i) => renglones(140, 930 + i * 124, 3, 290)).join("")}
    ${[0, 1, 2, 3].map((i) => renglones(508, 930 + i * 124, 3, 290)).join("")}
    <rect x="842" y="900" width="26" height="60" rx="4" fill="${ROSA}" ${L2}/>
    <rect x="842" y="980" width="26" height="60" rx="4" fill="${TEXTIL}" ${L2}/>
    <!-- notas pegadas -->
    <g transform="rotate(7 700 1440)"><rect x="620" y="1370" width="150" height="140" fill="${ROSA}" ${L2}/>${renglones(640, 1410, 3, 100, 28)}</g>
    <g transform="rotate(-9 260 860)"><rect x="190" y="790" width="140" height="130" fill="${TEXTIL}" ${L2}/>${renglones(210, 830, 3, 90, 28)}</g>
  </g>
  <!-- lápiz -->
  <g transform="rotate(32 300 1640)"><rect x="160" y="1630" width="300" height="16" rx="4" fill="${MADERA}" ${L2}/><path d="M 460 1630 l 30 8 l -30 8 z" fill="#FFFEFE" ${L2}/></g>
  <!-- teléfono boca abajo -->
  <g transform="rotate(14 880 1590)"><rect x="800" y="1450" width="150" height="290" rx="26" fill="#1A1A1A" ${L}/><circle cx="836" cy="1490" r="14" fill="none" stroke="#FFFEFE" stroke-width="2" opacity=".5"/></g>
  <!-- taza desde arriba, ya fría (más abajo, para no tocar el texto) -->
  <g transform="translate(40 330) scale(.85) translate(-900 -760) translate(900 760)">
  <circle cx="900" cy="760" r="106" fill="#FFFEFE" ${L}/>
  <!--C--><circle cx="900" cy="760" r="72" fill="${TEXTIL}" ${L}/><!--/C-->
  <!--C--><circle cx="900" cy="760" r="56" fill="#B99272" ${L2}/><!--/C-->
  <path d="M 972 744 q 40 6 34 40 q -6 22 -36 14" fill="none" ${L} stroke-width="6"/>
  </g>`;
};

const ESCENAS = { cama: escenaCama, umbral: escenaUmbral, agenda: escenaAgenda };

function html(p) {
  const fondo = BN ? P.FONDOS_BN[p.fondo] : FONDOS[p.fondo];
  P.MODO.tono = fondo;
  let base;
  if (p.foto) {
    const url = "data:image/png;base64," + fs.readFileSync(path.join(RAIZ, p.foto)).toString("base64");
    base = `<img src="${url}" style="position:absolute;inset:0;width:${W}px;height:${H}px">`;
  } else {
    base = `<svg width="${W}" height="${H}" viewBox="0 0 ${W} ${H}" style="position:absolute;inset:0">
      <defs><linearGradient id="disuelve" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0" stop-color="${fondo}" stop-opacity="1"/><stop offset="1" stop-color="${fondo}" stop-opacity="0"/>
      </linearGradient></defs>
      <rect x="0" y="600" width="${W}" height="${H - 600}" fill="${BN ? fondo : PARED}"/>
      ${BN ? P.bn(ESCENAS[p.escena]()).split('fill="#E9D3BC"').join(`fill="${fondo}"`).split('fill="#E3E1DA"').join(`fill="${fondo}"`) : ESCENAS[p.escena]()}
      <rect x="0" y="590" width="${W}" height="260" fill="url(#disuelve)"/>
    </svg>`;
  }
  return `<!doctype html><html><head><meta charset="utf-8"><style>
@font-face { font-family: "F"; src: url(${P.fuente("Fraunces-600.woff2")}) format("woff2"); font-weight: 600; }
@font-face { font-family: "F"; src: url(${P.fuente("Fraunces-500-italic.woff2")}) format("woff2"); font-style: italic; font-weight: 500; }
html, body { margin: 0; width: ${W}px; height: ${H}px; overflow: hidden; background: ${fondo}; -webkit-font-smoothing: antialiased; }
.txt { position: absolute; left: 110px; width: 880px; top: ${p.top || 300}px; }
.a, .b { text-wrap: balance; font-size: ${p.tam || 90}px; }
.a { font-family: "F"; font-weight: 600; color: #1A1A1A; letter-spacing: -0.015em; line-height: 1.12; }
.b { font-family: "F"; font-style: italic; font-weight: 500; color: #7D4F6A; line-height: 1.16; margin-top: 10px; }
</style></head><body>${base}
<div class="txt"><div class="a">${P.tipo(p.portada.a)}</div><div class="b">${P.tipo(p.portada.b)}</div></div>
</body></html>`;
}

(async () => {
  const datos = JSON.parse(fs.readFileSync(path.join(RAIZ, "feed/portadas_reels.json"), "utf8"));
  const filtro = process.argv.slice(2).find((a) => !a.startsWith("--"));
  const suf = BN ? "_bn" : "";
  const nav = await chromium.launch();
  for (const p of datos.portadas) {
    if (filtro && !p.id.startsWith(filtro)) continue;
    const dir = path.join(RAIZ, "salida", p.id);
    fs.mkdirSync(dir, { recursive: true });
    const pg = await nav.newPage({ viewport: { width: W, height: H } });
    await pg.setContent(html(p));
    await pg.evaluate(() => document.fonts.ready);
    await pg.screenshot({ path: path.join(dir, `portada_reel${suf}_1080x1920.png`) });
    await pg.screenshot({ path: path.join(dir, `portada_grilla${suf}_3x4.png`), clip: { x: 0, y: 240, width: W, height: 1440 } });
    await pg.close();
    console.log(dir);
  }
  await nav.close();
})();
