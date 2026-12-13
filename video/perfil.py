"""Imágenes del canal Moneybaby: avatar, banner y miniatura. Mismo estilo que los vídeos (cairo, formas propias).
Uso: python3 -I video/perfil.py <carpeta_salida> [titulo_miniatura]"""
import math
import os
import sys

import cairocffi as cairo

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import escena as E


def con_fondo(w, h, var="dia"):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
    c = cairo.Context(s)
    c.scale(w / E.W, h / E.H)
    c.set_source_surface(E.fondo(var), 0, 0)
    c.paint()
    return s, c


def agua(c):
    E.agua_atras(c, 0.4)
    E.agua_delante(c, 0.4)


def avatar(ruta):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, 800, 800)
    c = cairo.Context(s)
    g = cairo.RadialGradient(400, 300, 40, 400, 400, 560)
    g.add_color_stop_rgb(0, 1.0, 0.95, 0.5)
    g.add_color_stop_rgb(.45, 0.25, 0.85, 1.0)
    g.add_color_stop_rgb(1, 0.55, 0.30, 0.95)
    c.set_source(g)
    c.paint()
    E.confeti(c, 3.0)
    c.save()
    c.translate(400, 430)
    c.scale(2.35, 2.35)
    E.personaje(c, "pompi", 0, 0, 125, 0.45, 0.8, 0.0, False)
    c.restore()
    s.write_to_png(ruta)


def banner(ruta):
    s, c = con_fondo(2560, 1440)
    c.save()
    c.scale(2560 / E.W, 1440 / E.H)
    c.restore()
    c.identity_matrix()
    # nubes extra y confeti a gran tamaño
    c.save()
    c.scale(2, 2)
    E.confeti(c, 5.0)
    c.restore()
    c.save()
    c.scale(2, 2)
    agua(c)
    c.restore()
    # personajes dentro de la zona segura (1546x423 centrada)
    for nombre, x, y, r, f in [("pompi", 640, 770, 150, 0.0), ("doti", 1690, 780, 115, 2.2), ("plum", 1880, 810, 85, 1.1)]:
        E.personaje(c, nombre, x, y, r, 0.45, 0.7, f, False)
    E.texto_contorno(c, "Moneybaby", 1180, 760, 130, (1, .93, .3), (.05, .35, .65), 24)
    E.texto_contorno(c, "Canciones para cantar y bailar", 1180, 850, 46, (1, 1, 1), (.4, .25, .8), 14)
    s.write_to_png(ruta)


def miniatura(ruta, titulo, var="dia", objeto=None):
    s, c = con_fondo(1280, 720, var)
    if var != "noche":
        E.confeti(c, 4.0)
    E.agua_atras(c, 0.4)
    E.clima(c, 0.5, var)
    for nombre, x, y, r, f, g in [("plum", 245, 478, 104, 1.1, "arriba"), ("pompi", 640, 478, 160, 0.0, "arriba"), ("doti", 1040, 478, 120, 2.2, "arriba")]:
        E.isla(c, x, y + r * 1.02, r * 2.4, 0.5, f)
        E.personaje(c, nombre, x, y, r, 0.45, 1.0, f, False, g, (0, 0), 0)
    if objeto:
        E.objeto(c, objeto, 1180, 600, 58, 0.5, 0.3)
    E.patito(c, 75, 640, 0.5, 0.2, esc=1.2)
    E.texto_contorno(c, titulo, 640, 150, 118, (1, .93, .25), (.08, .3, .6), 20)
    s.write_to_png(ruta)


if __name__ == "__main__":
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    avatar(os.path.join(out, "avatar.png"))
    banner(os.path.join(out, "banner.png"))
    miniatura(os.path.join(out, "miniatura_ep01.png"), sys.argv[2] if len(sys.argv) > 2 else "¡A bañarse!")
    print("ok")
