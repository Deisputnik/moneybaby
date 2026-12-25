"""Banner de vídeo del canal: Pompi, Plum, Doti y Cuaki cantando en la bañera. Bucle de 12 s sin salto, sin letras.

Cómo enseña YouTube un banner de vídeo (comprobado el 25/12/2026):
  - ordenador: a todo lo ancho, solo la franja de arriba (un 40-55 %), con el nombre del canal encima en la mitad izquierda;
  - móvil: toda la altura, el centro en 4:3, con la foto de perfil encima, abajo en el centro.
Por eso el agua queda a media altura, las caras arriba y los personajes a la derecha del centro.

Uso: python3 -I video/banner_video.py <salida.mp4> [carpeta de muestras]
"""
import math
import os
import random
import subprocess
import sys

import cairocffi as cairo
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import escena as E

W, H, FPS, T, FUNDIDO = 2560, 1440, 24, 12.0, 1.0
K = W / E.W
E.AGUA_Y = 345                       # el agua, a media altura
BASE_Y = E.AGUA_Y + 24
QUIEN = [("plum", 610, 74, 1.1, "aplauso"), ("pompi", 785, 106, 0.0, "saludo"), ("doti", 1000, 86, 2.2, "baile")]   # nombre, x, radio, fase, gesto


def cielo():
    """Fondo fijo: cielo, arcoíris detrás de los personajes y nubes. La izquierda queda despejada para el nombre del canal."""
    E.configurar("dia")
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    s.set_device_scale(K, K)                             # pintado al tamaño de salida, sin ampliar
    c = cairo.Context(s)
    g = cairo.LinearGradient(0, 0, 0, E.AGUA_Y)
    g.add_color_stop_rgb(0, 0.24, 0.66, 1.0)
    g.add_color_stop_rgb(1, 0.70, 0.93, 1.0)
    c.set_source(g)
    c.paint()
    for k, col in enumerate([(1, .25, .3), (1, .6, .15), (1, .9, .2), (.3, .85, .35), (.2, .6, 1), (.65, .35, .95)]):
        c.set_source_rgba(*col, .85)
        c.set_line_width(20)
        c.arc(830, E.AGUA_Y + 70, 372 - k * 20, math.pi, 2 * math.pi)
        c.stroke()
    c.set_source_rgba(1, 1, 1, .95)
    for (x, y, k) in [(170, 92, 1.0), (1130, 70, 1.05), (520, 50, .7)]:
        for dx, dy, r in [(-40, 10, 34), (0, -8, 44), (45, 8, 36), (85, 14, 26)]:
            c.arc(x + dx * k, y + dy * k, r * k, 0, 2 * math.pi)
            c.fill()
    rnd = random.Random(7)
    for _ in range(14):
        x, y, r = rnd.randint(0, E.W), rnd.randint(20, E.AGUA_Y - 40), rnd.randint(9, 22)
        c.set_source_rgba(*rnd.choice([(1, .35, .6), (1, .85, .2), (.4, 1, .6), (.7, .5, 1), (1, .6, .2)]), .5)
        c.arc(x, y, r, 0, 2 * math.pi)
        c.fill()
    return s


def fotograma(c, fondo, burb, t):
    c.set_source_surface(fondo, 0, 0)
    c.paint()
    E.chispas(c, t)
    E.confeti(c, t)
    E.agua_atras(c, t)
    burb.dibujar(c, t)
    boca = 0.35 + 0.65 * abs(math.sin(2 * math.pi * t / 1.2))          # cantan al compás
    for nombre, x, r, fase, gesto in sorted(QUIEN, key=lambda q: q[2]):
        cy = BASE_Y - r * (E.FORMA[nombre][1] * 0.97 + 0.14)
        E.isla(c, x, BASE_Y + 6, r * 2.5, t, fase)
        mirada = (0, 0) if nombre == "pompi" else ((1 if x < 785 else -1) * 0.6, -.1)
        E.personaje(c, nombre, x, cy, r, t, boca * (0.8 if nombre != "pompi" else 1), fase, ((t + fase) % 3.0) < 0.14, gesto, mirada, 0)
    E.agua_delante(c, t)
    E.patito(c, 905, E.AGUA_Y + 78, t, 0.3, esc=1.25, pico=boca * .9, giro=-1)


def main():
    salida = sys.argv[1]
    fondo = cielo()
    burb = E.Burbujas()
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(s)
    c.scale(K, K)
    n, nf = int(T * FPS), int(FUNDIDO * FPS)

    def pinta(j):
        fotograma(c, fondo, burb, j / FPS)
        s.flush()
        return np.frombuffer(s.get_data(), np.uint8).reshape(H, W, 4).copy()

    enc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                            "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:v", "libx264", "-preset", "veryfast", "-crf", "10", "-pix_fmt", "yuv420p",
                            "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", salida], stdin=subprocess.PIPE)
    import cv2
    for j in range(n):
        f = pinta(j)
        if j < nf:        # el primer segundo se funde con el que seguiría al final: así el agua y el confeti no dan un salto al repetirse
            a = j / nf
            f = cv2.addWeighted(pinta(j + n), 1 - a, f, a, 0)
        enc.stdin.write(f.tobytes())
        if len(sys.argv) > 2 and j in (0, 12, 100, 200):
            cv2.imwrite(os.path.join(sys.argv[2], f"m{j}.jpg"), f[..., :3])
    enc.stdin.close()
    enc.wait()


if __name__ == "__main__":
    main()
