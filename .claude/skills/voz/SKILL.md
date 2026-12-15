---
name: voz
description: Pone la voz en off de Daniela (clonada desde una muestra suya o su grabación real) a un Reel de Dani, frase por frase y escena por escena, y la mezcla con el video. Úsala cuando Daniela diga "/voz", "ponle mi voz al reel N", "clona mi voz", "rehaz la voz de la frase 3", "más lento en la escena del café", "mezcla la voz" o entregue un audio para un reel.
---

# /voz · Voz en off con la voz de Daniela

Uso: `/voz <N> [instrucción]` (por ejemplo `/voz 3`, `/voz 3 la frase 4 más lenta`, `/voz 2 con esta grabación`). Todo en español. Para el criterio, lee el agente `.claude/agents/voz-en-off.md`; si el trabajo es largo, delégalo a ese agente.

## Motor (ya elegido)
- **Chatterbox Multilingual** (Resemble AI, licencia MIT, uso comercial permitido): clona la voz desde una muestra de 10-20 s y habla español. Corre en la CPU del contenedor, sin cuenta ni pago, y la voz no sale de aquí. Cada audio lleva la marca de agua inaudible de Resemble (Perth) que identifica voz sintética.
- **faster-whisper** (modelo `small`): escucha cada toma y verifica que dijo el texto; en las grabaciones reales encuentra dónde dice cada frase.
- El contenedor es efímero: **al inicio de cada sesión** corre el instalador (≈3 min la primera vez; si ya está, no hace nada):
  ```bash
  bash tools/voz/instalar_voz.sh
  ```

## Proceso
1. **Muestra de voz** (una vez por sesión, porque no se guarda en git). Daniela adjunta su grabación de referencia (guía: `guiones/GRABAR_MUESTRA_VOZ.md`). Cópiala a `assets/voz/` y:
   ```bash
   python3 tools/voz/voz_en_off.py muestra assets/voz/<archivo>.m4a
   ```
   Queda en `assets/voz/muestra_daniela.wav` (limpia, mono, ≤20 s). Si avisa que es corta, pide otra.
2. **Tabla de voz del reel:**
   ```bash
   python3 tools/voz/voz_en_off.py preparar reels/rN-*
   ```
   Crea `reels/rN-*/voz.json` con una línea por frase en pantalla (y el cierre), su escena, cuándo entra y el límite antes de la frase siguiente. Si ya existía, conserva lo editado a mano y toma los tiempos nuevos del `reel.json`.
3. **Voz, una de dos rutas:**
   - **Clonada:** genera 3 tomas por línea, las escucha con Whisper y elige la que dice bien el texto, cabe sin acelerar y tiene ritmo de sesión (≈70 % de su ventana). ≈20 s por toma.
     ```bash
     python3 tools/voz/voz_en_off.py generar reels/rN-*
     ```
   - **Grabación real de Daniela** (manda sobre la clonada): la limpia, la transcribe y corta cada frase (si repitió una frase por un error, usa la última). **Si una frase no la dijo tal cual está en pantalla (parecido bajo 95 %) o no aparece, se clona con su voz el texto exacto, automáticamente y sin preguntarle** (permiso de Daniela del 15-12). Si no hay muestra guardada, se saca de esa misma grabación. En el estado, la línea queda con `origen: "clonada"` y `grabada_decia` (lo que ella dijo). `--sin-clonar` lo apaga.
     ```bash
     python3 tools/voz/voz_en_off.py grabacion reels/rN-* assets/voz/<grabacion>.m4a
     ```
   - **Corregir frases sueltas con la voz clonada** (cuando dijo otra palabra): `generar reels/rN-* --solo 3,5`. Hace 6 tomas a su ritmo y elige la que dice bien el texto y más se parece a su voz. Criterio y pruebas: `habla-chilena.md` (en esta carpeta).
   - **Reel ágil** (decisión de Daniela del 15-12): las frases en pantalla duran lo que dura su voz más lo justo para leerlas; el respiro, la intro y el cierre de marca conservan su largo, y escenas, cámara, cambios de pose y velos se corren en la misma proporción.
     ```bash
     python3 tools/voz/voz_en_off.py compactar reels/rN-*            # propuesta
     python3 tools/voz/voz_en_off.py compactar reels/rN-* --aplicar  # escribe reel.json y voz.json
     ```
     Después hay que renderizar de nuevo el reel (`producir_reel.py --desde generar --render`) antes de mezclar: `mezclar` no pega la voz sobre un video con otra duración.
4. **Escucha y revisión** — arma la pista y el MP3 de escucha:
   ```bash
   python3 tools/voz/voz_en_off.py mezclar reels/rN-*
   ```
   Muestra la tabla y espera los comentarios de Daniela:
   ```bash
   python3 tools/voz/voz_en_off.py estado reels/rN-*
   ```
5. **Edición escena por escena** — se edita `reels/rN-*/voz.json` y se regenera solo lo pedido:

   | Pedido de Daniela | Qué cambiar en la línea |
   |---|---|
   | "más lento" / "más rápido" | `velocidad` 0,9-1,1 (o `pausa` más baja = más pausado) |
   | "más suave" / "con más emoción" | `intensidad` 0,3 / 0,5 (nunca más de 0,6) |
   | "que entre después" | `retraso` en segundos (0,15 por defecto) |
   | "me gustaba la otra toma" | `toma`: número de la toma (están en `salida/.../voz/lNN_tK.wav`) |
   | "dilo distinto" (otras palabras) | `dice`, **solo con texto validado por Teo** |
   | "esa quedó bien" | `aprobada: true` (no se vuelve a generar) |
   | "esa palabra suena rara" | `pronuncia`: cómo debe leerla el motor (manda sobre la regla automática) |

   ```bash
   python3 tools/voz/voz_en_off.py generar reels/rN-* --solo 3,5
   ```
   Para cambiar el momento en que aparece una frase, edita `desde`/`hasta` en el `reel.json` y corre `preparar` de nuevo (el texto en pantalla y la voz se mueven juntos).
6. **Mezcla final** (cuando el reel ya está renderizado con `producir_reel.py --render`): vuelve a correr `mezclar`. Deja `<nombre>_con_voz_1080.mp4` y `<nombre>_con_voz_720p.mp4` en la carpeta de salida (H.264 + AAC, −16 LUFS, techo −1 dBFS, misma duración que el reel). Verifica con `ffprobe` que tenga audio y dure lo mismo.
7. **Cierre:** anota en la ficha del reel la ruta usada (clonada o grabada), las tomas elegidas y los avisos; commit en español solo de `voz.json` (los audios no van a git: el repositorio es público).

## Habla chilena (decisión del 15-12)
Daniela pidió una voz adaptada al **habla**, no al lenguaje: el habla es cómo se usa la lengua en un contexto situado. Una voz clonada que pronuncia cada "s" delata que es clonada. Por eso **el texto en pantalla no cambia**, pero el motor lee una versión en habla chilena (`habla_chilena()` en `voz_en_off.py`):
- la "s" antes de consonante se aspira: "estoy" → "ehtoy", "descansar" → "dehcansar" (salvo en la primera palabra de la frase: ahí el motor lee "Ehtoy" como "Ato y");
- la "s" final se aspira si la palabra siguiente empieza con consonante: "es domingo" → "eh domingo" (antes de vocal o de una pausa se mantiene);
- "-ado" al final se relaja: "atrasado" → "atrasao".
Whisper verifica la toma comparando con el texto y con su pronunciación. Para una línea en habla neutra: `"ajustes": {"habla": "neutra"}`; para una palabra puntual: `pronuncia` en la línea. La regla la afina el agente `voz-en-off` escuchando las tomas.

## Trabajo a dúo
La sesión principal produce los reels y mantiene `tools/voz/voz_en_off.py`; el agente `voz-en-off` (otra sesión) pone la voz, ajusta las frases que Daniela pide y afina el habla. Antes de editar el script, uno avisa al otro y trae lo último de la rama del otro (merge), para no pisarse.

## Si algo falla
- "falta el motor de voz": corre `bash tools/voz/instalar_voz.sh`.
- "falta la muestra de voz": pide a Daniela su grabación de referencia.
- "no cabe: sobran X s": propón acortar `dice` (con Teo), alargar la frase en `reel.json` o `velocidad` 1,05-1,1.
- "dijo «…»" (parecido bajo): genera más tomas (`--tomas 5`) o escribe la palabra difícil como se pronuncia en `dice` (por ejemplo, separando una sigla).
- La voz suena metálica o con otro acento: la muestra es el problema; pide otra más larga, en una pieza sin eco, hablando como en sesión.
