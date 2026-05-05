import ssl
import asyncio
import json
from websockets.asyncio.server import serve, broadcast
from websockets.asyncio.client import connect


CURRENCY_NAMES = ["btc"]
BINANCE_STREM_API_URL = "wss://stream.binance.com:9443/ws"

ACTIVE_CONNECTIONS = []


def currency_name_to_stream_name(currency: str) -> str:
    return f"{currency}usdt@referencePrice"


async def handler(websocket):
    try:
        print("got connection")
        ACTIVE_CONNECTIONS.append(websocket)

        async for _ in websocket:
            pass

    finally:
        ACTIVE_CONNECTIONS.remove(websocket)
        print("disconnected")


async def stream(binance_client, server):
    while True:
        message = await binance_client.recv()
        print(f"got message - {message}")

        broadcast(ACTIVE_CONNECTIONS, message)


async def run_streaming_server(binance_client):
    ssl_context = ssl.SSLContext(ssl.PROTOCOL_TLSv1_2)
    ssl_context.load_cert_chain("server/cert.pem", "server/key.pem")

    async with serve(handler,
                     "localhost",
                     7443) as server:

        print("waiting")

        await asyncio.gather(
            stream(binance_client, server),
            server.serve_forever())


async def run_client():
    async with connect(BINANCE_STREM_API_URL) as binance_client:
        print("connected to binance")

        print("selecting currencies")
        selected_currencies = CURRENCY_NAMES
        stream_names = map(currency_name_to_stream_name, selected_currencies)

        print("subscribing")
        for index, stream_name in enumerate(stream_names):
            await binance_client.send(json.dumps({
                "method": "SUBSCRIBE",
                "params": [stream_name],
                "id": index,
            }))

        stop = asyncio.get_running_loop().create_future()
        await run_streaming_server(binance_client)


if __name__ == '__main__':
    asyncio.run(run_client())
