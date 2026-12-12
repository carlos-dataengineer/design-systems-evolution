#!/bin/sh
# Repassa a mensagem do usuário para o detector em Python.
# Tenta python3, depois python, depois o launcher py do Windows. Nunca falha.
entrada=$(cat)
script="$(dirname -- "$0")/sugestao.py"
for py in python3 python py; do
  if command -v "$py" >/dev/null 2>&1; then
    saida=$(printf '%s' "$entrada" | "$py" -I -X utf8 "$script" 2>/dev/null) && { printf '%s' "$saida"; exit 0; }
  fi
done
exit 0
