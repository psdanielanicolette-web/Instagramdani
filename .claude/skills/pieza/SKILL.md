---
name: pieza
description: Flujo completo del equipo para una pieza de contenido, de la estrategia al guion validado (Marco → Teo → Claudio → Teo → portada → Daniela). Úsala cuando Daniela diga "/pieza", "hagamos el carrusel de burnout", "arma la pieza del sábado", "necesito el guion de…" o pida una pieza nueva de cualquier formato. También "/pieza semana" para las 3 piezas de una semana.
---

# /pieza · Flujo completo Marco → Teo → Claudio

Uso: `/pieza <formato> <eje> [mes]` · formatos: `reel`, `carrusel`, `puente` (Habitar tu terapia), `desde-adentro`.
`/pieza semana <eje>` hace Reel, Carrusel y Puente de esa semana, encadenados.

Tú (la sesión principal) eres quien coordina: lanzas a los agentes **marco**, **teo** y **claudio** uno tras otro con la herramienta de agentes, porque cada paso depende del anterior. Todo en español.

## 0 · Preparar
1. Lee `docs/equipo/estado.md`. Si `ULTIMA_ACTUALIZACION` tiene más de 7 días, o `SEMANA` o `FASE` dicen "por confirmar", pregúntale a Daniela en una sola pregunta si el mes, la semana y la fase siguen vigentes, y actualiza el archivo.
2. Crea la carpeta `flujo/<AAAA-MM-DD>-<formato>-<eje>/` y en ella `estado.md` con una tabla de los pasos (pendiente / 🟢 / 🟡 / 🔴).

## 1 · Marco · briefing
Agente **marco**: "Escribe el briefing para <formato> <eje> mes <n> en `flujo/<pieza>/01-briefing-marco.md`."

## 2 · Teo · valida el briefing
Agente **teo**, modo A: "Valida `01-briefing-marco.md`; informe en `02-validacion-briefing.md`."
- 🟢 → sigue.
- 🟡 → si Teo entregó la idea central corregida, sigue con esa versión (Claudio la lee en el informe).
- 🔴 → Marco rehace una vez con las observaciones (`01b-briefing-marco.md`) y Teo revalida. Si vuelve a dar 🔴, **detente** y muéstrale a Daniela ambos informes.

**Desde adentro:** salta los pasos 1 a 3. Pídele a Daniela su texto (o léelo si ya está en la carpeta), guárdalo como `03-texto-daniela.md` y pasa a Teo en modo C.

## 3 · Claudio · guion
Agente **claudio**: "Produce el guion desde `01-briefing-marco.md` y `02-validacion-briefing.md`; entrégalo en `03-guion-claudio.md`."

## 4 · Teo · valida el guion
Agente **teo**, modo B (o C para Desde adentro): informe en `04-validacion-guion.md`.
- 🟡 → agente **claudio** aplica solo las modificaciones de Teo, y Teo hace una pasada rápida de confirmación. Como máximo **2 vueltas**; si sigue en 🟡, detente y muéstrale a Daniela lo pendiente.
- 🔴 → detente y muéstrale a Daniela el informe.
- Si Teo dejó **preguntas para Daniela**, no avances a 🟢: muéstralas arriba de todo.

## 5 · Portada (Reel, Carrusel, Puente)
1. Agente **teo**, modo D: destila la frase de portada y 2 variantes (`05a-portada-teo.md`).
2. Agente **claudio**: revisa el enganche (`05b-enganche-claudio.md`).
3. Agente **teo**: confirma que el enganche no costó significado (se agrega a `05a`).

## 6 · Versión final para Daniela
Arma `flujo/<pieza>/05-final.md` con el texto final completo (portada, gancho, desarrollo, cierre, caption, hashtags, briefing visual) y, arriba, el semáforo y la línea **"ESTADO: esperando aprobación de Daniela"**.

Muéstrale a Daniela:
- una tabla con los pasos y sus semáforos;
- el texto final;
- cualquier pregunta de Teo.

Y pregunta: **¿Apruebas este guion?**

## 7 · Tras la aprobación
- Cambia la línea a **"ESTADO: aprobado por Daniela <fecha>"**.
- **Reel:** agrega el guion aprobado a `guiones/reels-2-3-4-validados.md` (o al archivo de guiones validados del mes) con el mismo formato que los anteriores y ofrece seguir con `/reel`.
- **Carrusel / Puente:** ofrece la hoja de trabajo para Canva.
- Commit en español: `Pieza <formato> <eje>: guion validado por Teo y aprobado por Daniela`.

## Reglas
- Nunca le muestres a Daniela un guion como listo si algún paso de Teo no está en 🟢.
- No publiques nada: Daniela publica.
- No inventes contenido clínico para rellenar: si falta algo, es una pregunta para Daniela.
