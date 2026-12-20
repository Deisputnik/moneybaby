# Permiso de YouTube (una sola vez, lo hace el dueño del canal)

El publicador necesita tres secretos en GitHub (Settings → Secrets and variables → Actions):
`YOUTUBE_CLIENT_ID`, `YOUTUBE_CLIENT_SECRET` y `YOUTUBE_REFRESH_TOKEN`.

1. **Proyecto de Google Cloud propio de Moneybaby** (no compartir con ninguna otra marca; la cuota de 10.000 unidades diarias es por proyecto). Activar «YouTube Data API v3».
2. **Pantalla de consentimiento OAuth** y credencial «ID de cliente OAuth» de tipo aplicación web. Importante: si la aplicación se queda en estado «Prueba», el token de refresco caduca a los 7 días; para un token duradero hay que pasarla a «En producción» (aparecerá el aviso de aplicación no verificada, que es normal para uso propio).
3. **Generar el token de refresco** con el alcance de YouTube. **Al dar el permiso hay que elegir el canal Moneybaby** (@moneybabykids), no otra cuenta ni otro canal: el 22/11/2026 otro proyecto falló por dar el permiso con la cuenta equivocada.
4. Comprobarlo sin subir nada: `python3 herramientas/youtube.py comprobar` debe devolver el canal Moneybaby.

Las contraseñas y los códigos los introduce siempre el dueño; nadie más los escribe.

## Estado a 21/12/2026 (leer antes de tocar credenciales)
- La app de Google Cloud de Moneybaby está **«En producción»**: el token de refresco ya no caduca a los 7 días. Si vuelve a dar `invalid_grant`, avisar al dueño con una línea; no reintentar sin parar (cada pieza se bloquea a los 3 reintentos: tras renovar el secreto hay que poner `reintentos` a 0 en `cola/*.json`).
- Alcances del token: `youtube`, `youtube.force-ssl`, `yt-analytics.readonly` y `yt-analytics-monetary.readonly`.
- **Analíticas:** `herramientas/analytics.py` (workflow `analytics.yml`, a mano) lee 120 días de la YouTube Analytics API y escribe `analiticas/ultimo.json` (totales, tráfico, métricas por vídeo y retención). Úsalo para decidir mejoras de `docs/calidad.md`; son pocos datos, no sacar conclusiones fuertes.
- El token solo se pega en el secreto `YOUTUBE_REFRESH_TOKEN`; nunca en archivos, commits ni registros (repo público).

