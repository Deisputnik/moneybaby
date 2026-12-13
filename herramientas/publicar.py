#!/usr/bin/env python3
"""Publicador de la cola de Moneybaby.

Lee cola/*.json (un episodio por archivo). Sube a YouTube los que ya tocan (programado_utc <= ahora)
y cuyo vídeo está en render/ (el workflow lo descarga de la release «cola»). Al subir, mueve el JSON
a publicados/ con el resultado y apunta el vídeo en render/publicados.txt para que el workflow lo borre de la release.

Formato de cola/epNN.json:
  {"id": "ep01", "video": "ep01.mp4", "programado_utc": "2026-12-20T17:00:00Z",
   "youtube": {"titulo": "...", "descripcion": "...", "etiquetas": ["..."], "privacidad": "private"}}

Uso:
  python3 herramientas/publicar.py            # sube lo que toque (máx. 2 por ejecución)
  python3 herramientas/publicar.py --seco     # simula: valida y dice qué subiría, sin subir ni mover nada
Sin credenciales de YouTube no toca la cola.
"""
import argparse
import datetime
import glob
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import youtube  # noqa: E402

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAX_POR_EJECUCION = 2
MAX_REINTENTOS = 3


def _ahora():
    return datetime.datetime.now(datetime.timezone.utc)


def _fecha(texto):
    return datetime.datetime.fromisoformat(texto.replace("Z", "+00:00"))


def toca(item, ahora):
    if item.get("estado", "pendiente") != "pendiente":
        return False
    if item.get("reintentos", 0) >= MAX_REINTENTOS:
        return False
    return _fecha(item["programado_utc"]) <= ahora


def cargar_cola(raiz):
    cola = []
    for ruta in sorted(glob.glob(os.path.join(raiz, "cola", "*.json"))):
        with open(ruta, encoding="utf-8") as f:
            cola.append((ruta, json.load(f)))
    return cola


def _guardar(ruta, datos):
    with open(ruta, "w", encoding="utf-8") as f:
        json.dump(datos, f, ensure_ascii=False, indent=2)
        f.write("\n")


def procesar(raiz=RAIZ, ahora=None, maximo=MAX_POR_EJECUCION, seco=False, subir=None):
    """Devuelve un informe: {"publicados": [...], "errores": [...], "omitidos": [...]}."""
    ahora = ahora or _ahora()
    subir = subir or youtube.subir
    informe = {"publicados": [], "errores": [], "omitidos": []}
    render = os.path.join(raiz, "render")
    for ruta, item in cargar_cola(raiz):
        if len(informe["publicados"]) >= maximo:
            break
        ident = item.get("id") or os.path.splitext(os.path.basename(ruta))[0]
        if not toca(item, ahora):
            informe["omitidos"].append({"id": ident, "motivo": "no toca todavía o ya procesado"})
            continue
        problemas = youtube.validar(item)
        if problemas:
            informe["errores"].append({"id": ident, "error": "; ".join(problemas)})
            continue
        video = os.path.join(render, item.get("video", ""))
        if not os.path.isfile(video):
            informe["omitidos"].append({"id": ident, "motivo": f"falta el vídeo {item.get('video')} en la release cola"})
            continue
        if seco:
            informe["publicados"].append({"id": ident, "simulado": True, "titulo": item["youtube"]["titulo"]})
            continue
        try:
            resultado = subir(video, item)
        except Exception as e:  # noqa: BLE001
            if "uploadLimitExceeded" in str(e) or "quotaExceeded" in str(e):
                # Límite diario de subidas del canal: no es un fallo del vídeo. No gasta reintentos,
                # se aplaza 6 h y se deja de intentar el resto en esta pasada.
                item["programado_utc"] = (ahora + datetime.timedelta(hours=6)).strftime("%Y-%m-%dT%H:%M:%SZ")
                item["ultimo_error"] = "límite diario de subidas o de cuota de YouTube; aplazado 6 h"
                _guardar(ruta, item)
                informe["omitidos"].append({"id": ident, "motivo": item["ultimo_error"]})
                break
            item["reintentos"] = item.get("reintentos", 0) + 1
            item["ultimo_error"] = str(e)[:300]
            _guardar(ruta, item)
            informe["errores"].append({"id": ident, "error": str(e)[:300]})
            continue
        mini = os.path.join(raiz, "episodios", ident, "miniatura.png")
        if resultado.get("video_id") and os.path.isfile(mini):
            try:
                youtube.poner_miniatura(resultado["video_id"], mini)
            except Exception as e:  # noqa: BLE001 - la miniatura no debe tumbar la publicación
                item["aviso_miniatura"] = str(e)[:200]
        item["estado"] = "subido_no_listado" if item["youtube"].get("privacidad") == "public" else "publicado"
        item["objetivo"] = item["youtube"].get("privacidad", "private")
        item["resultado"] = resultado
        item["publicado_utc"] = ahora.strftime("%Y-%m-%dT%H:%M:%SZ")
        destino = os.path.join(raiz, "publicados", os.path.basename(ruta))
        os.makedirs(os.path.dirname(destino), exist_ok=True)
        _guardar(destino, item)
        os.remove(ruta)
        with open(os.path.join(render, "publicados.txt"), "a", encoding="utf-8") as f:
            f.write(item["video"] + "\n")
        informe["publicados"].append({"id": ident, "enlace": resultado.get("enlace"), "titulo": item["youtube"]["titulo"]})
    return informe


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seco", action="store_true", help="simula sin subir ni mover nada")
    args = ap.parse_args()
    if not args.seco and not youtube.credenciales_listas():
        print("Sin credenciales de YouTube: no se toca la cola.")
        return 0
    informe = procesar(seco=args.seco)
    print(json.dumps(informe, ensure_ascii=False, indent=2))
    return 1 if informe["errores"] else 0


if __name__ == "__main__":
    sys.exit(main())
