const WEB_SOCKET_URL = "ws://localhost:7443"

function subscribe() {
	console.log("trying to connect or something");

	let access_token_cookie = document.cookie.split(";").find((v) => v.trim().startsWith("access_token="))
	if (access_token_cookie === undefined) {
		console.log("No access token")
		return;
	}

	let access_token = access_token_cookie.replace("access_token=", "").trim()

    let sock = new WebSocket(`${WEB_SOCKET_URL}/ws?access_token=${access_token}`);

    sock.onopen = function(e) {
        console.log("connected i guess");
        document.getElementById("log").innerHTML += "<p>CONNECTED</p>";

		sock.send("fuck")
    };

    sock.onmessage = function(e) {
        console.log("got stuff:", e.data);

        var d = document.getElementById("log");
        d.innerHTML += "<p>" + e.data + "</p>";
    };

    sock.onerror = function(e) {
        console.log("something broke", e);
    };

    sock.onclose = function() {
        console.log("rip connection");
        document.getElementById("log").innerHTML += "<p>DISCONNECTED</p>";
    };
}

document.addEventListener("DOMContentLoaded", (event) => {
	let subButton = document.getElementById("sub")

	console.log(subButton)
	subButton.addEventListener("click", (event) => subscribe());
})
