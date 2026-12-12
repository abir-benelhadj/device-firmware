import asyncio
import sys
import json
import httpx
from mcp import Client, StdioServerParameters

# Adresse du serveur Ollama et modèle IA utilisé
OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL = "qwen3:1.7b"

# Association des actions aux méthodes et routes HTTP
ACTIONS = {
    "allumer_led": ("POST", "/api/led/on"),
    "eteindre_led": ("POST", "/api/led/off"),
    "etat_led": ("GET", "/api/led/status"),
    "veille": ("POST", "/api/core/sleep"),
    "reveil": ("POST", "/api/core/wakeup"),
    "etat_carte": ("GET", "/api/core/sleep")
}

# Instructions données au modèle IA
# Elles définissent son rôle et les actions disponibles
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

# Format JSON attendu dans la réponse de l'IA
# Le modèle doit choisir parmi les actions autorisées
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

    # Configuration du serveur MCP local
    serveur = StdioServerParameters(
        command=sys.executable,
        args=["src/ai/mcp/server.py"]
    )

    # Initialisation de l'historique de conversation
    historique = [
        {"role": "system", "content": PROMPT}
    ]

    # Ouverture de la communication avec le serveur MCP
    async with Client(serveur) as client:

        print("Agent IoT pret !")

        # Boucle permettant de dialoguer avec l'utilisateur
        while True:
            question = input("\nVous : ").strip()

            # Arrêt du programme
            if question.lower() == "exit":
                break

            # Ignorer les demandes vides
            if not question:
                continue

            # Conservation de la demande dans l'historique
            historique.append({
                "role": "user",
                "content": question
            })

            try:
                # Envoi de la conversation au modèle Ollama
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

                # Vérification du succès de la requête
                reponse.raise_for_status()

                # Conversion de la réponse IA en objet Python
                decision = json.loads(
                    reponse.json()["message"]["content"]
                )

                # Récupération de l'action choisie par l'IA
                action = decision["action"]

                if action in ACTIONS:

                    # Récupération de la méthode et de la route HTTP
                    methode, route = ACTIONS[action]

                    print("MCP :", methode, route)

                    # Appel de l'outil MCP générique
                    # Le serveur MCP transmet la requête à l'ESP32
                    resultat = await client.call_tool(
                        "requete_esp32",
                        {
                            "methode": methode,
                            "route": route
                        }
                    )

                    # Vérification des erreurs MCP
                    if resultat.is_error:
                        raise RuntimeError(
                            str(resultat.content)
                        )

                    # Lecture de la réponse réelle de l'ESP32
                    donnees = json.loads(
                        resultat.content[0].text
                    )

                    # Construction d'une réponse compréhensible
                    # à partir de l'état réel retourné par la carte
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

                # Réponse sans envoyer de commande à l'ESP32
                elif action in ["clarification", "discussion"]:
                    message = decision["message"]

                else:
                    message = "Action non reconnue."

            # Gestion des erreurs de communication
            except Exception as erreur:
                message = f"Erreur : {erreur}"

            # Affichage de la réponse à l'utilisateur
            print("IA :", message)

            # Conservation de la réponse dans l'historique
            historique.append({
                "role": "assistant",
                "content": message
            })


# Lancement du programme asynchrone
asyncio.run(main())