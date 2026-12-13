#!/usr/bin/env python3
"""Banco de música de Moneybaby (musica/banco.json): registra cada canción generada para guardarla y rotarla.
Uso: python3 herramientas/banco.py registrar epNN <carpeta_con_secciones.json>
Los mp3 NO van en git: viven en la release «voz» como <id>-musica.mp3. Aquí solo el registro, con la licencia."""
import datetime
import json
import os
import sys

import estado

RUTA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "musica", "banco.json")
LICENCIA = ("Generada con ElevenLabs Music con plan de pago (Starter o superior): licencia comercial, "
            "uso en YouTube monetizado permitido. Pista y letra propias de Moneybaby.")


def cargar():
    if os.path.isfile(RUTA):
        return json.load(open(RUTA, encoding="utf-8"))
    return {"licencia": LICENCIA, "pistas": []}


def registrar(ident, carpeta):
    spec = estado.leer(ident, "spec.json")
    sec = json.load(open(os.path.join(carpeta, "secciones.json"), encoding="utf-8"))
    b = cargar()
    b["pistas"] = [p for p in b["pistas"] if p["episodio"] != ident]
    b["pistas"].append({"episodio": ident, "titulo": spec["titulo_corto"], "tipo": "nana" if spec.get("musica_suave") else "cancion",
                        "archivo": f"{ident}-musica.mp3", "release": "voz", "duracion_s": sec["duracion"], "modelo": sec.get("modelo", ""),
                        "song_id": sec.get("song_id", ""), "reutiliza": spec.get("musica_de", ""), "fecha": datetime.date.today().isoformat()})
    b["pistas"].sort(key=lambda p: p["episodio"])
    os.makedirs(os.path.dirname(RUTA), exist_ok=True)
    with open(RUTA, "w", encoding="utf-8") as f:
        json.dump(b, f, ensure_ascii=False, indent=1)
    print("registrada", ident, "→", len(b["pistas"]), "pistas en el banco")


if __name__ == "__main__":
    if sys.argv[1] == "registrar":
        registrar(sys.argv[2], sys.argv[3])
