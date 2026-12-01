#!/usr/bin/env bash
# Kitzo para Linux: mostra a abertura, sobe o servidor local e abre o navegador.
# Não use sudo: a personalização vale para o seu usuário.
cd "$(dirname "$(readlink -f "$0")")" || exit 1

NODE="$(command -v node || command -v nodejs)"
if [ -n "$NODE" ]; then
  "$NODE" ./animacao.js
  [ $? -eq 130 ] && exit 130
else
  echo "(Instale o Node.js para ver a abertura animada.)"
fi

if ! command -v python3 >/dev/null; then
  echo "O Python 3 é necessário (ex.: sudo apt install python3)." >&2
  exit 1
fi
exec python3 -B linux/servidor.py "$@"
