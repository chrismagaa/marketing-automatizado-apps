#!/usr/bin/env python3
"""Barrido de voces / tonos / velocidad para elegir la voz del canal.

La primera prueba salió correcta de acento pero apagada y lenta. Este script cruza
voz x perfil de interpretación x velocidad sobre DOS frases cortas -- el hook y el
código deletreado -- que son los dos momentos donde se decide el video:

  - el hook define si la gente se queda (0:00-0:03)
  - el deletreo define si el video sirve para algo

Es deliberadamente barato: dos frases, no el guion entero.

Uso:
    export OPENAI_API_KEY="sk-..."
    python scripts/tune_tts.py                    # barrido por defecto
    python scripts/tune_tts.py --voces ash,verse  # solo algunas voces
    python scripts/tune_tts.py --speed 1.0,1.15
"""

import argparse
import os
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
SALIDA = RAIZ / "build" / "tts" / "tune"

HOOK = "Este Mazda tiene cuatro rojos distintos."
CODIGO = "El código es cuatro, seis, uve."

BASE = (
    "Habla en español latinoamericano neutro, sin acento anglosajón y sin ceceo. "
    "Al deletrear un código, separa cada carácter con una pausa breve y marcada. "
)

# Cada perfil es una hipótesis distinta sobre por qué la primera prueba sonó aburrida.
PERFILES = {
    "energico": BASE + (
        "Ritmo ágil y con energía. Sonríe al hablar. Sube ligeramente el tono al "
        "final de la primera frase, como quien suelta un dato que sorprende."
    ),
    "taller": BASE + (
        "Eres un colorista veterano explicándole algo a un compañero en el taller. "
        "Directo, seguro, con convicción. Nada de tono de locutor o de publicidad."
    ),
    "urgente": BASE + (
        "Ritmo rápido y tenso, como quien advierte de un error que va a costar caro. "
        "Frases cortas y marcadas. Sin pausas largas entre palabras."
    ),
}

# onyx queda como control: es la que ya escuchamos y sonó plana.
VOCES = ["ash", "verse", "sage", "nova", "coral", "onyx"]


def duracion(ruta: Path) -> float:
    r = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", str(ruta)],
        capture_output=True, text=True, check=True,
    )
    return float(r.stdout.strip())


def sintetizar(cliente, texto, voz, modelo, instrucciones, speed, ruta) -> None:
    kwargs = {"model": modelo, "voice": voz, "input": texto,
              "response_format": "mp3", "instructions": instrucciones}
    if speed != 1.0:
        kwargs["speed"] = speed
    with cliente.audio.speech.with_streaming_response.create(**kwargs) as r:
        r.stream_to_file(ruta)


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--voces", default=",".join(VOCES))
    p.add_argument("--perfiles", default=",".join(PERFILES))
    p.add_argument("--speed", default="1.0,1.15")
    p.add_argument("--model", default="gpt-4o-mini-tts")
    args = p.parse_args()

    if not os.environ.get("OPENAI_API_KEY"):
        print("ERROR: falta OPENAI_API_KEY en el entorno.", file=sys.stderr)
        return 1

    from openai import OpenAI
    cliente = OpenAI()

    voces = [v.strip() for v in args.voces.split(",") if v.strip()]
    perfiles = [p.strip() for p in args.perfiles.split(",") if p.strip()]
    speeds = [float(s) for s in args.speed.split(",")]

    SALIDA.mkdir(parents=True, exist_ok=True)
    print(f"{len(voces)*len(perfiles)*len(speeds)} variantes\n")
    print(f"{'variante':<28} {'hook':>6}  {'objetivo 3.0 s':>14}")

    filas = []
    for voz in voces:
        for perfil in perfiles:
            for speed in speeds:
                nombre = f"{voz}__{perfil}__s{speed}"
                rh = SALIDA / f"{nombre}__hook.mp3"
                rc = SALIDA / f"{nombre}__codigo.mp3"
                try:
                    sintetizar(cliente, HOOK, voz, args.model, PERFILES[perfil], speed, rh)
                    sintetizar(cliente, CODIGO, voz, args.model, PERFILES[perfil], speed, rc)
                except Exception as e:
                    print(f"{nombre:<28}  FALLÓ: {e}")
                    continue
                d = duracion(rh)
                marca = "  OK" if d <= 3.2 else f"  +{d-3.0:.2f}"
                print(f"{nombre:<28} {d:6.2f}  {marca:>14}")
                filas.append((d, nombre))

    if not filas:
        return 1

    filas.sort()
    print("\n--- los que entran en 3 s, del más corto al más largo ---")
    for d, n in filas:
        if d <= 3.2:
            print(f"  {d:5.2f}  {n}")

    # Audición: macOS anuncia el nombre de la variante antes de reproducirla,
    # si no es imposible saber cuál estás escuchando.
    guion = SALIDA / "audicionar.sh"
    guion.write_text(
        "#!/bin/bash\n"
        "# Escucha cada variante anunciada. Ctrl-C para salir.\n"
        f"cd \"{SALIDA}\"\n"
        "for f in *__hook.mp3; do\n"
        "  n=\"${f%__hook.mp3}\"\n"
        "  say -r 220 \"${n//__/ }\"\n"
        "  afplay \"$f\"; afplay \"${n}__codigo.mp3\"\n"
        "  sleep 0.4\n"
        "done\n"
    )
    guion.chmod(0o755)
    print(f"\n  escuchar todo:  {guion}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
