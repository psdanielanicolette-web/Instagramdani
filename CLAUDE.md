# Proyecto Daniela · Instagram de psicología clínica fenomenológica

Daniela es psicóloga clínica chilena, con el modelo fenomenológico de Giampiero Arciero (Heidegger y Ricœur). Su cliente ideal es una mujer de 25 a 40 años, profesional. Esta cuenta produce el contenido de su marca en Instagram: Reels animados, Carruseles y Puentes.

Responde siempre en **español**.

## Jerarquía de fuentes (quién manda)
0. **Identidad visual de la marca:** `docs/marca/identidad-visual-referencia-rapida.md` + **paleta DEFINITIVA del 20-12: `docs/marca/paleta.md`** — solo #FFFEFE, #EED3BB, #A9BAA0, #3F4A3A y #000000, ninguno más ; predomina el blanco; escenas en blanco y negro con 2 elementos pintados (Dani a color); la madera #D7B18F solo dentro de las escenas (entregada por Daniela el 20-12). **Leerla antes de cualquier trabajo gráfico** (portadas, Puentes, carruseles, escenas). Paleta estricta #FFFEFE · #EED3BB · #D7B18F · #3F4A3A · #000000; trazo uniforme; esquemático, nunca realista ni decorativo; composición simétrica y estable; espacio en blanco generoso; halo de fondo suave. Regla de oro: nunca resolver cercanía relajando el estilo gráfico.
1. **Sentido:** `docs/` → los 4 pilares y el significado de las portadas (Teo es el guardián fenomenológico). Ningún texto ni imagen puede contradecirlos.
2. **Reels:** el Documento maestro de Reels (resumen abajo) y `docs/hoja_personaje_dani.md`.
3. **Guiones validados:** `guiones/reels-2-3-4-validados.md` (los Reels 2, 3 y 4), la hoja de trabajo del Mes 1 y `feed/prompts-flow-feed.md`.
4. **Marca:** paleta, tipografía y reglas absolutas (abajo).

Si un pedido contradice esto, avisa antes de producir. Las frases de cierre siempre pasan por Teo.

## Los 4 pilares (filtro obligatorio)
- **Ansiedad:** tonalidad afectiva, una posición que la experiencia fáctica revela. Se entra por "¿qué estaba pasando cuando apareció?". NO es una señal corporal que escuchar, ni algo fisiológico, ni algo que se gestione.
- **Burnout:** funcionar sin habitarse. No es exceso de trabajo y no se proponen soluciones.
- **Soledad:** un modo de habitar el ser-con. Nunca una mujer sola en pantalla; nunca prometer que comprender libera.
- **Identidad:** acceso a la mismidad. Comprenderse para habitarse; nunca un "nuevo yo".

**Prohibido:**
- Lenguaje: psicología pop, tips o pasos, TCC, mindfulness genérico ("conecta contigo"), coaching, wellness.
- Imágenes: iconografía de salud mental (cerebros, nudos, nubes negras, espejos rotos, máscaras, personas ovilladas), dramatismo o pose de víctima.

Daniela no aparece en las piezas (**salvo la 4.ª categoría: sus videos con su cara, decisión del 20-12**). **@Dani** es un personaje que representa a la mujer del nicho, no a Daniela.

## Reels animados (Remotion · carpeta `video/`)
- **Estructura:**
  - intro de persiana y obturador en blanco y negro (1,7 s; la primera frase entra a los ≈0,9 s);
  - cuerpo de 25-35 s;
  - respiro sin texto;
  - mundo interno;
  - cierre de ≈7 s **sobre la última escena** (sin espiral): la luz baja con una veladura cálida y entra la frase en borgoña.
  - Total: 40-45 s.
- **Texto:**
  - Fraunces 600, 76 px, #1A1A1A, alineado a la izquierda, margen 92 px, top **300 px**, **en el espacio en blanco superior** (la ilustración no llega hasta arriba), ancho 800 px, interlineado 1,4.
  - Entra palabra por palabra (0,12 s entre palabras, 0,65 s de entrada, subida de 18 px) y sale con un fundido de 0,5 s.
  - El cierre va en borgoña #7D4F6A en la misma posición (300 px).
- **Espacio para el texto:** como en el Reel 1, la ilustración no llega hasta arriba; el tercio superior queda en blanco para las letras (no es un marco). Escenas con **planos de profundidad** (primer plano, Dani y fondo) y **cámara siempre en movimiento** (zoom o desplazamiento distinto en cada plano).
- **Producción automatizada (decisión del 13-12):** un solo comando por reel: `python3 tools/producir_reel.py reels/rN-*` (o el comando `/reel`). Detecta el rostro y los ojos de Dani (`tools/encuadre.py`, detector YuNet local), separa figuras, crea el parpadeo, prepara los fondos, **completa la tabla con la plantilla de marca** (encuadre para historias, cámara anclada al rostro que alterna acercarse/alejarse, velo y tarjeta de firma rosada al final), revisa la zona segura, corre `check` y deja la **hoja de contacto** en `salida/`. Se detiene ahí: Daniela aprueba y recién entonces `--render` (1080 final + 720p, verificados). En `reel.json` solo va lo propio del reel (frases, escenas, imágenes); lo que se escribe a mano manda sobre lo automático. Lo único manual por imagen: los puntos de la mesa y los objetos en `recorte.json` (y la vela si la hay).
- **Herramienta (decisión del 09-12):** fondos dibujados en Remotion y exportados como capas; **video final en HyperFrames**, generado desde la tabla del reel (`reels/rN-*/reel.json` → `python3 tools/generar_reel_hf.py`). Proceso completo en `hyperframes/PROMPT_MAESTRO_REELS.md` §0. Cada video lleva su ficha en `fichas/`.
- **Ritmo:** zooms lentos (máx. 1,15 con texto; ver Movimiento 11-12), cambios de pose de 0,9-1,4 s, fundido de 0,8 s entre escenas; cada escena entra y sale junto con su texto. Ningún dibujo sube de 780 px. La acción debe tener sentido con la frase ("Estoy funcionando" → sirve café).
- **Cámara:** ligada a lo que dice la frase, zoom de 1,3× como máximo, siempre con una deriva leve.
- **Movimiento (decisión del 11-12):** zoom **marcado** (1,00→1,15 con texto; sin texto hasta 1,30) con **ancla en el rostro** (`ax`, `ay` en la cámara del reel.json: ese punto queda quieto y la cabeza no sube a la franja del texto). Las escenas alternan acercarse y alejarse, con desplazamiento lateral (`px`). **Paralaje** en tres planos: fondo 0,55, personas 1,0 y primer plano 1,35. **Parpadeo** de Dani cada 3-5 s (`tools/ojos_cerrados.py`, con "ojos" en recorte.json). **Llama de vela** viva con halo cálido cuando hay vela ("vela" en recorte.json).
- **Comparación con TikTok (14-12):** el rostro y el texto cumplen en Historias y en Reels de Instagram. En TikTok el texto empieza 28 px antes del margen seguro (92 px contra 120 px) y, en la tarjeta de firma, el final de "adentro." y de "@miradainterna.cl" quedan bajo la columna de botones de la derecha (desde 840 px hacia abajo, a la derecha de 780 px). Si se publica en TikTok, hay que hacer una versión con margen de 120 px y la tarjeta más angosta. Comparación: `salida/P07-reel3-soledad/reel3_encuadre_instagram_vs_tiktok.jpg`.
- **Encuadre para historias de Instagram:** el rostro de Dani va **centrado** en horizontal (x y k calculados para que no se vean los bordes de la imagen) y la cabeza a ≈800 px. Zona segura: lo importante entre 250 px y 1580 px (arriba y abajo los tapa la interfaz).
- **Ambiente vivo:** en cada escena hay un objeto siempre en movimiento y, al cambiar de escena, se incorpora otro. Puede ser Dani o un elemento del fondo (cortina, planta, vapor, luz, vela); pueden moverse dos o tres a la vez. El polvo va solo donde hay un haz de sol.
- **Mundo interno:** veladura cálida con baja de saturación. Nunca gris.
- **Fondos (decisión del 24-11): dibujados en Remotion con el estilo del video del Reel 1**: pared blanca fría muy suave (#ECEBE6), líneas finas gris cálido (#6B645D, ≈2 px), muebles blancos, piso de tablas claras (#E4E2DC) y **el sol como protagonista** (haz cálido #FBEBCF en diagonal desde la ventana y manchas claras en el piso). Nivel de detalle: el de la muestra de cocina (`video/src/reel/FondoCocinaDetalle.tsx`). Lo que sigue en este punto quedó como referencia anterior: escenas completas de Flow en **line art blanco con línea negra normal**. Color solo en detalles (madera, marcos de puerta y ventana, una planta), **como máximo el 20 % del fondo**. **Dani siempre a todo color y es la única con detalle**: sábanas, muebles, cortina y piso son planos, con 2 o 3 pliegues como máximo y sin texturas. Siempre hay una ventana con cortina, que muestra solo luz o blanco. 4-6 objetos por escena (como las referencias de `assets/referencias/fondos/`, pero con un 20 % menos de elementos), con línea negra uniforme de ≈3 px. **Color de marca por objeto**: madera #D7B18F, textiles #EED3BB o #F4D5DC, plantas #3F4A3A, cerámica #EED3BB o #F4D5DC; nada de borgoña en los fondos. Control: `python3 tools/medir_fondo.py`. Arriba, la ilustración se disuelve en blanco. Luz: un brillo cálido muy suave. Sombra de contacto mínima. Ángulo según la escena; entre lugares se mantiene el estilo, no la misma casa. Primer plano = un objeto de la propia escena. Referencia aprobada: `assets/dani/r2/r2e_cama_APROBADA.png`. Daniela las genera editando las poses de Dani (`flow/REEL2_ESCENAS_COPIAR_Y_PEGAR.md`). Claude anima encima la cortina, la luz, el vapor y el polvo. Los fondos SVG de `Escena.tsx` quedan solo como respaldo.
- **Dani (decisión del 10-12):** las imágenes se generan de forma automatizada en **Canva** (gratis, con el rostro oficial como referencia; nunca Flow). **De Canva solo se usan las figuras humanas** (Dani y otras personas, a color). Los objetos de la escena (mesa, vela, platos, sillas…) van en **line art blanco y negro** (blanco con línea #6B645D) y el fondo es el de Remotion. Separación: `python3 tools/figuras_canva.py reels/rN-*/recorte.json assets/dani/rN video/public/dani`.
- **Dani (referencia anterior):**
  - Las imágenes vienen de Flow, solo imágenes, nunca video. Se recortan con `python3 tools/recortar_dani.py assets/dani/rN video/public/dani`.
  - Los gestos se hacen con fundidos entre las poses A y B, que deben estar alineadas.
  - Rostro oficial: `assets/referencias/dani_ROSTRO_OFICIAL.webp`. Es redondo y suave, adulto, con ojos pequeños; no anime.
- **Voz en off:** la voz de Daniela, grabada con el celular (`guiones/GRABAR_VOZ_EN_OFF.md`). Se limpia, se transcribe y las frases en pantalla se sincronizan con la voz.
- **Voz en off con la voz de Daniela (decisión del 14-12):** agente `voz-en-off` (`.claude/agents/`) y comando `/voz`. Motor local Chatterbox Multilingual (MIT) clonado desde una muestra suya (`guiones/GRABAR_MUESTRA_VOZ.md`); si ella graba el reel, su grabación manda. Una línea por frase en `reels/rN-*/voz.json`, editable escena por escena (`dice`, `velocidad`, `intensidad`, `retraso`, `toma`, `aprobada`). Comando: `python3 tools/voz/voz_en_off.py {muestra|preparar|generar|grabacion|mezclar|estado}`; instalación por sesión: `bash tools/voz/instalar_voz.sh`. La muestra y los audios no van a git (repositorio público). **Voz clonada más chilena (15-12):** muestra continua de su lectura, su ritmo (≈6 sílabas/s), pausas internas cortas y 6 tomas elegidas por parecido a su voz (`.claude/skills/voz/habla-chilena.md`). **Reels ágiles (15-12, pedido de Daniela):** las frases en pantalla duran lo que dura su voz (`voz_en_off.py compactar --aplicar`); R2 queda en 40,1 s, R3 en 37,1 s y R4 en 39,5 s (el R1 v11 ya era ágil). ⚠️ R3 y R4 quedan bajo los 40-45 s de la estructura: pendiente que Daniela confirme.
- **Habla chilena y clonado automático (decisión del 15-12):** la voz clonada lee en **habla** chilena, no en lenguaje escrito: "s" aspirada antes de consonante ("ehtoy"), "-ado" → "-ao"; el texto en pantalla no cambia (`habla_chilena()`; `pronuncia` por línea; `ajustes.habla: "neutra"` para apagarlo). Si en su grabación Daniela no dijo una frase tal cual está en pantalla, **se clona con su voz el texto exacto, sin preguntarle**. Trabajo a dúo: la sesión principal mantiene el script y los reels; el agente `voz-en-off` pone la voz, afina el habla y hace el Reel 3.
- **Entrega:** 1080×1920, 30 fps, H.264, **con la voz en off de Daniela** (sin música: la música se agrega en Instagram). Mientras no haya voz, va sin audio. Siempre una versión de 720p para revisión y otra final.
  - Revisión: `cd video && npm run r2:revision`
  - Final: `cd video && npm run r2:final`
- **Prompts de Flow para copiar y pegar:** `flow/`. El agente de Flow va apagado, con Nano Banana 2.1 en 9:16, la variante B se hace editando la imagen A, y siempre se adjunta el rostro oficial.

## Tarjeta de firma de la marca (decisión del 12-12)
- Frase: *"A veces el camino comienza mirando hacia adentro."* + **@miradainterna.cl**. **La valida Daniela, no Teo** (es la firma de la marca, no un cierre de guion; no aplica la lista de palabras descartadas de los guiones).
- Diseño (tarjeta fija, para feed e historias): fondo rosado #F4D5DC; frase en Fraunces Itálica 500 (84 px en 9:16 y 76 px en 4:5), centrada; línea fina; @miradainterna.cl en Inter 500, 52 px; todo en borgoña #7D4F6A.
- **Cierre de marca animado (decisión del 14-12, definitivo):** es el **final de los 4 Reels**, después de la frase de cierre en borgoña. La escena se funde (0,6 s) a un **rosado claro #F8E6EA**; la **espiral del Reel 1** (al 60 %, tomada del video original) se dibuja de afuera hacia adentro en 2 s, aparece el punto que late y la frase se escribe encima palabra por palabra mientras la espiral gira cada vez más lento; después la línea y @miradainterna.cl. Dura 6,8 s (con el fundido). Está pre-renderizado en `assets/firma/cierre_firma_espiral.mp4` (`tools/cierre_espiral.py`, opción B) y se pega con `python3 tools/agregar_cierre.py <reel.mp4> <corte_s> <salida.mp4> [<720p.mp4>]`. En el proceso automatizado es la firma por defecto (`"firma": {"modo": "espiral", "desde": <corte>}`; el reel dura corte + 6,8 s).
- Generador: `node tools/tarjeta_firma.js "<frase>" "@miradainterna.cl" salida/firma` (1080×1920 y 1080×1350).

## Reestructuración del feed (decisión de Daniela, 20-12) — manda sobre lo anterior donde choque
- **Motivo:** el contenido no está siendo viral. Se mantiene la estética del feed en ajedrez que ya aprobó.
- **1. Imágenes reales:** se incorporan fotografías reales y elementos asociados a los perfiles de psicología que venden. **Excepción explícita** a «nunca realista» del documento de marca. Lo dibujado sigue en line art (blanco y negro + 2 elementos pintados).
- **2. Cuarta categoría: videos de Daniela con su cara.** Cada 3 publicaciones, la 4.ª es un video hecho por ella. **Excepción explícita** a «Daniela no aparece en las piezas» (sigue valiendo para las demás categorías; @Dani sigue siendo el personaje).
- **3. El contenido de esa categoría se trabaja en un proyecto aparte** (no en este repositorio por ahora).
- **Ritmo de la grilla:** ciclos de 4 (3 piezas + 1 video). Si cada video cae en una posición par, siempre queda en una casilla «imagen» del ajedrez (sobre blanco); las frases siguen en las impares.
- **Pendiente:** rehacer el plan del Mes 1 con este ritmo; elegir la variante de verde de las portadas de frase (A/B/C, `salida/pruebas/`) y el nombre y título que firman las portadas.

## Feed
- **Formato:** 1080×1350.
- **Feed en ajedrez (decisión del 20-12, no puzzle):** las publicaciones impares en blanco #FFFEFE y las pares en color (paleta del 20-12: beige #EED3BB, salvia #A9BAA0 o rosa palo #F4D5DC). Así cada pieza funciona sola y el patrón no se rompe al publicar.
- **Portadas libres (Daniela, 20-12):** las portadas del feed se diseñan aparte y con total libertad; no tienen que mostrar imágenes del contenido de la publicación. El primer lienzo (ilustraciones de los Puentes y Reels como portadas) fue **rechazado**: no se lee como la cuenta de una psicóloga (parece de parvularia o de un diario personal). El ajedrez que le gusta es el de la referencia «Created by Misia»: sobrio, editorial y profesional. Segunda referencia recibida (también «by Misia», bodegones claros + tipográficas).
- **Portadas en ajedrez editorial (propuesta 20-12):** pares = bodegón (un objeto sereno en un panel beige suave + la frase pequeña debajo; si hay foto en `feed/portadas_feed.json`, se usa la foto); impares = tipográficas («Psicología clínica · eje», línea, frase, @miradainterna.cl) sobre blanco, beige o oliva. `node tools/portada_feed.js` → `salida/<id>/portada_feed.png`. Fotos: `python3 tools/foto_portada.py` (Gemini; el 20-12 la cuota gratuita no permite imágenes y Canva dio error).
- **Portadas en ajedrez blanco · rosa palo, con detalles verdes (decisión de Daniela, 20-12):** no toda la paleta en las portadas. Pares = imagen sobre blanco + frase pequeña; impares = frase sobre rosa palo #F4D5DC; el verde va solo en detalles (rayas en salvia, rótulos e itálica en oliva). Las imágenes son **ilustración editorial en line art** (no fotos, no infantil; **referencia de estilo aprobada: `assets/feed/modelo/referencia_estilo_aprobada.jpg`**, generada por Daniela con Nano Banana) y las genera Daniela con Nano Banana; ideas con sentido fenomenológico en `flow/PORTADAS_FEED_IMAGENES_NANO_BANANA.md`. El sentido profundo de cada pieza está en `guiones/HOJA_DE_TRABAJO_FEED_MES1.md`.
- **Imágenes de portada listas (20-12):** las 6 de Daniela (Nano Banana) en `assets/feed/fotos/` (fondo llevado a blanco con `python3 tools/blanquear_fondo.py`). Portadas: `node tools/portada_feed.js` (con frase) y `--sin-letras`; lienzos `python3 tools/lienzo_feed.py [--sin-letras]`. **Decisión de Daniela (20-12): CON LETRAS** (ilustración + eje + frase pequeña). El tono beige 25 % de las portadas de frase queda aprobado.
- **Portadas de frase (20-12):** fondo beige al 25 % (#FBF3ED; el 50 % se vio aún muy rosado) y el verde con más protagonismo: frase en oliva #3F4A3A, itálica y rótulos en salvia profundo #6F8564, raya salvia más larga (variaciones en `tools/paleta.js`).
- **Lienzo de portadas:** (versión rechazada, queda como herramienta) `python3 tools/lienzo_feed.py` → `salida/lienzo/` (las 12 portadas recortadas a 3:4, en el orden de la grilla). Puentes con `node tools/puente.js --bn` y portadas de Reels con `node tools/portada_reel.js --bn` (blanco y negro con 2 objetos de color; los Reels en sí no cambian).
- **@Dani:** en 3 de las 12 portadas como máximo (P1, P6 y P12).
- **Portadas:** versión corta, 8 palabras como máximo.
- **Llamado a la acción:** no se agregan llamados nuevos.
- **Paleta DEFINITIVA (20-12, `docs/marca/paleta.md`):** solo blanco #FFFEFE, beige #EED3BB, salvia #A9BAA0, oliva #3F4A3A y negro #000000. Ninguno más en el feed (fuera rosados y borgoña). Predomina el blanco (sin porcentajes estrictos). Escenas en blanco y negro con 2 elementos pintados en tonos de la paleta; la madera #D7B18F se permite dentro de las escenas; se pueden variar los tonos sin salir de su esencia. Carruseles: hilo y acentos en oliva, láminas en blanco y cierre en beige suave. **Aprobado por Daniela (20-12)**, también los Puentes con la paleta definitiva.
- **Tipografías:** Fraunces para títulos, Inter para cuerpo y etiquetas.
- **Textos del feed:** `guiones/HOJA_DE_TRABAJO_FEED_MES1.md` (hoja de trabajo definitiva, consolidada por Teo). El caption y los hashtags de cada pieza quedan en `salida/<pieza>/caption.txt`.
- **Carruseles (decisión del 20-12): diseño «hilo».**
  - Una línea borgoña continua (5 px) cruza las 9 láminas sin cortarse; en la lámina 9 se enrolla en la espiral de la marca, con el punto al centro.
  - Portada con la frase corta (negro y giro en itálica borgoña). Las escenas 2 a 7 alternan blanco y el tono suave del acento; las láminas 8 y 9 van en el acento (rosado en Ansiedad y Soledad, beige en Burnout e Identidad). **Rosa palo #F4D5DC (y el suave #FBECEF)**: el rosado claro #F8E6EA se probó y se descartó (20-12, poco profesional).
  - Textos en `feed/carruseles.json`; se generan con `node tools/carrusel_hilo.js` → `salida/<id>/hilo/`. El diseño sobrio anterior (`tools/carrusel.js`) queda como respaldo.
- **Puentes:** una portada de 1080×1350: frase corta arriba y escena en line art abajo (estilo de los fondos de los Reels, el sol como protagonista), que se disuelve en el color del tablero. Textos en `feed/puentes.json`; `node tools/puente.js`. P6 y P12 llevan a @Dani (prompts en `flow/PUENTES_P6_P12_COPIAR_Y_PEGAR.md`). **Versión vigente y APROBADA (20-12): blanco y negro** — la misma línea y escenas de la v1, pero todo en blanco (pared, piso y fondo) salvo **2 objetos con color por escena** (como en los fondos de los Reels); Dani va igual que en los Reels. `node tools/puente.js --bn` → `salida/<id>/portada_bn.png`. Objetos con color: P3 cojín + planta; P6 ventana + planta; P9 silla de madera + planta; P12 marco de la ventana + planta. La v1 a color (`portada.png`) y la v2 esquemática (`tools/puente_v2.js`) quedan como respaldo.
- **Lo que no cambia (decisión de Daniela, 20-12):** los Reels y @Dani quedan exactamente como están; la identidad visual nueva se aplica a los fondos y sobre todo a la serie Puente.
- **Portadas de los Reels (P1, P4, P7, P10):** 1080×1920, con todo lo importante dentro del recorte 3:4 de la grilla (y 240–1680) y la frase arriba (top 300). P1 es un cuadro del Reel 1 (9,0 s); P4, P7 y P10 llevan line art sin Dani (cama deshecha, mesa vista desde el umbral, agenda y taza). Textos en `feed/portadas_reels.json`; `node tools/portada_reel.js`. Vista de la grilla completa: `salida/grilla_feed_mes1.jpg`.

## Estructura del repositorio
- `docs/`: hoja de personaje y documentos de sentido.
- `estrategia/`: tendencias, ganchos y la plantilla de cuadratura.
- `guiones/`: textos validados y ganchos A/B.
- `reels/rN-*/`: plan de planos de cada Reel.
- `flow/`: prompts de Flow.
- `assets/`: imágenes de Dani y referencias.
- `video/`: proyecto Remotion (`src/reel/` = motor reutilizable; `src/reels/` = un archivo por Reel).
- `salida/`: archivos para publicar.

## Cómo trabajar
- Antes de un texto nuevo, usa `estrategia/cuadratura-guion.md`.
- **Reel nuevo:**
  1. Copia `video/src/reels/Reel2Burnout.tsx`.
  2. Cambia los planos, las frases y las imágenes.
  3. Regístralo en `video/src/Root.tsx`.
  4. Revisa la hoja de contacto de cuadros clave antes de renderizar entero.
- **Plugins de motion graphics (instalados el 14-12 en el proyecto, `.claude/settings.json`):** Motion Reel (hoja de contacto con crítica, entrega 9:16 exacta), animation-studio (animación dibujada en código, 9:16) y Remotion (skills oficiales). Se usan como apoyo del director de movimiento; el proceso de los reels sigue siendo `tools/producir_reel.py`.
- **Skills** en `.claude/skills/`: `director-movimiento` (propia: úsala antes de planificar o ajustar el movimiento de un reel) · `voz` (propia: voz en off de Daniela) · HyperFrames (`hyperframes`, `hyperframes-registry`, `media-use`…) · GSAP oficial (`gsap-*`) · `motion-design` (LottieFiles) · pack iArt (`motion-art-direction`, `animation-principles`…) · Remotion (`remotion-best-practices`).
- **Documentos en Word:** `node tools/md_a_word.js <archivo.md> salida/documentos/<nombre>.docx`. Las fichas quedan en `fichas/` y su versión Word en `salida/documentos/`.
- Commits en español. No se publica nada en Instagram desde aquí: Daniela publica y agrega la música.
