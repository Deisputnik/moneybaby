#!/usr/bin/env python3
"""GUARDIA de YouTube: un vídeo nuevo NO sale en público hasta pasar la revisión.
Mira publicados/*.json con estado «subido_no_listado». Para cada uno lee por API su estado:
  · señales de problema (licensedContent = posible Content ID, regionRestriction, rechazado/fallido) → «bloqueado» y se anota en equipo/atascos.md;
  · limpio, ya procesado y con ≥ ESPERA_H horas desde la subida → se pone en público y pasa a «publicado».
LÍMITE: el detalle de una reclamación de Content ID solo está en YouTube Studio; estas señales son una revisión de apoyo, no una garantía."""
import glob
import json
import os
import sys

import estado
import youtube

ESPERA_H = 1


def motivo(v):
    cd, st = v.get("contentDetails") or {}, v.get("status") or {}
    rr = cd.get("regionRestriction") or {}
    if rr.get("blocked") or ("allowed" in rr and not rr["allowed"]):
        return "restricción de regiones"
    if st.get("rejectionReason") or st.get("uploadStatus") in ("rejected", "failed"):
        return f"rechazado por YouTube ({st.get('rejectionReason') or st.get('uploadStatus')})"
    if cd.get("licensedContent"):
        return "licensedContent: posible reclamación de Content ID"
    return None


def main():
    if not youtube.credenciales_listas():
        sys.exit("faltan credenciales de YouTube")
    pendientes = []
    for ruta in glob.glob(os.path.join(estado.RAIZ, "publicados", "*.json")):
        item = json.load(open(ruta, encoding="utf-8"))
        if item.get("estado") == "subido_no_listado":
            pendientes.append((ruta, item))
    if not pendientes:
        print("nada que revisar")
        return
    vids = {v["id"]: v for v in youtube.estado_videos([i["resultado"]["video_id"] for _, i in pendientes][:50])}
    for ruta, item in pendientes:
        vid = item["resultado"]["video_id"]
        v = vids.get(vid)
        if not v:
            continue
        m = motivo(v)
        if m:
            item.update(estado="bloqueado", motivo=m)
            with open(os.path.join(estado.RAIZ, "equipo", "atascos.md"), "a", encoding="utf-8") as f:
                f.write(f"- {estado.iso()} · {item['id']} · guardia: {m} (vídeo {vid}, queda no listado)\n")
        else:
            horas = (estado.ahora() - estado.datetime.datetime.fromisoformat(item["publicado_utc"].replace("Z", "+00:00"))).total_seconds() / 3600
            if horas >= ESPERA_H and (v.get("status") or {}).get("uploadStatus") == "processed":
                try:
                    youtube.poner_publico(vid)
                    item.update(estado="publicado", hecho_publico_utc=estado.iso())
                    print("público:", item["id"], item["resultado"].get("enlace"))
                except Exception as e:  # noqa: BLE001 - un fallo no debe tumbar a los demás ni a la guardia
                    with open(os.path.join(estado.RAIZ, "equipo", "atascos.md"), "a", encoding="utf-8") as f:
                        f.write(f"- {estado.iso()} · {item['id']} · guardia: no pudo hacerlo público ({str(e)[:120]}); si es de permisos, renovar el token con el alcance youtube\n")
        with open(ruta, "w", encoding="utf-8") as f:
            json.dump(item, f, ensure_ascii=False, indent=2)
            f.write("\n")


if __name__ == "__main__":
    main()
