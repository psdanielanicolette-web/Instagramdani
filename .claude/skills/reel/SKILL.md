---
name: reel
description: Produce un Reel animado de Dani de punta a punta con el proceso automatizado (guion validado → escenas → imágenes de Canva → separación → tabla del reel → revisión → hoja de contacto → render). Úsala cuando Daniela diga "/reel", "hagamos el reel N", "produce el reel de <eje>", "renderiza el reel" o pida rehacer un reel con un guion nuevo.
---

# /reel · Producción de un Reel de Dani

Uso: `/reel <N> [eje]` (por ejemplo `/reel 4 identidad`). Todo en español.

Antes de empezar lee `CLAUDE.md` (reglas de marca, pilares, movimiento, encuadre para historias y tarjeta de firma). Para cualquier decisión de cámara o ritmo usa la skill **director-movimiento**.

## Paradas obligatorias (no se saltan)
1. **Guion:** solo texto validado en `guiones/reels-2-3-4-validados.md` o en un `flujo/*/05-final.md` con "ESTADO: aprobado por Daniela" (Daniela y Teo). Si el cierre usa palabras descartadas o no está validado, propón opciones, pásalas por el agente **teo** y espera.
2. **Poses de Canva:** muestra la hoja de poses y espera a que Daniela elija.
3. **Hoja de contacto:** muéstrala y espera la aprobación antes de `--render`.

## Pasos
1. **Tabla de pantallas** con tiempos (como la del Reel 3), 40-45 s: intro 1,7 s (primera frase ≈0,9 s), cuerpo, respiro sin texto, mundo interno, cierre en borgoña sobre la última escena y, al final, el **cierre de marca con espiral** (6,8 s, `"firma": {"modo": "espiral", "desde": <corte>}`; ver CLAUDE.md). Total 40-46 s.
2. **Plan de escenas** en `reels/rN-*/planos-y-escenas.md`: la acción dice lo mismo que la frase, un objeto vivo por escena, nunca iconografía de salud mental (y en Soledad nunca una mujer sola).
3. **Fondo:** si el lugar no existe en `hyperframes/capas_fondos/`, dibújalo en Remotion (`video/src/reel/LineArt.tsx`, estilo del Reel 1) y exporta la composición `FondoCapa` con los modos `base`, `cortina`, `planta`, `sol` (y `pano` si aplica) a `hyperframes/capas_fondos/<fondo>_<modo>.png`.
4. **Imágenes de Dani en Canva** (gratis, con el rostro oficial como referencia; nunca Flow). Exporta cada pose a `assets/dani/rN/<nombre>_canva.png` (944×1680). Detalles en `reels/r3-soledad/IMAGENES_CANVA.md`.
5. **`recorte.json`:** por imagen, los puntos de la mesa y los objetos (`objetos`, `gente`, `sillas`, `zona_mesa`) y la `vela` si la hay. **Los ojos NO hacen falta:** se detectan solos.
6. **`reel.json` mínimo:** `id`, `titulo`, `nombre`, `salida`, `carpeta_dani`, `detalles`, `duracion`, `escenas` (id, fondo, desde, hasta, `dani.imagenes`; opcional `camara: "acercar"|"alejar"`, `dani.centrar: false`, `primerplano`, `haz`) y `frases` y `cierre`. Todo lo demás lo completa la plantilla; lo que escribas a mano manda.
7. **Correr:**
   ```bash
   python3 tools/producir_reel.py reels/rN-*
   ```
   Revisa los avisos de zona segura y el `check`, mira la hoja de contacto (`salida/.../<nombre>_hoja_contacto.jpg`) y muéstrasela a Daniela.
8. **Tras la aprobación:**
   ```bash
   python3 tools/producir_reel.py reels/rN-* --desde generar --render
   ```
9. **Ficha** en `fichas/FICHA_REELn_*.md` + Word (`node tools/md_a_word.js`), commit en español y push. El 1080 queda fuera de git: envíalo a Daniela.

## Si algo falla
- "no encontré el rostro": marca `ojos` a mano en `recorte.json` ([cx, cy, ancho, alto] por ojo).
- La mesa o una mano salen en line art (o al revés): ajusta los puntos de `recorte.json` y vuelve a correr (el paso de figuras se rehace solo si cambia la imagen; borra `assets/dani/rN/<nombre>.png` para forzarlo).
- Aviso "la cabeza entra en el texto": baja la cabeza con `dani.y` o acorta la frase a menos líneas.
