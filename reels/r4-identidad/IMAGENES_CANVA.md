# Reel 4 · Identidad · Imágenes para generar en Canva

> **15-12:** esta vez las imágenes se hacen en **Flow** (se agotaron los créditos de Canva). Los prompts vigentes están en `flow/REEL4_IDENTIDAD_COPIAR_Y_PEGAR.md` (7 imágenes, con las poses B de la lista y de la pausa).
En Canva se usa **Magic Media → Imagen**, en formato **vertical 9:16**, y siempre con el **rostro oficial** adjunto como referencia (`assets/referencias/dani_ROSTRO_OFICIAL.webp`; en Canva es la imagen `MAHdRc43IPg`).
Para la imagen 2B, edita la 2A ("Same image, …") en vez de generar una nueva, así las dos poses quedan alineadas.

Descarga cada imagen en tamaño completo (PNG) y adjúntala en el chat con su nombre. Quedan en `assets/dani/r4/` como `<nombre>_canva.png`. Después se corre un solo comando:
`python3 tools/producir_reel.py reels/r4-identidad`

**Dani:** el mismo rostro de siempre, pelo largo ondulado burdeo oscuro y suéter de punto beige.
**La amiga:** pelo corto castaño y suéter terracota suave; la misma en todas las imágenes.
**Fondo:** blanco liso, porque el café lo dibuja Remotion (`cafe` en `video/src/reel/LineArt.tsx`). El tercio superior va vacío para el texto.

| # | Archivo | Escena · frase |
|---|---|---|
| 1 | r4_cafe | El café · "Me preguntan qué quiero." · **ya existe:** https://www.canva.com/M/MAHduHC3eB0 |
| 2A | r4_lista_dos | La lista · "Y respondo con lo que tengo que hacer." / "Soy la que cumple," |
| 2B | r4_lista_cuatro | La lista · "la que resuelve, la que sostiene." (un dedo por cada "la que") |
| 3 | r4_telefono | Lo de todos · "Entre tanto hacer, ya no sé dónde estoy yo." |
| 4 | r4_pausa | La pausa (respiro) · "No es que me haya perdido." |
| 5 | r4_ventana | Mundo interno · cierre en borgoña "Quizá hay un espacio entre eso que quiero y yo." |

## Prompts para copiar y pegar

**1 · r4_cafe**: ya está generada; usa el enlace de la tabla.

**2A · r4_lista_dos**
```
Medium shot of the same woman from the reference image (same face, same long wavy dark burgundy hair, same beige knit sweater, same semi-realistic editorial illustration style) seated at a small round café table, answering quickly with an efficient, busy expression, one hand raised counting on her fingers, two fingers up. Her friend (short brown hair, soft terracotta sweater) partly visible at the edge of the frame. A cream ceramic cup on the table. Soft warm morning light. Plain flat white background, no walls. The upper third of the frame is empty white. Clean ink outline, flat colors with soft shading. Not anime. No text.
```
**2B · r4_lista_cuatro** (editando la 2A)
```
Same image, same pose and framing, now four fingers up.
```

**3 · r4_telefono**
```
Medium shot of the same woman from the reference image (same face, same long wavy dark burgundy hair, same beige knit sweater, same semi-realistic editorial illustration style) seated at a small café table, looking down at her phone in her hand; on the table an open planner full of blank sticky notes and a cream ceramic cup. Absorbed, calm, not sad. Soft warm morning light. Plain flat white background, no walls. The upper third of the frame is empty white. Clean ink outline, flat colors with soft shading. Not anime. No text, no letters.
```

**4 · r4_pausa**
```
Medium close-up of the same woman from the reference image (same face, same long wavy dark burgundy hair, same beige knit sweater, same semi-realistic editorial illustration style) seated at a café table, silent, her gaze lowered to the cream cup she holds, serene, without guilt, not sad. Her friend (short brown hair, soft terracotta sweater) sits across, softly visible, waiting with a gentle warm smile. Soft warm morning light. Plain flat white background, no walls. The upper third of the frame is empty white. Clean ink outline, flat colors with soft shading. Not anime. No text.
```

**5 · r4_ventana**
```
The same woman from the reference image (same face, same long wavy dark burgundy hair, same beige knit sweater, same semi-realistic editorial illustration style) seated at a café table, holding her cream cup with both hands, looking slightly to the side into the distance, calm and thoughtful, present but somewhere else. Her friend (short brown hair, soft terracotta sweater) partly visible at the edge of the frame. Soft warm light on her face. Plain flat white background, no walls. The upper third of the frame is empty white. Clean ink outline, flat colors with soft shading. Not anime. No text.
```

## Lo que hace Claude cuando llegan
Primero marca los puntos de la mesa y de las tazas en `recorte.json`, y el vapor sobre las tazas.
Después corre el comando, que hace lo siguiente:
- detecta el rostro y los ojos;
- separa las figuras;
- crea el parpadeo;
- encuadra para historias;
- ancla la cámara al rostro, alternando acercarse y alejarse.

El comando se detiene en la hoja de contacto. Cuando Daniela la aprueba, se renderiza la versión final de 1080 y la de 720p, con el cierre de marca (espiral) desde los 37,8 s. El total es de 44,6 s.
