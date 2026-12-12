#!/usr/bin/env python3
"""Agente de VOZ: genera con ElevenLabs la voz cantada de cada parte de la letra de un episodio.
Uso: python3 herramientas/voces.py ep01 <carpeta_salida>   (necesita ELEVENLABS_API_KEY; escribe <parte>.mp3)
Cada parte cuesta créditos: se salta la que ya existe en la carpeta."""
import json
import os
import sys
import urllib.request

import estado


def generar(ident, salida):
    spec = estado.leer(ident, "spec.json")
    clave = os.environ.get("ELEVENLABS_API_KEY", "")
    if not clave:
        sys.exit("falta ELEVENLABS_API_KEY")
    v = spec["voz"]
    os.makedirs(salida, exist_ok=True)
    for parte, lineas in spec["partes"].items():
        destino = os.path.join(salida, f"{parte}.mp3")
        if os.path.isfile(destino) and os.path.getsize(destino) > 5000:
            continue
        cuerpo = json.dumps({"text": f'{v["estilo"]} ' + " ".join(lineas), "model_id": v["model_id"]}).encode()
        req = urllib.request.Request(f'https://api.elevenlabs.io/v1/text-to-speech/{v["voice_id"]}?output_format=mp3_44100_128', cuerpo,
                                     {"xi-api-key": clave, "Content-Type": "application/json", "Accept": "audio/mpeg"})
        with urllib.request.urlopen(req, timeout=180) as r:
            datos = r.read()
        if len(datos) < 5000:
            sys.exit(f"audio vacío en {parte}")
        with open(destino, "wb") as f:
            f.write(datos)
        print("voz", parte, len(datos))


if __name__ == "__main__":
    generar(sys.argv[1], sys.argv[2])
