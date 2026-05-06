protoc --proto_path=proto --python_out=server\events .\proto\coin_price.proto
protoc --proto_path=proto --js_out=import_style=es6,binary:.\server\static\events .\proto\coin_price.proto
