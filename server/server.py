import ssl
import asyncio
from websockets.asyncio.server import serve


async def echo(websocket):
    print("got connection")
    async for message in websocket:
        await websocket.send(message)


async def main():
    ssl_context = ssl.SSLContext(ssl.PROTOCOL_TLSv1_2)
    ssl_context.load_cert_chain("server/cert.pem", "server/key.pem")

    async with serve(echo, "localhost", 7443) as server:
        await server.serve_forever()


if __name__ == '__main__':
    asyncio.run(main())
