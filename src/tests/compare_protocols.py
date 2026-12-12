import asyncio
import time
import threading
import httpx
import aiocoap
import paho.mqtt.client as mqtt

mqtt_ready = threading.Event()
mqtt_response = threading.Event()

# Configuration MQTT

def on_connect(client, userdata, flags, reason_code, properties):
    if reason_code == 0:
        client.subscribe("iot/luminosity")

def on_subscribe(client, userdata, mid, reason_codes, properties):
    mqtt_ready.set()

def on_message(client, userdata, message):
    mqtt_response.set()

async def main():
    coap = await aiocoap.Context.create_client_context()

    mqtt_client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    mqtt_client.on_connect = on_connect
    mqtt_client.on_subscribe = on_subscribe
    mqtt_client.on_message = on_message

    mqtt_client.connect("192.168.4.2", 1883)
    mqtt_client.loop_start()

    try:
        if not mqtt_ready.wait(5):
            raise TimeoutError("Connexion MQTT impossible")

        http_times = []
        coap_times = []
        mqtt_times = []

        async with httpx.AsyncClient() as http:
            for i in range(10):

                # HTTP
                start = time.perf_counter()
                response = await http.get(
                    "http://192.168.4.1/api/luminosity"
                )
                response.raise_for_status()
                duration = (time.perf_counter() - start) * 1000
                http_times.append(duration)
                print(f"HTTP {i+1}: {duration:.2f} ms")

                # CoAP
                request = aiocoap.Message(
                    code=aiocoap.GET,
                    uri="coap://192.168.4.1/api/luminosity"
                )

                start = time.perf_counter()
                response = await asyncio.wait_for(
                    coap.request(request).response, timeout=5
                )
                duration = (time.perf_counter() - start) * 1000
                coap_times.append(duration)
                print(f"CoAP {i+1}: {duration:.2f} ms")

                # MQTT
                mqtt_response.clear()
                start = time.perf_counter()
                mqtt_client.publish("iot/luminosity/request", "get")

                if not mqtt_response.wait(5):
                    raise TimeoutError("Aucune reponse MQTT")

                duration = (time.perf_counter() - start) * 1000
                mqtt_times.append(duration)
                print(f"MQTT {i+1}: {duration:.2f} ms")

                print()
                await asyncio.sleep(0.5)

        print("--- RESULTATS ---")
        print(f"Moyenne HTTP : {sum(http_times)/10:.2f} ms")
        print(f"Moyenne CoAP : {sum(coap_times)/10:.2f} ms")
        print(f"Moyenne MQTT : {sum(mqtt_times)/10:.2f} ms")

    finally:
        mqtt_client.disconnect()
        mqtt_client.loop_stop()
        await coap.shutdown()

asyncio.run(main())