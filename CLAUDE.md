# Moneybaby · reglas del repo

Canal de YouTube infantil **Moneybaby** (@moneybabykids): canciones y vídeos en español para niños. Proyecto **aparte** de cualquier otra marca: ningún texto, vídeo, descripción ni metadato menciona a otras empresas.

1. **Todo es «hecho para niños»** y se declara como contenido sintético. Sin comentarios, sin datos, sin enlaces.
2. **Todo es original:** letras, personajes y música propios. No se copian ni se imitan canales ni canciones de otros. Las letras tradicionales se verifican una a una.
3. **Calidad antes de publicar** (`docs/calidad.md`). Un vídeo sin la lista aprobada no entra en `cola/`.
4. **Vídeos y audios nunca en git:** van a la release `cola` y el publicador los borra al subirlos.
5. **Solo herramientas gratuitas** salvo la voz (ElevenLabs).
6. **Visibilidad por defecto: privado.** Para publicar de verdad, el episodio dice `"privacidad": "public"` de forma explícita.
7. Cuota de la API de YouTube: 1.600 de 10.000 unidades por subida, unas 6 al día. El publicador sube como mucho 2 por ejecución.
8. La fuente de verdad del proyecto es la Biblia de Moneybaby (`claude/moneybaby/BIBLIA-MONEYBABY.md` en el proyecto de Claude).
9. Modelos: el más barato que resuelva la tarea; nunca Fable salvo desatasco de producción o publicación.
