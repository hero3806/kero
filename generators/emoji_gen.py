import asyncio
import os

import discord

from dotenv import load_dotenv
from pathlib import Path

load_dotenv()

TOKEN = os.environ["TOKEN"]

client = discord.Client(intents=discord.Intents.none())


async def generate_emojis():
    base_dir = Path(__file__).resolve().parent.parent
    file_path = os.path.join(base_dir, "structs", "emojis.py")

    os.makedirs(os.path.dirname(file_path), exist_ok=True)

    emojis = await client.fetch_application_emojis()

    with open(file_path, "w", encoding="utf-8") as f:
        f.write("class Emojis:\n")

        for emoji in emojis:
            name = emoji.name.upper()
            value = str(emoji)

            f.write(f"    {name} = {value!r}\n")

    print(f"[GENERATORS.EMOJI_GEN]Generated {len(emojis)} emojis → {file_path}")


async def main():
    try:
        await client.login(TOKEN)
        await generate_emojis()
    finally:
        await client.close()


asyncio.run(main())