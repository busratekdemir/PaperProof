#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
umask 077
host="${1:?Yerel IP gerekli}"
[[ "$host" =~ ^[0-9]+\.[0-9]+\.[0-9]+\.[0-9]+$ ]] || exit 2
mkdir -p .local/tls
cd .local/tls
if [[ ! -s PaperProof-CA.crt || ! -s ca.key ]]; then
  openssl req -x509 -newkey rsa:3072 -nodes -sha256 -days 365     -keyout ca.key -out PaperProof-CA.crt -subj '/CN=PaperProof Local CA'     -addext 'basicConstraints=critical,CA:TRUE,pathlen:0'     -addext 'keyUsage=critical,keyCertSign,cRLSign' >/dev/null 2>&1
fi
if [[ ! -f server.key || "$(cat server.ip 2>/dev/null || true)" != "$host" ]] || ! openssl x509 -checkend 86400 -noout -in server.pem >/dev/null 2>&1; then
  printf 'subjectAltName=IP:%s\nextendedKeyUsage=serverAuth\nbasicConstraints=critical,CA:FALSE\nkeyUsage=critical,digitalSignature,keyEncipherment\n' "$host" > server.ext
  openssl req -new -newkey rsa:2048 -nodes -keyout server.key -out server.csr -subj "/CN=$host" >/dev/null 2>&1
  openssl x509 -req -in server.csr -CA PaperProof-CA.crt -CAkey ca.key -CAcreateserial     -days 30 -sha256 -extfile server.ext -out server.pem >/dev/null 2>&1
  printf '%s\n' "$host" > server.ip
fi
