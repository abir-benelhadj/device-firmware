
import asyncio
import time
import httpx
import aiocoap

NB_TESTS = 10

async def main():

    http_times = []
    coap_times = []

    # Initialisation du client CoAP
    context = await aiocoap.Context.create_client_context()

    async with httpx.AsyncClient() as client:

        for i in range(NB_TESTS):

            # Mesure HTTP
            start = time.perf_counter()

            response = await client.get(
                "http://192.168.4.1/api/luminosity"
            )
            response.raise_for_status()

            duration = (time.perf_counter() - start) * 1000
            http_times.append(duration)

            print(f"HTTP {i+1} : {duration:.2f} ms")

            await asyncio.sleep(0.5)

            # Mesure CoAP
            request = aiocoap.Message(
                code=aiocoap.GET,
                uri="coap://192.168.4.1/api/luminosity"
            )

            start = time.perf_counter()

            response = await context.request(request).response

            duration = (time.perf_counter() - start) * 1000
            coap_times.append(duration)

            print(f"CoAP {i+1} : {duration:.2f} ms")

            await asyncio.sleep(0.5)

    # Calcul des moyennes
    http_avg = sum(http_times) / NB_TESTS
    coap_avg = sum(coap_times) / NB_TESTS

    print("\n--- TEMPS MOYENS ---")
    print(f"HTTP : {http_avg:.2f} ms")
    print(f"CoAP : {coap_avg:.2f} ms")

    # Estimation énergétique en mJ
    voltage = 3.3
    current = 0.088

    print("\n--- ENERGIE ESTIMEE ---")
    print(f"HTTP : {voltage * current * http_avg:.2f} mJ")
    print(f"CoAP : {voltage * current * coap_avg:.2f} mJ")

    await context.shutdown()

asyncio.run(main())
