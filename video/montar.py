"""Monta un vídeo de canción de Moneybaby: voz (ElevenLabs, Candela) + música propia + escena animada.
Uso: python3 -I video/montar.py <spec.json> <audios_dir> <salida.mp4> [--prueba SEGUNDOS]
El spec (episodios/<id>/spec.json) trae las partes de la letra, su orden, el título y las pasadas.
"""
import math
import os
import subprocess
import sys
import wave

import numpy as np
import cairocffi as cairo

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import escena as E
import musica as M

FPS = 24
SR = M.SR
BAR = 4 * M.BEAT

PARTES = {}
ORDEN = []
TITULO = ""


def leer(ruta):
    with wave.open(ruta) as w:
        x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
    return x


def voz_activa(x, umbral=0.02, ventana=0.02):
    n = int(ventana * SR)
    env = np.sqrt(np.convolve(x * x, np.ones(n) / n, mode="same"))
    idx = np.where(env > umbral)[0]
    return (idx[0] / SR, idx[-1] / SR) if len(idx) else (0, len(x) / SR)


def plan(audios, pasadas):
    """Coloca cada parte en un compás. Devuelve lista de dicts y duración total."""
    t = 2 * BAR  # intro de dos compases
    items = []
    for p in range(pasadas):
        for nombre in ORDEN:
            x = leer(os.path.join(audios, nombre + ".wav"))
            ini, fin = voz_activa(x)
            dur = len(x) / SR
            items.append({"nombre": nombre, "t0": t, "x": x, "voz": (t + ini, t + fin), "lineas": PARTES[nombre]})
            t = math.ceil((t + dur + 0.4) / BAR) * BAR
        t += BAR  # respiro instrumental
    return items, t + 2 * BAR


def tiempos_linea(item):
    """Reparte el tramo cantado entre las líneas y palabras según nº de letras."""
    a, b = item["voz"]
    pesos = [sum(len(w) + 1 for w in l.split()) for l in item["lineas"]]
    tot = sum(pesos)
    res, t = [], a
    for l, p in zip(item["lineas"], pesos):
        d = (b - a) * p / tot
        pal = l.split()
        pw = [len(w) + 1 for w in pal]
        s = sum(pw)
        marcas, tt = [], t
        for w, q in zip(pal, pw):
            marcas.append((tt, tt + d * q / s))
            tt += d * q / s
        res.append({"palabras": pal, "marcas": marcas, "t0": t, "t1": t + d})
        t += d
    return res


def mezcla(items, dur, suave=False):
    n = int(dur * SR)
    voz = np.zeros(n, dtype=np.float32)
    for it in items:
        i = int(it["t0"] * SR)
        seg = it["x"][: n - i]
        voz[i:i + len(seg)] += seg
    musica = M.pista(dur, 0, suave=suave)[:n]
    # la música baja bajo la voz (ducking suave)
    env = np.sqrt(np.convolve(voz * voz, np.ones(int(.25 * SR)) / int(.25 * SR), mode="same"))
    duck = 1 - 0.55 * np.clip(env / 0.08, 0, 1)
    sal = 0.9 * voz + 0.42 * musica * duck
    # fundidos
    f = int(1.2 * SR)
    sal[:f] *= np.linspace(0, 1, f)
    sal[-f:] *= np.linspace(1, 0, f)
    pico = np.max(np.abs(sal))
    sal = sal / pico * 0.89
    return sal.astype(np.float32), voz


def guardar_wav(x, ruta):
    with wave.open(ruta, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())


def main():
    global PARTES, ORDEN, TITULO
    import json
    spec = json.load(open(sys.argv[1], encoding="utf-8"))
    PARTES, ORDEN, TITULO = spec["partes"], spec["orden"], spec["titulo_corto"]
    audios, salida = sys.argv[2], sys.argv[3]
    prueba = float(sys.argv[sys.argv.index("--prueba") + 1]) if "--prueba" in sys.argv else None
    pasadas = int(spec.get("pasadas", 2))
    items, dur = plan(audios, pasadas)
    sal, voz = mezcla(items, dur, bool(spec.get("musica_suave")))
    tmp = os.path.splitext(salida)[0] + "_audio.wav"
    guardar_wav(sal, tmp)
    lineas = [(l, it) for it in items for l in tiempos_linea(it)]
    env = np.sqrt(np.convolve(voz * voz, np.ones(int(.04 * SR)) / int(.04 * SR), mode="same"))
    total = prueba if prueba else dur
    nf = int(total * FPS)

    fondo = E.fondo()
    burb = E.Burbujas()
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{E.W}x{E.H}", "-r", str(FPS),
           "-i", "-", "-i", tmp, "-t", str(total), "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", salida]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, E.W, E.H)
    c = cairo.Context(surf)
    for f in range(nf):
        t = f / FPS
        c.set_source_surface(fondo, 0, 0)
        c.paint()
        E.chispas(c, t)
        E.confeti(c, t)
        E.agua_atras(c, t)
        E.cascada(c, t)
        burb.dibujar(c, t)
        i = min(len(env) - 1, int(t * SR))
        boca = float(env[i]) / 0.09
        for nombre, x, y, r, fase in [("plum", 330, 385, 96, 1.1), ("pompi", 640, 372, 132, 0.0), ("doti", 950, 380, 112, 2.2)]:
            parp = ((t + fase) % 3.4) < 0.14
            E.personaje(c, nombre, x, y, r, t, boca * (0.8 if nombre != "pompi" else 1), fase, parp)
        E.patito(c, 1080, 452, t, 0.3)
        E.patito(c, 180, 462, t, 2.0)
        E.agua_delante(c, t)
        # letra
        activa = None
        for l, it in lineas:
            if l["t0"] - 0.35 <= t <= l["t1"] + 0.6:
                activa = l
        if activa:
            prog = sum(1 if t >= b else (max(0, (t - a) / (b - a)) if t > a else 0) for a, b in activa["marcas"])
            E.lirica(c, activa["palabras"], prog, t - activa["t0"])
        if t < 2 * BAR:
            E.titulo(c, TITULO, t, min(1, t / .6) * (1 if t < 2 * BAR - .8 else max(0, (2 * BAR - t) / .8)))
        surf.flush()
        p.stdin.write(bytes(surf.get_data()))
    p.stdin.close()
    p.wait()
    print("OK", salida, round(total, 1), "s", nf, "fotogramas")


if __name__ == "__main__":
    main()
