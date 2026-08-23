# Pipeline de marketing automatizado — ColorIgual

Este repo genera y publica shorts verticales que promocionan **ColorIgual**, una app
Flutter para coloristas automotrices. El short muestra la feature de IA de la app
encontrando el código de color de un auto a partir de marca, modelo y nombre del color.

Todo corre desatendido en GitHub Actions. Nadie revisa cada video antes de publicarlo.

Idioma de trabajo y de los shorts: **español (LatAm neutro)**.

---

## Estado actual

Fase 1 del plan: aún no existe ningún video. El objetivo inmediato es producir **un
short a mano** para validar el formato antes de automatizar nada.

Credenciales ya obtenidas: refresh token de YouTube, API key de OpenAI, APIs de Google
habilitadas, consentimiento OAuth publicado en producción.
Pendiente: librería de música.

---

## Arquitectura

Flujo por corrida:

```
cron (GitHub Actions)
  └─ pick_car.py        elige entrada sin usar de content/cars.yaml
  └─ write_script.py    OpenAI → guion JSON por escenas
  └─ synthesize.py      OpenAI TTS → un MP3 POR ESCENA + duración con ffprobe
  └─ record.sh          emulador Android → metraje crudo
  └─ compose.py         FFmpeg → MP4 final 9:16
  └─ publish_youtube.py videos.insert
  └─ commit de state/published.json
```

Estructura:

```
.github/workflows/short.yml
content/cars.yaml          banco curado de autos
content/style-guide.md     reglas del copy
content/music/             pistas con licencia
state/published.json       qué entradas ya salieron
scripts/*.py               ver flujo arriba
build/                     artefactos temporales (gitignored)
```

---

## Decisiones cerradas — no reabrir sin motivo

- **Orquestador:** GitHub Actions. No n8n, no servidor propio.
- **Un solo proveedor de IA:** OpenAI cubre guion (chat), narración (TTS) y
  subtítulos (Whisper con `timestamp_granularities: ["word"]`). Un solo secret.
- **Timings por escena, no por palabra.** El TTS de OpenAI no devuelve timings. Por eso
  se sintetiza **un MP3 por escena** y se mide con `ffprobe`. Nunca un solo MP3 para
  todo el guion.
- **El audio manda sobre el video.** La duración de la narración define la duración de
  cada toma, no al revés.
- **v1 es solo YouTube.** TikTok entra después vía API pre-auditada de terceros.
- **Scripts en Python.**
- **Voz del canal:** OpenAI `gpt-4o-mini-tts`, voz `sage`, `speed: 1.15`, con el perfil
  "taller" en `instructions` (colorista veterano hablándole a un compañero). Elegida a
  oído contra 36 variantes. El acento LatAm salió limpio, así que **no** hace falta el
  plan B de Google Cloud TTS. `onyx` con tono pausado sonaba apagada: no reabrir.
- **"uve", no "ve".** El deletreo peninsular se entendió mejor en la prueba. Los campos
  `codigo_hablado` de `cars.yaml` usan esa forma.

---

## Reglas duras del contenido

- **Todo lo que esté en inglés se muestra en pantalla, nunca se narra.** Un TTS en
  español destroza "Soul Red Crystal Metallic". El nombre comercial del color aparece
  como texto; la voz solo dice el código.
- **Los códigos alfanuméricos vienen deletreados desde el dato**, en el campo
  `codigo_hablado`. El TTS leería "46V" como "cuarenta y seis uve".
- **La fórmula se ve pero no se lee.** Aparece desenfocada o en scroll rápido. Publicar
  fórmulas legibles regala el valor de la app y toca licencias de los fabricantes.
- **El hook nunca menciona la app.** Los primeros 3 segundos plantean un problema que
  un colorista siente; la app aparece después.
- **Subtítulos quemados siempre.** Buena parte del consumo es sin sonido.

### Esquema de `content/cars.yaml`

```yaml
- marca: Mazda
  modelo: CX-5
  anio: 2021
  color: Soul Red Crystal        # solo se muestra
  codigo: 46V                    # solo se muestra
  codigo_hablado: cuatro, seis, uve
  gancho: tiene 4 variantes de fábrica
```

El campo `gancho` es lo que hace que 30 videos no suenen idénticos. La variación viene
del dato curado, no de la creatividad del modelo. Ejemplos: *cambió de código a mitad
del año modelo*, *el mismo nombre existe en dos códigos*, *el catálogo lo trae mal*,
*tricapa que casi nadie iguala al primer intento*.

Autos del mercado LatAm (Nissan Versa, VW Jetta, Chevrolet Aveo, Kia Rio, Mazda 3),
no del mercado estadounidense.

### Guion de referencia (~28 s)

| Tramo | Narración | En pantalla |
|---|---|---|
| 0:00–0:03 | "Este rojo de Mazda tiene cuatro variantes de fábrica." | Foto del auto · **4 variantes** |
| 0:03–0:07 | "Si eliges la equivocada, repintas el cofre dos veces." | **¿cuál es la correcta?** |
| 0:07–0:13 | "Marca, modelo y el nombre del color. Nada más." | Tecleo a 2× |
| 0:13–0:14.5 | *(silencio, sube la música)* | Procesando |
| 0:14.5–0:20 | "El código es cuatro, seis, uve." | Swatch · **46V** · *Soul Red Crystal* |
| 0:20–0:25 | "Con la fórmula completa, los gramos y el costo." | Scroll de fórmula, desenfocada |
| 0:25–0:28 | "ColorIgual. Link en la bio." | Ícono de la app |

~65 palabras. El tiempo de procesamiento de la IA **no es contenido**: en el corte final
dura máximo 1.5 s sin importar lo que haya tardado en la grabación real.

---

## Trampas conocidas

- **OAuth de YouTube:** si la pantalla de consentimiento vuelve a estado "Testing", el
  refresh token expira a los 7 días. Si aparece `invalid_grant`, es esto.
- **Cuota de YouTube:** 10.000 unidades/día, ~1.600 por subida. Da para ~6 al día.
- **Emulador en CI:** el runner de Ubuntu necesita KVM habilitado con regla udev antes
  de levantar el AVD. `screenrecord` tope 3 minutos.
- **AVD en 1080×1920** para tener 9:16 nativo sin recortes destructivos.
- **Sin backend stub el video no es reproducible:** si el test llama a la IA real, cada
  corrida tarda distinto y el recorte automático se descuadra.
- **Commit de estado:** el job necesita `permissions: contents: write` y el mensaje debe
  llevar `[skip ci]` para no re-dispararse.
- **Checkpoint temporal:** durante los primeros ~10 videos, subir con
  `privacyStatus: private` + `publishAt` a 24 h. El default sigue siendo publicar; solo
  da margen para borrar un video roto. Se quita cuando 10 seguidos salgan limpios.

---

## Decisión abierta — Fase 2

El `integration_test` de Flutter vive en el repo de la app, no aquí. Opciones:

1. **Maestro** (recomendado): flows en YAML que viven en este repo y manejan un APK ya
   compilado. Desacopla los dos repos por completo.
2. `actions/checkout` del repo de la app con un PAT y correr `flutter drive` desde aquí.
3. Mover el pipeline a una carpeta `marketing/` dentro del repo de la app.

Evaluar 1 antes de escribir código de grabación.

---

## Convenciones

- No commitear secrets. Todo por `${{ secrets.* }}`: `OPENAI_API_KEY`, `YT_CLIENT_ID`,
  `YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN`.
- `build/` en `.gitignore`.
- Cada script debe poder correrse solo desde CLI para depurar sin lanzar el workflow.
