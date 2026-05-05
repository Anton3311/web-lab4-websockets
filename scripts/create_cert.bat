mkcert -pkcs12 localhost

:: Extract the key from the p12 file
openssl pkcs12 -in localhost.p12 -nocerts -nodes -out key.pem

:: Extract the certificate from the p12 file
openssl pkcs12 -in localhost.p12 -clcerts -nokeys -out cert.pem
