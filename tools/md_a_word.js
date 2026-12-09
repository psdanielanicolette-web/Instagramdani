// Convierte un documento del proyecto (Markdown simple) a Word (.docx), en horizontal.
// Uso: node tools/md_a_word.js <entrada.md> <salida.docx> ["Título del documento"]
// Entiende: # títulos, ## subtítulos, ### apartados, tablas con |, listas con - y 1.,
// citas con >, **negrita** y *cursiva*. Las líneas --- se omiten.
const fs = require("fs");
const {
  Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell, WidthType,
  ShadingType, HeadingLevel, AlignmentType, PageOrientation, LevelFormat, BorderStyle,
} = require("docx");

const [, , entrada, salida, tituloDoc] = process.argv;
const lineas = fs.readFileSync(entrada, "utf8").split("\n");
const ANCHO = 14838; // A4 horizontal (16838) menos márgenes de 1000 a cada lado
const FUENTE = "Arial";
const BORGONA = "7D4F6A";

function runs(texto, base = {}) {
  // **negrita**, *cursiva*, `código`
  const out = [];
  const re = /(\*\*[^*]+\*\*|\*[^*]+\*|`[^`]+`)/g;
  let i = 0, m;
  while ((m = re.exec(texto))) {
    if (m.index > i) out.push(new TextRun({ text: texto.slice(i, m.index), font: FUENTE, ...base }));
    const t = m[0];
    if (t.startsWith("**")) out.push(new TextRun({ text: t.slice(2, -2), bold: true, font: FUENTE, ...base }));
    else if (t.startsWith("`")) out.push(new TextRun({ text: t.slice(1, -1), font: "Courier New", ...base }));
    else out.push(new TextRun({ text: t.slice(1, -1), italics: true, font: FUENTE, ...base }));
    i = m.index + t.length;
  }
  if (i < texto.length) out.push(new TextRun({ text: texto.slice(i), font: FUENTE, ...base }));
  return out.length ? out : [new TextRun({ text: "", font: FUENTE })];
}

function celdas(l) {
  return l.trim().replace(/^\|/, "").replace(/\|$/, "").split("|").map((c) => c.trim());
}

function tabla(filas) {
  const n = filas[0].length;
  // ancho de columna según el texto más largo (con mínimo y máximo)
  const largos = Array.from({ length: n }, (_, j) =>
    Math.min(60, Math.max(12, ...filas.map((f) => (f[j] || "").replace(/\*/g, "").length))),
  );
  const total = largos.reduce((a, b) => a + b, 0);
  const anchos = largos.map((l) => Math.floor((l / total) * ANCHO));
  anchos[n - 1] += ANCHO - anchos.reduce((a, b) => a + b, 0);
  const borde = { style: BorderStyle.SINGLE, size: 4, color: "BFB6AE" };
  const bordes = { top: borde, bottom: borde, left: borde, right: borde };
  return new Table({
    width: { size: ANCHO, type: WidthType.DXA },
    columnWidths: anchos,
    rows: filas.map((f, i) =>
      new TableRow({
        tableHeader: i === 0,
        children: anchos.map((w, j) =>
          new TableCell({
            width: { size: w, type: WidthType.DXA },
            borders: bordes,
            shading: i === 0 ? { type: ShadingType.CLEAR, color: "auto", fill: "EED3BB" } : undefined,
            margins: { top: 60, bottom: 60, left: 90, right: 90 },
            children: [new Paragraph({ children: runs(f[j] || "", { size: 18, bold: i === 0 ? true : undefined }) })],
          }),
        ),
      }),
    ),
  });
}

const hijos = [];
if (tituloDoc) hijos.push(new Paragraph({ heading: HeadingLevel.TITLE, children: runs(tituloDoc) }));
for (let i = 0; i < lineas.length; i++) {
  const l = lineas[i];
  if (!l.trim() || /^-{3,}\s*$/.test(l.trim())) continue;
  if (l.trim().startsWith("|")) {
    const filas = [];
    while (i < lineas.length && lineas[i].trim().startsWith("|")) {
      if (!/^\|?\s*:?-{2,}/.test(lineas[i].trim())) filas.push(celdas(lineas[i]));
      i++;
    }
    i--;
    hijos.push(tabla(filas));
    hijos.push(new Paragraph({ children: [] }));
    continue;
  }
  let m;
  if ((m = l.match(/^(#{1,3})\s+(.*)/))) {
    const nivel = [HeadingLevel.HEADING_1, HeadingLevel.HEADING_2, HeadingLevel.HEADING_3][m[1].length - 1];
    hijos.push(new Paragraph({ heading: nivel, children: runs(m[2]) }));
  } else if ((m = l.match(/^(\s*)[-*]\s+(.*)/))) {
    hijos.push(new Paragraph({ numbering: { reference: "vinetas", level: m[1].length >= 2 ? 1 : 0 }, children: runs(m[2]) }));
  } else if ((m = l.match(/^(\s*)\d+\.\s+(.*)/))) {
    hijos.push(new Paragraph({ numbering: { reference: "numeros", level: m[1].length >= 2 ? 1 : 0 }, children: runs(m[2]) }));
  } else if ((m = l.match(/^>\s?(.*)/))) {
    hijos.push(new Paragraph({ indent: { left: 400 }, children: runs(m[1], { italics: true, color: "5A524C" }) }));
  } else {
    hijos.push(new Paragraph({ children: runs(l.trim()) }));
  }
}

const titulo = (size, color) => ({ run: { font: FUENTE, size, bold: true, color }, paragraph: { spacing: { before: 240, after: 120 }, keepNext: true } });
const doc = new Document({
  styles: {
    default: { document: { run: { font: FUENTE, size: 21 } } },
    paragraphStyles: [
      { id: "Title", name: "Title", basedOn: "Normal", run: { font: FUENTE, size: 40, bold: true, color: BORGONA }, paragraph: { spacing: { before: 0, after: 240 }, keepNext: true } },
      { id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", quickFormat: true, ...titulo(32, BORGONA), paragraph: { spacing: { before: 360, after: 160 }, keepNext: true, outlineLevel: 0 } },
      { id: "Heading2", name: "Heading 2", basedOn: "Normal", next: "Normal", quickFormat: true, ...titulo(26, "2D2825"), paragraph: { spacing: { before: 280, after: 120 }, keepNext: true, outlineLevel: 1 } },
      { id: "Heading3", name: "Heading 3", basedOn: "Normal", next: "Normal", quickFormat: true, ...titulo(22, "2D2825"), paragraph: { spacing: { before: 200, after: 100 }, keepNext: true, outlineLevel: 2 } },
    ],
  },
  numbering: {
    config: [
      { reference: "vinetas", levels: [0, 1].map((lv) => ({ level: lv, format: LevelFormat.BULLET, text: lv ? "◦" : "•", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 500 + lv * 400, hanging: 260 } } } })) },
      { reference: "numeros", levels: [0, 1].map((lv) => ({ level: lv, format: LevelFormat.DECIMAL, text: `%${lv + 1}.`, alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 500 + lv * 400, hanging: 300 } } } })) },
    ],
  },
  sections: [{
    properties: { page: { size: { width: 11906, height: 16838, orientation: PageOrientation.LANDSCAPE }, margin: { top: 900, bottom: 900, left: 1000, right: 1000 } } },
    children: hijos,
  }],
});
Packer.toBuffer(doc).then((b) => { fs.writeFileSync(salida, b); console.log("Word:", salida); });
