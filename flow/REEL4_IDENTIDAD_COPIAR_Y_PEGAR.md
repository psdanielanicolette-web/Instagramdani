# Flow · Reel 4 · Identidad · Imágenes de Dani (copiar y pegar)
*Excepción del 15-12: esta vez se usa Flow porque se agotaron los créditos de Canva. La regla sigue siendo Canva.*

## Antes de empezar (una vez)
1. Abre tu proyecto en Flow.
2. **Apaga el agente.**
3. Elige el modelo **Nano Banana 2.1**, en formato **9:16**.
4. Usa **solo IMAGEN**, nunca video. El movimiento lo hace Claude en HyperFrames: zooms marcados, parpadeo y respiración.
5. **En TODAS las imágenes adjunta con "+" el rostro oficial:** `assets/referencias/dani_ROSTRO_OFICIAL.webp`. Es solo una referencia del rostro; su pose no se usa.

## La regla de las dos estéticas
- **Dani y su amiga van a todo color y con detalle.** Es lo único que se toma de Flow.
- **El escenario NO lo hace Flow.** El café lo dibuja Claude en Remotion, en line art blanco con línea fina gris cálida: ventana con sol, cortina, repisa, lámpara, mesón y planta. Por eso todos los prompts piden **fondo blanco liso, sin paredes ni ventanas**, y el **tercio superior vacío** para el texto.
- La mesa y las tazas pueden salir. Claude las separa y quedan como line art.

## Cómo hacer cada imagen
- **Imagen A:** pegas el prompt y generas. Revisa tres cosas: que sea Dani (pelo burdeo oscuro y ondulado, rostro redondo y suave, ojos pequeños, nada de anime), que tenga la ropa correcta y que **se le vean bien los ojos**, porque el parpadeo se arma desde ahí.
- **Imagen B (cuando la hay):** sobre la imagen A elegida usas **editar imagen** y pegas el prompt B. No la generes desde cero: A y B tienen que quedar alineadas para el fundido.
- **Descarga:** en PNG o en la máxima calidad, con el nombre indicado, y adjúntala en el chat.

**Ropa (igual en todas):**
- Dani: chaleco de punto crema sobre una camiseta blanca y jeans.
- La amiga: pelo corto castaño, suéter terracota suave y rostro mínimo; siempre la misma.

**Si sale anime o con la cara afilada**, edita la imagen con este prompt (adjuntando el rostro oficial):
```
Edit only her face, keep everything else exactly the same. Make it the face of the attached reference image: an adult woman of about 35 with a soft, gently rounded face, full soft cheeks, a small soft rounded chin, small simple dark eyes without shine, thin eyebrows. Not anime, not manga.
```

---

## 1 · El café
**Archivo:** `r4_cafe.png` (solo A) · Frase: *"Me preguntan qué quiero."*
```
Same face as the attached reference image. @Dani, a woman of about 35 with long wavy dark burgundy hair, wearing a cream knit cardigan over a white t-shirt and jeans, sits at a small round light-wood café table, seen from the side, listening. Across from her, her female friend (short brown hair, soft terracotta sweater, minimal face) leans in kindly, asking her something, one hand open. Two cream ceramic cups on the table. Both women fully visible from head to knees. Soft warm morning light from the right. Plain flat white background: no walls, no window, no room. The upper third of the frame is empty white. Semi-realistic editorial book illustration, clean ink outline, flat colors with soft shading. Not anime. No text.
```

## 2 · La lista (A y B)
**Archivo A:** `r4_lista_dos.png` · Frases: *"Y respondo con lo que tengo que hacer." / "Soy la que cumple,"*
```
Same face as the attached reference image. Medium shot of @Dani (long wavy dark burgundy hair, cream knit cardigan over a white t-shirt) seated at the small round café table, answering quickly with an efficient, busy expression, eyes open, one hand raised in front of her chest counting on her fingers, two fingers up. Her friend (short brown hair, terracotta sweater) partly visible at the right edge, seen from behind. A cream ceramic cup on the table. Soft warm morning light. Plain flat white background, no walls, no window. The upper third of the frame is empty white. Semi-realistic editorial book illustration, clean ink outline, flat colors with soft shading. Not anime. No text.
```
**Archivo B:** `r4_lista_cuatro.png` · Frase: *"la que resuelve, la que sostiene."* (editando la A)
```
Edit this image: keep everything exactly the same (face, hair, clothes, framing, light, friend, cup). Only change her raised hand: now four fingers up, still counting.
```

## 3 · Lo de todos
**Archivo:** `r4_telefono.png` (solo A) · Frase: *"Entre tanto hacer, ya no sé dónde estoy yo."*
```
Same face as the attached reference image. Medium shot of @Dani (long wavy dark burgundy hair, cream knit cardigan over a white t-shirt) seated at the small round café table, holding her phone in one hand and looking down at it, absorbed, calm, not sad, eyes visible. On the table an open planner covered with blank sticky notes and a cream ceramic cup. Soft warm morning light. Plain flat white background, no walls, no window. The upper third of the frame is empty white. Semi-realistic editorial book illustration, clean ink outline, flat colors with soft shading. Not anime. No text, no letters, no screen content.
```

## 4 · La pausa (A y B)
**Archivo A:** `r4_pausa_mira.png` · El respiro, sin texto
```
Same face as the attached reference image. Medium close-up of @Dani (long wavy dark burgundy hair, cream knit cardigan over a white t-shirt) at the café table, looking at her friend, lips slightly parted as if about to answer, eyes open. Her friend (short brown hair, terracotta sweater) softly visible across the table, waiting with a gentle warm smile. A cream ceramic cup in front of Dani. Soft warm morning light. Plain flat white background, no walls, no window. The upper third of the frame is empty white. Semi-realistic editorial book illustration, clean ink outline, flat colors with soft shading. Not anime. No text.
```
**Archivo B:** `r4_pausa_baja.png` · Frase: *"No es que me haya perdido."* (editando la A)
```
Edit this image: keep everything exactly the same (face, hair, clothes, framing, light, friend, cup). Only change Dani's expression: mouth closed, gaze lowered calmly to her cup, serene, without guilt, not sad.
```

## 5 · Mundo interno
**Archivo:** `r4_ventana.png` (solo A) · Cierre en borgoña: *"Quizá hay un espacio entre eso que quiero y yo."*
```
Same face as the attached reference image. @Dani (long wavy dark burgundy hair, cream knit cardigan over a white t-shirt) seated at the café table, holding her cream cup with both hands near her chest, looking slightly to the right into the distance, calm and thoughtful, present but somewhere else, eyes open. Her friend (short brown hair, terracotta sweater) partly visible at the left edge of the frame. Soft warm light on her face. Plain flat white background, no walls, no window. The upper third of the frame is empty white. Semi-realistic editorial book illustration, clean ink outline, flat colors with soft shading. Not anime. No text.
```

---

## Lo que hace Claude cuando llegan las 7 imágenes
`python3 tools/producir_reel.py reels/r4-identidad` se encarga de todo esto:
- detecta el rostro y los ojos;
- separa a Dani y a la amiga, y deja la mesa y las tazas en line art;
- arma el **parpadeo** cada 3-5 s;
- pone el café de Remotion detrás, con paralaje y la cortina, el sol y la lámpara en movimiento;
- encuadra para historias.

**Zoom más marcado en este reel:** hasta 1,22 con texto y 1,30 sin texto, con el ancla en el rostro y alternando acercarse y alejarse.

Los cambios de pose son fundidos de A a B, sincronizados con la frase.

El cierre de marca con la espiral entra a los 37,8 s. Total: 44,6 s.
