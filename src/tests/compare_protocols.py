# Comparaison des protocoles HTTP, CoAP et MQTT
# Ce script correspond à la première version du projet,
# dans laquelle les trois protocoles fonctionnent sur demande.
#
# Avec la nouvelle version autonome de MQTT, une publication
# peut arriver sans requête préalable.
# Ce script est donc conservé pour expliquer nos anciens résultats.
#
# Pour les nouvelles mesures HTTP et CoAP,
# on utilise le script compare_http_coap.py.
# Pour MQTT autonome, on analyse les transmissions avec tcpdump.
import asyncio
import time
import threading
import httpx
import aiocoap
import paho.mqtt.client as mqtt

# Événements permettant d'attendre la connexion
# et la réception d'une réponse MQTT
mqtt_ready = threading.Event()
mqtt_response = threading.Event()

# ---------- Configuration MQTT ----------

# Abonnement au topic de réponse après la connexion
def on_connect(client, userdata, flags, reason_code, properties):
    if reason_code == 0:
        client.subscribe("iot/luminosity")

# Confirmation de l'abonnement
def on_subscribe(client, userdata, mid, reason_codes, properties):
    mqtt_ready.set()

# Signalement de la réception d'un message
def on_message(client, userdata, message):
    mqtt_response.set()


async def main():

    # Initialisation du client CoAP
    coap = await aiocoap.Context.create_client_context()

    # Initialisation du client MQTT
    mqtt_client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    mqtt_client.on_connect = on_connect
    mqtt_client.on_subscribe = on_subscribe
    mqtt_client.on_message = on_message

    # Connexion au broker Mosquitto installé sur le Mac
    mqtt_client.connect("192.168.4.2", 1883)

    # Gestion des messages MQTT en arrière-plan
    mqtt_client.loop_start()

    try:
        # Attendre la confirmation de l'abonnement MQTT
        if not mqtt_ready.wait(5):
            raise TimeoutError("Connexion MQTT impossible")

        # Listes contenant les temps de réponse
        http_times = []
        coap_times = []
        mqtt_times = []

        # Initialisation du client HTTP
        async with httpx.AsyncClient() as http:

            # Dix mesures pour chaque protocole
            for i in range(10):

                # ---------- Test HTTP ----------

                # Démarrage du chronomètre
                start = time.perf_counter()

                # Demande de luminosité
                response = await http.get(
                    "http://192.168.4.1/api/luminosity"
                )
                response.raise_for_status()

                # Calcul de la durée en millisecondes
                duration = (time.perf_counter() - start) * 1000
                http_times.append(duration)
                print(f"HTTP {i+1}: {duration:.2f} ms")

                # ---------- Test CoAP ----------

                # Préparation de la requête GET
                request = aiocoap.Message(
                    code=aiocoap.GET,
                    uri="coap://192.168.4.1/api/luminosity"
                )

                # Mesure du temps entre l'envoi et la réponse
                start = time.perf_counter()

                response = await asyncio.wait_for(
                    coap.request(request).response, timeout=5
                )

                duration = (time.perf_counter() - start) * 1000
                coap_times.append(duration)
                print(f"CoAP {i+1}: {duration:.2f} ms")

                # ---------- Test MQTT ----------

                # Réinitialisation de l'événement de réception
                mqtt_response.clear()

                # Envoi d'une demande de luminosité
                start = time.perf_counter()
                mqtt_client.publish("iot/luminosity/request", "get")

                # Attente de la réponse du capteur
                if not mqtt_response.wait(5):
                    raise TimeoutError("Aucune reponse MQTT")

                # Calcul du temps de réponse MQTT
                duration = (time.perf_counter() - start) * 1000
                mqtt_times.append(duration)
                print(f"MQTT {i+1}: {duration:.2f} ms")

                # Pause entre deux séries de mesures
                print()
                await asyncio.sleep(0.5)

        # ---------- Résultats ----------

        # Calcul de la moyenne des dix mesures
        print("--- RESULTATS ---")
        print(f"Moyenne HTTP : {sum(http_times)/10:.2f} ms")
        print(f"Moyenne CoAP : {sum(coap_times)/10:.2f} ms")
        print(f"Moyenne MQTT : {sum(mqtt_times)/10:.2f} ms")

    finally:
        # Fermeture des connexions à la fin des tests
        mqtt_client.disconnect()
        mqtt_client.loop_stop()
        await coap.shutdown()


# Lancement du programme
asyncio.run(main())