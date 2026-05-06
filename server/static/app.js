require("./events/coin_price_pb.js")

const CoinPrice = proto.lab4.CoinPrice;

const WEB_SOCKET_URL = "ws://localhost:7443"

let logPerCurrency = {}

function subscribe() {
	console.log("trying to connect or something");
	let logs = document.getElementById("logs")

	let access_token_cookie = document.cookie.split(";").find((v) => v.trim().startsWith("access_token="))
	if (access_token_cookie === undefined) {
		console.log("No access token")
		return;
	}

	let access_token = access_token_cookie.replace("access_token=", "").trim()

    let sock = new WebSocket(`${WEB_SOCKET_URL}/ws?access_token=${access_token}`);
	sock.binaryType = "arraybuffer"

    sock.onopen = function(e) {
        console.log("connected i guess");
    };

    sock.onmessage = function(e) {
		try {
			let coinPrice = CoinPrice.deserializeBinary(e.data)
			let coinName = coinPrice.getCoinname()
			let price = coinPrice.getPrice()

			let log = logPerCurrency[coinName]
			if (log === undefined) {
				log = document.createElement("p")
				logPerCurrency[coinName] = log;
				logs.appendChild(log)
			}

			log.innerHTML = `<p>${coinName} - ${price}</p>`
		} catch (e) {
			console.log(`failed to parse message: ${e}`)
		}
    };

    sock.onerror = function(e) {
        console.log("error:", e);
    };

    sock.onclose = function() {
        console.log("closed");
    };
}

document.addEventListener("DOMContentLoaded", (event) => {
	let subButton = document.getElementById("sub")
	subButton.addEventListener("click", (event) => subscribe());
})
