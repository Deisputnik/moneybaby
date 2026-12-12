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


def fondo():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(s)
    g = cairo.LinearGradient(0, 0, 0, AGUA_Y)
    g.add_color_stop_rgb(0, 0.28, 0.72, 1.0)
    g.add_color_stop_rgb(1, 0.70, 0.93, 1.0)
    c.set_source(g)
    c.paint()
    # arcoíris grande detrás
    cols = [(1, .25, .3), (1, .6, .15), (1, .9, .2), (.3, .85, .35), (.2, .6, 1), (.65, .35, .95)]
    for k, col in enumerate(cols):
        c.set_source_rgba(*col, .85)
        c.set_line_width(26)
        c.arc(W / 2, AGUA_Y + 150, 560 - k * 26, math.pi, 2 * math.pi)
        c.stroke()
    # nubes
    c.set_source_rgba(1, 1, 1, .95)
    for (x, y, k) in [(150, 120, 1.0), (1000, 90, 1.2), (620, 60, .8)]:
        for dx, dy, r in [(-40, 10, 34), (0, -8, 44), (45, 8, 36), (85, 14, 26)]:
            c.arc(x + dx * k, y + dy * k, r * k, 0, 2 * math.pi)
            c.fill()
    # lunares de colores
    rnd = random.Random(7)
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


def personaje(c, nombre, cx, cy, r, t, boca, fase, parpadeo):
    luz, sombra = PALETA[nombre]
    salto = -abs(math.sin(math.pi * t / 0.6 + fase)) * r * 0.16
    sq = 1 + 0.05 * math.cos(2 * math.pi * t / 0.6 + fase + 1.2)
    c.save()
    c.translate(cx, cy + salto + r)
    c.scale(1 / sq * 1.0 + 0.0, sq)
    c.translate(0, -r)
    # sombra del agua
    # bracitos (burbujas pequeñas)
    for lado in (-1, 1):
        ang = math.sin(2 * math.pi * t / 1.2 + fase + lado) * 0.35
        bx = lado * r * 0.98
        by = r * (0.1 + 0.12 * math.sin(2 * math.pi * t / 1.2 + fase + lado))
        g = cairo.RadialGradient(bx - r * .06, by - r * .06, 1, bx, by, r * 0.22)
        g.add_color_stop_rgba(0, 1, 1, 1, .95)
        g.add_color_stop_rgba(.5, *luz, 0.9)
        g.add_color_stop_rgba(1, *sombra, 0.95)
        c.set_source(g)
        c.arc(bx, by, r * 0.22, 0, 2 * math.pi)
        c.fill()
    # cuerpo translúcido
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
    # motas de Doti
    if nombre == "doti":
        for (dx, dy, col) in [(-.5, .38, (1, .45, .65)), (.52, .32, (.45, .70, 1))]:
            c.set_source_rgba(*col, .95)
            c.arc(dx * r, dy * r, r * .09, 0, 2 * math.pi)
            c.fill()
    # mota de brillo (marca de Pompi) y brillo general
    c.set_source_rgba(1, 1, 1, .9)
    c.save()
    c.translate(-r * .45, -r * .55)
    c.rotate(-0.6)
    c.scale(1, .55)
    c.arc(0, 0, r * (.2 if nombre == "pompi" else .13), 0, 2 * math.pi)
    c.fill()
    c.restore()
    # ojos
    ojo_r = r * (0.25 if nombre != "plum" else 0.23)
    sep = r * 0.38
    ey = -r * 0.12
    for lado in (-1, 1):
        ex = lado * sep
        c.save()
        c.translate(ex, ey)
        c.scale(1, 0.1 if parpadeo else 1)
        c.set_source_rgb(1, 1, 1)
        c.arc(0, 0, ojo_r, 0, 2 * math.pi)
        c.fill()
        c.set_source_rgb(0.10, 0.12, 0.25)
        c.arc(0, ojo_r * .12, ojo_r * .66, 0, 2 * math.pi)
        c.fill()
        c.set_source_rgb(1, 1, 1)
        c.arc(-ojo_r * .22, -ojo_r * .12, ojo_r * .26, 0, 2 * math.pi)
        c.fill()
        c.arc(ojo_r * .2, ojo_r * .3, ojo_r * .11, 0, 2 * math.pi)
        c.fill()
        c.restore()
    # mejillas
    c.set_source_rgba(1, .45, .55, .9)
    for lado in (-1, 1):
        c.save()
        c.translate(lado * r * .62, r * .2)
        c.scale(1.3, .8)
        c.arc(0, 0, r * .1, 0, 2 * math.pi)
        c.fill()
        c.restore()
    # boca
    my = r * 0.34
    if boca > 0.12:
        h = r * (0.08 + 0.26 * min(1, boca))
        c.set_source_rgb(0.45, 0.10, 0.22)
        c.save()
        c.translate(0, my + h * .3)
        c.scale(1.25, h / (r * .17))
        c.arc(0, 0, r * .17, 0, math.pi)
        c.arc_negative(0, 0, r * .17, math.pi, 0) if False else None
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
    c.restore()


def patito(c, x, y, t, fase):
    c.save()
    c.translate(x, y + math.sin(2 * math.pi * t / 2.0 + fase) * 5)
    c.rotate(math.sin(2 * math.pi * t / 2.6 + fase) * 0.06)
    c.set_source_rgb(1, .86, .18)
    c.save(); c.scale(1.25, .85); c.arc(0, 0, 34, 0, 2 * math.pi); c.fill(); c.restore()
    c.arc(30, -30, 22, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(1, .55, .15)
    c.move_to(46, -32); c.line_to(66, -26); c.line_to(46, -22); c.close_path(); c.fill()
    c.set_source_rgb(.1, .12, .25)
    c.arc(36, -36, 3.5, 0, 2 * math.pi); c.fill()
    c.set_source_rgba(1, .7, .1, .9)
    c.save(); c.translate(-6, 0); c.rotate(-.3); c.scale(1, .6); c.arc(0, 0, 18, 0, 2 * math.pi); c.fill(); c.restore()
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
    c.fill()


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
    c.fill()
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
