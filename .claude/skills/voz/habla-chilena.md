# Habla chilena y voz clonada de Daniela

Lo que hace que una voz suene chilena, y qué se puede controlar en la voz clonada.

## Rasgos del habla chilena (registro culto y cercano, como en sesión)
- **Ritmo rápido:** el chileno habla de corrido y con pocas pausas. Daniela lee sus reels a **≈6 sílabas por segundo** (medido en su grabación del 14-12: entre 4,9 y 8,9 según la frase). El clon, sin ajuste, habla a 2-3 síl/s, con pausas largas entre palabras: **es lo que más delata que no es ella**.
- **La /s/ al final de sílaba se aspira o se pierde:** "quizá(h)", "lo(h) otro(h)", "dónde e(h)toy". Por eso dice "quizás" y suena "quizá": son lo mismo y se acepta.
- **La /d/ entre vocales se debilita**, sobre todo en "-ado": "apreta(d)o", "atrasa(d)o", "cansa(d)o".
- **Entonación:** las frases terminan con una subida y caída suave y con la última vocal alargada; poco énfasis dramático.
- **Seseo y yeísmo** ("ca**s**a" = "ca**z**a", "ll" = "y"), como en toda América.
- Lo coloquial ("po", "cachai", voseo "estái") **no va** en la voz de la marca.

## Qué se controla en la herramienta (`tools/voz/voz_en_off.py`)
El motor (Chatterbox Multilingual) no tiene un "español de Chile": el acento lo copia de la muestra. Toma la entonación y el acento de los **primeros 6 s** de la muestra y el timbre de los primeros 10 s.

| Palanca | Ajuste | Por qué (pruebas del 15-12) |
|---|---|---|
| Muestra | su lectura **continua** de 10-15 s, de la misma grabación que el reel | Parecido a su voz: ≈90 % con la lectura continua, contra ≈84 % uniendo frases sueltas (`--muestra-reel`). |
| `pausa` (cfg) | 0,6 | Más alto = sigue más el acento de la muestra y habla más rápido. Con 0,35 el parecido sube un poco, pero habla a 2 síl/s. |
| `intensidad` | 0,45 | Tono de sesión, sin dramatismo. |
| `pausa_max` | 0,22 s | Acorta los silencios internos del clon. |
| `igualar_ritmo` | sí (hasta ×1,3) | Lleva la toma a sus sílabas por segundo en ese reel. |
| `igualar_timbre` | no | Igualar la ecualización bajaba el parecido 2-3 puntos. |
| `tomas` | 6 | Se elige la que dice bien el texto, cabe, más se parece a su voz (huella de voz del motor) y más se acerca a su ritmo. |
| `pronuncia` (por línea) | opcional | Texto que se le da al motor si hay que forzar una pronunciación; `dice` se sigue usando para verificar. |

Referencia: sus frases reales dan entre 85 % y 92 % de parecido con su propio perfil; una toma clonada aceptable está en ese mismo rango.

## Habla en el texto que lee el motor (`habla_chilena()`, 15-12)
La voz clonada no lee el texto escrito, sino cómo se dice: "s" aspirada antes de consonante ("ehtoy", "dihtancia", "ehpacio", "dehcansar") y "-ado" → "-ao" ("apretao", "atrasao"). El texto en pantalla no cambia, y `pronuncia` por línea manda sobre la regla.
- La primera palabra de la frase no se toca: al inicio, el motor lee "Ehtoy" como "Ato y".
- Las palabras de dos letras no se tocan: "No eh que…" se lee como muletilla ("No, eh, que…"; "Sé que no. Hey, la reunión…").
- Con "ehtoy" y "ehté" el motor se equivoca en ≈1 de cada 2 tomas ("dónde tuyo", "he de fallando"). Por eso se hacen 6 tomas y gana la que Whisper oye igual al texto.

## Lo que no alcanza el clon local
El acento se copia solo en parte. Si la voz clonada todavía no suena a ella, la alternativa es un servicio de pago (ElevenLabs), que clona mejor el acento con 1-2 minutos de muestra, pero la voz pasa por sus servidores: lo decide Daniela.
