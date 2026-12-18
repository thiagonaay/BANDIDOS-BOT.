import os
import discord
from discord import app_commands
from discord.ext import commands
from datetime import datetime, timezone

TOKEN = os.getenv("DISCORD_TOKEN")
GUILD_ID = os.getenv("GUILD_ID")  # Opcional: ID del servidor para registrar comandos más rápido.

intents = discord.Intents.default()
intents.members = True

class BandidosBot(commands.Bot):
    def __init__(self):
        super().__init__(command_prefix="!", intents=intents)

    async def setup_hook(self):
        if GUILD_ID and GUILD_ID.isdigit():
            guild = discord.Object(id=int(GUILD_ID))
            self.tree.copy_global_to(guild=guild)
            await self.tree.sync(guild=guild)
            print(f"Comandos sincronizados en el servidor {GUILD_ID}.")
        else:
            await self.tree.sync()
            print("Comandos globales sincronizados. Pueden tardar un rato en aparecer.")

bot = BandidosBot()

def duracion(fecha: datetime) -> str:
    ahora = datetime.now(timezone.utc)
    segundos = max(0, int((ahora - fecha).total_seconds()))
    dias_totales = segundos // 86400
    anios, resto = divmod(dias_totales, 365)
    meses, dias = divmod(resto, 30)
    partes = []
    if anios:
        partes.append(f"{anios} año{'s' if anios != 1 else ''}")
    if meses:
        partes.append(f"{meses} mes{'es' if meses != 1 else ''}")
    if dias or not partes:
        partes.append(f"{dias} día{'s' if dias != 1 else ''}")
    return ", ".join(partes)

def fecha_discord(fecha: datetime) -> str:
    marca = int(fecha.timestamp())
    return f"<t:{marca}:D> (<t:{marca}:R>)"

tiempo = app_commands.Group(name="tiempo", description="Consulta la antigüedad de miembros del servidor")

@tiempo.command(name="yo", description="Mira cuánto tiempo llevas en este servidor")
async def tiempo_yo(interaction: discord.Interaction):
    if interaction.guild is None or interaction.user.joined_at is None:
        await interaction.response.send_message("No pude consultar tu fecha de ingreso.", ephemeral=True)
        return
    fecha = interaction.user.joined_at
    embed = discord.Embed(
        title="⏳ Tu antigüedad en el servidor",
        description=f"{interaction.user.mention} llevas **{duracion(fecha)}** en el servidor.",
        color=discord.Color.blurple()
    )
    embed.add_field(name="Entraste", value=fecha_discord(fecha), inline=False)
    await interaction.response.send_message(embed=embed)

@tiempo.command(name="usuario", description="Consulta cuánto lleva otro miembro en el servidor")
@app_commands.describe(miembro="Persona cuya antigüedad quieres consultar")
async def tiempo_usuario(interaction: discord.Interaction, miembro: discord.Member):
    if miembro.joined_at is None:
        await interaction.response.send_message("No pude consultar la fecha de ingreso de esa persona.", ephemeral=True)
        return
    embed = discord.Embed(
        title="⏳ Antigüedad del miembro",
        description=f"{miembro.mention} lleva **{duracion(miembro.joined_at)}** en el servidor.",
        color=discord.Color.blurple()
    )
    embed.add_field(name="Entró", value=fecha_discord(miembro.joined_at), inline=False)
    await interaction.response.send_message(embed=embed)

@tiempo.command(name="todos", description="Muestra los miembros con más antigüedad en el servidor")
async def tiempo_todos(interaction: discord.Interaction):
    if interaction.guild is None:
        await interaction.response.send_message("Este comando solo funciona dentro de un servidor.", ephemeral=True)
        return
    await interaction.response.defer()
    miembros = []
    try:
        async for miembro in interaction.guild.fetch_members(limit=None):
            if not miembro.bot and miembro.joined_at is not None:
                miembros.append(miembro)
    except discord.Forbidden:
        await interaction.followup.send(
            "No tengo permiso para consultar la lista de miembros. Revisa que **Server Members Intent** esté activado en Discord Developer Portal."
        )
        return
    miembros.sort(key=lambda m: m.joined_at or datetime.max.replace(tzinfo=timezone.utc))
    if not miembros:
        await interaction.followup.send("No encontré miembros para mostrar.")
        return
    lineas = [
        f"**{i}.** {m.display_name} — {duracion(m.joined_at)}"
        for i, m in enumerate(miembros[:25], start=1)
    ]
    extra = f"\n\nMostrando los primeros 25 de {len(miembros)} miembros." if len(miembros) > 25 else ""
    embed = discord.Embed(
        title="📜 Antigüedad de los miembros",
        description="\n".join(lineas) + extra,
        color=discord.Color.blurple()
    )
    await interaction.followup.send(embed=embed)

bot.tree.add_command(tiempo)

@bot.tree.command(name="top-tiempo", description="Ranking de los miembros más antiguos del servidor")
async def top_tiempo(interaction: discord.Interaction):
    if interaction.guild is None:
        await interaction.response.send_message("Este comando solo funciona dentro de un servidor.", ephemeral=True)
        return
    await interaction.response.defer()
    miembros = []
    try:
        async for miembro in interaction.guild.fetch_members(limit=None):
            if not miembro.bot and miembro.joined_at is not None:
                miembros.append(miembro)
    except discord.Forbidden:
        await interaction.followup.send(
            "No tengo permiso para consultar la lista de miembros. Activa **Server Members Intent** en Discord Developer Portal."
        )
        return
    miembros.sort(key=lambda m: m.joined_at or datetime.max.replace(tzinfo=timezone.utc))
    if not miembros:
        await interaction.followup.send("Todavía no hay miembros para incluir en el ranking.")
        return
    lineas = [
        f"**{i}.** {m.display_name} — {duracion(m.joined_at)}"
        for i, m in enumerate(miembros[:10], start=1)
    ]
    embed = discord.Embed(
        title="🏆 TOP de antigüedad — BANDIDOS",
        description="\n".join(lineas),
        color=discord.Color.gold()
    )
    await interaction.followup.send(embed=embed)

@bot.event
async def on_ready():
    print(f"BANDIDOS BOT conectado como {bot.user}.")

if not TOKEN:
    raise RuntimeError("Falta DISCORD_TOKEN. Agrégalo en Secrets de Replit; nunca lo publiques.")
bot.run(TOKEN)
