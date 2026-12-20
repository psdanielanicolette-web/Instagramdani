#!/usr/bin/env node
/*
 * Portadas de los Puentes del feed (1080×1350): frase arriba + escena en line art abajo,
 * con el estilo de los fondos de los Reels (pared #ECEBE6, línea #6B645D, muebles blancos,
 * color de marca por objeto y el sol como protagonista). Arriba la ilustración se disuelve
 * en el color del tablero del feed. El Puente es distinto del Carrusel: más luz, apertura.
 *
 * Uso:  node tools/puente.js [P03] [--bn]   (--bn: blanco y negro con 2 objetos de color → portada_bn.png)
 * Salida: salida/<id>/portada.png
 * Textos: feed/puentes.json
 */
const fs = require("fs");
const path = require("path");
const { chromium } = require("playwright");

const RAIZ = path.resolve(__dirname, "..");
const fuente = (f) => "data:font/woff2;base64," + fs.readFileSync(path.join(RAIZ, "video/public/fonts", f)).toString("base64");
const W = 1080, H = 1350, M = 110;
const NEGRO = "#1A1A1A", BORGONA = "#7D4F6A";
const LT = "#6B645D", MADERA = "#D7B18F", TEXTIL = "#EED3BB", ROSA = "#F4D5DC", OLIVA = "#3F4A3A";
const PARED = "#ECEBE6", PISO = "#E4E2DC", SOL = "#FBEBCF";
const FONDOS = { blanco: "#FFFEFE", beige: "#EED3BB", rosado: "#F4D5DC" };
const L = `stroke="${LT}" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"`;
const L2 = `stroke="${LT}" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"`;

// Modo blanco y negro (--bn, decisión de Daniela 20-12): la misma línea de la v1, pero todo en blanco
// salvo DOS objetos con color por escena (marcados <!--C-->…<!--/C-->), como en los fondos de los Reels.
const MODO = { bn: process.argv.includes("--bn"), tono: "#FFFEFE" };
// Feed en ajedrez (decisión 20-12): impares en blanco, pares en un tono suave (beige o rosado tenue).
const FONDOS_BN = { blanco: "#FFFEFE", beige: "#F7EADF", rosado: "#F4D5DC" };
const COLORES = [MADERA, TEXTIL, ROSA, OLIVA, "#F6E4D2", "#FFFCF4", "#F7F5F0", "#FFF6E6"];
const bn = (svg) => !MODO.bn ? svg : svg.split(/(<!--C-->[\s\S]*?<!--\/C-->)/).map((t) =>
  t.startsWith("<!--C-->") ? t.split(`fill="${ROSA}"`).join(`fill="${TEXTIL}"`) : COLORES.reduce((a, c) => a.split(`fill="${c}"`).join('fill="#FFFEFE"'), t)
    .replace(/stroke="#3F4A3A"/g, `stroke="${LT}"`)).join("");

const tipo = (s) => s.replace(/ (\S+)$/, "\u00A0$1").replace(/(^|[\s.,])(\S{1,2}) /g, "$1$2\u00A0");

// ---------- piezas de line art ----------
const ventana = (x, y, w, h) => `
  <rect x="${x}" y="${y}" width="${w}" height="${h}" fill="${MADERA}" ${L}/>
  <rect x="${x + 16}" y="${y + 16}" width="${w - 32}" height="${h - 32}" fill="#FFFCF4" ${L}/>
  <rect x="${x + w / 2 - 5}" y="${y + 16}" width="10" height="${h - 32}" fill="${MADERA}" ${L2}/>
  <rect x="${x + 16}" y="${y + h * 0.48 - 5}" width="${w - 32}" height="10" fill="${MADERA}" ${L2}/>
  <line x1="${x + w * 0.22}" y1="${y + h * 0.12}" x2="${x + w * 0.36}" y2="${y + h * 0.26}" ${L2} opacity=".45"/>
  <rect x="${x - 22}" y="${y + h}" width="${w + 44}" height="18" fill="${MADERA}" ${L}/>`;

const cortina = (x, y, w, h) => `
  <line x1="${x - 24}" y1="${y}" x2="${x + w + 200}" y2="${y}" ${L}/>
  <circle cx="${x - 28}" cy="${y}" r="6" fill="#fff" ${L}/>
  <path d="M ${x} ${y} C ${x + 2} ${y + h * .35}, ${x - 6} ${y + h * .7}, ${x + 4} ${y + h}
    Q ${x + w * .25} ${y + h + 10}, ${x + w * .5} ${y + h - 4} Q ${x + w * .75} ${y + h + 8}, ${x + w} ${y + h}
    C ${x + w + 4} ${y + h * .7}, ${x + w - 2} ${y + h * .35}, ${x + w} ${y} Z" fill="#F7F5F0" fill-opacity=".9" ${L}/>
  <path d="M ${x + w * .35} ${y + 8} C ${x + w * .36} ${y + h * .4}, ${x + w * .38} ${y + h * .7}, ${x + w * .4} ${y + h - 8}" fill="none" ${L2}/>
  <path d="M ${x + w * .68} ${y + 8} C ${x + w * .69} ${y + h * .4}, ${x + w * .7} ${y + h * .7}, ${x + w * .72} ${y + h - 8}" fill="none" ${L2}/>`;

const planta = (x, y, s = 1) => `
  <g transform="translate(${x},${y}) scale(${s})">
    ${[[-60, -150, -20], [-20, -190, 0], [30, -170, 15], [70, -120, 30], [-90, -90, -40], [10, -220, 8]].map(([dx, dy, c]) =>
      `<path d="M 0 -10 Q ${c} ${dy * .5}, ${dx} ${dy} Q ${dx * .4 + c} ${dy * .55}, 0 -10 Z" fill="${OLIVA}" ${L2}/>`).join("")}
    <path d="M -52 -12 L 52 -12 L 40 90 L -40 90 Z" fill="${TEXTIL}" ${L}/>
    <line x1="-52" y1="4" x2="52" y2="4" ${L2}/>
  </g>`;

const piso = (y, alto = H) => `
  <rect x="0" y="${y}" width="${W}" height="${alto - y}" fill="${MODO.bn ? MODO.tono : PISO}"/>
  <line x1="0" y1="${y}" x2="${W}" y2="${y}" ${L}/>
  ${[0.2, 0.5, 0.85].map((k, i) => `<line x1="0" y1="${y + (alto - y) * k}" x2="${W}" y2="${y + (alto - y) * k + 6 * i}" stroke="${LT}" stroke-width="1.2" opacity=".3"/>`).join("")}`;

// haz de sol en diagonal desde la ventana (baja hacia la izquierda) + manchas en el piso
const sol = (vx, vy, vw, vh, pisoY, largo) => `
  <defs>
    <linearGradient id="gsol" x1="1" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="${SOL}" stop-opacity=".95"/><stop offset="1" stop-color="${SOL}" stop-opacity=".3"/>
    </linearGradient>
    <filter id="bsol"><feGaussianBlur stdDeviation="9"/></filter>
  </defs>
  <polygon points="${vx + vw * .1},${vy + 20} ${vx + vw * .9},${vy + 20} ${vx + vw * .5 - largo * .5},${pisoY + 40} ${vx - largo},${pisoY + 40}"
    fill="url(#gsol)" filter="url(#bsol)"/>
  ${[0, 1].map((i) => [0, 1].map((j) => {
    const px = vx - largo * .85 + i * 130 + j * 40, py = pisoY + 40 + j * 62;
    return `<polygon points="${px},${py} ${px + 116},${py} ${px + 70},${py + 50} ${px - 46},${py + 50}" fill="#FFF8EA" opacity=".95" filter="url(#bsol)"/>`;
  }).join("")).join("")}`;

// ---------- escenas ----------
// P3 · Ansiedad · el reposo que sí es posible: sillón con luz cálida (quietud que esta vez descansa)
const escenaSillon = () => {
  const pisoY = 1150;
  return `
  ${piso(pisoY)}
  ${sol(690, 600, 280, 420, pisoY, 560)}
  ${ventana(690, 600, 280, 420)}
  ${cortina(620, 578, 110, 560)}
  <!-- sillón -->
  <g>
    <rect x="292" y="1102" width="14" height="62" rx="4" fill="${MADERA}" ${L2}/>
    <rect x="548" y="1102" width="14" height="62" rx="4" fill="${MADERA}" ${L2}/>
    <path d="M 312 1010 L 312 850 Q 312 800 362 800 L 494 800 Q 544 800 544 850 L 544 1010 Z" fill="${TEXTIL}" ${L}/>
    <path d="M 340 830 Q 428 812 516 830" fill="none" ${L2} opacity=".6"/>
    <rect x="270" y="1060" width="314" height="52" rx="14" fill="${TEXTIL}" ${L}/>
    <rect x="320" y="990" width="214" height="78" rx="20" fill="#F6E4D2" ${L}/>
    <path d="M 334 1004 Q 427 994 520 1004" fill="none" ${L2} opacity=".6"/>
    <rect x="258" y="930" width="78" height="170" rx="34" fill="${TEXTIL}" ${L}/>
    <rect x="518" y="930" width="78" height="170" rx="34" fill="${TEXTIL}" ${L}/>
    <!--C--><path d="M 352 905 Q 350 862 392 858 L 452 866 Q 486 874 478 918 L 470 978 Q 420 990 366 978 Z" fill="${ROSA}" ${L}/><!--/C-->
    <!-- manta doblada sobre el brazo -->
    <path d="M 518 950 Q 556 938 596 950 L 596 1000 Q 556 990 518 1002 Z" fill="#FFFEFE" ${L2}/>
  </g>
  <!-- mesa lateral con taza y libro -->
  <g>
    <ellipse cx="672" cy="1012" rx="62" ry="14" fill="${MADERA}" ${L}/>
    <line x1="672" y1="1026" x2="672" y2="1150" ${L} stroke-width="5"/>
    <ellipse cx="672" cy="1152" rx="40" ry="8" fill="${MADERA}" ${L2}/>
    <rect x="630" y="984" width="70" height="16" rx="3" fill="#FFFEFE" ${L2}/>
    <rect x="636" y="972" width="58" height="12" rx="3" fill="${ROSA}" ${L2}/>
    <path d="M 686 940 L 690 970 Q 702 976 714 970 L 718 940 Z" fill="${TEXTIL}" ${L2}/>
    <path d="M 718 946 q 14 3 0 18" fill="none" ${L2}/>
  </g>
  <!--C-->${planta(150, 1062, 1.05)}<!--/C-->`;
};

// P9 · Soledad · un lugar íntimo de presencia propia: silla junto a la ventana con cuaderno (recogimiento, no aislamiento)
const escenaSilla = () => {
  const pisoY = 1150;
  return `
  ${piso(pisoY)}
  <!-- el sol entra desde la izquierda en esta escena: espejo del haz -->
  <g transform="translate(${W},0) scale(-1,1)">${sol(W - 390, 600, 280, 420, pisoY, 520)}</g>
  ${ventana(110, 600, 280, 420)}
  ${cortina(350, 578, 110, 560)}
  <!-- silla de madera, de tres cuartos, con un cuaderno abierto y un lápiz -->
  <g><!--C-->
    <!-- patas traseras: siguen de los parantes del respaldo -->
    <rect x="590" y="800" width="18" height="335" rx="6" fill="${MADERA}" ${L}/>
    <rect x="740" y="800" width="18" height="335" rx="6" fill="${MADERA}" ${L}/>
    <rect x="584" y="796" width="180" height="40" rx="12" fill="${MADERA}" ${L}/>
    <rect x="608" y="870" width="132" height="14" rx="5" fill="${MADERA}" ${L2}/>
    <!-- asiento en perspectiva, con cojín -->
    <path d="M 576 1004 L 772 1004 L 806 1044 L 542 1044 Z" fill="${MADERA}" ${L}/>
    <path d="M 542 1044 L 806 1044 L 806 1060 L 542 1060 Z" fill="${MADERA}" ${L}/>
    <!--/C--><path d="M 586 1010 L 764 1010 L 788 1038 L 562 1038 Z" fill="${ROSA}" ${L2}/><!--C-->
    <!-- patas delanteras -->
    <rect x="548" y="1060" width="18" height="102" rx="6" fill="${MADERA}" ${L}/>
    <rect x="782" y="1060" width="18" height="102" rx="6" fill="${MADERA}" ${L}/>
    <line x1="566" y1="1120" x2="782" y2="1120" ${L2}/>
    <!--/C--><!-- cuaderno abierto sobre el asiento -->
    <g transform="translate(676 1026) scale(${MODO.bn ? 0.55 : 1}) translate(-676 -1026)">
    <path d="M 604 1028 Q 640 1010 676 1020 Q 712 1010 748 1028 L 744 1036 Q 710 1022 676 1030 Q 642 1022 608 1036 Z" fill="#FFFEFE" ${L2}/>
    <line x1="676" y1="1020" x2="676" y2="1030" ${L2}/>
    <path d="M 618 1024 q 24 -8 48 -2 M 688 1022 q 24 -8 48 -2" fill="none" ${L2} opacity=".5"/>
    <line x1="706" y1="1018" x2="752" y2="1004" stroke="${OLIVA}" stroke-width="4" stroke-linecap="round"/>
    </g>
  </g>
  <!-- taza en el suelo junto a la silla -->
  <path d="M 838 1128 L 842 1160 Q 856 1166 870 1160 L 874 1128 Z" fill="${TEXTIL}" ${L2}/>
  <path d="M 874 1134 q 14 3 0 18" fill="none" ${L2}/>
  <!--C-->${planta(960, 1062, 1)}<!--/C-->`;
};

// P12 · Identidad · reencuentro con quien ya es: Dani entera frente a una ventana grande y su
// reflejo, entero y sereno, en el vidrio (nunca espejo roto). La figura viene de Flow/Canva.
const figura = (archivo) => {
  const f = path.join(RAIZ, archivo);
  const { execSync } = require("child_process");
  const [w, h] = execSync(`python3 -c "from PIL import Image; print(*Image.open('${f}').size)"`).toString().trim().split(" ").map(Number);
  return { url: "data:image/png;base64," + fs.readFileSync(f).toString("base64"), w, h };
};
const escenaReflejo = (p) => {
  const pisoY = 1250, fig = figura(p.figura);
  const alto = 670, ancho = alto * fig.w / fig.h, fx = 300, fy = pisoY + 14 - alto;
  const vx = 640, vy = 540, vw = 330, vh = 620, gx = vx + 16, gy = vy + 16, gw = vw - 32, gh = vh - 32;
  const ra = 430, rw = ra * fig.w / fig.h; // reflejo: más pequeño, como si estuviera más lejos en el vidrio
  return `
  ${piso(pisoY)}
  ${sol(vx, vy, vw, vh, pisoY, 420)}
  <defs><clipPath id="vidrio"><rect x="${gx}" y="${gy}" width="${gw}" height="${gh}"/></clipPath></defs>
  <!--C--><rect x="${vx}" y="${vy}" width="${vw}" height="${vh}" fill="${MADERA}" ${L}/><!--/C-->
  <rect x="${gx}" y="${gy}" width="${gw}" height="${gh}" fill="#FFFCF4" ${L}/>
  <g clip-path="url(#vidrio)" opacity=".34">
    <image href="${fig.url}" x="${-(gx + gw * 0.52 + rw / 2)}" y="${gy + gh - ra - 10}" width="${rw}" height="${ra}" transform="scale(-1,1)"/>
  </g>
  <rect x="${gx}" y="${gy}" width="${gw}" height="${gh}" fill="#FFF6E6" opacity=".18"/>
  <!--C--><rect x="${gx}" y="${gy + gh * 0.16 - 5}" width="${gw}" height="10" fill="${MADERA}" ${L2}/><!--/C-->
  <line x1="${gx + gw * 0.12}" y1="${gy + gh * 0.24}" x2="${gx + gw * 0.28}" y2="${gy + gh * 0.34}" ${L2} opacity=".4"/>
  <!--C--><rect x="${vx - 22}" y="${vy + vh}" width="${vw + 44}" height="18" fill="${MADERA}" ${L}/><!--/C-->
  ${cortina(vx + vw - 10, vy - 22, 90, 640)}
  <!--C-->${planta(130, pisoY - 88, 0.95)}<!--/C-->
  <!--ENCIMA-->
  <image href="${fig.url}" x="${fx}" y="${fy}" width="${ancho}" height="${alto}"/>`;
};

// P6 · Burnout · volver a estar: Dani corre la cortina por la mañana y la luz entra hasta ella.
// La cortina cuelga de la barra y su borde queda recogido en el puño de Dani (p.mano: punto del
// puño en la figura recortada, en píxeles).
const escenaCortina = (p) => {
  const pisoY = 1250, fig = figura(p.figura);
  const alto = 720, s = alto / fig.h, ancho = fig.w * s, fx = 150, fy = pisoY + 14 - alto;
  const hx = fx + p.mano[0] * s, hy = fy + p.mano[1] * s;
  const vx = hx + 110, vy = 560, vw = 330, vh = 560, rodY = 536;
  const izq = hx - 170, der = hx + 150;
  const cortinaAbierta = `
  <line x1="${izq - 30}" y1="${rodY}" x2="${vx + vw + 120}" y2="${rodY}" ${L}/>
  <circle cx="${izq - 34}" cy="${rodY}" r="6" fill="#fff" ${L}/>
  <path d="M ${izq} ${rodY} L ${der} ${rodY}
    C ${der - 10} ${rodY + 70}, ${hx + 40} ${hy - 70}, ${hx} ${hy}
    C ${hx - 20} ${hy + 160}, ${hx + 20} ${pisoY - 200}, ${hx + 4} ${pisoY - 16}
    Q ${hx - 40} ${pisoY - 4}, ${hx - 80} ${pisoY - 14} Q ${izq + 30} ${pisoY - 2}, ${izq} ${pisoY - 14} Z"
    fill="#F7F5F0" fill-opacity=".95" ${L}/>
  ${[0.25, 0.5, 0.75].map((k) => `<path d="M ${izq + (der - izq) * k} ${rodY + 6} Q ${hx - 20 + 30 * k} ${hy - 80}, ${hx - 6} ${hy - 4}" fill="none" ${L2}/>`).join("")}
  ${[0.3, 0.65].map((k) => `<path d="M ${hx - 6} ${hy + 10} Q ${hx - 30 - 60 * k} ${hy + 260}, ${hx - 20 - (hx - izq - 20) * k} ${pisoY - 18}" fill="none" ${L2}/>`).join("")}`;
  return `
  ${piso(pisoY)}
  ${sol(vx, vy, vw, vh, pisoY, 640)}
  <!--C-->${ventana(vx, vy, vw, vh)}<!--/C-->
  ${planta(vx + vw * 0.72, vy + vh - 90 * 0.42, 0.42)}
  ${cortina(vx + vw + 10, rodY, 80, 700).replace(/<line[^>]*\/>\s*<circle[^>]*\/>/, "")}
  ${cortinaAbierta}
  <!--C-->${planta(vx + vw + 70, pisoY - 88, 0.9)}<!--/C-->
  <!--ENCIMA-->
  <image href="${fig.url}" x="${fx}" y="${fy}" width="${ancho}" height="${alto}"/>`;
};

const ESCENAS = { sillon: escenaSillon, silla: escenaSilla, "dani-reflejo": escenaReflejo, "dani-cortina": escenaCortina };

function html(p) {
  const fondo = MODO.bn ? FONDOS_BN[p.fondo] : FONDOS[p.fondo];
  MODO.tono = fondo;
  const esc = bn(ESCENAS[p.escena](p)).split("<!--ENCIMA-->");
  return `<!doctype html><html><head><meta charset="utf-8"><style>
@font-face { font-family: "F"; src: url(${fuente("Fraunces-600.woff2")}) format("woff2"); font-weight: 600; }
@font-face { font-family: "F"; src: url(${fuente("Fraunces-500-italic.woff2")}) format("woff2"); font-style: italic; font-weight: 500; }
html, body { margin: 0; width: ${W}px; height: ${H}px; overflow: hidden; background: ${fondo}; -webkit-font-smoothing: antialiased; }
svg { position: absolute; inset: 0; }
.txt { position: absolute; left: ${M}px; width: ${W - 2 * M}px; top: 150px; }
.a, .b { text-wrap: balance; font-size: ${p.tam || 92}px; }
.a { font-family: "F"; font-weight: 600; color: ${NEGRO}; letter-spacing: -0.015em; line-height: 1.12; }
.b { font-family: "F"; font-style: italic; font-weight: 500; color: ${MODO.bn ? OLIVA : BORGONA}; line-height: 1.16; margin-top: 10px; }
</style></head><body>
<svg width="${W}" height="${H}" viewBox="0 0 ${W} ${H}">
  <defs><linearGradient id="disuelve" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="${fondo}" stop-opacity="1"/><stop offset="1" stop-color="${fondo}" stop-opacity="0"/>
  </linearGradient></defs>
  <rect x="0" y="480" width="${W}" height="${H - 480}" fill="${MODO.bn ? fondo : PARED}"/>
  ${esc[0]}
  <rect x="0" y="470" width="${W}" height="230" fill="url(#disuelve)"/>
  ${esc[1] || ""}
</svg>
<div class="txt"><div class="a">${tipo(p.portada.a)}</div>${p.portada.b ? `<div class="b">${tipo(p.portada.b)}</div>` : ""}</div>
</body></html>`;
}

module.exports = { bn, MODO, FONDOS_BN, fuente, tipo, figura, ventana, cortina, planta, piso, sol, L, L2, W, NEGRO, BORGONA, LT, MADERA, TEXTIL, ROSA, OLIVA, PARED, PISO, SOL, FONDOS, RAIZ };

if (require.main === module) (async () => {
  const datos = JSON.parse(fs.readFileSync(path.join(RAIZ, "feed/puentes.json"), "utf8"));
  const filtro = process.argv.slice(2).find((a) => !a.startsWith("--"));
  const nombre = MODO.bn ? "portada_bn.png" : "portada.png";
  const nav = await chromium.launch();
  for (const p of datos.puentes) {
    if (filtro && !p.id.startsWith(filtro)) continue;
    if (!ESCENAS[p.escena]) { console.log(`${p.id}: escena "${p.escena}" pendiente (imagen de Dani desde Canva)`); continue; }
    const dir = path.join(RAIZ, "salida", p.id);
    fs.mkdirSync(dir, { recursive: true });
    const pg = await nav.newPage({ viewport: { width: W, height: H } });
    await pg.setContent(html(p));
    await pg.evaluate(() => document.fonts.ready);
    await pg.screenshot({ path: path.join(dir, nombre) });
    await pg.close();
    console.log(path.join(dir, nombre));
  }
  await nav.close();
})();
