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

    sock.onopen = function(e) {
        console.log("connected i guess");

		sock.send("fuck")
    };

    sock.onmessage = function(e) {
		try {
			let parsedJson = JSON.parse(e.data)
			let currency = parsedJson.s
			let price = parsedJson.r;

			let log = logPerCurrency[currency]
			if (log === undefined) {
				log = document.createElement("p")
				logPerCurrency[currency] = log;
				logs.appendChild(log)
			}

			log.innerHTML = `<p>${currency} - ${price}</p>`
		} catch {
			console.log("failed to parse message")
		}
    };

    sock.onerror = function(e) {
        console.log("error:", e);
    };

    sock.onclose = function() {
        console.log("closed:", e);
    };
}

document.addEventListener("DOMContentLoaded", (event) => {
	let subButton = document.getElementById("sub")
	subButton.addEventListener("click", (event) => subscribe());
})
