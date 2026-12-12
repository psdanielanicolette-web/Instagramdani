# Ficha · Reel 3 · Soledad · *la distancia que nadie ve*
**Versión:** final (HyperFrames, guion final del 12-12) · 44 s · 1080×1920 · 30 fps · sin audio (pendiente la voz de Daniela)
**Archivo de revisión:** `salida/P07-reel3-soledad/reel3_soledad_final_720p.mp4`
**Proyecto:** `hyperframes/reel3/`, generado desde `reels/r3-soledad/reel.json` con `tools/generar_reel_hf.py`

## Sentido
| | |
|---|---|
| **Pilar (Teo)** | La soledad como un modo de habitar el ser-con: estar con otros sin estar ahí. Nunca una mujer sola; no se promete que comprender libera |
| **Polo visual** | Rodeada: la mesa llena, las amigas hablan y ríen, y la mirada de Dani se va |
| **Decisión de diseño** | Dani siempre acompañada en el cuadro. La distancia se ve en la mirada y en la cámara (la toma desde el umbral de la puerta), no en el aislamiento |

## Guion final (validado con Teo y Daniela, 12-12-2026)
- **Gancho:** En la mesa todos hablan. Me río cuando toca, pero no estoy ahí.
- **Desarrollo:** Estoy con gente y me siento sola. Nadie lo nota. A veces, ni yo.
- **Cierre que abre:** No es que yo esté fallando. **Quizá esta distancia me cuenta algo de mí.**
- **Firma (validada por Daniela):** tarjeta rosada #F4D5DC desde los 40,6 s: *"A veces el camino comienza mirando hacia adentro."* (Fraunces Itálica) + **@miradainterna.cl** (Inter 500, 52 px), en borgoña. La escena se funde al rosado y después entra la tarjeta, que se acerca muy lento hasta los 44 s
- **Voz en off:** "En la mesa todos hablan, y yo escucho… o al menos eso creo. Me río cuando toca, pero no estoy ahí. Estoy con gente y me siento sola. Nadie lo nota. A veces, ni yo. No es que yo esté fallando. Quizá esta distancia me cuenta algo de mí."
- **Palabras descartadas:** rara, ingrata, desconectada, extraña, todavía no tiene nombre, aún no he mirado, entender, mirar hacia adentro, conectar con.

## Gráfica
| | |
|---|---|
| **Personas** | Generadas en **Canva** (gratis, con el rostro oficial como referencia). De Canva **solo se usan las figuras humanas**: Dani y sus amigas, a todo color |
| **Objetos** | Mesa, vela, platos, copas y sillas convertidos a **line art blanco con línea gris cálida #6B645D** (estilo del Reel 1), alineados con las personas |
| **Fondo** | Comedor de noche dibujado en Remotion (`FondoComedorNoche`): pared, ventana con cortina, lámpara colgante, cuadro y aparador con flores |
| **Cómo se separa** | `python3 tools/figuras_canva.py reels/r3-soledad/recorte.json assets/dani/r3 video/public/dani` (BiRefNet + modelo de personas + SAM con puntos; gratis y local) |
| **Texto** | Fraunces 600, 76 px, a 300 px, en la franja blanca superior; cierre en borgoña #7D4F6A |

## Movimiento (v2)
| | |
|---|---|
| **Zoom** | Marcado: de 1,00 a 1,15 con texto y hasta 1,28 en el respiro, con **ancla en el rostro** (la cabeza no sube a la franja del texto). Las escenas alternan acercarse y alejarse |
| **Paralaje** | Tres planos: el fondo se mueve menos (0,55), las personas a ritmo normal y el marco de la puerta más (1,35) |
| **Vida** | Dani **parpadea** cada 3-5 s y respira; la **llama de la vela** tiembla con un halo cálido; cortina y luz de la lámpara |
| **Encuadre** | Rostro de Dani **centrado**; texto y figuras dentro de la zona segura de las historias de Instagram (250–1580 px) |

## Escenas
| Tiempo | Escena | Frase | Imagen | Cámara | Vivo |
|---|---|---|---|---|---|
| 0–1,7 | Intro | (la 1.ª frase entra a los 0,9 s) | — | Persiana y obturador | — |
| 0–6,8 | La mesa | En la mesa todos hablan. | Dani escucha, la amiga gesticula | Se acerca lento | Cortina, luz de la lámpara, respiración |
| 6,0–10,8 | La risa | Me río cuando toca, | Dani ríe con sus amigas | Se acerca | Cortina, luz, respiración |
| 10,0–14,4 | La mirada | pero no estoy ahí. (la sonrisa se apaga) | La mirada se va fuera del grupo | Sube al rostro | Cortina, luz |
| 13,6–17,6 | Las manos (respiro) | — | Mesa, manos | Cerca, casi quieta | Luz de la lámpara |
| 16,8–24,4 | Desde el umbral | Estoy con gente y me siento sola. | La mesa vista desde la puerta | Se aleja | Cortina, lámpara; marco de puerta delante |
| 23,6–30,8 | El brazo | Nadie lo nota. A veces, ni yo. | La amiga le toca el brazo | Se acerca | Cortina, luz, respiración |
| 30,0–44 | Mundo interno, cierre y tarjeta de firma | No es que yo esté fallando. / **Quizá esta distancia me cuenta algo de mí.** (borgoña) · 40,6 s: tarjeta rosada con la firma | La mirada lejos | Casi quieta | Veladura cálida; cortina |

## Pendientes
1. **Voz en off** de Daniela (texto arriba): al llegar se sincronizan las frases con su lectura.
2. Restos mínimos de color en las flores de la mesa (imagen 2); se pueden pasar a line art con más puntos en `recorte.json`.

