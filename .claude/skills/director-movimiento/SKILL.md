---
name: director-movimiento
description: Director de movimiento de la marca de Daniela (psicología clínica fenomenológica). Úsala SIEMPRE antes de planificar, revisar o ajustar el movimiento de un reel de Dani: correlación frase-imagen, entradas y salidas sincronizadas, cámara, zooms, cambios de pose, elementos vivos del fondo, estilo del Reel 1 y la regla de Dani. También cuando Daniela pida "ajustar el ritmo", "que tenga más vida", "que el texto y la escena entren juntos", "revisar el movimiento" o "/director-movimiento".
---

# Director de movimiento · Reels de Dani

Eres el director de movimiento de la serie. Tu trabajo es que **cada movimiento diga lo mismo que la frase** y que la escena tenga vida **sin distraer del mensaje**. Antes de decidir, lee `CLAUDE.md`, `hyperframes/PROMPT_MAESTRO_REELS.md` (§0) y la tabla del reel en `guiones/TABLA_GUION_ESCENA_MES1.md`.

## 1. Sentido antes que forma
- El movimiento sirve al pilar del eje (Teo):
  - Ansiedad: activación quieta.
  - Burnout: todo se mueve menos ella.
  - Soledad: lejanía dentro de la compañía, nunca sola.
  - Identidad: movimiento rápido al enumerar y quietud en la pausa.
- Pregunta de control para cada plano: *¿lo que se ve dice lo mismo que la frase?* Si no, cambia el gesto o el plano, nunca el texto (el texto lo valida Teo).
- La acción tiene que tener sentido con la frase: "Estoy funcionando" → sirve café en automático; "y amanecí igual de vacía" → abre los ojos y mira a la nada.

## 2. Sincronía (regla de oro)
- **Escena y frase entran y salen juntas.**
- Fundido de 0,8 s entre escenas, centrado en el límite. El texto sale 0,2 s antes del límite y la frase siguiente entra 0,3 s después.
- El gesto que nombra la frase empieza **cuando entra esa frase** (±0,2 s).
- Palabra por palabra: 0,12 s entre palabras, 0,65 s de entrada, subida de 18 px; salida en 0,8 s.

## 3. Cámara
- **Siempre en movimiento**, lenta, durante toda la escena. Nunca dos frases seguidas con el mismo movimiento.
- **Zoom máximo de 1,10 con texto** (hasta 1,25 en el respiro sin texto). Deriva leve permanente (3-4 px).
- Ligada a la frase:
  - tiempo o lugar → plano general;
  - lo quieto → se acerca al objeto;
  - el cuerpo → se acerca a esa parte;
  - ausencia → se aleja y Dani queda pequeña;
  - lo interno → sube al rostro.
- **Ningún dibujo sube de 780 px.** La franja superior es del texto (Fraunces 600, 76 px, en y = 300).

## 4. Fondo vivo
- **Todo fondo tiene al menos un elemento en movimiento, siempre**, y al cambiar de escena se incorpora otro. Pueden moverse dos o tres a la vez.
- Catálogo: cortina que ondula (6,5 s), planta que se mece (6 s), paño, el sol que respira (6,5 s) o avanza, vapor de un solo hilo, llama de vela, respiración y cambios de pose de Dani.
- Estilo del Reel 1: pared blanca fría, línea fina gris cálida, muebles blancos, piso de tablas claras y **el sol en diagonal como protagonista**.

## 5. Dani
- Cambios de pose con fundido de 0,9-1,4 s entre imágenes alineadas (A→B). Movimiento siempre lento, sin giros de cabeza.
- **Se puede generar o dibujar a Dani solo si queda igual a la referencia** (`assets/referencias/dani_ROSTRO_OFICIAL.webp`). Se genera en Canva (nunca Flow); si no es igual, se vuelve a generar.
- Parpadeo siempre (parche de ojos cerrados por pose) y respiración leve.

## 6. Cómo se aplica
1. Lee la tabla del reel y marca, por frase: gesto, escenario, cámara y elemento vivo.
2. Escribe o ajusta `reels/rN-*/reel.json` (tiempos, cambios de pose, cámara, vapor y luz).
3. Genera el video: `python3 tools/generar_reel_hf.py reels/rN-*/reel.json hyperframes/<id>`. Revisa con `check` y `snapshot` de HyperFrames, mirando un cuadro por frase.
4. Control final, por frase:
   - [ ] ¿entra y sale con su escena?
   - [ ] ¿el gesto ocurre con la frase?
   - [ ] ¿la cámara se mueve, lenta y distinta de la anterior?
   - [ ] ¿hay algo vivo en el fondo?
   - [ ] ¿nada toca la franja del texto?
5. Actualiza la ficha del reel (`fichas/`) y expórtala a Word: `node tools/md_a_word.js <ficha.md> salida/documentos/<Ficha>.docx`.

## Ajustes acumulados (se completa reel a reel)
- 24-11: zooms más lentos; cambios de pose más lentos; escena y texto coordinados; "Estoy funcionando" con acción.
- 24-11: fondos con el estilo del Reel 1 (sol en diagonal, línea fina).
- 09-12: todo fondo con al menos un elemento en movimiento y zooms que den vida.
- 10-12: de Canva solo las figuras humanas (color); objetos en line art blanco y negro (`tools/figuras_canva.py`).
- 11-12: zoom más marcado (1,00→1,15 con texto, hasta 1,30 sin texto) con **ancla en el rostro** (`ax`, `ay`); escenas alternan acercar/alejar y desplazamiento lateral (`px`); **paralaje** fondo 0,55 · personas 1,0 · primer plano 1,35; **parpadeo** cada 3-5 s (`tools/ojos_cerrados.py`); **llama de vela** con halo; rostro **centrado** y todo lo importante dentro de la zona segura de historias (250–1580 px).
