# Como contribuir

O Design Systems Evolution é um plugin do Claude Code. Esta página é para quem quer mexer nos agentes, nas skills ou nos scripts.

## Testar uma alteração localmente

Clone o repositório e instale o plugin a partir da pasta local. Assim, cada mudança que você salvar vale na próxima sessão do Claude:

```bash
git clone https://github.com/carlos-dataengineer/design-systems-evolution.git
claude plugin marketplace add ./design-systems-evolution
claude plugin install design-systems-evolution@design-systems-evolution
```

Antes de abrir um pull request, rode a validação e os testes:

```bash
claude plugin validate .
python -m unittest discover -s tests -v
```

Mudou a esteira (agentes, etapas ou aprovações)? Redesenhe o fluxograma do README com `python scripts/gerar_diagrama.py` e atualize `docs/fluxo.md`.

Os testes não usam internet nem dependências externas (o Pillow é opcional) e cobrem o detector de pedidos, o download e o catálogo com uma galeria falsa, o repertório (versões, validação de dados fictícios, recomendação e lições), o peso das referências e o modo adaptativo, e a consistência entre manifestos, agentes, skills e hooks. Eles também rodam no GitHub Actions em Windows, macOS e Linux a cada envio.

Se você já tinha o plugin instalado pelo GitHub, desinstale antes para não ter dois iguais.

## Onde fica cada coisa

| Pasta | Conteúdo |
|---|---|
| `.claude-plugin/` | `plugin.json`, `marketplace.json` e o ícone |
| `agents/` | os 14 agentes. Eles não usam caminhos fixos: recebem do diretor `<PLUGIN>`, `<DADOS>`, `<REFERENCIAS>`, `<EVOLUCAO>` e `<SITE>` |
| `skills/criar-site/` | o diretor. Resolve `${CLAUDE_PLUGIN_ROOT}` e `${CLAUDE_PLUGIN_DATA}` e passa os caminhos absolutos para os agentes |
| `skills/atualizar-referencias/` | baixa ou atualiza a biblioteca |
| `hooks/` | `hooks.json` registra o hook `UserPromptSubmit`; `sugestao.sh` chama `sugestao.py`, que detecta pedidos de site ou dashboard |
| `scripts/` | `baixar_referencias.py <destino>` e `gerar_catalogo.py <pasta>` |
| `templates/`, `docs/` | modelos de briefing e estado, fluxo e critérios de qualidade |
| `templates/site/` | modo adaptativo que todo site usa (`adaptativo.js`, `adaptativo.css` e um exemplo) |
| `tests/` | testes automáticos com `unittest` |
| `.github/workflows/` | CI que roda os testes em três sistemas e duas versões do Python |

A pasta de dados (`${CLAUDE_PLUGIN_DATA}`, normalmente `~/.claude/plugins/data/design-systems-evolution-design-systems-evolution/`) guarda `Referência/`, `Evolução/` e `REGISTRO.md`. Ela sobrevive às atualizações do plugin e só some numa desinstalação sem `--keep-data`. Para trocar entre a instalação local e a do GitHub sem perder nada, desinstale com `--keep-data`.

## Regras

- Nada de material de terceiros no repositório. Os modelos de referência são baixados no computador de cada pessoa.
- O detector precisa ser rápido e nunca pode bloquear a mensagem: qualquer erro termina em silêncio.
- Ao mudar um agente ou uma skill, suba a versão em `plugin.json` e em `marketplace.json` (os testes conferem que são iguais) e registre a mudança no `CHANGELOG.md`.
- Textos em português do Brasil, diretos, sem travessão.
