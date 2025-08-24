import aiohttp
import asyncio

async def post_adv():
    async with aiohttp.ClientSession() as session:
        response = await session.post("http://127.0.0.1:8080/adv",
                                      json={"header":"SALE GARAGE",
                                      "description":"There's a possum inside!",
                                            "owner":"Gogi"})
        print(response.status)
        print(await response.json())

async def get_adv():
    async with aiohttp.ClientSession() as session:
        response = await session.get("http://127.0.0.1:8080/adv/30")
        print(response.status)
        print(await response.json())


async def delete_adv():
    async with aiohttp.ClientSession() as session:
        response = await session.delete("http://127.0.0.1:8080/adv/30")
        print(response.status)
        print(await response.json())


asyncio.run(post_adv())
asyncio.run(get_adv())
asyncio.run(delete_adv())