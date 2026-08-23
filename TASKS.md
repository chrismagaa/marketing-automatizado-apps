# Backlog

Orden estricto. No saltar a la fase 2 sin cerrar la 1: automatizar un formato que no
retiene solo produce más videos malos.

---

## Fase 1 — Un video a mano *(activa)*

Sin CI, sin scripts de orquestación. El objetivo es validar el formato.

- [x] `content/style-guide.md` con las reglas duras del contenido (ver CLAUDE.md).
- [~] `content/cars.yaml` con 5 entradas iniciales del mercado LatAm, cada una con
      su `gancho` y `codigo_hablado`.
- [ ] Elegir librería de música. Para esta fase, Pixabay Music: licencia comercial sin
      atribución y sin Content ID. No pagar nada todavía.
- [x] Probar el TTS de OpenAI con las 65 palabras del guion de referencia. **Escucharlo.**
      Resuelto: `sage` + perfil "taller" + `speed 1.15`. Sin acento anglosajón, plan B
      de Google descartado. Hook acortado a "Este Mazda tiene cuatro rojos distintos.
- [ ] Grabar la pantalla del emulador a mano, buscando el auto del guion.
      **BLOQUEADO por espacio en disco.** El disco interno está al 100% (1.7 GB libres
      de 228 GB). El emulador exige ~10 GB y `flutter build apk` otros pocos. Los AVDs
      en `~/.android` ocupan 24 GB: Pixel_8_2 (11 GB), Medium_Phone (8.7 GB),
      Pixel_Tablet (5 GB). Borrar los dos últimos libera 13.7 GB y desbloquea todo.
      El SSD externo NO sirve de alternativa: es exFAT y QEMU se cuelga en
      `snapshot.lock` sin crear `userdata.img` (misma causa que los archivos `._*`).

      Receta del AVD 1080x1920 (ya probada, solo falta espacio):
      `avdmanager create avd -n ColorIgual_Short_1080x1920 -k "system-images;android-36;google_apis_playstore;arm64-v8a" -d pixel_6`
      y luego forzar en `config.ini`: `hw.lcd.width=1080`, `hw.lcd.height=1920`,
      `hw.lcd.density=420`, `showDeviceFrame=no`, y BORRAR `skin.name`/`skin.path`
      (el skin reimpone su propia resolución). Los 3 AVDs actuales son 1080x2400 o
      tablet: no sirven, grabar en 20:9 y recortar es el recorte destructivo a evitar.

      App: `/Volumes/SSD-EXTERNO/Proyectos/Movil/car_color_system` (v1.8.1+37,
      applicationId `com.camgapps.car_color_system`, label `ColorIgual`). No hay APK
      compilado todavía. Tiene un `tools/screenshot_generator/` sin explorar que puede
      servir para el plan B de screenshots.
- [ ] Montar el video (FFmpeg o editor).
- [ ] **Bloqueante antes de publicar:** verificar el dato del Mazda 3. El hook afirma
      "cuatro rojos distintos" y el YAML dice "tricapa"; ninguna de las dos está
      confirmada (`verificado: false`). Grabar y montar sí se puede sin esto.
- [ ] Publicarlo manualmente en YouTube.
- [ ] Esperar 7 días y mirar la curva de retención.

**Criterio de salida:** hay un video publicado y sabes en qué segundo se va la gente.
Ese punto de fuga define qué arreglar antes de automatizar.

---

## Fase 2 — Grabación automatizada

- [ ] Decidir Maestro vs. checkout del repo de la app (ver CLAUDE.md).
      **Dato nuevo:** el repo de la app NO tiene carpeta `integration_test/`. La opción 2
      de CLAUDE.md la daba por existente. Habría que escribirla desde cero, lo que
      refuerza a Maestro.
- [ ] Flow/test parametrizado por marca y modelo.
- [ ] Flavor con backend stub: respuesta mockeada, latencia fija.
- [ ] AVD 1080×1920.
- [ ] `scripts/record.sh`: levanta emulador, corre el flow, graba, extrae con `adb pull`.

**Criterio de salida:** `./scripts/record.sh "Mazda" "CX-5"` deja un MP4 crudo en `build/`.

**Plan B si el emulador da guerra:** capturar 5–6 screenshots en momentos clave y
ensamblarlos con cortes y zoom suave. Determinista, pero pierde el movimiento real de
la UI. Solo como fallback.

---

## Fase 3 — Guion y voz

- [ ] `scripts/write_script.py` — OpenAI devuelve JSON por escenas:
      `{narracion, texto_pantalla, duracion_objetivo}`. El style guide va en el prompt
      como restricción dura.
- [ ] `scripts/synthesize.py` — un MP3 por escena + duración vía `ffprobe`.
- [ ] Subtítulos con Whisper sobre el audio ya generado, granularidad de palabra.

**Criterio de salida:** de una entrada del YAML salen N archivos de audio y un JSON de
timings.

---

## Fase 4 — Composición

- [ ] `scripts/compose.py` — FFmpeg: recorta tiempos muertos, sincroniza con los timings
      de escena, superpone hook y subtítulos, inserta el swatch final, mezcla narración
      con música ~18 dB por debajo.
- [ ] Salida: MP4 vertical, H.264 + AAC, < 3 min.

**Criterio de salida:** un comando toma una entrada del YAML y escupe el video final.

---

## Fase 5 — Publicación en YouTube

- [ ] `scripts/publish_youtube.py` con `videos.insert`.
- [ ] Título, descripción y tags desde el JSON del guion.
- [ ] `privacyStatus: private` + `publishAt` a 24 h (checkpoint temporal).

**Criterio de salida:** el video de la fase 4 queda agendado sin abrir el navegador.

---

## Fase 6 — Orquestación

- [ ] `state/published.json` y `scripts/pick_car.py`.
- [ ] `.github/workflows/short.yml` — cron 3× por semana.
- [ ] `permissions: contents: write`; commit de estado con `[skip ci]`.
- [ ] Notificación a Telegram **solo en fallo**. No es aprobación, es enterarte.

**Criterio de salida:** tres semanas, nueve videos, cero intervención.

---

## Fase 7 — TikTok

- [ ] Elegir proveedor pre-auditado (Post for Me, upload-post, Zernio).
      Pregunta obligatoria antes de pagar: *¿su integración con TikTok pasó la auditoría?*
      Si la respuesta es ambigua, los posts salen privados sin que nada falle a la vista.
- [ ] `scripts/publish_tiktok.py`.
- [ ] Link en bio con referrer distinto al de YouTube.

---

## Fase 8 — Métricas

- [ ] YouTube Analytics API → `state/metrics.json`.
- [ ] Lo que importa: instalaciones y punto de fuga de retención, no vistas.
- [ ] Con 20–30 videos ya hay señal para ajustar el guion base.

---

## Riesgos a vigilar

- **El banco se agota:** 50 autos duran ~4 meses a 13 videos/mes.
- **Repetición:** mismo formato con distinto auto puede leerse como contenido en masa
  y perder alcance. La variación tiene que venir del `gancho` y del style guide.
- **El emulador es la pieza más frágil.** El workflow debe reintentar una vez.
- **Licencias de música:** los planes de entrada de las librerías cubren contenido
  personal, no promoción de un negocio. Al pasar a plan pagado, verificar que el tier
  cubra uso comercial de marca propia.
