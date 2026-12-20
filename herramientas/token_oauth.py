#!/usr/bin/env python3
"""Cambia un código de autorización de Google por un token de refresco y lo devuelve CIFRADO.

El repo es público, así que el token nunca se imprime ni se guarda en claro: se cifra con la
clave pública que viene en oauth/solicitud.json y solo quien tiene la clave privada puede leerlo.
Usa los secretos YOUTUBE_CLIENT_ID y YOUTUBE_CLIENT_SECRET del repo. Uso único, tras renovar permisos.
"""
import base64
import json
import os
import subprocess
import sys
import tempfile
import urllib.error
import urllib.parse
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import youtube  # noqa: E402

SOL = "oauth/solicitud.json"
RESP = "oauth/respuesta.json"


def main():
    sol = json.load(open(SOL, encoding="utf-8"))
    datos = urllib.parse.urlencode({
        "code": sol["code"],
        "client_id": os.environ["YOUTUBE_CLIENT_ID"],
        "client_secret": os.environ["YOUTUBE_CLIENT_SECRET"],
        "redirect_uri": sol["redirect_uri"],
        "grant_type": "authorization_code",
    }).encode()
    salida = {}
    try:
        r = json.load(urllib.request.urlopen(urllib.request.Request(youtube.TOKEN_URL, data=datos), timeout=60))
    except urllib.error.HTTPError as e:
        salida["error"] = f"HTTP {e.code}: {e.read().decode('utf-8', 'replace')[:300]}"
        r = None
    if r is not None:
        salida["scope"] = r.get("scope")
        rt = r.get("refresh_token")
        if not rt:
            salida["error"] = "Google no devolvió refresh_token (falta access_type=offline y prompt=consent)"
        else:
            os.environ["YOUTUBE_REFRESH_TOKEN"] = rt
            try:
                salida["canal"] = youtube.comprobar()
            except Exception as e:  # noqa: BLE001
                salida["comprobacion_error"] = str(e)[:300]
            with tempfile.TemporaryDirectory() as d:
                pub = os.path.join(d, "pub.pem")
                open(pub, "w").write(sol["pubkey"])
                cif = subprocess.run(
                    ["openssl", "pkeyutl", "-encrypt", "-pubin", "-inkey", pub,
                     "-pkeyopt", "rsa_padding_mode:oaep"],
                    input=rt.encode(), capture_output=True, check=True).stdout
            salida["token_cifrado"] = base64.b64encode(cif).decode()
    os.makedirs("oauth", exist_ok=True)
    json.dump(salida, open(RESP, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    os.remove(SOL)
    print({k: v for k, v in salida.items() if k != "token_cifrado"})


if __name__ == "__main__":
    main()
