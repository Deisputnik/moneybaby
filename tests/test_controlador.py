

def test_puede_gastar_eleven():
    import herramientas.controlador as c
    assert c.puede_gastar_eleven({"musica_de": "ep10"})
    assert c.puede_gastar_eleven({"gasto_eleven": True})
    assert not c.puede_gastar_eleven({})
    assert not c.puede_gastar_eleven({"gasto_eleven": "si"})


def test_recopilatorio_y_segundo_short(tmp_path, monkeypatch):
    import json, herramientas.controlador as c
    for d in ("cola", "publicados", "equipo", "episodios/ep10", "episodios/rec01"):
        (tmp_path / d).mkdir(parents=True)
    monkeypatch.setattr(c, "RAIZ", str(tmp_path)); monkeypatch.setattr(c.estado, "RAIZ", str(tmp_path))
    spec = {"id": "ep10", "audio": "cancion", "titulo_corto": "A recoger", "partes": {"estribillo": ["a"], "puente": ["Cada cosa en su sitio,"]}, "youtube": {"privacidad": "public"}}
    (tmp_path / "episodios/ep10/spec.json").write_text(json.dumps(spec))
    rec = {"incluye": ["ep10"], "audio": "cancion", "partes": {}, "youtube": {}}
    voz = {"ep10-musica.mp3"}
    assert c.fase_de("rec01", rec, voz, set()) == "espera"
    (tmp_path / "publicados/ep10.json").write_text("{}")
    assert c.fase_de("rec01", rec, voz, set()) == "render"
    lanzados = []
    monkeypatch.setattr(c, "lanzar", lambda w, i=None, extra=(): (lanzados.append((w, i, tuple(extra))), (True, ""))[1])
    (tmp_path / "publicados/ep10-short.json").write_text("{}")
    c.gestionar_shorts(["ep10"], {"ep10": "publicado"}, voz, set())
    assert lanzados == [("shorts.yml", "ep10", (("segundo", "true"),))]
    c.gestionar_shorts(["ep10"], {"ep10": "publicado"}, voz, {"ep10-short2.mp4"})
    q = json.loads((tmp_path / "cola/ep10-short2.json").read_text())
    assert q["video"] == "ep10-short2.mp4" and q["youtube"]["titulo"].startswith("Cada cosa en su sitio |")
    a, b = c.programar("rec01", rec), None
    (tmp_path / "cola/rec01.json").rename(tmp_path / "cola/recA.json")
    b = c.programar("rec01", rec)
    assert a["programado_utc"][:10] != b["programado_utc"][:10]
