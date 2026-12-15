from typing import overload

import aiohttp

import json

api = "https://api.modrinth.com/v2"

@overload
async def get_mods(query: str | None = None) -> list[dict]:
    ...

@overload
async def get_mods(*, modpack: dict) -> list[dict] | None:
    ...


async def get_mods(
    query: str | None = None,
    *,
    modpack: dict | None = None
) -> list[dict] | None:

    if modpack is not None:
        if not modpack.get("latest_version"):
            print("[UTILITIES.MINECRAFT.SERVICE.GET_MODS] Invalid dictionary")
            return None

        async with aiohttp.ClientSession() as session:
            async with session.get(
                f"{api}/version/{modpack['latest_version']}",
                headers={"User-Agent": "Kero/1.0"}
            ) as response:
                response.raise_for_status()
                data = await response.json()

        return data["dependencies"]

    params = {
        "facets": '[["project_type:mod"]]',
        "limit": 30,
    }

    if query is not None:
        params["query"] = query

    async with aiohttp.ClientSession() as session:
        async with session.get(
            f"{api}/search",
            params=params,
            headers={"User-Agent": "Kero/1.0"}
        ) as response:
            response.raise_for_status()
            data = await response.json()

    return data["hits"]

async def get_projects(mods: list[str]) -> list[dict]:
    async with aiohttp.ClientSession() as session:
        async with session.get(
            f"{api}/projects",
            params={"ids": json.dumps(mods)},
            headers={"User-Agent": "Kero/1.0"}
        ) as response:
            response.raise_for_status()
            return await response.json()
    
    
async def get_modpacks(query: str | None = None):
    params = {
        "facets": '[["project_type:modpack"]]',
        "limit": 30,
    }

    if query is not None:
        params["query"] = query

    async with aiohttp.ClientSession() as session:
        async with session.get(
            f"{api}/search",
            params=params,
            headers={"User-Agent": "Kero/1.0"}
        ) as response:
            response.raise_for_status()
            data = await response.json()
            
    return data["hits"]