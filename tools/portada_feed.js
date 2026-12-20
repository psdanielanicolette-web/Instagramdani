#!/usr/bin/env node
/*
 * Portadas del feed en AJEDREZ (decisión de Daniela, 20-12; referencias «by Misia»).
 *  - Pares: «bodegón» (un solo objeto sereno en un panel suave + la frase pequeña debajo).
 *    Si existe la foto en feed/portadas_feed.json (foto.archivo), se usa la foto en vez del dibujo.
 *  - Impares: tipográficas (rótulo «Psicología clínica · eje», frase, @miradainterna.cl).
 *  - Identidad visual (docs/marca) con la paleta actualizada (docs/marca/paleta.md, tools/paleta.js); trazo único;
 *    composición simétrica; blanco generoso. Fraunces (títulos) + Inter (rótulos).
 * Las portadas son libres: no muestran el contenido de la pieza.
 *
 * Uso: node tools/portada_feed.js [P04]  → salida/<id>/portada_feed.png (post 1080×1350 · reel 1080×1920)
 */
const fs = require("fs");
const path = require("path");
const { chromium } = require("playwright");
const { fuente, tipo, RAIZ } = require("./puente.js");

const PAL = require("./paleta.js");
const BL = PAL.blanco, BE = PAL.beige, MA = "#D7B18F" /* solo en los dibujos de respaldo, fuera de la paleta */, OL = PAL.oliva, NE = PAL.negro;
const T = `stroke="${NE}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"`;
const FONDO = { blanco: BL, beige: BE, salvia: PAL.salvia };
const W = 1080;
// Variantes de prueba (20-12): VARIANTE=A|B|C → fondo beige 15 % y el verde como elemento gráfico; letras siempre sólidas.
const VAR = process.env.VARIANTE || "";
const SIN_LETRAS = process.argv.includes("--sin-letras"); // variante: la imagen sola, sin la frase debajo

// ---------- bodegones: un objeto, trazo único, centrados en una caja de 600×520 (origen arriba-izq.) ----------
const mesa = (y) => `<line x1="40" y1="${y}" x2="560" y2="${y}" ${T}/>`;
const OBJ = {
  // P2 · computador cerrado y una taza
  2: () => `${mesa(430)}
    <path d="M 150 430 L 190 404 L 410 404 L 450 430 Z" fill="${BL}" ${T}/>
    <line x1="160" y1="424" x2="440" y2="424" ${T}/>
    <path d="M 470 360 L 476 430 L 524 430 L 530 360 Z" fill="${MA}" ${T}/>
    <path d="M 530 376 q 22 4 16 26 q -4 12 -18 12" fill="none" ${T}/>`,
  // P4 · velador con un vaso de agua y una lámpara apagada
  4: () => `${mesa(470)}
    <rect x="200" y="300" width="200" height="24" fill="${MA}" ${T}/>
    <line x1="220" y1="324" x2="220" y2="470" ${T}/><line x1="380" y1="324" x2="380" y2="470" ${T}/>
    <line x1="220" y1="410" x2="380" y2="410" ${T}/>
    <path d="M 250 300 L 254 240 L 286 240 L 290 300 Z" fill="${BL}" ${T}/>
    <line x1="253" y1="262" x2="287" y2="262" ${T} opacity=".5"/>
    <line x1="340" y1="300" x2="340" y2="200" ${T}/>
    <path d="M 300 200 L 380 200 L 362 140 L 318 140 Z" fill="${BL}" ${T}/>
    <ellipse cx="340" cy="300" rx="26" ry="6" fill="${BL}" ${T}/>`,
  // P6 · cortina abierta y una rama de olivo en la ventana
  6: () => `
    <rect x="150" y="40" width="300" height="360" fill="${BL}" ${T}/>
    <line x1="300" y1="40" x2="300" y2="400" ${T}/>
    <line x1="120" y1="400" x2="480" y2="400" ${T}/>
    <line x1="90" y1="20" x2="510" y2="20" ${T}/>
    <path d="M 120 20 C 150 140, 200 200, 210 300 C 200 360, 150 420, 120 470 L 100 470 L 100 20 Z" fill="${BL}" ${T}/>
    <path d="M 500 20 L 500 470 L 450 470 C 470 330, 470 160, 440 20 Z" fill="${BL}" ${T}/>
    <path d="M 290 400 L 284 340 Q 300 330 316 340 L 310 400 Z" fill="${BL}" ${T}/>
    <path d="M 300 336 C 302 300, 296 270, 306 236" fill="none" ${T}/>
    ${[[300, 300, -1], [302, 280, 1], [298, 262, -1], [304, 248, 1]].map(([x, y, s]) =>
      `<path d="M ${x} ${y} q ${14 * s} -8 ${26 * s} -2 q ${-12 * s} 10 ${-26 * s} 2 z" fill="${OL}" ${T}/>`).join("")}`,
  // P8 · dos tazas en la misma mesa, con distancia entre ellas
  8: () => `<rect x="60" y="380" width="480" height="20" fill="${MA}" ${T}/>
    <line x1="90" y1="400" x2="90" y2="500" ${T}/><line x1="510" y1="400" x2="510" y2="500" ${T}/>
    ${[150, 400].map((x) => `<path d="M ${x} 320 L ${x + 6} 380 L ${x + 54} 380 L ${x + 60} 320 Z" fill="${BL}" ${T}/>
      <path d="M ${x + 60} 334 q 22 4 16 26 q -4 12 -18 12" fill="none" ${T}/>
      <ellipse cx="${x + 30}" cy="380" rx="44" ry="7" fill="${BL}" ${T}/>`).join("")}`,
  // P10 · cuaderno abierto en blanco y un lápiz (vista superior)
  10: () => `
    <path d="M 100 120 L 300 140 L 500 120 L 500 420 L 300 440 L 100 420 Z" fill="${BL}" ${T}/>
    <line x1="300" y1="140" x2="300" y2="440" ${T}/>
    <g transform="rotate(-24 300 480)"><rect x="200" y="470" width="220" height="14" rx="3" fill="${MA}" ${T}/>
    <path d="M 420 470 L 446 477 L 420 484 Z" fill="${BL}" ${T}/></g>`,
  // P12 · florero con espigas secas y dos libros
  12: () => `${mesa(470)}
    <rect x="130" y="440" width="200" height="30" fill="${BE}" ${T}/>
    <rect x="150" y="412" width="170" height="28" fill="${BL}" ${T}/>
    <path d="M 390 470 C 350 470, 344 400, 370 370 C 384 352, 376 330, 380 316 L 420 316 C 424 330, 416 352, 430 370 C 456 400, 450 470, 410 470 Z" fill="${BL}" ${T}/>
    ${[[-70, 120], [-30, 150], [10, 160], [50, 140], [86, 110]].map(([dx, h]) =>
      `<path d="M 400 318 Q ${400 + dx * 0.4} ${318 - h * 0.6}, ${400 + dx} ${318 - h}" fill="none" ${T}/>
       <ellipse cx="${400 + dx}" cy="${318 - h}" rx="9" ry="24" transform="rotate(${dx * 0.4} ${400 + dx} ${318 - h})" fill="${MA}" ${T}/>`).join("")}`,
};

const htmlPieza = (p) => {
  const reel = p.formato === "reel";
  const H = reel ? 1920 : 1350, top = reel ? 240 : 0, alto = reel ? 1440 : 1350;
  let cuerpo, bg;
  if (p.foto) {
    bg = BL;
    // la foto la genera Daniela con Nano Banana (ideas en flow/PORTADAS_FEED_IMAGENES_NANO_BANANA.md);
    // mientras no exista, queda un marcador neutro en su lugar
    const foto = fs.existsSync(path.join(RAIZ, p.foto.archivo))
      ? `<img src="data:image/png;base64,${fs.readFileSync(path.join(RAIZ, p.foto.archivo)).toString("base64")}" style="width:100%;height:100%;object-fit:cover">`
      : `<div class="hueco">Imagen ${p.id.slice(0, 3)}<br>(Nano Banana)</div>`;
    cuerpo = SIN_LETRAS ? `<div class="sola">${foto}</div>` : `<div class="panel">${foto}</div>
      <div class="pie"><div class="rot">${p.eje}</div>
      <div class="fa">${tipo(p.a)}</div>${p.b ? `<div class="fb">${tipo(p.b)}</div>` : ""}</div>`;
  } else {
    bg = process.env.PORTADA_FONDO || PAL.beige_medio; // ajedrez: blanco (imagen) · beige al 50 % (frase), el verde con protagonismo
    if (VAR) bg = "#FCF8F4";
    const cred = VAR ? `<div class="cred">Psicóloga clínica · Enfoque fenomenológico</div>` : "";
    cuerpo = `<div class="tx"><div class="rot">Psicología clínica · ${p.eje}</div><div class="raya"></div>
      <div class="ta">${tipo(p.a)}</div>${p.b ? `<div class="tb">${tipo(p.b)}</div>` : ""}</div>
      ${VAR === "A" ? `<div class="banda">${cred}<div class="firma2">@miradainterna.cl</div></div>`
        : VAR === "B" ? `<div class="marco"></div><div class="firma">${cred}@miradainterna.cl</div>`
        : VAR === "C" ? `<div class="hoja"></div><div class="firma">${cred}@miradainterna.cl</div>`
        : `<div class="firma">@miradainterna.cl</div>`}`;
  }
  const osc = bg === OL;
  let c1 = osc ? BL : OL, c2 = osc ? BE : PAL.salvia_profundo, c3 = osc ? BE : PAL.salvia_profundo;
  if (VAR) { c1 = NE; c2 = OL; c3 = OL; } // letras sólidas: negro y oliva
  return { H, html: `<!doctype html><html><head><meta charset="utf-8"><style>
@font-face { font-family: "F"; src: url(${fuente("Fraunces-600.woff2")}) format("woff2"); font-weight: 600; }
@font-face { font-family: "F"; src: url(${fuente("Fraunces-500-italic.woff2")}) format("woff2"); font-style: italic; font-weight: 500; }
@font-face { font-family: "I"; src: url(${fuente("Inter-500.woff2")}) format("woff2"); font-weight: 500; }
html, body { margin: 0; width: ${W}px; height: ${H}px; overflow: hidden; background: ${bg}; -webkit-font-smoothing: antialiased; }
.caja { position: absolute; left: 0; top: ${top}px; width: ${W}px; height: ${alto}px; }
.panel { position: absolute; left: 110px; right: 110px; top: 110px; height: ${alto - 520}px; background: ${BL};
  display: flex; align-items: center; justify-content: center; overflow: hidden; }
.pie { position: absolute; left: 110px; right: 110px; top: ${alto - 370}px; text-align: center; }
.rot { font-family: "I"; font-size: 22px; letter-spacing: .32em; text-transform: uppercase; color: ${c3}; }
.pie .rot { margin-bottom: 26px; }
.pie .rot::after { content: ""; display: block; width: 48px; height: 3px; border-radius: 2px; background: ${PAL.salvia}; margin: 16px auto 0; }
.fa, .fb { font-family: "F"; font-size: 50px; line-height: 1.2; text-wrap: balance; color: ${NE}; }
.fa { font-weight: 600; } .fb { font-style: italic; font-weight: 500; color: ${OL}; }
.tx { position: absolute; left: 130px; right: 130px; top: 50%; transform: translateY(-50%); text-align: center; }
.raya { width: 120px; height: 5px; border-radius: 3px; background: ${PAL.salvia}; margin: 34px auto 46px; }
.sola { position: absolute; left: 60px; right: 60px; top: ${(alto - 960) / 2}px; height: 960px; display: flex; align-items: center; justify-content: center; }
.hueco { font-family: "I"; font-size: 30px; letter-spacing: .1em; color: #B9B4AD; text-align: center; line-height: 1.6; }
.ta, .tb { font-family: "F"; font-size: 82px; line-height: 1.14; text-wrap: balance; }
.ta { font-weight: 600; color: ${c1}; letter-spacing: -0.01em; } .tb { font-style: italic; font-weight: 500; color: ${c2}; margin-top: 12px; }
.firma { position: absolute; left: 0; right: 0; bottom: 110px; text-align: center; font-family: "I"; font-size: 24px; letter-spacing: .08em; color: ${c3}; }
.cred { font-family: "I"; font-size: 22px; letter-spacing: .14em; text-transform: uppercase; color: ${OL}; margin-bottom: 12px; }
.banda { position: absolute; left: 0; right: 0; bottom: 0; height: 190px; background: ${PAL.salvia}; display: flex; flex-direction: column; align-items: center; justify-content: center; }
.firma2 { font-family: "I"; font-size: 26px; letter-spacing: .08em; color: ${OL}; }
.marco { position: absolute; inset: 46px; border: 5px solid ${PAL.salvia}; }
.hoja { display: none; }
${VAR === "C" ? `.tx .rot { display: inline-block; background: ${PAL.salvia}; padding: 16px 30px 14px 36px; border-radius: 40px; color: ${OL}; } .tx .raya { display: none; } .tx .ta { margin-top: 56px; }` : ""}
${VAR ? `.pie .rot { color: ${OL}; } .pie .rot::after { width: 90px; height: 5px; } .fb { color: ${OL}; } .fa { color: ${NE}; }` : ""}
</style></head><body><div class="caja">${cuerpo}</div></body></html>` };
};

(async () => {
  const datos = JSON.parse(fs.readFileSync(path.join(RAIZ, "feed/portadas_feed.json"), "utf8"));
  const filtro = process.argv.slice(2).find((a) => !a.startsWith("--"));
  const nav = await chromium.launch();
  for (const p of datos.portadas) {
    if (filtro && !p.id.startsWith(filtro)) continue;
    const { H, html } = htmlPieza(p);
    const pg = await nav.newPage({ viewport: { width: W, height: H } });
    await pg.setContent(html);
    await pg.evaluate(() => document.fonts.ready);
    const dir = VAR ? path.join(RAIZ, "salida/pruebas", `variante_${VAR}`, p.id) : path.join(RAIZ, "salida", p.id);
    fs.mkdirSync(dir, { recursive: true });
    await pg.screenshot({ path: path.join(dir, SIN_LETRAS && p.foto ? "portada_feed_sin_letras.png" : "portada_feed.png") });
    await pg.close();
    console.log(path.join(dir, SIN_LETRAS && p.foto ? "portada_feed_sin_letras.png" : "portada_feed.png"));
  }
  await nav.close();
})();
