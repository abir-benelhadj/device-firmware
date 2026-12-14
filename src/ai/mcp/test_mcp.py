import asyncio
import sys
from mcp import Client, StdioServerParameters


async def main():

    # Configuration du serveur MCP local
    serveur = StdioServerParameters(
        command=sys.executable,
        args=["src/ai/mcp/server.py"]
    )

    # Connexion du client au serveur MCP
    async with Client(serveur) as client:

        # Test de l'outil MCP générique
        # Envoi d'une requête POST pour allumer la LED
        resultat = await client.call_tool(
            "requete_esp32",
            {
                "methode": "POST",
                "route": "/api/led/on"
            }
        )

        # Affichage de la réponse retournée par l'ESP32
        print(resultat)


# Lancement du programme asynchrone
asyncio.run(main())