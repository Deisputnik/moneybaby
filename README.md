# Moneybaby

Canal de YouTube infantil **Moneybaby** (@moneybabykids): canciones y vídeos en español, serie «Pompi y la Pandilla Burbuja». Repo privado de producción y publicación. Las reglas están en `CLAUDE.md`.

## Estructura
- `docs/` personajes, lista de calidad y cómo dar el permiso de YouTube.
- `episodios/` plan del lote de lanzamiento; `letras/` letras originales.
- `cola/` un JSON por episodio listo para publicar (el vídeo va en la release `cola`, nunca en git).
- `publicados/` episodios ya subidos, con su resultado.
- `herramientas/youtube.py` subida a YouTube (siempre «hecho para niños» y contenido sintético); `herramientas/publicar.py` publicador de la cola.
- `.github/workflows/publicar.yml` lo ejecuta cada 3 horas y a mano. Sin secretos de YouTube no toca nada.
- `tests/` pruebas del publicador (`python3 -m unittest discover tests`).

## Flujo
1. Letra y guion → voz y música → imagen y montaje → **lista de calidad** (`docs/calidad.md`).
2. El vídeo se sube a la release `cola` y se añade `cola/epNN.json` con `programado_utc` y los metadatos.
3. El workflow sube lo que toque (máximo 2 por ejecución), mueve el JSON a `publicados/` y borra el vídeo de la release.

Todo se sube **privado** salvo que el episodio diga `"privacidad": "public"`.

## Estado (12/12/2026)
Canal creado y configurado. Pendientes: permiso de YouTube y secretos (`docs/oauth.md`), diseño final de personajes, avatar y banner, música con licencia, primeros 8 episodios.
