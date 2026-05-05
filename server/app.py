import ssl
import requests
from flask import Flask, redirect, request, Response, render_template
from auth import OPEN_ID_ENDPOINT, CLIENT_ID, CLIENT_SECRET, decode_jwt


app = Flask(__name__)

STUDENT_NAME = "Anton Plakhotia"
STUDENT_GROUP = "KP-31"

SERVER_PORT = 5000
SERVER_ADDR = "localhost"
SERVER_URL = f"https://{SERVER_ADDR}:{SERVER_PORT}"

LOGIN_CALLBACK_ENDPOINT_NAME = "/login_callback"
LOGIN_CALLBACK_URL = f"{SERVER_URL}{LOGIN_CALLBACK_ENDPOINT_NAME}"

STATUS_UNAUTHORIZED = 401


@app.route("/user-info")
def user_info():
    access_token = request.cookies.get("access_token")
    if access_token is None:
        page = render_template("unauthorized.html",
                               server_url=f"{SERVER_URL}/login")

        return Response(page, STATUS_UNAUTHORIZED)

    claims = decode_jwt(access_token)
    name = claims["name"]

    return render_template("user_info.html",
                           name=name,
                           student_name=STUDENT_NAME,
                           student_group=STUDENT_GROUP)


@app.route(LOGIN_CALLBACK_ENDPOINT_NAME)
def login_callback():
    code = request.args.get("code")

    redirect_uri = f"{SERVER_URL}/user-info"

    data = {
            "grant_type": "authorization_code",
            "code": code,
            "client_id": CLIENT_ID,
            "client_secret": CLIENT_SECRET,
            "redirect_uri": redirect_uri,
    }

    response = requests.post(
            f"{OPEN_ID_ENDPOINT}/api/login/oauth/access_token",
            json=data)

    if response.ok:
        json_response = response.json()
        access_token = json_response["access_token"]

        response = redirect(redirect_uri, 200)
        response.headers["Authorization"] = "Bearer " + access_token
        response.set_cookie(f"access_token={access_token}; Path=/")
        return response

    return Response("Unauthorized", STATUS_UNAUTHORIZED)


@app.route("/login")
def loign():
    url = f"{OPEN_ID_ENDPOINT}/login/oauth/authorize?client_id={CLIENT_ID}&response_type=code&redirect_uri={LOGIN_CALLBACK_URL}&scope=openid profile email"
    return redirect(url)


if __name__ == '__main__':
    context = ssl.SSLContext(ssl.PROTOCOL_TLSv1_2)
    context.load_cert_chain("cert.pem", "key.pem")

    app.run(SERVER_ADDR, SERVER_PORT, ssl_context=context)
