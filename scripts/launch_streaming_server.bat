for /f "delims=" %%i in ('mkcert -CAROOT') do set ROOT_CA=%%i\rootCA.pem

python server\streaming_server.py
