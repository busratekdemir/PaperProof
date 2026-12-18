#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/.."
mkdir -p .local/run
chmod 700 .local/run
PGDATA="$PWD/.local/postgres"
export PGDATA PGHOST="$PWD/.local/run" PGPORT=55436 PGUSER=paperproof
if [[ "${1:-}" == "stop" ]]; then pg_ctl stop -m fast; exit; fi
if [[ ! -s "$PGDATA/PG_VERSION" ]]; then
  initdb -U "$PGUSER" -A trust --encoding=UTF8 --locale=C >/dev/null
  printf "listen_addresses = ''\nport = %s\nunix_socket_directories = '%s'\n" "$PGPORT" "$PGHOST" >> "$PGDATA/postgresql.conf"
fi
pg_ctl status >/dev/null 2>&1 || pg_ctl start -l "$PWD/.local/postgres.log" -w
psql -d postgres -tAc "SELECT datname FROM pg_database WHERE datname = 'paperproof'" | grep -qx paperproof || createdb paperproof
