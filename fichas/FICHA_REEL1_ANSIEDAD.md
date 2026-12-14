# Ficha · Reel 1 · Ansiedad
**Versión:** final con cierre de marca (14-12-2026) · 41,7 s · 1080×1920 · 30 fps · H.264 · sin audio (la música se agrega en Instagram)
**Archivos:** `salida/P01-reel1-ansiedad/reel1_ansiedad_final_1080.mp4` (para publicar; fuera de git) y `reel1_ansiedad_final_720p.mp4` (revisión)

## Base
- Video aprobado v11 (`assets/referencias/reel1_v11.mp4`, 42,7 s), sin cambios hasta los 34,9 s (última frase: "que no sé qué es.").
- **Sale el cierre anterior** (espiral sobre crema + "A veces la salida es mirar hacia adentro.").

## Cierre nuevo (decisión de Daniela, 14-12)
- 34,9 s: la escena se funde (0,6 s) a rosado claro #F8E6EA.
- La espiral del Reel 1 (la misma acuarela, al 60 %) se dibuja de afuera hacia adentro en 2 s y aparece el punto que late.
- La frase *"A veces el camino comienza mirando hacia adentro."* (Fraunces Itálica 500, 84 px, borgoña) se escribe encima palabra por palabra mientras la espiral gira cada vez más lento.
- Línea fina y **@miradainterna.cl** (Inter 500, 52 px). Final a los 41,7 s.
- Es el mismo cierre de los 4 Reels (`assets/firma/cierre_firma_espiral.mp4`).

## Cómo se rehace
```
python3 tools/agregar_cierre.py assets/referencias/reel1_v11.mp4 34.9 salida/P01-reel1-ansiedad/reel1_ansiedad_final_1080.mp4 salida/P01-reel1-ansiedad/reel1_ansiedad_final_720p.mp4
```

## Pendientes
- Voz en off de Daniela (si se agrega, se sincroniza antes del cierre).
