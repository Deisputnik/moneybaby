"""Escena de Moneybaby: bañera con Pompi, Plum y Doti dibujados con cairo. Todo original, formas simples."""
import math
import random
import cairocffi as cairo

W, H = 1280, 720
AGUA_Y = 430
FUENTE = "Fredoka"

PALETA = {
    "pompi": ((0.10, 0.88, 1.00), (0.00, 0.55, 0.85)),   # turquesa
    "plum": ((0.80, 0.50, 1.00), (0.52, 0.18, 0.85)),    # lila
    "doti": ((1.00, 0.92, 0.25), (1.00, 0.62, 0.05)),    # amarillo pastel
}


def _estrella(c, x, y, r, a):
    c.save()
    c.translate(x, y)
    c.rotate(a)
    c.move_to(0, -r)
    for i in range(4):
        c.curve_to(0, -r * .2, r * .2, 0, r, 0) if False else None
    c.restore()


def brillo(c, x, y, r, alfa):
    """Destello de cuatro puntas."""
    c.save()
    c.translate(x, y)
    c.set_source_rgba(1, 1, 1, alfa)
    c.move_to(0, -r)
    c.curve_to(r * .08, -r * .08, r * .08, -r * .08, r, 0)
    c.curve_to(r * .08, r * .08, r * .08, r * .08, 0, r)
    c.curve_to(-r * .08, r * .08, -r * .08, r * .08, -r, 0)
    c.curve_to(-r * .08, -r * .08, -r * .08, -r * .08, 0, -r)
    c.fill()
    c.restore()


def fondo(var="dia"):
    configurar(var)
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(s)
    g = cairo.LinearGradient(0, 0, 0, AGUA_Y)
    cielo = {"noche": ((0.05, 0.07, 0.25), (0.24, 0.22, 0.52)), "lluvia": ((0.46, 0.58, 0.76), (0.76, 0.84, 0.93)),
             "sol": ((0.30, 0.76, 1.0), (0.80, 0.95, 1.0))}.get(var, ((0.28, 0.72, 1.0), (0.70, 0.93, 1.0)))
    g.add_color_stop_rgb(0, *cielo[0])
    g.add_color_stop_rgb(1, *cielo[1])
    c.set_source(g)
    c.paint()
    if var == "noche":
        r0 = random.Random(9)
        for _ in range(60):
            c.set_source_rgba(1, 1, .9, r0.uniform(.4, .95))
            c.arc(r0.uniform(0, W), r0.uniform(10, AGUA_Y - 60), r0.uniform(1.2, 3.2), 0, 2 * math.pi)
            c.fill()
        gl = cairo.RadialGradient(1010, 120, 20, 1010, 120, 190)
        gl.add_color_stop_rgba(0, 1, .97, .75, .55); gl.add_color_stop_rgba(1, 1, .97, .75, 0)
        c.set_source(gl); c.arc(1010, 120, 190, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(1, .96, .72); c.arc(1010, 120, 70, 0, 2 * math.pi); c.fill()
        c.set_source_rgba(.92, .86, .55, .8)
        for dx, dy, rr in [(-22, -18, 12), (20, 14, 16), (-8, 30, 8), (28, -30, 7)]:
            c.arc(1010 + dx, 120 + dy, rr, 0, 2 * math.pi); c.fill()
    else:
        # arcoíris grande detrás
        cols = [(1, .25, .3), (1, .6, .15), (1, .9, .2), (.3, .85, .35), (.2, .6, 1), (.65, .35, .95)]
        for k, col in enumerate(cols):
            c.set_source_rgba(*col, .35 if var == "lluvia" else .85)
            c.set_line_width(26)
            c.arc(W / 2, AGUA_Y + 150, 560 - k * 26, math.pi, 2 * math.pi)
            c.stroke()
    # nubes
    nube = (.74, .78, .88) if var == "lluvia" else ((.55, .55, .8) if var == "noche" else (1, 1, 1))
    c.set_source_rgba(*nube, .95 if var != "noche" else .5)
    for (x, y, k) in [(150, 120, 1.0), (1000, 90, 1.2), (620, 60, .8)]:
        if (var == "sol" and x == 150) or (var == "noche" and x == 1000):
            continue
        for dx, dy, r in [(-40, 10, 34), (0, -8, 44), (45, 8, 36), (85, 14, 26)]:
            c.arc(x + dx * k, y + dy * k, r * k, 0, 2 * math.pi)
            c.fill()
    # lunares de colores
    rnd = random.Random(7)
    if var == "noche":
        rnd = random.Random(8)
    for _ in range(18):
        x, y, r = rnd.randint(0, W), rnd.randint(20, AGUA_Y - 40), rnd.randint(10, 26)
        col = rnd.choice([(1, .35, .6), (1, .85, .2), (.4, 1, .6), (.7, .5, 1), (1, .6, .2)])
        c.set_source_rgba(*col, .55)
        c.arc(x, y, r, 0, 2 * math.pi)
        c.fill()
    # isla de jabón (fondo izquierda)
    for (x, y, r) in [(120, 438, 70), (210, 428, 85), (300, 440, 60), (200, 400, 50), (150, 405, 38)]:
        gg = cairo.RadialGradient(x - r * .3, y - r * .4, r * .1, x, y, r)
        gg.add_color_stop_rgb(0, 1, 1, 1)
        gg.add_color_stop_rgb(1, 0.88, 0.95, 1)
        c.set_source(gg)
        c.arc(x, y, r, 0, 2 * math.pi)
        c.fill()
    # grifo
    c.set_source_rgb(0.78, 0.84, 0.90)
    c.rectangle(1118, 0, 44, 70)
    c.fill()
    c.set_source_rgb(0.62, 0.70, 0.80)
    c.rectangle(1090, 56, 100, 34)
    c.fill()
    c.set_source_rgb(0.90, 0.35, 0.40)
    c.arc(1140, 20, 18, 0, 2 * math.pi)
    c.fill()
    return s


def confeti(c, t):
    """Estrellas y corazones de colores que caen despacio: movimiento que atrae la vista de los peques."""
    r = random.Random(21)
    cols = [(1, .35, .6), (1, .85, .2), (.4, 1, .6), (.7, .5, 1), (1, .6, .2), (.3, .8, 1)]
    for i in range(26):
        x0, v, ph, tam = r.uniform(0, W), r.uniform(40, 90), r.uniform(0, 6.28), r.uniform(9, 17)
        y = (r.uniform(0, 600) + t * v) % 640 - 20
        x = x0 + math.sin(t * 1.3 + ph) * 26
        col = cols[i % len(cols)]
        c.save()
        c.translate(x, y)
        c.rotate(t * (1 + (i % 3)) + ph)
        c.set_source_rgba(*col, .95)
        if i % 2:
            for k in range(5):
                a = k * 2 * math.pi / 5 - math.pi / 2
                (c.move_to if k == 0 else c.line_to)(math.cos(a) * tam, math.sin(a) * tam)
                a2 = a + math.pi / 5
                c.line_to(math.cos(a2) * tam * .45, math.sin(a2) * tam * .45)
            c.close_path()
        else:
            c.arc(0, 0, tam * .6, 0, 2 * math.pi)
        c.fill()
        c.restore()


def texto_contorno(c, txt, x, y, tam, relleno, contorno=(0.05, 0.35, 0.45), grosor=9, ancho_max=None):
    c.select_font_face(FUENTE, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    c.set_font_size(tam)
    ext = c.text_extents(txt)
    c.move_to(x - ext[4] / 2, y)
    c.text_path(txt)
    c.set_line_width(grosor)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.set_source_rgb(*contorno)
    c.stroke_preserve()
    c.set_source_rgb(*relleno)
    c.fill()


OSCURO = 0.0          # 0 = día, 1 = noche (oscurece el agua)
GESTOS = ("baile", "aplauso", "saludo", "senalar", "arriba", "mecer")
FORMA = {"pompi": (1.0, 1.0), "plum": (0.92, 1.1), "doti": (1.1, 0.93)}   # cada uno con su silueta
OSCURO_TINTE = lambda rgb: tuple(v * (1 - .55 * OSCURO) for v in rgb)


def configurar(var):
    global OSCURO
    OSCURO = 1.0 if var == "noche" else 0.0


def _manos(gesto, t, fase):
    """Posición (en radios, desde el centro del cuerpo) de la mano izquierda y la derecha según el gesto."""
    w = 2 * math.pi * t / 0.6
    if gesto == "baile":
        return (-1.2, -0.15 + 0.62 * math.sin(w + fase)), (1.2, -0.15 - 0.62 * math.sin(w + fase))
    if gesto == "aplauso":
        k = 0.5 + 0.5 * math.cos(w + fase)
        return (-(0.14 + 0.5 * k), 0.38), (0.14 + 0.5 * k, 0.38)
    if gesto == "saludo":
        return (-1.05, 0.35), (1.22 + 0.2 * math.sin(2 * math.pi * t * 2.5 + fase), -0.98)
    if gesto == "senalar":
        return (-0.98, 0.42), (1.75, -0.1 + 0.05 * math.sin(w + fase))
    if gesto == "arriba":
        return (-1.02 + 0.1 * math.sin(w + fase), -0.82), (1.02 - 0.1 * math.sin(w + fase), -0.82)
    s = math.sin(2 * math.pi * t / 2.4 + fase)           # mecer (nanas): brazos lentos
    return (-1.08, 0.3 + 0.12 * s), (1.08, 0.3 - 0.12 * s)


def _mano(c, x, y, rr, luz, sombra, lado):
    g = cairo.RadialGradient(x - rr * .3, y - rr * .3, 1, x, y, rr)
    g.add_color_stop_rgba(0, 1, 1, 1, 1)
    g.add_color_stop_rgba(.5, *luz, 1)
    g.add_color_stop_rgba(1, *sombra, 1)
    c.set_source(g)
    c.arc(x, y, rr, 0, 2 * math.pi)
    c.fill()
    c.arc(x + lado * rr * .85, y - rr * .45, rr * .45, 0, 2 * math.pi)   # pulgar
    c.fill()
    c.set_source_rgba(1, 1, 1, .8)
    c.set_line_width(max(2, rr * .12))
    c.arc(x, y, rr - 1, 0, 2 * math.pi)
    c.stroke()


def _gorro_pompi(c, r):
    c.save()
    c.translate(0, -r * .93)
    c.rotate(-0.1)
    c.set_source_rgb(1, .30, .32)                       # gorro de barquito de papel
    c.move_to(-r * .52, 0); c.line_to(-r * .38, -r * .34); c.line_to(r * .38, -r * .34); c.line_to(r * .52, 0)
    c.close_path(); c.fill()
    c.set_source_rgb(1, 1, 1)
    c.move_to(-r * .42, -r * .34); c.line_to(0, -r * .78); c.line_to(r * .42, -r * .34); c.close_path(); c.fill()
    c.set_source_rgb(1, .85, .2)
    c.rectangle(-r * .5, -r * .12, r, r * .1); c.fill()
    c.set_source_rgb(1, .30, .32)
    c.arc(0, -r * .8, r * .07, 0, 2 * math.pi); c.fill()
    c.restore()


def _gafas_plum(c, r, ojo_r, sep, ey):
    c.set_source_rgba(.42, .12, .62, .95)
    c.set_line_width(max(3, r * .05))
    for lado in (-1, 1):
        c.arc(lado * sep, ey, ojo_r * 1.32, 0, 2 * math.pi)
        c.stroke()
    c.move_to(-sep + ojo_r * 1.3, ey); c.curve_to(-sep * .3, ey - r * .08, sep * .3, ey - r * .08, sep - ojo_r * 1.3, ey); c.stroke()
    c.set_source_rgba(1, 1, 1, .25)
    for lado in (-1, 1):
        c.arc(lado * sep, ey, ojo_r * 1.3, 0, 2 * math.pi)
        c.fill()
    # lazo rosa
    c.save()
    c.translate(r * .5, -r * .86)
    c.rotate(.5)
    c.set_source_rgb(1, .45, .72)
    for lado in (-1, 1):
        c.move_to(0, 0); c.line_to(lado * r * .3, -r * .15); c.line_to(lado * r * .3, r * .15); c.close_path(); c.fill()
    c.arc(0, 0, r * .07, 0, 2 * math.pi); c.set_source_rgb(1, .75, .88); c.fill()
    c.restore()


def _boina_doti(c, r):
    c.save()
    c.translate(-r * .1, -r * .92)
    c.rotate(-.22)
    c.set_source_rgb(.95, .25, .55)
    c.save(); c.scale(1, .5); c.arc(0, 0, r * .56, math.pi, 2 * math.pi); c.fill(); c.restore()
    c.save(); c.scale(1, .22); c.arc(0, 0, r * .6, 0, 2 * math.pi); c.fill(); c.restore()
    c.arc(0, -r * .29, r * .07, 0, 2 * math.pi); c.fill()
    c.set_source_rgba(1, 1, 1, .5)
    c.arc(-r * .2, -r * .12, r * .06, 0, 2 * math.pi); c.fill()
    c.restore()


def personaje(c, nombre, cx, cy, r, t, boca, fase, parpadeo, gesto="baile", mirada=(0, 0), animo=0):
    """Pompi, Plum y Doti: silueta propia, accesorio, manos con pulgar, pies, cejas y gestos (pensado para 3-5 años)."""
    luz, sombra = PALETA[nombre]
    fx, fy = FORMA[nombre]
    salto = -abs(math.sin(math.pi * t / 0.6 + fase)) * r * 0.16
    sq = 1 + 0.05 * math.cos(2 * math.pi * t / 0.6 + fase + 1.2)
    c.save()
    c.translate(cx, cy + salto + r * fy)
    c.scale(1 / sq, sq)
    c.translate(0, -r * fy)
    # pies (detrás del cuerpo)
    paso = math.sin(2 * math.pi * t / 0.6 + fase)
    for lado in (-1, 1):
        px, py = lado * r * .36 * fx, r * fy * .97
        c.save()
        c.translate(px, py - max(0, paso * lado) * r * .05)
        c.scale(1.5, 1)
        g = cairo.RadialGradient(-r * .03, -r * .04, 1, 0, 0, r * .17)
        g.add_color_stop_rgba(0, 1, 1, 1, 1)
        g.add_color_stop_rgba(.5, *luz, 1)
        g.add_color_stop_rgba(1, *sombra, 1)
        c.set_source(g)
        c.arc(0, 0, r * .16, 0, 2 * math.pi)
        c.fill()
        c.restore()
    # cuerpo translúcido con su silueta
    c.save()
    c.scale(fx, fy)
    g = cairo.RadialGradient(-r * .3, -r * .35, r * .1, 0, 0, r)
    g.add_color_stop_rgba(0, 1, 1, 1, .95)
    g.add_color_stop_rgba(.25, *luz, 0.96)
    g.add_color_stop_rgba(.85, *sombra, 0.96)
    g.add_color_stop_rgba(1, *sombra, 0.75)
    c.set_source(g)
    c.arc(0, 0, r, 0, 2 * math.pi)
    c.fill()
    c.set_source_rgba(1, 1, 1, .75)
    c.set_line_width(max(3, r * .04))
    c.arc(0, 0, r - 2, 0, 2 * math.pi)
    c.stroke()
    c.restore()
    if nombre == "doti":
        for (dx, dy, col) in [(-.5, .38, (1, .45, .65)), (.52, .32, (.45, .70, 1)), (.1, .62, (.5, .9, .5))]:
            c.set_source_rgba(*col, .95)
            c.arc(dx * r * fx, dy * r * fy, r * .09, 0, 2 * math.pi)
            c.fill()
    c.set_source_rgba(1, 1, 1, .9)
    c.save()
    c.translate(-r * .45 * fx, -r * .55 * fy)
    c.rotate(-0.6)
    c.scale(1, .55)
    c.arc(0, 0, r * (.2 if nombre == "pompi" else .13), 0, 2 * math.pi)
    c.fill()
    c.restore()
    # ojos (la mirada sigue a quien toca)
    ojo_r = r * (0.25 if nombre != "plum" else 0.23) * (1.12 if animo == 1 else 1)
    sep = r * 0.38 * fx
    ey = -r * 0.12 * fy
    for lado in (-1, 1):
        c.save()
        c.translate(lado * sep, ey)
        c.scale(1, 0.1 if parpadeo else 1)
        c.set_source_rgb(1, 1, 1)
        c.arc(0, 0, ojo_r, 0, 2 * math.pi)
        c.fill()
        px, py = mirada[0] * ojo_r * .26, mirada[1] * ojo_r * .2
        c.set_source_rgb(0.10, 0.12, 0.25)
        c.arc(px, ojo_r * .12 + py, ojo_r * .66, 0, 2 * math.pi)
        c.fill()
        c.set_source_rgb(1, 1, 1)
        c.arc(px - ojo_r * .22, py - ojo_r * .12, ojo_r * .26, 0, 2 * math.pi)
        c.fill()
        c.arc(px + ojo_r * .2, py + ojo_r * .3, ojo_r * .11, 0, 2 * math.pi)
        c.fill()
        c.restore()
    # cejas expresivas
    c.set_source_rgba(.22, .10, .30, .95)
    c.set_line_width(max(4, r * .06))
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for lado in (-1, 1):
        sube = r * (0.05 + 0.10 * min(1, boca)) + (r * .14 if animo == 1 else 0) + (r * .12 if (animo == 2 and lado == 1) else 0)
        inclina = (-.05 if (animo == 2 and lado == -1) else 0.0)
        bx, by = lado * sep, ey - ojo_r * 1.38 - sube
        c.move_to(bx - ojo_r * .75, by + ojo_r * .12 + inclina * r)
        c.curve_to(bx - ojo_r * .3, by - ojo_r * .2, bx + ojo_r * .3, by - ojo_r * .2, bx + ojo_r * .75, by + ojo_r * .12 - inclina * r)
        c.stroke()
    # mejillas
    c.set_source_rgba(1, .45, .55, .9)
    for lado in (-1, 1):
        c.save()
        c.translate(lado * r * .62 * fx, r * .2 * fy)
        c.scale(1.3, .8)
        c.arc(0, 0, r * .1, 0, 2 * math.pi)
        c.fill()
        c.restore()
    # boca
    my = r * 0.34 * fy
    if boca > 0.12:
        h = r * (0.08 + 0.26 * min(1, boca))
        c.set_source_rgb(0.45, 0.10, 0.22)
        c.save()
        c.translate(0, my + h * .3)
        c.scale(1.25, h / (r * .17))
        c.arc(0, 0, r * .17, 0, math.pi)
        c.close_path()
        c.fill()
        c.restore()
        c.set_source_rgb(1, .55, .62)
        c.save()
        c.translate(0, my + h * .75)
        c.scale(1, .6)
        c.arc(0, 0, r * .08, 0, 2 * math.pi)
        c.fill()
        c.restore()
    else:
        c.set_source_rgb(0.45, 0.10, 0.22)
        c.set_line_width(max(4, r * .07))
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.arc(0, my - r * .12, r * .24, 0.2 * math.pi, 0.8 * math.pi)
        c.stroke()
    # accesorio propio
    if nombre == "pompi":
        _gorro_pompi(c, r)
    elif nombre == "plum":
        _gafas_plum(c, r, ojo_r, sep, ey)
    else:
        _boina_doti(c, r)
    # brazos con manos (por delante)
    (lx, ly), (rx, ry) = _manos(gesto, t, fase)
    for lado, (hx, hy) in ((-1, (lx, ly)), (1, (rx, ry))):
        sx, sy = lado * r * .86 * fx, r * .18 * fy
        ex, ey2 = hx * r, hy * r
        c.set_source_rgba(*sombra, .97)
        c.set_line_width(r * .2)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.move_to(sx, sy); c.line_to(ex, ey2); c.stroke()
        c.set_source_rgba(*luz, .97)
        c.set_line_width(r * .15)
        c.move_to(sx, sy); c.line_to(ex, ey2); c.stroke()
        _mano(c, ex, ey2, r * .17, luz, sombra, lado)
    c.restore()


def isla(c, x, y, ancho, t, fase=0.0):
    """Islita de jabón sobre la que se apoyan los personajes."""
    y += math.sin(2 * math.pi * t / 2.4 + fase) * 3
    for dx, dy, rr in [(-.36, .0, .26), (-.12, -.06, .3), (.14, -.04, .3), (.38, .0, .25), (0, .05, .34)]:
        gg = cairo.RadialGradient(x + dx * ancho - rr * ancho * .2, y + dy * ancho * .4 - rr * ancho * .15, 2, x + dx * ancho, y + dy * ancho * .4, rr * ancho * .62)
        gg.add_color_stop_rgb(0, 1, 1, 1)
        gg.add_color_stop_rgb(1, .86, .94, 1)
        c.set_source(gg)
        c.save()
        c.translate(x + dx * ancho, y + dy * ancho * .4)
        c.scale(1, .42)
        c.arc(0, 0, rr * ancho * .62, 0, 2 * math.pi)
        c.fill()
        c.restore()
    c.set_source_rgba(1, 1, 1, .9)
    for k in range(5):
        c.arc(x + (k - 2) * ancho * .19, y - ancho * (.06 + .02 * ((k * 7) % 3)), ancho * .028, 0, 2 * math.pi)
        c.fill()


def patito(c, x, y, t, fase, esc=1.0, pico=0.0, giro=1):
    """Cuaki, el patito de goma amigo: solo dice «cuac»; mueve el pico, parpadea y bambolea."""
    c.save()
    c.translate(x, y + math.sin(2 * math.pi * t / 2.0 + fase) * 5)
    c.rotate(math.sin(2 * math.pi * t / 2.6 + fase) * 0.06)
    c.scale(esc * giro, esc)
    c.set_source_rgb(1, .86, .18)
    c.save(); c.scale(1.25, .85); c.arc(0, 0, 34, 0, 2 * math.pi); c.fill(); c.restore()
    c.arc(30, -30, 22, 0, 2 * math.pi); c.fill()
    ap = 4 + 9 * pico
    c.set_source_rgb(1, .55, .15)
    c.move_to(46, -32 - ap * .3); c.line_to(68, -27 - ap * .5); c.line_to(46, -26); c.close_path(); c.fill()
    c.move_to(46, -26); c.line_to(66, -24 + ap * .5); c.line_to(46, -20 + ap * .3); c.close_path(); c.fill()
    blink = ((t + fase) % 3.1) < 0.12
    c.set_source_rgb(.1, .12, .25)
    c.save(); c.translate(36, -37); c.scale(1, .15 if blink else 1); c.arc(0, 0, 4.2, 0, 2 * math.pi); c.fill(); c.restore()
    c.set_source_rgba(1, .45, .5, .8)
    c.arc(28, -26, 4.5, 0, 2 * math.pi); c.fill()
    c.set_source_rgba(1, .7, .1, .95)
    c.save(); c.translate(-6, 0); c.rotate(-.3 + .35 * math.sin(2 * math.pi * t / 0.6 + fase)); c.scale(1, .6); c.arc(0, 0, 18, 0, 2 * math.pi); c.fill(); c.restore()
    c.restore()


def _forma(c, puntos):
    for k, (px, py) in enumerate(puntos):
        (c.move_to if k == 0 else c.line_to)(px, py)
    c.close_path()


def _bola(c, r, c1, c2):
    g = cairo.RadialGradient(-r * .3, -r * .35, r * .08, 0, 0, r)
    g.add_color_stop_rgb(0, 1, 1, 1)
    g.add_color_stop_rgb(.35, *c1)
    g.add_color_stop_rgb(1, *c2)
    c.set_source(g)
    c.arc(0, 0, r, 0, 2 * math.pi)
    c.fill()


def objeto(c, tipo, x, y, r, t, fase=0.0, pop=1.0):
    """Objetos sencillos para aprender (frutas, formas, tiempo, juguetes). Sin texto; rebotan al ritmo."""
    s = pop * (1 + .05 * math.sin(2 * math.pi * t / 0.6 + fase))
    c.save()
    c.translate(x, y - abs(math.sin(math.pi * t / 1.2 + fase)) * r * .18)
    c.scale(s, s)
    c.rotate(math.sin(2 * math.pi * t / 2.0 + fase) * .08)
    if tipo == "manzana":
        _bola(c, r, (1, .35, .35), (.75, .08, .15))
        c.set_source_rgb(.45, .28, .1); c.set_line_width(r * .09); c.move_to(0, -r * .9); c.line_to(r * .08, -r * 1.2); c.stroke()
        c.set_source_rgb(.3, .75, .3); c.save(); c.translate(r * .3, -r * 1.05); c.rotate(-.5); c.scale(1, .5); c.arc(0, 0, r * .3, 0, 2 * math.pi); c.fill(); c.restore()
    elif tipo == "naranja":
        _bola(c, r, (1, .68, .2), (.95, .4, .05))
        c.set_source_rgb(.3, .75, .3); c.save(); c.translate(0, -r * .98); c.scale(1.3, .5); c.arc(0, 0, r * .22, 0, 2 * math.pi); c.fill(); c.restore()
    elif tipo == "pera":
        c.save(); c.translate(0, r * .25); _bola(c, r * .85, (.85, .95, .35), (.5, .75, .15)); c.restore()
        c.save(); c.translate(0, -r * .5); _bola(c, r * .55, (.85, .95, .35), (.55, .78, .18)); c.restore()
        c.set_source_rgb(.45, .28, .1); c.set_line_width(r * .09); c.move_to(0, -r * 1.0); c.line_to(r * .1, -r * 1.3); c.stroke()
    elif tipo == "fresa":
        c.save(); c.translate(0, r * .1)
        g = cairo.RadialGradient(-r * .3, -r * .3, 2, 0, 0, r)
        g.add_color_stop_rgb(0, 1, .55, .55); g.add_color_stop_rgb(1, .85, .1, .2)
        c.set_source(g); _forma(c, [(-r, -r * .5), (r, -r * .5), (r * .15, r), (-r * .15, r)])
        c.fill_preserve(); c.arc(0, -r * .45, r * .95, math.pi, 2 * math.pi); c.fill()
        c.set_source_rgba(1, .95, .6, .9)
        for dx, dy in [(-.4, -.1), (.35, -.15), (0, .25), (-.15, .6), (.2, .45)]:
            c.arc(dx * r, dy * r, r * .06, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(.3, .75, .3); _forma(c, [(-r * .5, -r * .6), (0, -r * .85), (r * .5, -r * .6), (0, -r * .45)]); c.fill()
        c.restore()
    elif tipo == "platano":
        c.set_source_rgb(1, .88, .25); c.set_line_width(r * .55); c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.arc(0, -r * .3, r * 1.0, .25 * math.pi, .85 * math.pi); c.stroke()
        c.set_source_rgba(1, 1, 1, .45); c.set_line_width(r * .12)
        c.arc(0, -r * .38, r * .92, .32 * math.pi, .78 * math.pi); c.stroke()
    elif tipo == "uvas":
        for dx, dy in [(-.45, -.3), (.45, -.3), (0, -.3), (-.22, .2), (.22, .2), (0, .7)]:
            c.save(); c.translate(dx * r, dy * r); _bola(c, r * .4, (.75, .45, 1), (.4, .15, .7)); c.restore()
    elif tipo == "circulo":
        _bola(c, r, (1, .5, .6), (.9, .15, .4))
    elif tipo == "cuadrado":
        g = cairo.LinearGradient(-r, -r, r, r); g.add_color_stop_rgb(0, .55, .85, 1); g.add_color_stop_rgb(1, .15, .5, .95)
        c.set_source(g); c.rectangle(-r * .85, -r * .85, r * 1.7, r * 1.7); c.fill()
        c.set_source_rgba(1, 1, 1, .5); c.rectangle(-r * .7, -r * .7, r * .5, r * .15); c.fill()
    elif tipo == "triangulo":
        g = cairo.LinearGradient(-r, -r, r, r); g.add_color_stop_rgb(0, 1, .9, .4); g.add_color_stop_rgb(1, 1, .6, .1)
        c.set_source(g); _forma(c, [(0, -r), (r * 1.05, r * .8), (-r * 1.05, r * .8)]); c.fill()
        c.set_source_rgba(1, 1, 1, .5); c.arc(-r * .15, r * .05, r * .1, 0, 2 * math.pi); c.fill()
    elif tipo == "estrella":
        c.set_source_rgb(1, .85, .2)
        pts = []
        for k in range(10):
            a = k * math.pi / 5 - math.pi / 2; rr = r if k % 2 == 0 else r * .45
            pts.append((math.cos(a) * rr, math.sin(a) * rr))
        _forma(c, pts); c.fill()
        c.set_source_rgba(1, 1, 1, .55); c.arc(-r * .12, -r * .2, r * .12, 0, 2 * math.pi); c.fill()
    elif tipo == "corazon":
        g = cairo.RadialGradient(-r * .3, -r * .3, 2, 0, 0, r * 1.2); g.add_color_stop_rgb(0, 1, .6, .7); g.add_color_stop_rgb(1, .92, .15, .4)
        c.set_source(g)
        c.move_to(0, r * .9); c.curve_to(-r * 1.5, -r * .1, -r * .6, -r * 1.1, 0, -r * .4)
        c.curve_to(r * .6, -r * 1.1, r * 1.5, -r * .1, 0, r * .9); c.fill()
    elif tipo == "sol":
        c.set_source_rgb(1, .8, .15)
        for k in range(10):
            c.save(); c.rotate(k * math.pi / 5 + t * .3); c.move_to(r * 1.05, -r * .1); c.line_to(r * 1.5, 0); c.line_to(r * 1.05, r * .1); c.close_path(); c.fill(); c.restore()
        _bola(c, r, (1, .95, .5), (1, .72, .1))
    elif tipo == "nube":
        c.set_source_rgb(.93, .96, 1)
        for dx, dy, rr in [(-.6, .1, .5), (0, -.2, .65), (.6, .1, .5), (0, .2, .6)]:
            c.arc(dx * r, dy * r, rr * r, 0, 2 * math.pi); c.fill()
    elif tipo == "gota":
        g = cairo.LinearGradient(0, -r, 0, r); g.add_color_stop_rgb(0, .6, .9, 1); g.add_color_stop_rgb(1, .1, .55, .95)
        c.set_source(g); c.move_to(0, -r * 1.1); c.curve_to(r * .9, -r * .1, r * .9, r * .9, 0, r * .9); c.curve_to(-r * .9, r * .9, -r * .9, -r * .1, 0, -r * 1.1); c.fill()
        c.set_source_rgba(1, 1, 1, .6); c.arc(-r * .3, r * .2, r * .12, 0, 2 * math.pi); c.fill()
    elif tipo == "luna":
        _bola(c, r, (1, .97, .75), (.95, .85, .5))
        c.set_source_rgba(.9, .8, .45, .7)
        for dx, dy, rr in [(-.3, -.25, .16), (.3, .2, .2), (-.1, .5, .1)]:
            c.arc(dx * r, dy * r, rr * r, 0, 2 * math.pi); c.fill()
    elif tipo == "barco":
        c.set_source_rgb(.95, .35, .35); _forma(c, [(-r * 1.1, 0), (r * 1.1, 0), (r * .7, r * .55), (-r * .7, r * .55)]); c.fill()
        c.set_source_rgb(.5, .3, .15); c.rectangle(-r * .05, -r * 1.0, r * .1, r); c.fill()
        c.set_source_rgb(1, 1, 1); _forma(c, [(r * .1, -r * .95), (r * .9, -r * .15), (r * .1, -r * .15)]); c.fill()
    elif tipo == "pez":
        c.set_source_rgb(1, .55, .2); c.save(); c.scale(1.3, .85); c.arc(0, 0, r * .8, 0, 2 * math.pi); c.fill(); c.restore()
        _forma(c, [(r * .9, 0), (r * 1.5, -r * .5), (r * 1.5, r * .5)]); c.fill()
        c.set_source_rgb(1, 1, 1); c.arc(-r * .55, -r * .12, r * .16, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(.1, .12, .25); c.arc(-r * .58, -r * .12, r * .08, 0, 2 * math.pi); c.fill()
    elif tipo == "pelota":
        _bola(c, r, (1, 1, 1), (.85, .9, 1))
        for col, a in (((1, .3, .35), 0), ((.3, .6, 1), 2.1), ((1, .85, .2), 4.2)):
            c.set_source_rgb(*col); c.move_to(0, 0); c.arc(0, 0, r * .98, a, a + 1.0); c.close_path(); c.fill()
    else:  # patito
        c.restore(); patito(c, x, y, t, fase, esc=r / 40); return
    c.restore()


def clima(c, t, var):
    """Capa viva según el escenario: lluvia, sol que gira o estrellas."""
    if var == "lluvia":
        rnd = random.Random(3)
        c.set_source_rgba(.75, .9, 1, .8)
        c.set_line_width(3)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        for _ in range(70):
            x0 = rnd.uniform(-60, W)
            v = rnd.uniform(380, 560)
            y = (rnd.uniform(0, 600) + t * v) % 640 - 40
            c.move_to(x0 + y * .12, y); c.line_to(x0 + y * .12 + 5, y + 28); c.stroke()
    elif var == "sol":
        c.save()
        c.translate(190, 110)
        c.set_source_rgba(1, .85, .2, .95)
        for k in range(12):
            c.save(); c.rotate(k * math.pi / 6 + t * .35); c.move_to(86, -13); c.line_to(128, 0); c.line_to(86, 13); c.close_path(); c.fill(); c.restore()
        c.translate(0, 0)
        g = cairo.RadialGradient(-18, -18, 4, 0, 0, 78); g.add_color_stop_rgb(0, 1, 1, .7); g.add_color_stop_rgb(1, 1, .72, .1)
        c.set_source(g); c.arc(0, 0, 78, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(.35, .15, .1); c.arc(-26, -8, 7, 0, 2 * math.pi); c.fill(); c.arc(26, -8, 7, 0, 2 * math.pi); c.fill()
        c.set_line_width(6); c.set_line_cap(cairo.LINE_CAP_ROUND); c.arc(0, 8, 30, .2 * math.pi, .8 * math.pi); c.stroke()
        c.restore()


class Burbujas:
    def __init__(self, n=46, semilla=11):
        r = random.Random(semilla)
        self.p = [(r.uniform(0, W), r.uniform(0, 1), r.uniform(12, 42), r.uniform(18, 46), r.uniform(0, 6.28)) for _ in range(n)]

    def dibujar(self, c, t):
        for (x0, f0, rad, vel, ph) in self.p:
            y = (AGUA_Y + 200) - ((f0 * 900 + t * vel) % 900)
            x = x0 + math.sin(t * .8 + ph) * 22
            if y < -rad or y > H + rad:
                continue
            g = cairo.RadialGradient(x - rad * .3, y - rad * .35, rad * .05, x, y, rad)
            g.add_color_stop_rgba(0, 1, 1, 1, .85)
            g.add_color_stop_rgba(.6, .8, .95, 1, .18)
            g.add_color_stop_rgba(1, .7, .9, 1, .45)
            c.set_source(g)
            c.arc(x, y, rad, 0, 2 * math.pi)
            c.fill()
            c.set_source_rgba(1, 1, 1, .7)
            c.set_line_width(2)
            c.arc(x, y, rad, 0, 2 * math.pi)
            c.stroke()


def agua_atras(c, t):
    g = cairo.LinearGradient(0, AGUA_Y - 10, 0, H)
    g.add_color_stop_rgb(0, .25, .85, 1.0)
    g.add_color_stop_rgb(1, .05, .50, .90)
    c.set_source(g)
    c.move_to(0, H)
    for x in range(0, W + 1, 16):
        c.line_to(x, AGUA_Y + math.sin(x / 70 + t * 1.8) * 6)
    c.line_to(W, H)
    c.close_path()
    c.fill_preserve()
    if OSCURO:
        c.set_source_rgba(.02, .04, .22, .5 * OSCURO)
        c.fill()
    else:
        c.new_path()


def agua_delante(c, t):
    g = cairo.LinearGradient(0, AGUA_Y + 40, 0, H)
    g.add_color_stop_rgba(0, .55, .92, .98, .42)
    g.add_color_stop_rgba(1, .12, .60, .78, .70)
    c.set_source(g)
    c.move_to(0, H)
    for x in range(0, W + 1, 16):
        c.line_to(x, AGUA_Y + 34 + math.sin(x / 55 - t * 2.1) * 7)
    c.line_to(W, H)
    c.close_path()
    c.fill_preserve()
    if OSCURO:
        c.set_source_rgba(.02, .04, .22, .4 * OSCURO)
        c.fill()
    else:
        c.new_path()
    c.set_source_rgba(1, 1, 1, .55)
    c.set_line_width(3)
    for x in range(0, W + 1, 16):
        y = AGUA_Y + 34 + math.sin(x / 55 - t * 2.1) * 7
        c.line_to(x, y) if x else c.move_to(x, y)
    c.stroke()


def cascada(c, t):
    c.set_source_rgba(.55, .90, 1, .85)
    c.rectangle(1130, 90, 22, AGUA_Y - 90)
    c.fill()
    c.set_source_rgba(1, 1, 1, .7)
    c.set_line_width(3)
    for i in range(7):
        x = 1134 + i * 3
        off = (t * 260 + i * 63) % 120
        for y in range(90, AGUA_Y, 120):
            c.move_to(x, y + off - 120 if y + off - 120 > 90 else 90)
            c.line_to(x, min(AGUA_Y, y + off - 70) if y + off - 70 > 90 else 90)
    c.stroke()
    # espuma de caída
    for k in range(5):
        a = (t * 2 + k * .7) % 3.5
        c.set_source_rgba(1, 1, 1, max(0, .7 - a * .2))
        c.arc(1141 + math.sin(k * 2 + t) * 30, AGUA_Y - a * 20, 10 + k * 2, 0, 2 * math.pi)
        c.fill()


def chispas(c, t):
    r = random.Random(5)
    for i in range(18):
        x, y = r.uniform(40, W - 40), r.uniform(30, AGUA_Y + 40)
        fase = r.uniform(0, 6.28)
        v = max(0, math.sin(t * 2.4 + fase))
        if v > .05:
            brillo(c, x, y, 10 + 14 * v, v * .95)


def lirica(c, linea, progreso, t_local):
    """linea: lista de palabras; progreso: nº de palabras cantadas (float)."""
    # banner
    c.set_source_rgba(1, 1, 1, .88)
    x0, y0, w, h = 60, 560, W - 120, 130
    rr = 38
    c.new_sub_path()
    c.arc(x0 + w - rr, y0 + rr, rr, -math.pi / 2, 0)
    c.arc(x0 + w - rr, y0 + h - rr, rr, 0, math.pi / 2)
    c.arc(x0 + rr, y0 + h - rr, rr, math.pi / 2, math.pi)
    c.arc(x0 + rr, y0 + rr, rr, math.pi, 1.5 * math.pi)
    c.close_path()
    c.fill()
    c.select_font_face(FUENTE, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    texto = " ".join(linea)
    tam = 70
    c.set_font_size(tam)
    while c.text_extents(texto)[4] > w - 80 and tam > 30:
        tam -= 2
        c.set_font_size(tam)
    total = c.text_extents(texto)[4]
    x = W / 2 - total / 2
    y = y0 + h / 2 + tam * .33
    esp = c.text_extents(" ")[4]
    for i, pal in enumerate(linea):
        ext = c.text_extents(pal)[4]
        cantada = progreso >= i + 1
        activa = i <= progreso < i + 1
        dy = -math.sin(min(1, progreso - i) * math.pi) * 8 if activa else 0
        c.move_to(x, y + dy)
        c.text_path(pal)
        c.set_line_width(7)
        c.set_line_join(cairo.LINE_JOIN_ROUND)
        c.set_source_rgb(1, 1, 1)
        c.stroke_preserve()
        if cantada or activa:
            c.set_source_rgb(*[(1, .3, .45), (1, .55, .1), (.55, .35, .95), (.1, .7, .4), (.15, .55, 1)][i % 5])
        else:
            c.set_source_rgb(.15, .55, .70)
        c.fill()
        x += ext + esp


def titulo(c, texto, t, alfa=1.0):
    c.push_group()
    texto_contorno(c, "Moneybaby", W / 2, 122, 112, (1, .93, .4), (.05, .45, .55), 14)
    texto_contorno(c, texto, W / 2, 190, 48, (1, 1, 1), (.35, .30, .75), 10)
    c.pop_group_to_source()
    c.paint_with_alpha(alfa)
