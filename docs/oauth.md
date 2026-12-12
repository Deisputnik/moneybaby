# Permiso de YouTube (una sola vez, lo hace el dueño del canal)

El publicador necesita tres secretos en GitHub (Settings → Secrets and variables → Actions):
`YOUTUBE_CLIENT_ID`, `YOUTUBE_CLIENT_SECRET` y `YOUTUBE_REFRESH_TOKEN`.

1. **Proyecto de Google Cloud propio de Moneybaby** (no compartir con ninguna otra marca; la cuota de 10.000 unidades diarias es por proyecto). Activar «YouTube Data API v3».
2. **Pantalla de consentimiento OAuth** y credencial «ID de cliente OAuth» de tipo aplicación web. Importante: si la aplicación se queda en estado «Prueba», el token de refresco caduca a los 7 días; para un token duradero hay que pasarla a «En producción» (aparecerá el aviso de aplicación no verificada, que es normal para uso propio).
3. **Generar el token de refresco** con el alcance de YouTube. **Al dar el permiso hay que elegir el canal Moneybaby** (@moneybabykids), no otra cuenta ni otro canal: el 22/11/2026 otro proyecto falló por dar el permiso con la cuenta equivocada.
4. Comprobarlo sin subir nada: `python3 herramientas/youtube.py comprobar` debe devolver el canal Moneybaby.

Las contraseñas y los códigos los introduce siempre el dueño; nadie más los escribe.
