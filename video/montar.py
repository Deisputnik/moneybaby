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


def plan_cancion(audios, spec):
    """Modo canción: una pista con melodía real (ElevenLabs Music) + secciones.json con sus tiempos.
    Devuelve items (letra por sección), duración, audio mono, señal de «voz» para la boca y la duración del título."""
    import json
    sec = json.load(open(os.path.join(audios, "secciones.json"), encoding="utf-8"))
    x = leer(os.path.join(audios, "musica.wav"))
    dur1 = len(x) / SR
    rep = int(spec.get("repeticiones") or max(1, math.ceil(125 / dur1)))   # la canción se repite hasta pasar de 2 min
    x = np.tile(x, rep)
    items, mascara = [], np.zeros(len(x), dtype=np.float32)
    for r in range(rep):
        for s in sec["secciones"]:
            if not s["lineas"]:
                continue
            a, b = r * dur1 + s["t0"] + 0.45, r * dur1 + s["t1"] - 0.7
            items.append({"nombre": s["nombre"], "voz": (a, b), "lineas": s["lineas"], "t0": a})
            mascara[int(a * SR):int(b * SR)] = 1
    n = int(0.15 * SR)
    mascara = np.convolve(mascara, np.ones(n) / n, mode="same")
    dur = len(x) / SR
    # la boca sigue la energía de la mezcla en la banda de la voz, solo dentro de las secciones cantadas
    ban = x
    env = np.sqrt(np.convolve(ban * ban, np.ones(int(.05 * SR)) / int(.05 * SR), mode="same"))
    ref = np.percentile(env[mascara > .5], 90) if (mascara > .5).any() else 0.1
    voz = (x * mascara * (0.075 / max(ref, 1e-4))).astype(np.float32)
    sal = x.copy()
    f = int(1.0 * SR)
    sal[:f] *= np.linspace(0, 1, f)
    sal[-f:] *= np.linspace(1, 0, f)
    sal = sal / max(np.max(np.abs(sal)), 1e-4) * 0.89
    intro = next((s["t1"] for s in sec["secciones"] if s["lineas"] == [] and s["t0"] == 0), 4.0)
    return items, dur, sal.astype(np.float32), voz, min(max(intro, 3.0), 6.0)


def guardar_wav(x, ruta):
    with wave.open(ruta, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())


DEF_X = {"plum": 320, "pompi": 640, "doti": 960}
BASE_R = {"pompi": 120, "plum": 94, "doti": 108}
BASE_Y = 452


def foco_de(lineas):
    txt = " ".join(lineas).lower()
    pos = {n: txt.find(n) for n in DEF_X if n in txt}
    return min(pos, key=pos.get) if pos else None


def tramos_de(items):
    """Un tramo por sección cantada: cuándo empieza, quién protagoniza y qué objeto toca."""
    res = []
    for k, it in enumerate(sorted(items, key=lambda i: i["voz"][0])):
        res.append({"a": it["voz"][0] - 0.5, "foco": foco_de(it["lineas"]), "k": k, "nombre": it["nombre"]})
    return res


def tramo_en(tramos, t):
    cur = None
    for tr in tramos:
        if t >= tr["a"]:
            cur = tr
    return cur


def dibujar_personajes(c, t, boca, tr, spec, est, var):
    nana = bool(spec.get("musica_suave"))
    foco = tr["foco"] if tr else None
    k = tr["k"] if tr else 0
    if foco:
        otros = [n for n in ("plum", "pompi", "doti") if n != foco]
        meta = {otros[0]: (300, 0.88), foco: (640, 1.22), otros[1]: (985, 0.88)}
    else:
        meta = {n: (DEF_X[n], 1.0) for n in DEF_X}
    for n, (tx, ke) in meta.items():
        e = est[n]
        e["x"] += (tx - e["x"]) * 0.14
        e["r"] += (BASE_R[n] * ke - e["r"]) * 0.14
    for n in sorted(est, key=lambda n: est[n]["r"]):
        e = est[n]
        r = e["r"]
        fase = {"pompi": 0.0, "plum": 1.1, "doti": 2.2}[n]
        if nana:
            gesto = "mecer"
        elif foco is None:
            gesto = "baile"
        elif n == foco:
            gesto = "saludo" if k % 2 == 0 else "senalar"
        else:
            gesto = "aplauso"
        mirada = (0, 0) if (foco is None or n == foco) else ((1 if est[foco]["x"] > e["x"] else -1), -.2)
        animo = 1 if (tr and tr["nombre"] == "puente") else (2 if (foco and n == foco and k % 3 == 0) else 0)
        parp = ((t + fase) % 3.4) < 0.14
        cy = BASE_Y - r * (E.FORMA[n][1] * 0.97 + 0.14)
        E.isla(c, e["x"], BASE_Y + 6, r * 2.5, t, fase)
        E.personaje(c, n, e["x"], cy, r, t, boca * (0.8 if n != "pompi" else 1), fase, parp, gesto, mirada, animo)


def main():
    global PARTES, ORDEN, TITULO
    import json
    spec = json.load(open(sys.argv[1], encoding="utf-8"))
    PARTES, ORDEN, TITULO = spec["partes"], spec["orden"], spec["titulo_corto"]
    audios, salida = sys.argv[2], sys.argv[3]
    prueba = float(sys.argv[sys.argv.index("--prueba") + 1]) if "--prueba" in sys.argv else None
    pasadas = int(spec.get("pasadas", 2))
    if os.path.isfile(os.path.join(audios, "secciones.json")) and os.path.isfile(os.path.join(audios, "musica.wav")):
        items, dur, sal, voz, t_tit = plan_cancion(audios, spec)
        print("modo canción:", round(dur, 1), "s,", len(items), "tramos cantados")
    else:
        items, dur = plan(audios, pasadas)
        sal, voz = mezcla(items, dur, bool(spec.get("musica_suave")))
        t_tit = 2 * BAR
    tmp = os.path.splitext(salida)[0] + "_audio.wav"
    guardar_wav(sal, tmp)
    lineas = [(l, it) for it in items for l in tiempos_linea(it)]
    env = np.sqrt(np.convolve(voz * voz, np.ones(int(.04 * SR)) / int(.04 * SR), mode="same"))
    total = prueba if prueba else dur
    nf = int(total * FPS)

    esc = spec.get("escenario", {})
    var = esc.get("fondo", "noche" if spec.get("musica_suave") else "dia")
    objetos = esc.get("objetos", [])
    fondo = E.fondo(var)
    burb = E.Burbujas()
    tramos = tramos_de(items)
    est = {n: {"x": DEF_X[n], "r": BASE_R[n]} for n in DEF_X}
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
        E.confeti(c, t) if var != "noche" else None
        E.agua_atras(c, t)
        E.cascada(c, t)
        burb.dibujar(c, t)
        E.clima(c, t, var)
        i = min(len(env) - 1, int(t * SR))
        boca = min(1.25, float(env[i]) / 0.09)
        tr = tramo_en(tramos, t)
        dibujar_personajes(c, t, boca, tr, spec, est, var)
        E.agua_delante(c, t)
        E.patito(c, 1095, 498, t, 0.3, esc=1.35, pico=min(1, boca) * .9, giro=-1)
        if objetos and tr is not None:
            pp = min(1, max(0, (t - tr["a"]) / 0.5))
            pop = 1 - (1 - pp) ** 3 * (1 + .6 * (1 - pp))
            E.objeto(c, objetos[tr["k"] % len(objetos)], 185, 497, 52, t, tr["k"] * .7, pop)
        # letra
        activa = None
        for l, it in lineas:
            if l["t0"] - 0.35 <= t <= l["t1"] + 0.6:
                activa = l
        if activa:
            prog = sum(1 if t >= b else (max(0, (t - a) / (b - a)) if t > a else 0) for a, b in activa["marcas"])
            E.lirica(c, activa["palabras"], prog, t - activa["t0"])
        if t < t_tit:
            E.titulo(c, TITULO, t, min(1, t / .6) * (1 if t < t_tit - .8 else max(0, (t_tit - t) / .8)))
        surf.flush()
        p.stdin.write(bytes(surf.get_data()))
    p.stdin.close()
    p.wait()
    print("OK", salida, round(total, 1), "s", nf, "fotogramas")


if __name__ == "__main__":
    main()
