import asyncio
import time
import httpx
import aiocoap

async def main():
    coap = await aiocoap.Context.create_client_context()

    async with httpx.AsyncClient() as http:
        http_times = []
        coap_times = []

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
            response = await coap.request(request).response
            duration = (time.perf_counter() - start) * 1000
            coap_times.append(duration)
            print(f"CoAP {i+1}: {duration:.2f} ms")

            await asyncio.sleep(0.5)

        print("\n--- RESULTATS ---")
        print(f"Moyenne HTTP : {sum(http_times)/10:.2f} ms")
        print(f"Moyenne CoAP : {sum(coap_times)/10:.2f} ms")

    await coap.shutdown()

asyncio.run(main())