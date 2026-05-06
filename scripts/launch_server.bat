pushd server

set SSLKEYLOGFILE=E:\server_keylogfile.txt

for /f "delims=" %%i in ('mkcert -CAROOT') do set ROOT_CA=%%i\rootCA.pem

python app.py

popd
