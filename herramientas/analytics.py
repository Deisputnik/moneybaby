#!/usr/bin/env python3
"""Lee YouTube Analytics (solo lectura, sin datos monetarios) y guarda un resumen en analiticas/ultimo.json."""
import datetime, glob, json, os, sys, urllib.parse
sys.path.insert(0, "herramientas")
import youtube

BASE = "https://youtubeanalytics.googleapis.com/v2/reports"
hoy = datetime.date.today()
ini = (hoy - datetime.timedelta(days=120)).isoformat()
fin = hoy.isoformat()
salida = {"generado": fin, "desde": ini}

def informe(tok, **p):
    p.update({"ids": "channel==MINE", "startDate": ini, "endDate": fin})
    _, _, c = youtube._peticion(BASE + "?" + urllib.parse.urlencode(p), cabeceras={"Authorization": f"Bearer {tok}"})
    d = json.loads(c)
    cols = [h["name"] for h in d.get("columnHeaders", [])]
    return [dict(zip(cols, r)) for r in d.get("rows", [])]

try:
    tok = youtube.token_acceso()
    salida["canal"] = youtube.comprobar()
    m = "views,estimatedMinutesWatched,averageViewDuration,averageViewPercentage,likes,comments,subscribersGained,subscribersLost"
    salida["total"] = informe(tok, metrics=m)
    salida["por_dia"] = informe(tok, metrics="views,estimatedMinutesWatched,subscribersGained", dimensions="day", sort="day")
    salida["fuentes_trafico"] = informe(tok, metrics="views,estimatedMinutesWatched", dimensions="insightTrafficSourceType", sort="-views")
    vids = informe(tok, metrics=m, dimensions="video", sort="-views", maxResults=200)
    ids = {}
    for f in glob.glob("publicados/*.json"):
        v = json.load(open(f)).get("resultado", {}).get("video_id")
        if v:
            ids[v] = f.split("/")[-1][:-5]
    for v in vids:
        v["episodio"] = ids.get(v["video"], "?")
    salida["por_video"] = vids
    salida["ok"] = True
except Exception as e:
    salida["ok"] = False
    salida["error"] = str(e)[:600]
os.makedirs("analiticas", exist_ok=True)
json.dump(salida, open("analiticas/ultimo.json", "w"), ensure_ascii=False, indent=1)
print("ok" if salida["ok"] else "ERROR: " + salida["error"])
