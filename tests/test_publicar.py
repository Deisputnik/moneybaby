import datetime
import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "herramientas"))
import publicar  # noqa: E402
import youtube  # noqa: E402

AHORA = datetime.datetime(2026, 12, 20, 18, 0, tzinfo=datetime.timezone.utc)


def episodio(**cambios):
    base = {"id": "ep01", "video": "ep01.mp4", "programado_utc": "2026-12-20T17:00:00Z",
            "youtube": {"titulo": "¡Pompi no quiere bañarse! | Burbuja, burbuja | Canciones Infantiles",
                        "descripcion": "Canción original de Pompi.", "etiquetas": ["canciones infantiles"]}}
    base.update(cambios)
    return base


class TestMetadatos(unittest.TestCase):
    def test_siempre_para_ninos_y_sintetico_y_privado_por_defecto(self):
        m = youtube.metadatos(episodio())
        self.assertTrue(m["status"]["selfDeclaredMadeForKids"])
        self.assertTrue(m["status"]["containsSyntheticMedia"])
        self.assertEqual(m["status"]["privacyStatus"], "private")
        self.assertEqual(m["snippet"]["categoryId"], "10")

    def test_publico_solo_si_se_pide_y_pasa_por_la_guardia(self):
        """«public» es el objetivo: se sube NO LISTADO y la guardia lo publica tras la revisión."""
        ep = episodio()
        ep["youtube"]["privacidad"] = "public"
        self.assertEqual(youtube.metadatos(ep)["status"]["privacyStatus"], "unlisted")

    def test_rechaza_otras_marcas_y_enlaces(self):
        ep = episodio()
        ep["youtube"]["descripcion"] = "Hecho por Neogest Lab"
        self.assertTrue(youtube.validar(ep))
        ep["youtube"]["descripcion"] = "Mira https://ejemplo.com"
        self.assertTrue(youtube.validar(ep))

    def test_rechaza_titulo_largo_y_vacio(self):
        ep = episodio()
        ep["youtube"]["titulo"] = "a" * 101
        self.assertTrue(youtube.validar(ep))
        ep["youtube"]["titulo"] = " "
        self.assertTrue(youtube.validar(ep))
        with self.assertRaises(ValueError):
            youtube.metadatos(ep)


class TestCola(unittest.TestCase):
    def _raiz(self, ep, con_video=True):
        raiz = tempfile.mkdtemp()
        os.makedirs(os.path.join(raiz, "cola"))
        os.makedirs(os.path.join(raiz, "render"))
        with open(os.path.join(raiz, "cola", "ep01.json"), "w", encoding="utf-8") as f:
            json.dump(ep, f)
        if con_video:
            open(os.path.join(raiz, "render", "ep01.mp4"), "wb").write(b"x")
        return raiz

    def test_toca_por_fecha(self):
        self.assertTrue(publicar.toca(episodio(), AHORA))
        self.assertFalse(publicar.toca(episodio(programado_utc="2026-12-21T00:00:00Z"), AHORA))
        self.assertFalse(publicar.toca(episodio(estado="publicado"), AHORA))
        self.assertFalse(publicar.toca(episodio(reintentos=3), AHORA))

    def test_publica_y_mueve(self):
        raiz = self._raiz(episodio())
        inf = publicar.procesar(raiz, AHORA, subir=lambda v, p: {"estado": "publicado", "enlace": "https://youtube.com/watch?v=x"})
        self.assertEqual(len(inf["publicados"]), 1)
        self.assertFalse(os.path.exists(os.path.join(raiz, "cola", "ep01.json")))
        self.assertTrue(os.path.exists(os.path.join(raiz, "publicados", "ep01.json")))
        self.assertIn("ep01.mp4", open(os.path.join(raiz, "render", "publicados.txt")).read())

    def test_seco_no_mueve_nada(self):
        raiz = self._raiz(episodio())
        inf = publicar.procesar(raiz, AHORA, seco=True, subir=lambda v, p: self.fail("no debe subir"))
        self.assertTrue(inf["publicados"][0]["simulado"])
        self.assertTrue(os.path.exists(os.path.join(raiz, "cola", "ep01.json")))

    def test_sin_video_se_omite(self):
        raiz = self._raiz(episodio(), con_video=False)
        inf = publicar.procesar(raiz, AHORA, subir=lambda v, p: self.fail("no debe subir"))
        self.assertEqual(inf["publicados"], [])
        self.assertEqual(len(inf["omitidos"]), 1)

    def test_error_cuenta_reintento(self):
        raiz = self._raiz(episodio())

        def falla(v, p):
            raise RuntimeError("boom")
        inf = publicar.procesar(raiz, AHORA, subir=falla)
        self.assertEqual(len(inf["errores"]), 1)
        guardado = json.load(open(os.path.join(raiz, "cola", "ep01.json"), encoding="utf-8"))
        self.assertEqual(guardado["reintentos"], 1)

    def test_maximo_por_ejecucion(self):
        raiz = self._raiz(episodio())
        for n in (2, 3):
            ep = episodio(id=f"ep0{n}", video=f"ep0{n}.mp4")
            json.dump(ep, open(os.path.join(raiz, "cola", f"ep0{n}.json"), "w", encoding="utf-8"))
            open(os.path.join(raiz, "render", f"ep0{n}.mp4"), "wb").write(b"x")
        inf = publicar.procesar(raiz, AHORA, maximo=2, subir=lambda v, p: {"estado": "publicado", "enlace": "x"})
        self.assertEqual(len(inf["publicados"]), 2)


if __name__ == "__main__":
    unittest.main()
