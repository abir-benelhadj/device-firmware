from mcp.server.mcpserver import MCPServer
import httpx

mcp = MCPServer("ESP32-IoT")

ESP32_URL = "http://192.168.4.1"


@mcp.tool()
def requete_esp32(methode: str, route: str) -> dict:
    """Envoie une requête HTTP GET ou POST vers l'ESP32."""

    if methode.upper() not in ["GET", "POST"]:
        raise ValueError("Méthode non autorisée")

    if not route.startswith("/api/"):
        raise ValueError("Route non autorisée")

    reponse = httpx.request(
        methode.upper(),
        ESP32_URL + route,
        timeout=5
    )

    reponse.raise_for_status()
    return reponse.json()


if __name__ == "__main__":
    mcp.run(transport="stdio")