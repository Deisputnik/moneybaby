# Música de Moneybaby

**Desde el 13/12/2026 cada episodio lleva una canción con melodía real** (voz cantada y acompañamiento), no una voz recitada sobre un bucle. Antes la voz hablaba sobre el mismo arpegio en todos los episodios.

## Cómo se hace
1. `herramientas/musica_api.py` compone la canción con **ElevenLabs Music** a partir de la letra del spec (`partes` y `orden`) y de un plan por secciones: intro instrumental, cada parte de la letra, final instrumental. Guarda `musica.mp3` y `secciones.json` (tiempos de cada sección).
2. `voces.yml` la sube a la release `voz` como `epNN-musica.mp3` y `epNN-secciones.json`, y la anota en `musica/banco.json`.
3. `video/montar.py` (modo canción) coloca la letra y mueve la boca solo en las secciones cantadas. Si la canción dura menos de 2 min se repite hasta pasar de 2 min (mínimo de calidad).
4. Si no hay créditos (queda menos de 3.800), el flujo cae a la voz hablada de siempre (`herramientas/voces.py`) y deja la marca `epNN-voz-hablada.flag`.

## Banco de música (rotación)
- `musica/banco.json` guarda el registro de cada pista: episodio, título, tipo (canción o nana), archivo, duración, modelo, `song_id` de ElevenLabs y fecha. Los mp3 viven en la release `voz` (no van en git).
- Se rotan entre episodios y se reutilizan en compilados y karaokes; no se repite la misma canción en episodios consecutivos.

## Reutilizar canciones (orden del dueño, 13/12/2026)
No hay que componer una canción nueva para cada vídeo: gasta créditos de ElevenLabs. Las canciones se guardan (release `voz` + `musica/banco.json`) y se reutilizan. En el `spec.json` de un episodio con la **misma letra** que otro ya compuesto se pone `"musica_de": "epNN"`: `voces.yml` copia esa canción del banco y no llama a la API (0 créditos). Sirve para versiones con otro escenario o personajes, karaokes, nanas repetidas y compilados. Los Shorts ya salen de la canción del propio episodio, sin créditos extra. Solo se compone una nueva cuando la letra es nueva.

## Licencia (anotada también en la Biblia §12)
Generada con ElevenLabs Music con **plan de pago** (Starter o superior): licencia comercial, uso en YouTube monetizado permitido (excluye cine, TV y videojuegos de gran estudio). Lo generado durante una suscripción de pago se puede usar comercialmente sin límite de tiempo. La letra es propia de Moneybaby.

## Coste y límites
- Unos **1.040 créditos por canción** de 73 s (modelo `music_v1`); el plan Starter da 40.000 al mes y se renueva a primeros de enero de 2027.
- `music_v1` queda retirado el 31/01/2027: migrar a `music_v2_5` (los modelos nuevos no aceptan aún el formato `composition_plan` de este agente; probar con `prompt` + letra).
- La generación del flujo usa la API desde GitHub Actions para no depender de ninguna sesión.
- La regla 5 de `CLAUDE.md` dice «solo herramientas gratuitas salvo la voz (ElevenLabs)»: la música sale del mismo plan de ElevenLabs. Pendiente de que el dueño confirme esa ampliación.

## Gasto mínimo en ElevenLabs (orden del dueño, 19/12/2026)
- El controlador **no lanza `voces.yml`** salvo que el spec lleve `"musica_de": "epNN"` (reutiliza una canción ya hecha, 0 créditos) o `"gasto_eleven": true` (autorización expresa).
- Para sacar un vídeo nuevo sin gastar: copiar el spec de un episodio con canción, cambiar `fondo`, `objetos`, título y miniatura, y poner `musica_de` con el episodio de origen. Solo cuesta el render.
- Los Shorts salen de canciones ya hechas (`shorts.yml`) y tampoco gastan créditos. El renderizado y la subida tampoco.
- Antes de pedir una canción nueva, mirar `musica/banco.json`: si hay una del mismo tema, se reutiliza.
