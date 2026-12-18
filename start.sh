#!/usr/bin/env bash
# Native CPU workstation by default. Service state stays inside this checkout.
set -euo pipefail
cd "$(dirname "$0")"
export PYTHONPATH="${PWD}/backend"
export MPLCONFIGDIR="${MPLCONFIGDIR:-$PWD/.local/matplotlib}"
export OMP_NUM_THREADS="${OMP_NUM_THREADS:-2}"
export OPENBLAS_NUM_THREADS="${OPENBLAS_NUM_THREADS:-2}"
export VECLIB_MAXIMUM_THREADS="${VECLIB_MAXIMUM_THREADS:-2}"
umask 077
port="${PAPERPROOF_PORT:-8017}"
host=127.0.0.1
tls=()
case "${1:-}" in
  --docker) exec docker compose up --build ;;
  --lan)
    if [[ -n "${PAPERPROOF_LAN_IP:-}" ]]; then
      host="$PAPERPROOF_LAN_IP"
    else
      interface="$(route -n get default 2>/dev/null | awk '/interface:/ { print $2 }')" || true
      host="$(ipconfig getifaddr "${interface:-en0}" 2>/dev/null || true)"
    fi
    if [[ ! "$host" =~ ^[0-9]+\.[0-9]+\.[0-9]+\.[0-9]+$ ]]; then
      echo "Yerel IPv4 bulunamadı. PAPERPROOF_LAN_IP değişkenini Mac'in yerel IPv4 adresiyle ayarlayın." >&2
      exit 1
    fi
    scripts/tls.sh "$host"
    tls=(--ssl-certfile .local/tls/server.pem --ssl-keyfile .local/tls/server.key)
    if [[ -z "${PAPERPROOF_PASSWORD:-}" ]]; then
      [[ -s .local/tls/password ]] || openssl rand -hex 16 > .local/tls/password
      export PAPERPROOF_PASSWORD="$(cat .local/tls/password)"
    fi
    printf 'Telefon URL: https://%s:%s · Kullanıcı: lab\nCA: %s/.local/tls/PaperProof-CA.crt\nKullanıcı parolası: %s\n' "$host" "$port" "$PWD" "$PAPERPROOF_PASSWORD"
    ;;
  "") ;;
  *) echo "Kullanım: ./start.sh [--lan|--docker]" >&2; exit 2 ;;
esac

mkdir -p .local "$MPLCONFIGDIR"
printf 'PaperProof · %s · CPU\n' "$(uname -m)"
for tool in node npm; do
  command -v "$tool" >/dev/null || { echo "$tool gerekli." >&2; exit 1; }
done
if [[ ! -x .venv/bin/python ]]; then
  python3.11 -m venv .venv
fi
if ! .venv/bin/python -c 'import fastapi, cv2, psycopg, rfc8785, alembic, autogluon.tabular, web3' >/dev/null 2>&1; then
  .venv/bin/python -m pip install -r backend/requirements.lock
fi
[[ -x frontend/node_modules/.bin/vite ]] || npm --prefix frontend ci
[[ -x blockchain/node_modules/.bin/hardhat ]] || npm --prefix blockchain ci
if [[ ! -f frontend/dist/index.html ]] || find frontend/src frontend/public frontend/vite.config.ts -newer frontend/dist/index.html -print -quit | grep -q .; then
  npm --prefix frontend run build
fi
if [[ -z "${DATABASE_URL:-}" ]]; then scripts/postgres.sh; fi
.venv/bin/alembic upgrade head

rpc="${PAPERPROOF_RPC_URL:-http://127.0.0.1:18545}"
rpc_ready() {
  curl --noproxy '*' -fsS --max-time 2 "$rpc"     -H 'Content-Type: application/json'     --data '{"jsonrpc":"2.0","method":"eth_chainId","params":[],"id":1}' | grep -q '"0x7a69"'
}
chain_pid=
cleanup() {
  if [[ -n "$chain_pid" ]]; then kill "$chain_pid" 2>/dev/null || true; fi
}
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM
if ! rpc_ready; then
  if [[ "$rpc" != http://127.0.0.1:18545 ]]; then
    echo "Yapılandırılan Hardhat RPC erişilemiyor." >&2
    exit 1
  fi
  (cd blockchain && exec node node_modules/hardhat/dist/src/cli.js node --network paperproof --hostname 127.0.0.1 --port 18545) > .local/chain.log 2>&1 &
  chain_pid=$!
  for _ in {1..40}; do
    rpc_ready 2>/dev/null && break
    kill -0 "$chain_pid" 2>/dev/null || { tail -20 .local/chain.log >&2; exit 1; }
    sleep .25
  done
  rpc_ready || { tail -20 .local/chain.log >&2; exit 1; }
fi
npm --prefix blockchain run deploy
scripts/bootstrap.sh
if [[ ${#tls[@]} -gt 0 ]]; then
  .venv/bin/python -m uvicorn paperproof.main:app --host "$host" --port "$port" --no-proxy-headers "${tls[@]}"
else
  .venv/bin/python -m uvicorn paperproof.main:app --host "$host" --port "$port" --no-proxy-headers
fi
