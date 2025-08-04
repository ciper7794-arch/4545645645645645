import discord
from discord.ext import commands
from discord import app_commands
import json
import os

intents = discord.Intents.default()
intents.guilds = True
intents.members = True
intents.messages = True
intents.message_content = True

TOKEN = os.getenv("DISCORD_TOKEN")
GUILD_ID = int(os.getenv("GUILD_ID"))

bot = commands.Bot(command_prefix="!", intents=intents)
tree = bot.tree

def load_questions():
    if not os.path.exists("questions.json"):
        with open("questions.json", "w") as f:
            json.dump([], f)
    with open("questions.json", "r") as f:
        return json.load(f)

def save_questions(questions):
    with open("questions.json", "w") as f:
        json.dump(questions, f, indent=2)

questions = load_questions()
log_channel_id = None

@bot.event
async def on_ready():
    await tree.sync(guild=discord.Object(id=GUILD_ID))
    print(f"Bot ist online als {bot.user}")

@tree.command(name="setlog", description="Setzt den Log-Channel", guild=discord.Object(id=GUILD_ID))
@app_commands.checks.has_permissions(administrator=True)
async def setlog(interaction: discord.Interaction, channel: discord.TextChannel):
    global log_channel_id
    log_channel_id = channel.id
    await interaction.response.send_message(f"Log-Channel gesetzt: {channel.mention}", ephemeral=True)

@tree.command(name="frage_hinzufuegen", description="Fügt eine Bewerbungsfrage hinzu", guild=discord.Object(id=GUILD_ID))
@app_commands.checks.has_permissions(administrator=True)
async def frage_hinzufuegen(interaction: discord.Interaction, frage: str):
    questions.append(frage)
    save_questions(questions)
    await interaction.response.send_message("Frage hinzugefügt.", ephemeral=True)

@tree.command(name="fragen_anzeigen", description="Zeigt alle Bewerbungsfragen", guild=discord.Object(id=GUILD_ID))
async def fragen_anzeigen(interaction: discord.Interaction):
    if not questions:
        await interaction.response.send_message("Keine Fragen vorhanden.", ephemeral=True)
        return
    msg = "\n".join(f"{i+1}. {q}" for i, q in enumerate(questions))
    await interaction.response.send_message(f"Aktuelle Fragen:\n{msg}", ephemeral=True)

bot.run(TOKEN)