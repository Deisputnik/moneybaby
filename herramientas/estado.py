"""Estado de cada episodio (episodios/<id>/estado.json). Fases: voz → render → calidad → cola → publicado | parado."""
import datetime
import json
import os

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FASES = ("voz", "render", "calidad", "cola", "publicado", "parado")


def ahora():
    return datetime.datetime.now(datetime.timezone.utc)


def iso(d=None):
    return (d or ahora()).strftime("%Y-%m-%dT%H:%M:%SZ")


def ruta(ident, nombre):
    return os.path.join(RAIZ, "episodios", ident, nombre)


def leer(ident, nombre="estado.json", defecto=None):
    try:
        with open(ruta(ident, nombre), encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return defecto if defecto is not None else {}


def escribir(ident, datos, nombre="estado.json"):
    with open(ruta(ident, nombre), "w", encoding="utf-8") as f:
        json.dump(datos, f, ensure_ascii=False, indent=2)
        f.write("\n")


def pasar(ident, fase, nota=""):
    e = leer(ident)
    e.update(fase=fase, desde=iso(), nota=nota)
    e.setdefault("intentos", {})
    escribir(ident, e)
    return e


def episodios():
    base = os.path.join(RAIZ, "episodios")
    return sorted(d for d in os.listdir(base) if os.path.isfile(os.path.join(base, d, "spec.json"))) if os.path.isdir(base) else []
