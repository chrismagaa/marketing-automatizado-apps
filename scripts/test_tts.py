#!/usr/bin/env python3
"""Prueba el TTS de OpenAI con el guion de referencia (fase 1 de TASKS.md).

Sintetiza UN MP3 POR ESCENA -- nunca un solo MP3 para todo el guion -- y mide cada
uno con ffprobe. Esa es la decisión cerrada del proyecto: el TTS de OpenAI no
devuelve timings, así que la duración se obtiene midiendo audio real.

El objetivo de esta prueba es ESCUCHAR el resultado y decidir dos cosas:
  1. Si la voz arrastra acento anglosajón en español (plan B: Google Cloud TTS es-US).
  2. Cómo suena el código deletreado: "uve" (peninsular) vs "ve" (LatAm).

Uso:
    export OPENAI_API_KEY="sk-..."
    python scripts/test_tts.py                 # voz por defecto
    python scripts/test_tts.py --voice onyx    # probar otra voz
    python scripts/test_tts.py --todas         # una carpeta por cada voz candidata
"""

import argparse
import os
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
SALIDA = RAIZ / "build" / "tts"

# Guion de referencia de CLAUDE.md (~65 palabras).
# La escena 4 es silencio deliberado: el tiempo de proceso de la IA no es contenido.
ESCENAS = [
    (1, "Este Mazda tiene cuatro rojos distintos.", 3.0),
    (2, "Si eliges la equivocada, repintas el cofre dos veces.", 4.0),
    (3, "Marca, modelo y el nombre del color. Nada más.", 6.0),
    (4, None, 1.5),  # silencio, sube la música
    (5, "El código es cuatro, seis, uve.", 5.5),
    (6, "Con la fórmula completa, los gramos y el costo.", 5.0),
    (7, "ColorIgual. Link en la bio.", 3.0),
]

# Variante para comparar el deletreo. "uve" es peninsular; LatAm neutro dice "ve".
VARIANTE_VE = "El código es cuatro, seis, ve."

# Configuración de voz del canal. Elegida a oído tras el barrido de tune_tts.py:
# sage + perfil "taller" + speed 1.15. onyx con tono pausado sonaba apagada.
VOZ = "sage"
SPEED = 1.15
MODELO = "gpt-4o-mini-tts"

INSTRUCCIONES = (
    "Habla en español latinoamericano neutro, sin acento anglosajón y sin ceceo. "
    "Al deletrear un código, separa cada carácter con una pausa breve y marcada. "
    "Eres un colorista veterano explicándole algo a un compañero en el taller. "
    "Directo, seguro, con convicción. Nada de tono de locutor o de publicidad."
)

VOCES_CANDIDATAS = ["onyx", "echo", "nova", "alloy", "shimmer"]


def duracion(ruta: Path) -> float:
    """Duración real del audio en segundos, vía ffprobe."""
    r = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", str(ruta)],
        capture_output=True, text=True, check=True,
    )
    return float(r.stdout.strip())


def silencio(ruta: Path, segundos: float) -> None:
    """Genera un MP3 de silencio para que la escena 4 ocupe su lugar en el timeline."""
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-f", "lavfi",
         "-i", "anullsrc=r=24000:cl=mono", "-t", str(segundos), str(ruta)],
        check=True,
    )


def sintetizar(cliente, texto: str, voz: str, modelo: str, ruta: Path) -> None:
    kwargs = {"model": modelo, "voice": voz, "input": texto,
              "response_format": "mp3", "instructions": INSTRUCCIONES}
    if SPEED != 1.0:
        kwargs["speed"] = SPEED
    with cliente.audio.speech.with_streaming_response.create(**kwargs) as respuesta:
        respuesta.stream_to_file(ruta)


def correr(cliente, voz: str, modelo: str) -> None:
    destino = SALIDA / voz
    destino.mkdir(parents=True, exist_ok=True)

    print(f"\n=== voz: {voz}  ·  modelo: {modelo}  ·  speed: {SPEED} ===")
    print(f"{'escena':>6}  {'real':>6}  {'objetivo':>8}  {'delta':>7}  texto")

    total = 0.0
    partes = []
    for num, texto, objetivo in ESCENAS:
        ruta = destino / f"escena_{num}.mp3"
        if texto is None:
            silencio(ruta, objetivo)
            etiqueta = "(silencio)"
        else:
            sintetizar(cliente, texto, voz, modelo, ruta)
            etiqueta = texto

        real = duracion(ruta)
        total += real
        partes.append(ruta)
        delta = real - objetivo
        marca = "  <-- se pasa" if delta > 0.7 else ""
        print(f"{num:>6}  {real:6.2f}  {objetivo:8.2f}  {delta:+7.2f}  {etiqueta}{marca}")

    # Variante del deletreo, para comparar de oído.
    ruta_ve = destino / "escena_5_variante_ve.mp3"
    sintetizar(cliente, VARIANTE_VE, voz, modelo, ruta_ve)
    print(f"{'5b':>6}  {duracion(ruta_ve):6.2f}  {'—':>8}  {'—':>7}  {VARIANTE_VE}")

    print(f"\n  TOTAL narración + silencio: {total:.2f} s  (objetivo 25–30 s)")
    if total > 30:
        print("  ⚠ se pasa de 30 s: hay que recortar palabras, no acelerar la voz")

    # Pista continua solo para escuchar. El pipeline real NUNCA usa esto:
    # compose.py sincroniza escena por escena.
    lista = destino / "_concat.txt"
    lista.write_text("".join(f"file '{p.name}'\n" for p in partes))
    preview = destino / "_preview.mp3"
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0",
         "-i", str(lista), "-c", "copy", str(preview)],
        check=True,
    )
    print(f"  escuchar:  afplay {preview}")
    print(f"  comparar:  afplay {destino/'escena_5.mp3'} && afplay {ruta_ve}")


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--voice", default=VOZ, help=f"voz de OpenAI (default: {VOZ})")
    p.add_argument("--model", default=MODELO, help="modelo de TTS")
    p.add_argument("--todas", action="store_true", help="probar todas las voces candidatas")
    args = p.parse_args()

    if not os.environ.get("OPENAI_API_KEY"):
        print("ERROR: falta OPENAI_API_KEY en el entorno.", file=sys.stderr)
        print('  export OPENAI_API_KEY="sk-..."', file=sys.stderr)
        return 1

    from openai import OpenAI
    cliente = OpenAI()

    for voz in (["ash", "verse", "sage", "nova", "coral"] if args.todas else [args.voice]):
        correr(cliente, voz, args.model)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
