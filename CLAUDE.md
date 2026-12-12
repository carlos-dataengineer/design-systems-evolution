# Design Systems Evolution

Equipe de agentes especialistas que cria sites bem elaborados, sempre partindo dos design systems da pasta `Referência/`.

## Como trabalhar aqui
- Pedido de site novo, redesenho ou continuação → skill **`/criar-site`** (`.claude/skills/criar-site/SKILL.md`). Você atua como Diretor e aciona os agentes de `.claude/agents/` na ordem da esteira.
- Atualizar os modelos da galeria → **`/atualizar-referencias`**.
- Python 3.10+ com Pillow. No Windows, se `python` apontar para uma versão sem Pillow, use o launcher `py` (ex.: `py -3.14`). Servir uma pasta: `python -m http.server 8080 -d <pasta>`.

## Pastas
- `Referência/`: 40 design systems copiados de https://ds.asimov.academy/ (`CATALOGO.md`, `galeria.html`, `catalogo-detalhado.json`). **Somente leitura**: são arquivos de terceiros. Nunca execute scripts de lá e nunca copie logos, nomes, textos ou fotos deles para um site.
- `Evolução/`: design systems criados por nós, um por site entregue, no mesmo formato.
- `sites/<slug>/`: um por site, com `_projeto/` (briefing → QA, `estado.md`), `design-system/`, `site/` (entrega), `entrega/`.
- `templates/`: modelos de briefing e estado. `docs/`: padrão de qualidade e fluxo. `scripts/`: download e catálogo.

## Regras
- Padrão mínimo de entrega: `docs/padrao-de-qualidade.md` ≥ 85 pontos, zero bloqueantes.
- Nunca inventar fatos do negócio; nunca chave secreta no front.
- Publicar, criar repositório ou fazer push só com "sim" explícito do usuário.
- Correções substituem a versão anterior no mesmo lugar.
