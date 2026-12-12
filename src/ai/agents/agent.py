import asyncio
import sys
import json
import httpx
from mcp import Client, StdioServerParameters

OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL = "qwen3:1.7b"

ACTIONS = {
    "allumer_led": ("POST", "/api/led/on"),
    "eteindre_led": ("POST", "/api/led/off"),
    "etat_led": ("GET", "/api/led/status"),
    "veille": ("POST", "/api/core/sleep"),
    "reveil": ("POST", "/api/core/wakeup"),
    "etat_carte": ("GET", "/api/core/sleep")
}

PROMPT = """
Tu es un assistant IoT qui controle un ESP32.

Comprends le francais, meme avec des fautes
d'orthographe, et utilise le contexte de la conversation.

Actions disponibles :
- allumer_led : allumer la lumiere
- eteindre_led : eteindre la lumiere
- etat_led : verifier si la LED est allumee
- veille : rendre la carte inactive
- reveil : rendre la carte active
- etat_carte : consulter l'etat de la carte
- clarification : demander une precision
- discussion : repondre sans action

Si l'utilisateur demande "et la ?", "et maintenant ?"
ou "elle est comment ?", consulte l'etat de la LED
sans modifier son etat.

Les actions differees ne sont pas implementees.
N'invente jamais de reglementation ou de restriction.

Choisis une action adaptee a la demande.
Si la demande est ambigue, demande une precision.
N'invente jamais une action.
Reponds au format JSON avec action et message.
"""

SCHEMA = {
    "type": "object",
    "properties": {
        "action": {
            "type": "string",
            "enum": list(ACTIONS) + [
                "clarification", "discussion"
            ]
        },
        "message": {"type": "string"}
    },
    "required": ["action", "message"]
}


async def main():
    serveur = StdioServerParameters(
        command=sys.executable,
        args=["src/ai/mcp/server.py"]
    )

    historique = [
        {"role": "system", "content": PROMPT}
    ]

    async with Client(serveur) as client:

        print("Agent IoT pret !")

        while True:
            question = input("\nVous : ").strip()

            if question.lower() == "exit":
                break

            if not question:
                continue

            historique.append({
                "role": "user",
                "content": question
            })

            try:
                reponse = httpx.post(
                    OLLAMA_URL,
                    json={
                        "model": MODEL,
                        "messages": historique,
                        "format": SCHEMA,
                        "stream": False,
                        "think": False,
                        "options": {"temperature": 0}
                    },
                    timeout=120
                )

                reponse.raise_for_status()

                decision = json.loads(
                    reponse.json()["message"]["content"]
                )

                action = decision["action"]

                if action in ACTIONS:
                    methode, route = ACTIONS[action]

                    print("MCP :", methode, route)

                    resultat = await client.call_tool(
                        "requete_esp32",
                        {
                            "methode": methode,
                            "route": route
                        }
                    )

                    if resultat.is_error:
                        raise RuntimeError(
                            str(resultat.content)
                        )

                    donnees = json.loads(
                        resultat.content[0].text
                    )

                    if "led" in donnees:
                        if donnees["led"] == "on":
                            message = "La LED est allumee."
                        else:
                            message = "La LED est eteinte."

                    elif "status" in donnees:
                        if donnees["status"] == "active":
                            message = "La carte est active."
                        else:
                            message = "La carte est inactive."

                    else:
                        message = str(donnees)

                elif action in ["clarification", "discussion"]:
                    message = decision["message"]

                else:
                    message = "Action non reconnue."

            except Exception as erreur:
                message = f"Erreur : {erreur}"

            print("IA :", message)

            historique.append({
                "role": "assistant",
                "content": message
            })


asyncio.run(main())