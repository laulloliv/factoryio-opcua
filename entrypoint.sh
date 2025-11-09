#!/usr/bin/env bash
set -e

CERTS_DIR="/certificates"
APP_URI="urn:factoryio:opcua:server"
EXTRA_DNS="server-opcua,host.docker.internal"

mkdir -p "$CERTS_DIR"
HOSTNAME_NOW="$(hostname)"

SAN_LIST="DNS:localhost,IP:127.0.0.1,DNS:${HOSTNAME_NOW},URI:${APP_URI}"
if [ -n "$EXTRA_DNS" ]; then
  IFS=',' read -ra arr <<< "$EXTRA_DNS"
  for d in "${arr[@]}"; do
    SAN_LIST="${SAN_LIST},DNS:${d}"
  done
fi

if [ ! -f "$CERTS_DIR/server_key.pem" ] || [ ! -f "$CERTS_DIR/server_cert.pem" ]; then
  echo "[entrypoint] Creating certificates with SAN: ${SAN_LIST}"
  openssl genrsa -out "$CERTS_DIR/server_key.pem" 2048
  openssl req -x509 -new -nodes -key "$CERTS_DIR/server_key.pem" -sha256 -days 3650 \
    -out "$CERTS_DIR/server_cert.pem" -subj "/CN=FactoryIO_OPC_Server" \
    -addext "subjectAltName=${SAN_LIST}"
fi

exec "$@"
