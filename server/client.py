from websockets.sync.client import connect


def hello():
    with connect("wss://localhost:6000") as websocket:
        websocket.send("Hello world!")
        message = websocket.recv()
        print(f"Received: {message}")


hello()
