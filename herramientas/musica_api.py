#!/usr/bin/env python3
"""Agente de MÚSICA: compone con ElevenLabs Music la canción del episodio (melodía real + voz cantada).
Uso: python3 herramientas/musica_api.py epNN <carpeta_salida>      (necesita ELEVENLABS_API_KEY)
Escribe <salida>/musica.mp3 y <salida>/secciones.json (inicio, fin y líneas de cada sección, para la letra y la boca).
Licencia: plan de pago de ElevenLabs (Starter o superior) = uso comercial, YouTube monetizado incluido.
Salida 3 = sin créditos suficientes (el flujo cae a la voz hablada de siempre)."""
import json
import os
import subprocess
import sys
import urllib.error
import urllib.request

import estado

RESERVA = 2500          # créditos que no se tocan
SEG_LINEA = 3.6         # segundos de canto por línea de letra
INTRO, FINAL = 4.0, 4.0


def creditos_libres(clave):
    try:
        req = urllib.request.Request("https://api.elevenlabs.io/v1/user/subscription", headers={"xi-api-key": clave})
        with urllib.request.urlopen(req, timeout=30) as r:
            d = json.load(r)
        return int(d["character_limit"]) - int(d["character_count"])
    except Exception as e:  # sin permiso de lectura: se sigue y se avisa
        print("aviso: no se pudo leer el saldo:", str(e)[:120])
        return None


def estilos(spec):
    suave = bool(spec.get("musica_suave"))
    if suave:
        pos = ["lullaby for toddlers", "soft music box and gentle harp", "slow 70 BPM", "warm calm female voice singing a simple soothing melody",
               "Spanish from Spain", "very gentle", "lots of space between phrases"]
    else:
        pos = ["children's sing-along song", "Spanish from Spain", "cheerful and warm", "around 100 BPM", "marimba, ukulele, glockenspiel and soft hand claps",
               "friendly clear female vocal with a simple catchy repeating melody", "easy for 3 to 5 year olds to sing along", "clean words, very clear diction"]
    neg = ["aggressive", "distorted guitar", "dark or scary", "heavy bass", "autotune effect", "rap", "spoken word", "explicit", "sad"]
    return pos, neg


def plan(spec):
    pos, neg = estilos(spec)
    suave = bool(spec.get("musica_suave"))
    secciones = [{"section_name": "Intro", "positive_local_styles": ["instrumental intro", "the main melody played on marimba" if not suave else "music box plays the main melody"],
                  "negative_local_styles": ["vocals"], "duration_ms": int(INTRO * 1000), "lines": []}]
    meta = [{"nombre": "intro", "parte": None, "lineas": []}]
    contador = {}
    for p in spec["orden"]:
        lineas = spec["partes"][p]
        contador[p] = contador.get(p, 0) + 1
        dur = min(110.0, max(6.0, SEG_LINEA * len(lineas) * (1.25 if suave else 1)))
        local = {"estribillo": ["catchy chorus", "everyone sings along", "full and joyful"],
                 "puente": ["short gentle build-up", "bright and playful"]}.get(p, ["verse", "light and bouncy", "clear lead vocal"])
        if suave:
            local = ["slow and sleepy", "soft and soothing"]
        secciones.append({"section_name": f"{p} {contador[p]}", "positive_local_styles": local, "negative_local_styles": [],
                          "duration_ms": int(dur * 1000), "lines": list(lineas)})
        meta.append({"nombre": p, "parte": p, "lineas": list(lineas)})
    secciones.append({"section_name": "Final", "positive_local_styles": ["short instrumental ending", "resolves on the tonic and fades gently"],
                      "negative_local_styles": ["vocals"], "duration_ms": int(FINAL * 1000), "lines": []})
    meta.append({"nombre": "final", "parte": None, "lineas": []})
    return {"positive_global_styles": pos, "negative_global_styles": neg, "sections": secciones}, meta


def llamar(clave, modelo, plan_c):
    cuerpo = json.dumps({"composition_plan": plan_c, "model_id": modelo}).encode()
    req = urllib.request.Request("https://api.elevenlabs.io/v1/music?output_format=mp3_44100_128", cuerpo,
                                 {"xi-api-key": clave, "Content-Type": "application/json", "Accept": "audio/mpeg"})
    with urllib.request.urlopen(req, timeout=600) as r:
        return r.read(), r.headers.get("song-id", "")


def duracion(ruta):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", ruta], capture_output=True, text=True)
    return float(out.stdout.strip())


def generar(ident, salida):
    spec = estado.leer(ident, "spec.json")
    clave = os.environ.get("ELEVENLABS_API_KEY", "")
    if not clave:
        sys.exit("falta ELEVENLABS_API_KEY")
    os.makedirs(salida, exist_ok=True)
    destino = os.path.join(salida, "musica.mp3")
    if os.path.isfile(destino) and os.path.getsize(destino) > 50000 and os.path.isfile(os.path.join(salida, "secciones.json")):
        print("ya existe la canción de", ident)
        return
    libres = creditos_libres(clave)
    print("créditos libres:", libres)
    if libres is not None and libres < RESERVA + 1300:
        print("SIN_CREDITOS")
        sys.exit(3)
    plan_c, meta = plan(spec)
    datos, song_id, ultimo = None, "", ""
    for modelo in ("music_v2_5", "music_v2", "music_v1"):
        try:
            datos, song_id = llamar(clave, modelo, plan_c)
            print("modelo", modelo, "song-id", song_id, len(datos), "bytes")
            break
        except urllib.error.HTTPError as e:
            ultimo = f"{modelo}: HTTP {e.code} {e.read().decode('utf-8', 'replace')[:300]}"
            print("fallo", ultimo)
    if not datos or len(datos) < 50000:
        sys.exit("no se pudo generar la música: " + ultimo)
    with open(destino, "wb") as f:
        f.write(datos)
    real = duracion(destino)
    prev = sum(s["duration_ms"] for s in plan_c["sections"]) / 1000
    k = real / prev if abs(real - prev) / prev > 0.03 else 1.0
    t, secs = 0.0, []
    for s, m in zip(plan_c["sections"], meta):
        d = s["duration_ms"] / 1000 * k
        secs.append({**m, "t0": round(t, 3), "t1": round(t + d, 3)})
        t += d
    with open(os.path.join(salida, "secciones.json"), "w", encoding="utf-8") as f:
        json.dump({"modelo": modelo, "song_id": song_id, "duracion": round(real, 2), "planificada": prev, "secciones": secs}, f, ensure_ascii=False, indent=1)
    print("OK", ident, "real", round(real, 1), "s; planificada", prev, "s")


if __name__ == "__main__":
    generar(sys.argv[1], sys.argv[2])
