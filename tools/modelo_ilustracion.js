#!/usr/bin/env node
/*
 * MODELO de ilustración editorial para las portadas del feed (propuesta del 20-12).
 * Line art fino y uniforme en negro, blanco dominante, solo 2 elementos pintados con tonos de la paleta
 * (aquí: la taza en beige y la rama en salvia/oliva). Nada infantil: geometría precisa, sin contornos
 * gruesos, sin caras, sin sombras de caricatura, mucho aire.
 * P6 · «No volver a funcionar. / Volver a estar.»: la ventana abierta, la cortina que se mueve, una taza que humea.
 * Uso: node tools/modelo_ilustracion.js → assets/feed/modelo/p06_modelo.png (1000×1000) + salida/modelo_portada_p06.png
 */
const fs = require("fs"), path = require("path");
const { chromium } = require("playwright");
const { fuente, tipo, RAIZ } = require("./puente.js");
const PAL = require("./paleta.js");
const K = PAL.negro, B = PAL.blanco;
const T = `stroke="${K}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"`;
const Tl = `stroke="${K}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" opacity=".45"`;

const svg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 1000" width="1000" height="1000">
<rect width="1000" height="1000" fill="${B}"/>
<!-- barra de la cortina -->
<line x1="236" y1="138" x2="764" y2="138" ${T}/>
<circle cx="230" cy="138" r="6" fill="${B}" ${T}/><circle cx="770" cy="138" r="6" fill="${B}" ${T}/>
<!-- ventana -->
<rect x="330" y="176" width="340" height="520" fill="${B}" ${T}/>
<rect x="346" y="192" width="308" height="488" fill="${B}" ${T}/>
<line x1="500" y1="192" x2="500" y2="680" ${T}/>
<line x1="346" y1="420" x2="654" y2="420" ${T}/>
<line x1="560" y1="230" x2="600" y2="270" ${Tl}/><line x1="580" y1="232" x2="610" y2="262" ${Tl}/>
<!-- alféizar -->
<path d="M 304 696 L 696 696 L 710 714 L 290 714 Z" fill="${B}" ${T}/>
<line x1="298" y1="714" x2="702" y2="714" ${T}/>
<!-- cortina derecha, quieta -->
<path d="M 688 138 L 690 860 L 752 860 L 750 138 Z" fill="${B}" ${T}/>
<path d="M 718 150 C 716 400, 722 620, 720 850" fill="none" ${Tl}/>
<!-- cortina izquierda, levantada por el aire -->
<path d="M 250 138 C 246 420, 256 640, 268 860 Q 300 874 330 862 Q 352 852 366 862
         C 374 700, 430 520, 452 360 C 462 280, 420 190, 404 138 Z" fill="${B}" ${T}/>
<path d="M 300 150 C 300 420, 306 640, 312 858" fill="none" ${Tl}/>
<path d="M 360 150 C 388 260, 400 420, 352 600" fill="none" ${Tl}/>
<!-- PINTADO 1 · taza (beige) con vapor -->
<ellipse cx="452" cy="694" rx="56" ry="8" fill="${B}" ${T}/>
<path d="M 420 640 L 426 690 Q 452 700 478 690 L 484 640 Z" fill="${PAL.beige}" ${T}/>
<ellipse cx="452" cy="640" rx="32" ry="6" fill="${PAL.beige}" ${T}/>
<path d="M 484 652 q 20 2 18 18 q -2 12 -20 12" fill="none" ${T}/>
<path d="M 444 624 c -12 -16 10 -26 -2 -44 c -8 -12 2 -22 6 -28" fill="none" ${Tl}/>
<path d="M 462 622 c -10 -14 8 -22 -2 -38" fill="none" ${Tl}/>
<!-- PINTADO 2 · vaso con una rama (salvia, nervios oliva) -->
<path d="M 560 620 L 564 694 L 596 694 L 600 620" fill="${B}" ${T}/>
<line x1="562" y1="648" x2="598" y2="648" ${Tl}/>
<path d="M 580 690 C 582 640, 576 580, 590 520" fill="none" ${T}/>
${[[583, 640, -1, 0], [579, 610, 1, 1], [582, 580, -1, 2], [586, 552, 1, 3], [589, 528, -1, 4]].map(([x, y, s, i]) =>
  `<path d="M ${x} ${y} C ${x + 14 * s} ${y - 18}, ${x + 40 * s} ${y - 16}, ${x + 50 * s} ${y - 10} C ${x + 36 * s} ${y + 2}, ${x + 14 * s} ${y + 6}, ${x} ${y} Z" fill="${PAL.salvia}" ${T}/>
   <path d="M ${x + 4 * s} ${y - 2} L ${x + 40 * s} ${y - 9}" fill="none" stroke="${PAL.oliva}" stroke-width="1.6" stroke-linecap="round"/>`).join("")}
<!-- piso: una sola línea -->
<line x1="150" y1="880" x2="850" y2="880" ${T}/>
</svg>`;

(async () => {
  const nav = await chromium.launch();
  let pg = await nav.newPage({ viewport: { width: 1000, height: 1000 } });
  await pg.setContent(`<html><body style="margin:0">${svg}</body></html>`);
  const img = path.join(RAIZ, "assets/feed/modelo/p06_modelo.png");
  await pg.screenshot({ path: img });
  await pg.close();
  // la portada completa, sobre blanco y sin letras (las letras son el pendiente de Daniela)
  const url = "data:image/png;base64," + fs.readFileSync(img).toString("base64");
  pg = await nav.newPage({ viewport: { width: 1080, height: 1350 } });
  await pg.setContent(`<html><body style="margin:0;width:1080px;height:1350px;background:${B};display:flex;align-items:center;justify-content:center">
    <img src="${url}" style="width:960px;height:960px"></body></html>`);
  await pg.screenshot({ path: path.join(RAIZ, "salida/modelo_portada_p06.png") });
  await nav.close();
  console.log(img);
})();
