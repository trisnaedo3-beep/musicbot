import os
import discord
from discord.ext import commands
import yt_dlp

TOKEN = os.environ["TOKEN"]
REQUEST_CHANNEL_NAME = "🎼┋request-lagu"

intents = discord.Intents.default()
intents.message_content = True
intents.voice_states = True

bot = commands.Bot(command_prefix="!", intents=intents)
YTDL_OPTIONS = {
    "format": "bestaudio/best",
    "noplaylist": True,
    "quiet": True,
    "default_search": "ytsearch1",
}

FFMPEG_OPTIONS = {
    "before_options": "-reconnect 1 -reconnect_streamed 1 -reconnect_delay_max 5",
    "options": "-vn",
}

@bot.event
async def on_ready():
    print(f"Bot berhasil login sebagai {bot.user}")

@bot.command()
async def join(ctx):
    if not ctx.author.voice:
        await ctx.send("❌ Kamu harus masuk voice channel terlebih dahulu.")
        return

    channel = ctx.author.voice.channel

    if ctx.voice_client is None:
        await channel.connect()
        await ctx.send(f"🎧 Masuk ke **{channel.name}**.")
    else:
        await ctx.voice_client.move_to(channel)
        await ctx.send(f"🎧 Pindah ke **{channel.name}**.")

@bot.command()
async def req(ctx, *, lagu):
    if ctx.channel.name != REQUEST_CHANNEL_NAME:
        await ctx.send(
            f"❌ Request lagu hanya boleh dilakukan di "
            f"#{REQUEST_CHANNEL_NAME}."
        )
        return

    if not ctx.author.voice:
        await ctx.send("❌ Kamu harus masuk voice channel terlebih dahulu.")
        return

    voice = ctx.voice_client

    if voice is None:
        voice = await ctx.author.voice.channel.connect()
    elif voice.channel != ctx.author.voice.channel:
        await voice.move_to(ctx.author.voice.channel)

    if voice.is_playing():
        voice.stop()

    query_lagu = lagu.replace("-", " ")
    query = f"ytsearch1:{query_lagu}"

    try:
        with yt_dlp.YoutubeDL(YTDL_OPTIONS) as ydl:
            info = ydl.extract_info(query, download=False)

        if not info or not info.get("entries"):
            await ctx.send("❌ Lagu tidak ditemukan.")
            return

        info = info["entries"][0]

        audio_url = info["url"]
        title = info.get("title", query_lagu)

        source = discord.FFmpegPCMAudio(
            audio_url,
            **FFMPEG_OPTIONS
        )

        voice.play(
            source,
            after=lambda error: print(f"Pemutaran selesai: {error}")
        )

        await ctx.send(f"🎵 Sekarang memutar: **{title}**")

    except Exception as e:
        print(f"ERROR: {e}")
        await ctx.send(
            "❌ Terjadi kesalahan saat mencari atau memutar lagu."
        )

@bot.command()
async def stop(ctx):
    if ctx.voice_client is None:
        await ctx.send("❌ Bot tidak sedang berada di voice channel.")
        return

    voice = ctx.voice_client

    if voice.is_playing():
        voice.stop()

    await voice.disconnect()

    await ctx.send(
        "⏹️ Musik dihentikan dan bot keluar dari voice channel."
    )

bot.run(os.environ["TOKEN"])
