# Changelog

## 1.2.0 (2026-12-12)

O plugin passa a aprender com o próprio repertório e os sites passam a se ajustar ao aparelho.

- Novo agente `arquivista-de-evolucao` (etapa 12). Ao fim de cada projeto, ele guarda a criação em `Evolução/` como uma referência nova: vitrine do site com dados fictícios, design system com a aba Vitrine e `ficha.json` com tipo, nicho, atmosfera, cores, fontes, assinaturas, técnicas, nota, feedback do usuário e lições.
- Novo `scripts/repertorio.py`: numera as versões, valida que a vitrine não tem dados reais (e-mail, telefone, CPF, CNPJ, chaves e nomes do cliente), recomenda as criações mais parecidas com o briefing pesando nota e aprovação, aponta o que está saturado e consolida tudo em `REPERTORIO.md`.
- O curador consulta o repertório antes de escolher e sempre inclui pelo menos uma referência de fora. O diretor de arte precisa diferir das criações mais parecidas em pelo menos 2 de 4 pontos.
- O diretor anota o feedback do usuário em cada aprovação; o revisor escreve lições reaproveitáveis.
- Modo adaptativo em todo site (`templates/site/`): três níveis de desempenho (alto, médio e leve) escolhidos pelo aparelho e pela fluidez medida, com a mesma identidade visual nos três. Testável com `?desempenho=leve`.
- Frontend, motion, direção de arte, SEO/performance e revisão passam a cuidar de aparelhos fracos. A rubrica reprova o site que trava ou pisca no nível leve.
- O catálogo marca o peso de cada referência (leve, médio ou pesado). Na galeria, os pesados abrem a prévia em vez do modelo ao vivo, e há um filtro "Leves".
- A galeria da Evolução mostra nota, tipo, nicho e o link da vitrine.
- Fluxograma completo do projeto no README (`docs/img/fluxo-completo.svg`), gerado por `scripts/gerar_diagrama.py`.
- 51 testes automáticos.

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
