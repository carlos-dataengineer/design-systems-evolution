# Changelog

## 1.1.0 (2026-12-12)

Revisão geral de robustez.

- O download das referências grava cada arquivo primeiro como `.parcial` e só depois renomeia. Um download interrompido não deixa mais arquivo pela metade na biblioteca.
- O download informa o resultado pelo código de saída: 0 tudo certo, 1 faltaram arquivos, 2 sem acesso à galeria. Entradas inválidas ou que tentem sair da pasta de destino são ignoradas e listadas, em vez de interromper tudo.
- Sem internet, o diretor avisa e segue com os modelos que já existem ou com a coleção Evolução.
- A galeria (`galeria.html`) escapa nomes e cores vindos dos modelos antes de exibir.
- O catálogo funciona com versões antigas do Pillow e não quebra com um `catalogo.json` corrompido.
- O detector não pergunta mais quando a mensagem começa com um comando (`/algo`).
- O revisor de qualidade sabe capturar telas sem ferramentas de navegador (Chrome/Edge sem janela ou Playwright).
- O designer de sistema não depende mais de dois modelos específicos para ver o formato das referências.
- Testes automáticos (31) e CI no GitHub Actions em Windows, macOS e Linux.
- README: atualização em dois passos (`marketplace update` e `plugin update`) e desinstalação com `--keep-data`.

## 1.0.0 (2026-12-12)

Primeira versão como plugin do Claude Code.

- Diretor e 13 agentes especialistas, do briefing à publicação.
- Pergunta automática quando alguém pede um site ou dashboard.
- Biblioteca de 40 design systems de referência, baixada no primeiro uso para a pasta de dados do plugin.
- Coleção Evolução com o design system de cada site entregue.
