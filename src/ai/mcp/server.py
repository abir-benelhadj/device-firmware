from mcp.server.mcpserver import MCPServer
import httpx

# Création du serveur MCP
mcp = MCPServer("ESP32-IoT")

# Adresse du serveur HTTP de l'ESP32
ESP32_URL = "http://192.168.4.1"

# Déclaration d'un outil MCP générique
# Il peut utiliser différentes routes HTTP de l'ESP32
@mcp.tool()
def requete_esp32(methode: str, route: str) -> dict:
    """Envoie une requête HTTP GET ou POST vers l'ESP32."""

    # Vérification des méthodes HTTP autorisées
    if methode.upper() not in ["GET", "POST"]:
        raise ValueError("Méthode non autorisée")

    # Vérification du préfixe de la route demandée
    if not route.startswith("/api/"):
        raise ValueError("Route non autorisée")

    # Envoi de la requête HTTP vers l'ESP32
    # Temps d'attente maximal de 5 secondes
    reponse = httpx.request(
        methode.upper(),
        ESP32_URL + route,
        timeout=5
    )

    # Vérification du succès de la requête HTTP
    reponse.raise_for_status()

    # Retour de la réponse JSON à l'agent IA via MCP
    return reponse.json()


# Démarrage du serveur MCP
# Communication avec le client MCP via les entrées/sorties standard
if __name__ == "__main__":
    mcp.run(transport="stdio")