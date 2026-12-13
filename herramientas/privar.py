#!/usr/bin/env python3
"""Pone en privado episodios ya publicados (cada uno 50 unidades de cuota). Uso: python3 herramientas/privar.py ep01,ep02
Anota «privado» en publicados/<id>.json para que nada lo vuelva a publicar."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import estado  # noqa: E402
import youtube  # noqa: E402


def main():
    ids = [i.strip() for i in (sys.argv[1] if len(sys.argv) > 1 else "").split(",") if i.strip()]
    fallos = 0
    for ident in ids:
        ruta = os.path.join(estado.RAIZ, "publicados", f"{ident}.json")
        if not os.path.isfile(ruta):
            print(ident, "no está en publicados/")
            continue
        item = json.load(open(ruta, encoding="utf-8"))
        if item.get("estado") == "privado":
            print(ident, "ya estaba privado")
            continue
        try:
            youtube.poner_privado(item["resultado"]["video_id"])
        except Exception as e:  # noqa: BLE001
            print(ident, "ERROR:", str(e)[:200])
            fallos += 1
            continue
        item.update(estado="privado", objetivo="private", privado_utc=estado.iso())
        with open(ruta, "w", encoding="utf-8") as f:
            json.dump(item, f, ensure_ascii=False, indent=2)
            f.write("\n")
        print(ident, "→ privado")
    return 1 if fallos else 0


if __name__ == "__main__":
    sys.exit(main())
