import os
import asyncpg

_HOST = os.getenv("DATABASE_HOST")
_PASSWORD = os.getenv("DATABASE_PASSWORD")
_NAME = os.getenv("DATABASE_NAME")
_USER = os.getenv("DATABASE_USER")
_PORT = int(os.getenv("DATABASE_PORT", "5432"))


async def connect() -> asyncpg.Pool:
    return await asyncpg.create_pool(
        host=_HOST,
        port=_PORT,
        user=_USER,
        password=_PASSWORD,
        database=_NAME,
        ssl='require',
    )