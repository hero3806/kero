import aiohttp


async def get_mods(query: str | None = None):
        params = {
            "facets": '[["project_type:mod"]]',
            "limit": 30,
        }

        if query is not None:
            params["query"] = query

        async with aiohttp.ClientSession() as session:
            async with session.get(
                "https://api.modrinth.com/v2/search",
                params=params,
                headers={"User-Agent": "Kero/1.0"}
            ) as response:
                response.raise_for_status()
                data = await response.json()
                
        return data["hits"]
    
async def get_modpacks(query: str | None = None):
    params = {
        "facets": '[["project_type:modpack"]]',
        "limit": 30,
    }

    if query is not None:
        params["query"] = query

    async with aiohttp.ClientSession() as session:
        async with session.get(
            "https://api.modrinth.com/v2/search",
            params=params,
            headers={"User-Agent": "Kero/1.0"}
        ) as response:
            response.raise_for_status()
            data = await response.json()
            
    return data["hits"]