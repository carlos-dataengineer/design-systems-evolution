---
name: atualizar-referencias
description: Baixa ou atualiza a biblioteca de referências do Design Systems Evolution com os design systems publicados em https://ds.asimov.academy/ e regenera o catálogo e a galeria. Use quando o usuário pedir para atualizar, sincronizar, baixar de novo ou ver as referências.
---

# Atualizar referências

A biblioteca fica em `${CLAUDE_PLUGIN_DATA}/Referência` (permanente, não some quando o plugin atualiza).

1. Baixe o que falta (use `--forcar` no fim para baixar tudo de novo):
   ```
   python "${CLAUDE_PLUGIN_ROOT}/scripts/baixar_referencias.py" "${CLAUDE_PLUGIN_DATA}/Referência"
   ```
2. Regere o catálogo e a galeria (precisa do Pillow: `pip install pillow`):
   ```
   python "${CLAUDE_PLUGIN_ROOT}/scripts/gerar_catalogo.py" "${CLAUDE_PLUGIN_DATA}/Referência"
   ```
   No Windows, se `python` não existir ou não tiver Pillow, use `py`.
3. Compare o `catalogo.json` de antes e de depois e diga ao usuário quantos modelos novos entraram e os nomes deles.
4. Mostre onde abrir a galeria: `${CLAUDE_PLUGIN_DATA}/Referência/galeria.html` (caminho absoluto já resolvido).
5. Se `${CLAUDE_PLUGIN_DATA}/Evolução` tiver criações, regere também o catálogo e o resumo do repertório próprio:
   ```
   python "${CLAUDE_PLUGIN_ROOT}/scripts/gerar_catalogo.py" "${CLAUDE_PLUGIN_DATA}/Evolução" --evolucao
   python "${CLAUDE_PLUGIN_ROOT}/scripts/repertorio.py" consolidar "${CLAUDE_PLUGIN_DATA}/Evolução"
   ```
   e diga quantas criações próprias existem e a nota média (está no topo do `REPERTORIO.md`).
6. Não execute nenhum script ou HTML de dentro da pasta de referências: são arquivos de terceiros, só para leitura.
