# Style guide — shorts de ColorIgual

Restricciones duras del copy. Este archivo se inyecta literal en el prompt de
`write_script.py` (fase 3), así que todo lo que diga tiene que ser verificable por
una máquina o rechazable a simple vista. Nada de consejos vagos.

Idioma: **español LatAm neutro**. Sin voseo, sin modismos de un solo país.
Duración objetivo: **25–30 s**, ~65 palabras de narración.

---

## 1. Qué se narra y qué se muestra

| Elemento | Voz | Pantalla |
|---|---|---|
| Nombre comercial del color (*Soul Red Crystal*) | **nunca** | sí, en cursiva |
| Código de color (46V) | sí, **deletreado** desde `codigo_hablado` | sí, grande |
| Marca y modelo | sí | sí |
| Fórmula, gramos, costo | se mencionan en genérico | desenfocada o en scroll rápido |
| Nombre de la app | solo en el cierre | solo en el cierre |

**Regla raíz:** todo lo que esté en inglés se muestra, nunca se narra. Un TTS en
español destroza cualquier nombre comercial anglosajón y el video pierde credibilidad
ante el único público que importa: alguien que trabaja con esos nombres a diario.

**Códigos:** la narración usa el campo `codigo_hablado` tal cual viene del YAML, sin
reinterpretarlo. El TTS leería "46V" como "cuarenta y seis uve". Nunca se genera el
deletreo desde el modelo.

**Fórmula:** se ve pero no se lee. Publicar fórmulas legibles regala el valor de la app
y toca licencias de los fabricantes. Si un frame deja la fórmula legible, el video se
descarta — no se corrige el texto, se recorta el frame.

---

## 2. Estructura obligatoria (7 tramos)

1. **Hook (0:00–0:03)** — un problema que un colorista siente. **No menciona la app.**
2. **Consecuencia (0:03–0:07)** — qué cuesta equivocarse, en trabajo o material.
3. **Acción (0:07–0:13)** — qué se teclea: marca, modelo, nombre del color. Nada más.
4. **Espera (0:13–0:14.5)** — silencio, sube la música. Máximo 1.5 s en el corte final
   sin importar lo que haya tardado la grabación real. El tiempo de proceso no es contenido.
5. **Resultado (0:14.5–0:20)** — el código, deletreado. Swatch en pantalla.
6. **Profundidad (0:20–0:25)** — fórmula, gramos, costo. En genérico.
7. **Cierre (0:25–0:28)** — nombre de la app y llamado a la acción.

El tramo 4 nunca lleva narración. Los demás nunca van vacíos.

---

## 3. El hook

Es el 80% del video. Reglas:

- Sale del campo `gancho` del YAML, no de la creatividad del modelo. La variación entre
  30 videos viene del dato curado; si el hook se inventa, todos suenan igual.
- Afirma un hecho concreto y contraintuitivo sobre **ese** auto. No una pregunta retórica
  genérica, no una estadística de la industria.
- Menciona el auto en los primeros 3 segundos: filtra a quien no es del oficio.
- Prohibido: "¿Sabías que...?", "En este video te voy a mostrar", "Atención coloristas",
  cualquier apertura que describa el video en vez de plantear el problema.

Ejemplos que sirven:
- "Este rojo de Mazda tiene cuatro variantes de fábrica."
- "Este código cambió a mitad del año modelo."
- "El catálogo lo trae mal."

---

## 4. Tono

Colega que resuelve, no vendedor. Frases cortas, indicativo presente, segunda persona
del singular. Sin superlativos ("increíble", "revolucionario"), sin emojis en la
narración, sin urgencia falsa. La app se presenta por lo que hace, nunca con adjetivos.

Cero promesas de exactitud absoluta: se dice "el código", no "el código exacto
garantizado". Es una herramienta de consulta, y prometer de más es un reclamo real.

---

## 5. Subtítulos

Siempre quemados — buena parte del consumo es sin sonido. Máximo 4 palabras por línea,
2 líneas simultáneas. Los textos de pantalla (nombre del color, código) son elementos
gráficos aparte, no subtítulo, y no se duplican con él.

---

## 6. Checklist de rechazo

Un guion se descarta si:

- [ ] El hook menciona la app o pregunta algo retórico.
- [ ] La narración contiene una palabra en inglés.
- [ ] El código aparece en la narración sin deletrear.
- [ ] La fórmula queda legible en algún frame.
- [ ] Pasa de 30 s o de 75 palabras.
- [ ] Falta el swatch con el código en pantalla.
- [ ] Promete exactitud garantizada.
