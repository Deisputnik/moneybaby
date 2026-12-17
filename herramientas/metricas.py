"""Métricas públicas de los vídeos publicados (vistas, likes, comentarios). Solo lectura."""
import glob, json, sys, urllib.parse
sys.path.insert(0, "herramientas")
import youtube

ids = {}
for f in sorted(glob.glob("publicados/*.json")):
    d = json.load(open(f))
    v = d.get("resultado", {}).get("video_id")
    if v and d.get("estado") == "publicado":
        ids[v] = (f.split("/")[-1][:-5], d.get("publicado_utc") or d.get("subido_utc") or "")
tok = youtube.token_acceso()
lista = list(ids)
print("episodio | publicado | vistas | likes | coment | duración | privacidad")
for i in range(0, len(lista), 50):
    lote = lista[i:i + 50]
    _, _, c = youtube._peticion(
        f"{youtube.API}/videos?" + urllib.parse.urlencode({"part": "statistics,contentDetails,status", "id": ",".join(lote)}),
        None, {"Authorization": f"Bearer {tok}"})
    for it in json.loads(c).get("items", []):
        s = it.get("statistics", {})
        n, p = ids[it["id"]]
        print(f"{n} | {p[:16]} | {s.get('viewCount','?')} | {s.get('likeCount','?')} | {s.get('commentCount','?')} | {it['contentDetails']['duration']} | {it['status']['privacyStatus']}")
