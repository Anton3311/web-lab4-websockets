import jwt
import os
import requests


STATUS_UNAUTHORIZED = 401

OPEN_ID_ENDPOINT = "https://localhost:10443"
CLIENT_ID = "f29823f947eb46c5262f"
CLIENT_SECRET = "b2ac641670d412ea72d4be4611b6c5af84325f8e"


def decode_jwt(token):
    try:
        root_ca = os.environ.get("ROOT_CA")
        casdoor_config = requests.get(f"{OPEN_ID_ENDPOINT}/.well-known/openid-configuration",
                                      verify=root_ca).json()

        # casdoor returns urls with http not https,
        # even if it is configured to use https
        jwks_uri = casdoor_config["jwks_uri"].replace("http", "https")
        jwks = requests.get(jwks_uri, verify=root_ca).json()

        header = jwt.get_unverified_header(token)

        keys = jwks["keys"]
        matching_key = None
        for key in keys:
            if key["kid"] == header["kid"]:
                matching_key = key

        if matching_key is None:
            raise Exception("No matching key")

        public_key = jwt.algorithms.RSAAlgorithm.from_jwk(key)

        decoded = jwt.decode(
                token,
                public_key,
                algorithms=key["alg"],
                audience=CLIENT_ID)

        return decoded
    except Exception as e:
        raise Exception("Failed to retrieve jwt public keys", e)
