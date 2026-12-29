#!/usr/bin/env python3
"""Fórmula de Moneybaby (orden del dueño 29/12/2026: mejorar cada capítulo mirando las estadísticas). Sin modelo, solo biblioteca estándar.

Lee analiticas/ultimo.json (lo escribe herramientas/analytics.py), compara los vídeos entre sí y deja equipo/formula.md, que se lee antes de escribir
un episodio o short nuevo. Añade, si responde, lo que calcula el Entrenador de Neogest Lab con las visitas públicas (repo público)."""
import glob
import json
import os
import urllib.request

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENTRENADOR = "https://raw.githubusercontent.com/Deisputnik/neogestlab-redes/main/equipo/formula/moneybaby.md"
MIN_VISTAS = 10   # con menos, el porcentaje visto es pura casualidad


def titulos():
    t = {}
    for f in glob.glob(os.path.join(RAIZ, "publicados", "*.json")):
        d = json.load(open(f, encoding="utf-8"))
        t[os.path.basename(f)[:-5]] = str((d.get("youtube") or {}).get("titulo") or "")[:90]
    return t


def fila(v, t):
    ep = v.get("episodio", "?")
    return (f"- {t.get(ep) or ep + ' (' + v.get('video', '') + ')'}: {v.get('averageViewPercentage', 0):.0f} % del vídeo visto, "
            f"{v.get('averageViewDuration', 0)} s de media, {v.get('views', 0)} visitas")


def redactar(datos, t, extra=""):
    val = sorted((v for v in datos.get("por_video", []) if v.get("views", 0) >= MIN_VISTAS), key=lambda v: -v.get("averageViewPercentage", 0))
    L = ["# Fórmula · Moneybaby", "", f"Lo escribe `herramientas/formula.py`. Datos de YouTube Analytics del {datos.get('generado', '?')}.",
         f"Son datos, no órdenes: mandan la Biblia y `docs/calidad.md`. Solo se comparan vídeos con {MIN_VISTAS} visitas o más: hay {len(val)}.", ""]
    if len(val) < 4:
        L.append("Todavía no hay vídeos suficientes para comparar: no se cambia nada.")
    else:
        n = min(3, len(val) // 2)
        L += ["## Los que más se ven (mira qué hacen al empezar)"] + [fila(v, t) for v in val[:n]]
        L += ["", "## Los que antes se abandonan (no repetir su arranque)"] + [fila(v, t) for v in val[-n:][::-1]]
        if sum(v.get("views", 0) for v in val) < 1000:
            L += ["", "Aviso: hay muy pocas visitas en total; tómalo como pista, no como prueba."]
    if extra:
        L += ["", "## Visitas públicas (Entrenador de Neogest Lab)", extra]
    return "\n".join(L) + "\n"


def del_entrenador():
    try:
        with urllib.request.urlopen(ENTRENADOR, timeout=20) as r:
            return r.read().decode("utf-8").split("\n\n", 1)[1].strip()
    except Exception:
        return ""


def main():
    datos = json.load(open(os.path.join(RAIZ, "analiticas", "ultimo.json"), encoding="utf-8"))
    if not datos.get("ok"):
        print("La última lectura de Analytics falló; se conserva la fórmula anterior.")
        return 0
    os.makedirs(os.path.join(RAIZ, "equipo"), exist_ok=True)
    with open(os.path.join(RAIZ, "equipo", "formula.md"), "w", encoding="utf-8") as f:
        f.write(redactar(datos, titulos(), del_entrenador()))
    print("equipo/formula.md actualizado")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
