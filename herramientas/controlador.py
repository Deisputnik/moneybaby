#!/usr/bin/env python3
"""CONTROLADOR de Moneybaby: determinista, sin modelo. Corre cada 30 min y tras cada paso del flujo.

Deduce la fase de cada episodio a partir de HECHOS (archivos y assets de las releases), no de un marcador que pueda quedarse desfasado:
  voz      faltan las voces en la release «voz»         → lanza voces.yml (si hay ELEVENLABS_API_KEY)
  render   hay voces, no hay vídeo en la release «cola» → lanza render.yml
  calidad  hay vídeo y no hay calidad.json              → lanza calidad.yml
  cola     calidad ≥ 90 → escribe cola/<id>.json (programado a ≥ 4 h del anterior) y lanza publicar.yml cuando toca
  publicado / parado
Cada episodio es independiente: un episodio parado NUNCA frena a los demás. Si una fase se relanza 3 veces sin avanzar, el episodio pasa a «parado»
con el motivo en equipo/atascos.md (sin avisos al dueño). Salidas: equipo/control/ESTADO.md y equipo/atascos.md."""
import glob
import json
import os
import subprocess
import sys

import estado

RAIZ = estado.RAIZ
INTERVALO_H = 6          # horas entre subidas programadas (≈4 al día; YouTube limita las subidas de un canal nuevo)
MAX_EN_PRODUCCION = 12   # orden del dueño (13/12): con ~5 días de cola no se produce más hasta ver métricas; ep25-ep29 esperan en «voz»
ESPERA_REINTENTO_MIN = 40
MAX_LANZAMIENTOS = 3
INTERVALO_SHORT_H = 8     # horas entre Shorts: la cuota de la API (≈6 subidas al día entre largos y Shorts) manda


def puede_gastar_eleven(spec):
    """Orden del dueño (19/12/2026): gastar lo mínimo en ElevenLabs. Solo se lanza voces.yml si el episodio reutiliza una
    canción ya hecha («musica_de», cuesta 0 créditos) o si el spec autoriza el gasto de forma explícita («gasto_eleven»: true)."""
    return bool(spec.get("musica_de")) or spec.get("gasto_eleven") is True


def gh(*args):
    r = subprocess.run(["gh", *args], capture_output=True, text=True)
    return r.returncode, r.stdout.strip(), r.stderr.strip()


def assets(release):
    rc, out, _ = gh("release", "view", release, "--json", "assets", "-q", ".assets[].name")
    return set(out.split()) if rc == 0 else set()


def lanzar(workflow, ident=None, extra=()):
    args = ["workflow", "run", workflow]
    if ident:
        args += ["-f", f"id={ident}"]
    for k, v in extra:
        args += ["-f", f"{k}={v}"]
    rc, _, err = gh(*args)
    return rc == 0, err


def audio_listo(ident, spec, voz):
    """Con «audio»: «cancion» hace falta la canción compuesta (o la marca de que se cayó a la voz hablada)."""
    partes = all(f"{ident}-{p}.mp3" in voz for p in spec["partes"])
    if spec.get("audio") == "cancion":
        return f"{ident}-musica.mp3" in voz or (partes and f"{ident}-voz-hablada.flag" in voz)
    return partes


def fase_de(ident, spec, voz, cola):
    if os.path.isfile(os.path.join(RAIZ, "publicados", f"{ident}.json")):
        return "publicado"
    if os.path.isfile(os.path.join(RAIZ, "cola", f"{ident}.json")):
        return "cola"
    if not spec.get("incluye") and spec.get("audio") == "cancion" and not audio_listo(ident, spec, voz):
        return "voz"
    cal = estado.leer(ident, "calidad.json")
    if f"{ident}.mp4" in cola:
        if not cal:
            return "calidad"
        return "cola_pendiente" if cal.get("ok") else "parado"
    if spec.get("incluye"):   # recopilatorio: se monta con canciones ya hechas, cuando todas son públicas o están en cola
        listas = all(f"{i}-musica.mp3" in voz and any(os.path.isfile(os.path.join(RAIZ, d, f"{i}.json")) for d in ("publicados", "cola"))
                     for i in spec["incluye"])
        return "render" if listas else "espera"
    if audio_listo(ident, spec, voz):
        return "render"
    return "voz"


HORAS_HUECO = (14, 15, 17, 18, 20)   # UTC (15-16-18-19-21 h en Madrid, 8-9-11-12-14 h en México; público: madres de España, México y EE. UU., 19/12/2026), minuto :10 → 5 subidas por día de cuota (10.000 unidades / 1.600 por subida; el día de cuota empieza a las 08:00 UTC)


HORA_RECOPILATORIO, HORA_SHORT2 = 15, 18   # UTC: con el catálogo hecho, uno de cada al día; así dura y no se vacía el canal (22/12/2026)


def hueco_diario(hora):
    """Primer día, desde hoy, con esa hora libre en cola/ y al menos 2 h por delante."""
    DT = estado.datetime
    ocupadas = set()
    for ruta in glob.glob(os.path.join(RAIZ, "cola", "*.json")):
        try:
            ocupadas.add(json.load(open(ruta, encoding="utf-8"))["programado_utc"][:13])
        except Exception:  # noqa: BLE001
            pass
    t = estado.ahora().replace(hour=hora, minute=10, second=0, microsecond=0)
    while t < estado.ahora() + DT.timedelta(hours=2) or estado.iso(t)[:13] in ocupadas:
        t += DT.timedelta(days=1)
    return t


def siguiente_hueco():
    """Primer hueco libre posterior a todo lo ya programado (largos y Shorts comparten cuota: 5 subidas al día)."""
    DT = estado.datetime
    ultimo = estado.ahora()
    for ruta in glob.glob(os.path.join(RAIZ, "cola", "*.json")):
        try:
            ultimo = max(ultimo, DT.datetime.fromisoformat(json.load(open(ruta, encoding="utf-8"))["programado_utc"].replace("Z", "+00:00")))
        except Exception:  # noqa: BLE001
            pass
    dia = ultimo.replace(hour=0, minute=0, second=0, microsecond=0)
    for _ in range(3):
        for h in HORAS_HUECO:
            t = dia + DT.timedelta(hours=h, minutes=10)
            if t > ultimo:
                return t
        dia += DT.timedelta(days=1)
    return ultimo + DT.timedelta(hours=4)


def programar(ident, spec):
    """Escribe cola/<id>.json con la hora de subida: el siguiente hueco libre del día (5 subidas por día de cuota)."""
    hora = hueco_diario(HORA_RECOPILATORIO) if spec.get("incluye") else siguiente_hueco()
    item = {"id": ident, "video": f"{ident}.mp4", "programado_utc": estado.iso(hora), "youtube": spec["youtube"]}
    with open(os.path.join(RAIZ, "cola", f"{ident}.json"), "w", encoding="utf-8") as f:
        json.dump(item, f, ensure_ascii=False, indent=2)
        f.write("\n")
    return item


def programar_short(ident, spec, segundo=False):
    """Escribe cola/<id>-short.json: un Short vertical del episodio, en el siguiente hueco libre. El segundo Short va a su hora diaria."""
    hora = hueco_diario(HORA_SHORT2) if segundo else siguiente_hueco()
    clave = f"{ident}-short2" if segundo else f"{ident}-short"
    yt = spec["youtube"]
    corto = spec.get("titulo_corto", "Canción")
    estribillo = [l for l in spec["partes"].get("puente" if segundo else "estribillo", [])][:4]
    titulo = f"{estribillo[0].strip(' ,.')} | {corto} #Shorts" if segundo and estribillo else f"{corto} | Pompi y la Pandilla Burbuja #Shorts"
    if len(titulo) > 100:
        titulo = f"{corto} · otro trocito | Pompi #Shorts"
    desc = (f"{corto}: un trocito de la canción de Pompi, Plum y Doti.\n\n" + "\n".join(estribillo) +
            "\n\nCanción original de Moneybaby. Imágenes, voz y música creadas con inteligencia artificial.\n\n#Shorts #CancionesInfantiles")
    item = {"id": clave, "video": f"{clave}.mp4", "programado_utc": estado.iso(hora),
            "youtube": {"titulo": titulo[:100], "descripcion": desc,
                        "etiquetas": list(yt.get("etiquetas", []))[:10] + ["shorts", "canciones infantiles"],
                        "privacidad": yt.get("privacidad", "private")}}
    with open(os.path.join(RAIZ, "cola", f"{clave}.json"), "w", encoding="utf-8") as f:
        json.dump(item, f, ensure_ascii=False, indent=2)
        f.write("\n")
    return item


def gestionar_shorts(ids, fases, voz, cola):
    """Un Short por episodio con canción nueva, cuando su episodio largo ya está en cola o publicado.
    Si el vídeo vertical existe en la release, se programa; si no, se lanza shorts.yml (uno por pasada)."""
    # Segundos Shorts: solo cuando ya no falta ningún primero, y con 3 días de margen en cola (se hacen poco a poco).
    hechos = [i for i in ids if any(os.path.isfile(os.path.join(RAIZ, d, f"{i}-short.json")) for d in ("cola", "publicados"))]
    if len(glob.glob(os.path.join(RAIZ, "cola", "*-short2.json"))) < 3 and all(
            i in hechos or estado.leer(i, "spec.json").get("audio") != "cancion" or f"{i}-musica.mp3" not in voz for i in ids):
        for ident in hechos:
            if any(os.path.isfile(os.path.join(RAIZ, d, f"{ident}-short2.json")) for d in ("cola", "publicados")):
                continue
            est = estado.leer(ident)
            if f"{ident}-short2.mp4" in cola:
                programar_short(ident, estado.leer(ident, "spec.json"), segundo=True)
                break
            n, ult = est.get("short2_intentos", 0), est.get("short2_lanzado")
            if n >= MAX_LANZAMIENTOS:
                anotar_atasco(ident, "short2", f"shorts.yml relanzado {n} veces sin avanzar")
                continue
            if ult and (estado.ahora() - estado.datetime.datetime.fromisoformat(ult.replace("Z", "+00:00"))).total_seconds() < ESPERA_REINTENTO_MIN * 60:
                break
            lanzar("shorts.yml", ident, extra=[("segundo", "true")])
            est["short2_intentos"], est["short2_lanzado"] = n + 1, estado.iso()
            estado.escribir(ident, est)
            break
    lanzado = False
    for ident in ids:
        spec = estado.leer(ident, "spec.json")
        if fases.get(ident) not in ("cola", "publicado") or spec.get("audio") != "cancion" or f"{ident}-musica.mp3" not in voz:
            continue
        if any(os.path.isfile(os.path.join(RAIZ, d, f"{ident}-short.json")) for d in ("cola", "publicados")):
            continue
        if f"{ident}-short.mp4" in cola:
            programar_short(ident, spec)
            continue
        est = estado.leer(ident) or {"fase": fases[ident], "intentos": {}}
        n = est.get("short_intentos", 0)
        ult = est.get("short_lanzado")
        reciente = ult and (estado.ahora() - estado.datetime.datetime.fromisoformat(ult.replace("Z", "+00:00"))).total_seconds() < ESPERA_REINTENTO_MIN * 60
        if reciente or lanzado:
            continue
        if n >= MAX_LANZAMIENTOS:
            anotar_atasco(ident, "short", f"shorts.yml relanzado {n} veces sin avanzar")
            continue
        ok, err = lanzar("shorts.yml", ident)
        est["short_intentos"], est["short_lanzado"] = n + 1, estado.iso()
        estado.escribir(ident, est)
        lanzado = True
        if not ok:
            anotar_atasco(ident, "short", f"no se pudo lanzar shorts.yml: {err[:120]}")


def anotar_atasco(ident, fase, motivo):
    ruta = os.path.join(RAIZ, "equipo", "atascos.md")
    linea = f"- {estado.iso()} · {ident} · {fase}: {motivo}\n"
    previo = open(ruta, encoding="utf-8").read() if os.path.isfile(ruta) else "# Atascos de Moneybaby (los gestiona el Controlador solo)\n\n"
    if f"{ident} · {fase}: {motivo}" not in previo:
        with open(ruta, "w", encoding="utf-8") as f:
            f.write(previo + linea)


def main():
    os.makedirs(os.path.join(RAIZ, "cola"), exist_ok=True)
    os.makedirs(os.path.join(RAIZ, "equipo", "control"), exist_ok=True)
    hay_eleven = os.environ.get("HAY_ELEVEN", "") == "true"
    voz, cola = assets("voz"), assets("cola")
    filas = []
    ids = estado.episodios()
    fases = {i: fase_de(i, estado.leer(i, "spec.json"), voz, cola) for i in ids}
    en_produccion = sum(1 for f in fases.values() if f in ("render", "calidad", "cola_pendiente", "cola"))
    voz_en_curso = any(f == "voz" and (estado.leer(i) or {}).get("intentos", {}).get("voz", 0) > 0 for i, f in fases.items())
    for ident in ids:
        spec = estado.leer(ident, "spec.json")
        est = estado.leer(ident) or {"fase": "", "intentos": {}}
        fase = fase_de(ident, spec, voz, cola)
        if fase != est.get("fase"):
            est = {"fase": fase, "desde": estado.iso(), "intentos": {}, "nota": ""}
        nota = est.get("nota", "")
        n = est["intentos"].get(fase, 0)
        reciente = est.get("lanzado") and (estado.ahora() - estado.datetime.datetime.fromisoformat(est["lanzado"].replace("Z", "+00:00"))).total_seconds() < ESPERA_REINTENTO_MIN * 60
        if fase == "cola_pendiente":
            programar(ident, spec)
            fase = est["fase"] = "cola"
            nota = "calidad ≥ 90: programado en cola/"
        elif fase == "parado":
            fallos = "; ".join(estado.leer(ident, "calidad.json").get("fallos", []))
            nota = f"calidad < 90: {fallos}"
            anotar_atasco(ident, "calidad", fallos)
        elif fase in ("voz", "render", "calidad") and not reciente:
            flujo = {"voz": "voces.yml", "render": "recopilatorio.yml" if spec.get("incluye") else "render.yml", "calidad": "calidad.yml"}[fase]
            if fase == "voz" and not hay_eleven:
                nota = "esperando la voz (sin ELEVENLABS_API_KEY: se genera en sesión con el conector)"
            elif fase == "voz" and not puede_gastar_eleven(spec):
                nota = "en espera: sin gasto autorizado en ElevenLabs (usar «musica_de» para reutilizar una canción, o «gasto_eleven»: true)"
            elif fase == "voz" and n == 0 and (en_produccion >= MAX_EN_PRODUCCION or voz_en_curso):
                nota = "en espera: ya hay episodios en producción (se empieza cuando salga alguno)"
            elif n >= MAX_LANZAMIENTOS:
                nota = f"parado: {fase} relanzado {n} veces sin avanzar"
                anotar_atasco(ident, fase, nota)
                fase = est["fase"] = "parado"
            else:
                ok, err = lanzar(flujo, ident)
                est["intentos"][fase] = n + 1
                est["lanzado"] = estado.iso()
                if fase == "voz":
                    voz_en_curso = True
                nota = f"lanzado {flujo} (intento {n + 1})" if ok else f"no se pudo lanzar {flujo}: {err[:120]}"
                if not ok:
                    anotar_atasco(ident, fase, nota)
        est["nota"] = nota
        estado.escribir(ident, est)
        filas.append((ident, spec.get("tipo", ""), fase, nota))
    gestionar_shorts(ids, fases, voz, cola)
    # publicar lo que ya toca (en vez de esperar al reloj de publicar.yml)
    ahora = estado.ahora()
    for ruta in glob.glob(os.path.join(RAIZ, "cola", "*.json")):
        try:
            t = json.load(open(ruta, encoding="utf-8"))
            if estado.datetime.datetime.fromisoformat(t["programado_utc"].replace("Z", "+00:00")) <= ahora and t.get("estado", "pendiente") == "pendiente":
                lanzar("publicar.yml", extra=[("seco", "false")])
                break
        except Exception:  # noqa: BLE001
            pass
    semaforo = "🔴" if any(f[2] == "parado" for f in filas) else ("🟡" if any(f[2] in ("voz", "render", "calidad") for f in filas) else "🟢")
    md = [f"# Estado de Moneybaby {semaforo}", f"Actualizado {estado.iso()}", "", "| Episodio | Tipo | Fase | Nota |", "|---|---|---|---|"]
    md += [f"| {a} | {b} | {c} | {d} |" for a, b, c, d in filas]
    with open(os.path.join(RAIZ, "equipo", "control", "ESTADO.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    sys.exit(main())
