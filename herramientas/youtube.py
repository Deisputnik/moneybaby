#!/usr/bin/env python3
"""Subida de episodios a YouTube (canal Moneybaby, @moneybabykids).

Solo biblioteca estándar. Credenciales SOLO por variables de entorno (secretos de GitHub Actions),
nunca en el repo:
  YOUTUBE_CLIENT_ID, YOUTUBE_CLIENT_SECRET, YOUTUBE_REFRESH_TOKEN

Uso:
  python3 herramientas/youtube.py comprobar                    # dice a qué canal da acceso el token (no sube nada)
  python3 herramientas/youtube.py subir video.mp4 cola/ep01.json
  python3 herramientas/youtube.py miniatura VIDEO_ID imagen.png

Todo vídeo se declara «hecho para niños» y con contenido sintético (voz o imagen generadas por IA).
Cuota de la API: cada subida gasta 1.600 de 10.000 unidades diarias (unas 6 subidas al día).
"""
import json
import mimetypes
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

TOKEN_URL = "https://oauth2.googleapis.com/token"
UPLOAD_URL = "https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status"
THUMB_URL = "https://www.googleapis.com/upload/youtube/v3/thumbnails/set?videoId="
API = "https://www.googleapis.com/youtube/v3"
CATEGORIA_MUSICA = "10"
PRIVACIDADES = ("private", "unlisted", "public")
# El canal es independiente: ningún metadato puede nombrar a otras marcas.
PROHIBIDAS = ("neogest",)


def credenciales_listas():
    return all(os.environ.get(k) for k in ("YOUTUBE_CLIENT_ID", "YOUTUBE_CLIENT_SECRET", "YOUTUBE_REFRESH_TOKEN"))


def _peticion(url, datos=None, cabeceras=None, metodo=None, timeout=120):
    req = urllib.request.Request(url, data=datos, headers=cabeceras or {}, method=metodo)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, dict(r.headers), r.read()
    except urllib.error.HTTPError as e:
        cuerpo = e.read().decode("utf-8", "replace")
        raise RuntimeError(f"YouTube HTTP {e.code}: {cuerpo[:400]}") from None


def token_acceso():
    datos = urllib.parse.urlencode({
        "client_id": os.environ["YOUTUBE_CLIENT_ID"],
        "client_secret": os.environ["YOUTUBE_CLIENT_SECRET"],
        "refresh_token": os.environ["YOUTUBE_REFRESH_TOKEN"],
        "grant_type": "refresh_token",
    }).encode()
    _, _, cuerpo = _peticion(TOKEN_URL, datos, {"Content-Type": "application/x-www-form-urlencoded"})
    return json.loads(cuerpo)["access_token"]


def comprobar():
    tok = token_acceso()
    _, _, cuerpo = _peticion(f"{API}/channels?part=snippet,statistics&mine=true",
                             cabeceras={"Authorization": f"Bearer {tok}"})
    items = json.loads(cuerpo).get("items", [])
    if not items:
        raise RuntimeError("El token no da acceso a ningún canal")
    c = items[0]
    return {"canal_id": c["id"], "titulo": c["snippet"]["title"],
            "handle": c["snippet"].get("customUrl", ""), "suscriptores": c.get("statistics", {}).get("subscriberCount")}


def _limpiar(texto, maximo):
    texto = re.sub(r"[<>]", "", texto or "").strip()
    return texto[:maximo]


def validar(post):
    """Devuelve la lista de problemas del bloque `youtube` de un episodio (vacía si está bien)."""
    yt = post.get("youtube") or {}
    problemas = []
    titulo = yt.get("titulo", "")
    desc = yt.get("descripcion", "")
    if not titulo.strip():
        problemas.append("falta youtube.titulo")
    if len(titulo) > 100:
        problemas.append("el título pasa de 100 caracteres")
    if not desc.strip():
        problemas.append("falta youtube.descripcion")
    if yt.get("privacidad", "private") not in PRIVACIDADES:
        problemas.append("youtube.privacidad debe ser private, unlisted o public")
    texto = " ".join([titulo, desc] + list(yt.get("etiquetas") or [])).lower()
    for palabra in PROHIBIDAS:
        if palabra in texto:
            problemas.append(f"el metadato nombra a otra marca ({palabra})")
    if "http://" in texto or "https://" in texto:
        problemas.append("los vídeos infantiles no llevan enlaces")
    return problemas


def metadatos(post):
    problemas = validar(post)
    if problemas:
        raise ValueError("; ".join(problemas))
    yt = post["youtube"]
    return {
        "snippet": {
            "title": _limpiar(yt["titulo"], 100),
            "description": _limpiar(yt["descripcion"], 4900),
            "tags": [_limpiar(t, 30) for t in (yt.get("etiquetas") or [])][:15],
            "categoryId": str(yt.get("categoria", CATEGORIA_MUSICA)),
            "defaultLanguage": "es", "defaultAudioLanguage": "es",
        },
        "status": {
            "privacyStatus": "unlisted" if yt.get("privacidad") == "public" else yt.get("privacidad", "private"),   # «public» = objetivo: se sube no listado y la guardia lo publica
            "selfDeclaredMadeForKids": True,                    # canal infantil: siempre
            "containsSyntheticMedia": True,                     # voz o imagen generadas por IA: se declara siempre
        },
    }


def subir(video, post):
    if not credenciales_listas():
        return {"estado": "sin_credenciales"}
    meta = metadatos(post)                                      # valida antes de gastar cuota
    tok = token_acceso()
    cuerpo_meta = json.dumps(meta).encode()
    tam = os.path.getsize(video)
    _, cab, _ = _peticion(UPLOAD_URL, cuerpo_meta, {
        "Authorization": f"Bearer {tok}", "Content-Type": "application/json; charset=UTF-8",
        "X-Upload-Content-Type": "video/mp4", "X-Upload-Content-Length": str(tam)}, metodo="POST")
    destino = cab.get("Location") or cab.get("location")
    if not destino:
        raise RuntimeError("YouTube no devolvió la URL de subida")
    with open(video, "rb") as f:                                # se envía en flujo, sin cargar el vídeo entero en memoria
        _, _, cuerpo = _peticion(destino, f, {"Authorization": f"Bearer {tok}", "Content-Type": "video/mp4",
                                              "Content-Length": str(tam)}, metodo="PUT", timeout=1800)
    vid = json.loads(cuerpo)["id"]
    return {"estado": "publicado", "video_id": vid, "enlace": f"https://youtube.com/watch?v={vid}",
            "titulo": meta["snippet"]["title"], "privacidad": meta["status"]["privacyStatus"]}


def poner_miniatura(video_id, ruta):
    """Requiere la cuenta verificada por teléfono (miniaturas propias)."""
    tok = token_acceso()
    tipo = mimetypes.guess_type(ruta)[0] or "image/png"
    with open(ruta, "rb") as f:
        _peticion(THUMB_URL + urllib.parse.quote(video_id), f.read(),
                  {"Authorization": f"Bearer {tok}", "Content-Type": tipo}, metodo="POST")
    return {"estado": "miniatura_puesta", "video_id": video_id}


def estado_videos(ids):
    """Recursos de la API (status + contentDetails) de hasta 50 vídeos del canal."""
    tok = token_acceso()
    _, _, c = _peticion(f"{API}/videos?" + urllib.parse.urlencode({"part": "status,contentDetails", "id": ",".join(ids)}), None,
                        {"Authorization": f"Bearer {tok}"})
    return json.loads(c).get("items", [])


def poner_publico(video_id):
    tok = token_acceso()
    cuerpo = json.dumps({"id": video_id, "status": {"privacyStatus": "public", "selfDeclaredMadeForKids": True,
                                                    "containsSyntheticMedia": True}}).encode()
    _peticion(f"{API}/videos?part=status", cuerpo, {"Authorization": f"Bearer {tok}", "Content-Type": "application/json"}, metodo="PUT")
    return {"estado": "publico", "video_id": video_id}


def poner_privado(video_id):
    tok = token_acceso()
    cuerpo = json.dumps({"id": video_id, "status": {"privacyStatus": "private", "selfDeclaredMadeForKids": True,
                                                    "containsSyntheticMedia": True}}).encode()
    _peticion(f"{API}/videos?part=status", cuerpo, {"Authorization": f"Bearer {tok}", "Content-Type": "application/json"}, metodo="PUT")
    return {"estado": "privado", "video_id": video_id}


if __name__ == "__main__":
    orden = sys.argv[1] if len(sys.argv) > 1 else "comprobar"
    if orden == "comprobar":
        print(json.dumps(comprobar(), ensure_ascii=False))
    elif orden == "subir":
        print(json.dumps(subir(sys.argv[2], json.load(open(sys.argv[3], encoding="utf-8"))), ensure_ascii=False))
    elif orden == "miniatura":
        print(json.dumps(poner_miniatura(sys.argv[2], sys.argv[3]), ensure_ascii=False))
    else:
        sys.exit(__doc__)
