import ssl
import asyncio
import json
import random
from websockets.asyncio.server import serve, broadcast
from websockets.asyncio.client import connect
from websockets.http11 import Response
from websockets.datastructures import Headers
from urllib.parse import urlparse, parse_qs
from auth import decode_jwt, STATUS_UNAUTHORIZED
import events.coin_price_pb2


CURRENCY_NAMES = ["btc", "eth", "bnb", "sol", "xrp", "ada",
                  "trx"]
BINANCE_STREAM_API_URL = "wss://stream.binance.com:9443/ws"

ACTIVE_CONNECTIONS = []


def currency_name_to_stream_name(currency: str) -> str:
    return f"{currency}usdc@referencePrice"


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

        event = json.loads(message)
        event_type = event.get("e")

        try:
            if event_type == "referencePrice":
                coin_price = events.coin_price_pb2.CoinPrice()
                coin_price.coinName = event["s"]
                coin_price.price = float(event["r"])

                # why a method for binary serialization is called `SerializeToString` huh?
                serialized_message = coin_price.SerializeToString()
                broadcast(ACTIVE_CONNECTIONS, serialized_message)
        except Exception as e:
            print(e)


async def process_request(connection, request):
    parsed_url = urlparse(request.path)
    access_token = parse_qs(parsed_url.query).get("access_token")

    if access_token is None:
        print("Access toke not provided")
        return Response(STATUS_UNAUTHORIZED, "Access token not provided", Headers())

    try:
        decode_jwt(access_token[0])
        return None
    except Exception:
        print("Invalid access token")
        return Response(STATUS_UNAUTHORIZED, "Invalid access token", Headers())


async def run_streaming_server(binance_client):
    ssl_context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    ssl_context.load_cert_chain("server/cert.pem", "server/key.pem")

    async with serve(handler,
                     "localhost",
                     7443,
                     process_request=process_request) as server:

        print("waiting")

        await asyncio.gather(
            stream(binance_client, server),
            server.serve_forever())


async def run_client():
    async with connect(BINANCE_STREAM_API_URL) as binance_client:
        print("connected to binance")

        k = 5

        print(f"selecting {k} currencies")
        selected_currencies = random.sample(CURRENCY_NAMES, k)
        print(f"selected: {selected_currencies}")
        stream_names = map(currency_name_to_stream_name, selected_currencies)

        print("subscribing")
        for index, stream_name in enumerate(stream_names):
            await binance_client.send(json.dumps({
                "method": "SUBSCRIBE",
                "params": [stream_name],
                "id": index,
            }))

        await run_streaming_server(binance_client)


if __name__ == '__main__':
    asyncio.run(run_client())
