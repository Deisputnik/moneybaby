#!/usr/bin/env python3
"""Agente de CALIDAD (sin modelo): aplica a un vídeo renderizado lo medible de docs/calidad.md.
Uso: python3 herramientas/calidad.py ep01 video.mp4  → escribe episodios/ep01/calidad.json; sale 0 si la nota es ≥ 90.
Lo que no se mide (letra original, personajes coherentes) está fijado en el spec y en el motor de render: la letra la revisa una persona o Claude al crear el spec
(campo letra_revisada). Penalizaciones: cada fallo resta puntos; los críticos (sin audio, metadatos inválidos, menos duración) dejan la nota < 90."""
import json
import re
import subprocess
import sys

import estado
import youtube

MIN_DURACION = {"cancion": 120, "episodio": 480, "recopilatorio": 480, "compilado": 1800}


def _ffprobe(video):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height:format=duration", "-of", "json", video],
                       capture_output=True, text=True)
    return json.loads(r.stdout or "{}")


def _loudness(video):
    r = subprocess.run(["ffmpeg", "-nostats", "-i", video, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True)
    m = re.findall(r"I:\s+(-?\d+\.\d+) LUFS", r.stderr)
    p = re.findall(r"Peak:\s+(-?\d+\.\d+) dBFS", r.stderr)
    return (float(m[-1]) if m else None, float(p[-1]) if p else None)


def _silencio_largo(video, maximo=6.0):
    r = subprocess.run(["ffmpeg", "-nostats", "-i", video, "-af", f"silencedetect=n=-45dB:d={maximo}", "-f", "null", "-"], capture_output=True, text=True)
    return len(re.findall(r"silence_start", r.stderr))


def evaluar(ident, video):
    spec = estado.leer(ident, "spec.json")
    fallos, nota = [], 100
    info = _ffprobe(video)
    tipos = [s["codec_type"] for s in info.get("streams", [])]
    dur = float((info.get("format") or {}).get("duration") or 0)
    vs = [s for s in info.get("streams", []) if s["codec_type"] == "video"]
    if "audio" not in tipos or not vs:
        fallos.append("falta pista de audio o de vídeo"); nota -= 60
    if vs and (vs[0]["width"] < 1280 or vs[0]["height"] < 720):
        fallos.append("resolución menor de 1280x720"); nota -= 20
    minimo = MIN_DURACION.get(spec.get("tipo", "episodio"), 480)
    if dur < minimo:
        fallos.append(f"dura {dur:.0f}s y el mínimo de «{spec.get('tipo')}» es {minimo}s"); nota -= 25
    lufs, pico = _loudness(video)
    if lufs is None or not (-20 <= lufs <= -12):
        fallos.append(f"volumen fuera de rango ({lufs} LUFS; debe estar entre -20 y -12)"); nota -= 15
    if pico is not None and pico > -0.5:
        fallos.append(f"el audio satura (pico {pico} dBFS)"); nota -= 10
    if _silencio_largo(video):
        fallos.append("hay un silencio de más de 6 s"); nota -= 10
    problemas = youtube.validar({"youtube": spec["youtube"]})
    if problemas:
        fallos += problemas; nota -= 40
    desc = spec["youtube"].get("descripcion", "")
    faltan = [l for ls in spec["partes"].values() for l in ls if l.strip().lower() not in desc.lower()]
    if faltan:
        fallos.append(f"la descripción no lleva la letra completa (faltan {len(faltan)} versos)"); nota -= 10
    partes = spec["youtube"].get("titulo", "").split("|")
    if len(partes) != 3:
        fallos.append("el título debe tener tres piezas separadas por «|»"); nota -= 10
    if not spec.get("letra_revisada"):
        fallos.append("letra sin marcar como revisada (original)"); nota -= 30
    res = {"nota": max(0, nota), "ok": nota >= 90, "duracion": round(dur, 1), "lufs": lufs, "pico": pico, "fallos": fallos, "revisado": estado.iso()}
    estado.escribir(ident, res, "calidad.json")
    return res


if __name__ == "__main__":
    r = evaluar(sys.argv[1], sys.argv[2])
    print(json.dumps(r, ensure_ascii=False, indent=2))
    sys.exit(0 if r["ok"] else 1)
