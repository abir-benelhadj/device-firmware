import asyncio
import sys
from mcp import Client, StdioServerParameters


async def main():
    serveur = StdioServerParameters(
        command=sys.executable,
        args=["src/ai/mcp/server.py"]
    )

    async with Client(serveur) as client:
        resultat = await client.call_tool(
            "requete_esp32",
            {
                "methode": "POST",
                "route": "/api/led/on"
            }
        )

        print(resultat)


asyncio.run(main())
