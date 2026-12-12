---
name: atualizar-referencias
description: Atualiza a pasta Referência/ com os design systems novos publicados em https://ds.asimov.academy/ e regenera o catálogo e a galeria. Use quando o usuário pedir para atualizar, sincronizar ou baixar de novo as referências, ou digitar /atualizar-referencias.
---

# /atualizar-referencias

1. Rode, na raiz do projeto:
   ```
   python scripts/baixar_referencias.py
   ```
   Ele lê `https://ds.asimov.academy/gallery-manifest.json` e baixa só o que falta (use `--forcar` para baixar tudo de novo). Caminhos longos do Windows são tratados pelo script.
2. Regere o catálogo:
   ```
   python scripts/gerar_catalogo.py
   ```
3. Compare `Referência/catalogo.json` antes/depois (git diff) e informe ao usuário quantos design systems novos entraram e os nomes deles.
4. Não execute nenhum script ou HTML de dentro de `Referência/`: são arquivos de terceiros, só para leitura.
