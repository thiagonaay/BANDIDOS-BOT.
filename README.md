# BANDIDOS BOT

Bot de Discord que consulta la antigüedad de los miembros usando la fecha real en que entraron al servidor (`joined_at`). No mide tiempo en canales de voz.

## Comandos

Discord requiere elegir una subopción para los comandos agrupados:

- `/tiempo yo` — tu antigüedad.
- `/tiempo usuario` — selecciona un miembro para consultar su antigüedad.
- `/tiempo todos` — lista hasta 25 miembros, desde el más antiguo.
- `/top-tiempo` — ranking de los 10 miembros más antiguos.

Los bots se excluyen del listado y del ranking.

## Preparación en Replit

1. Crea un proyecto Python y sube `main.py` y `requirements.txt`.
2. En **Tools / Secrets** (o **Secrets**) crea `DISCORD_TOKEN` y pega allí el token del bot.
3. Opcional: crea `GUILD_ID` con el ID numérico de tu servidor para que los comandos aparezcan más rápido.
4. Ejecuta `python main.py`.

**Nunca pegues el token en el chat, en el código público ni en capturas.** Si se filtra, restablécelo desde Discord Developer Portal.

## Ajustes en Discord Developer Portal

En la aplicación del bot:
- En **Bot**, activa **Server Members Intent**.
- En **OAuth2 / URL Generator**, selecciona los scopes `bot` y `applications.commands`.
- Permisos recomendados: `View Channels`, `Send Messages` y `Embed Links`.
- El bot debe estar invitado al servidor.

## Nota sobre `/tiempo todos`

Discord no permite que un comando raíz `/tiempo` se ejecute sin elegir una opción si se configura como grupo de subcomandos. Por eso se usa `/tiempo yo`, `/tiempo usuario` y `/tiempo todos`. La lista muestra como máximo 25 personas para no exceder el límite de mensajes de Discord.
