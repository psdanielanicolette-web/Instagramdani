---
name: validar
description: Teo valida un texto suelto que no pasó por /pieza (guion escrito a mano, caption, bio, correo, página web, texto de Desde adentro, tendencia viral) o revalida guiones ya existentes. Úsala con "/validar", "pásale esto a Teo", "revisa si esto traiciona el modelo".
---

# /validar · Teo revisa un texto

Uso: `/validar <archivo o carpeta>`, o `/validar` y pegar el texto.

1. Si Daniela pegó el texto, guárdalo en `flujo/validaciones/<AAAA-MM-DD>-<nombre-corto>.md`.
2. Lanza el agente **teo** (un agente por archivo, en paralelo si son varios) con el modo que corresponda: B para guiones, C para Desde adentro y E para textos sueltos o tendencias. El informe se guarda junto al archivo, con el mismo nombre terminado en `.teo.md`.
3. Muestra una tabla: archivo · semáforo · problema principal · ¿preguntas para Daniela?
4. Si quedaron preguntas, ofrece `/responder-teo`.

**Revisión de guiones vigentes:** `/validar guiones/` revisa lo que ya está validado contra los aprendizajes más recientes de Daniela, por ejemplo para encontrar cierres con palabras descartadas después.
