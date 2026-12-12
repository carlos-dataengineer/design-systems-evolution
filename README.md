# Design Systems Evolution

Uma equipe de agentes para o Claude Code que monta sites completos, do briefing até a publicação, usando como base uma coleção de design systems de referência.

Eu criei este projeto porque cansei de pedir "faz um site bonito" para uma IA e receber sempre a mesma landing page genérica. O que faz um site parecer profissional é ter um ponto de partida visual forte e passar por várias mãos: alguém que entende o negócio, alguém que escreve, alguém que desenha, alguém que programa e alguém que revisa. Então separei cada uma dessas funções em um agente e dei a todos a mesma biblioteca de referências para consultar.

Cada site que sai daqui deixa um design system novo na pasta `Evolução/`. Com o tempo, a biblioteca cresce e os próximos projetos ficam com mais opções de referência. Daí o nome.

![Galeria de referências, temas escuros](docs/img/galeria-escuro.jpg)

![Galeria de referências, temas claros](docs/img/galeria-claro.jpg)

<sub>Galeria local gerada pelo projeto (`Referência/galeria.html`). As prévias são dos modelos da galeria [ASIMOV Design Systems](https://ds.asimov.academy/) e pertencem aos seus autores.</sub>

## Como funciona

Você descreve o site que quer. Um agente diretor organiza o trabalho e chama os especialistas na ordem certa. Cada um lê o que os anteriores produziram, faz a sua parte e salva o resultado em arquivo, então nada se perde entre uma etapa e outra.

O processo para em três momentos para você aprovar antes de seguir: depois do briefing e da escolha das referências, depois da definição visual e com o site pronto.

```mermaid
flowchart TD
    A([Seu pedido]) --> D{{Diretor<br/>/criar-site}}
    D --> B[Briefing]
    B --> R[Escolha das referências<br/>Referência/ e Evolução/]
    R --> OK1([Você aprova])
    OK1 --> IA[Arquitetura do site]
    IA --> T[Textos]
    T --> DA[Direção de arte]
    DA --> DS[Design system]
    DA --> MI[Imagens e ícones]
    DS --> OK2([Você aprova])
    OK2 --> FE[Código do site]
    MI --> FE
    FE --> MO[Animações]
    MO --> AC[Acessibilidade]
    MO --> SEO[SEO e velocidade]
    AC --> QA[Revisão final]
    SEO --> QA
    QA -- precisa ajustar --> D
    QA -- aprovado --> OK3([Você aprova])
    OK3 --> P[Publicação]
    P --> EV[(Evolução/<br/>novo design system)]
    EV -. vira referência .-> R
```

## A equipe

| Etapa | Agente | O que faz |
|---|---|---|
| | Diretor (`/criar-site`) | Conversa com você, distribui as tarefas, confere cada entrega e anota o andamento |
| 01 | `estrategista-de-briefing` | Entende o negócio, o público, o objetivo do site e o que falta saber |
| 02 | `curador-de-referencias` | Escolhe de 2 a 4 modelos da biblioteca e diz o que aproveitar de cada um |
| 03 | `arquiteto-de-informacao` | Define as páginas, a ordem das seções e o caminho até a conversão |
| 04 | `redator-ux` | Escreve todos os textos: títulos, botões, formulários, mensagens de erro e SEO |
| 05 | `diretor-de-arte` | Cria o conceito visual: cores, fontes, grade, estilo de imagem e layout de cada seção |
| 06 | `designer-de-sistema` | Transforma o visual em tokens CSS e componentes, no mesmo formato das referências |
| 07 | `especialista-em-midia` | Busca ou cria imagens e ícones, otimiza tudo e registra as licenças |
| 08 | `engenheiro-frontend` | Programa o site em HTML, CSS e JavaScript, responsivo do celular ao monitor grande |
| 09 | `especialista-em-motion` | Coloca as animações de entrada, rolagem e interação |
| 10 | `auditor-de-acessibilidade` | Confere contraste, teclado, leitores de tela e formulários (WCAG 2.2 AA) |
| 10 | `especialista-seo-performance` | Cuida de metadados, dados estruturados e velocidade de carregamento |
| 10 | `revisor-de-qualidade` | Abre o site no navegador em 4 tamanhos de tela, testa tudo e dá uma nota de 0 a 100 |
| 11 | `publicador` | Prepara a entrega, publica (só com a sua autorização) e guarda o design system em `Evolução/` |

Um site só é considerado pronto com nota 85 ou mais e nenhum problema grave. Os critérios estão em [docs/padrao-de-qualidade.md](docs/padrao-de-qualidade.md).

## Instalação

### O que você precisa

- [Claude Code](https://claude.com/claude-code), no terminal ou no app desktop do Claude
- Python 3.10 ou mais novo
- Git
- Opcional: Node.js (para rodar o Lighthouse) e FFmpeg (para tratar imagens e vídeos)

### 1. Baixe o projeto

```bash
git clone https://github.com/carlos-dataengineer/design-systems-evolution.git
cd design-systems-evolution
```

No Windows, ative os caminhos longos antes de baixar as referências. Alguns arquivos delas passam do limite de 260 caracteres:

```bash
git config --global core.longpaths true
```

### 2. Baixe as referências

Os modelos não ficam guardados neste repositório porque não são meus. O script abaixo baixa todos direto da galeria original para a pasta `Referência/`:

```bash
python scripts/baixar_referencias.py
```

São cerca de 40 design systems e 260 MB. Depois gere o catálogo e a galeria local (precisa do Pillow):

```bash
pip install pillow
python scripts/gerar_catalogo.py
```

No Windows, se o comando `python` não funcionar, use `py` no lugar.

### 3. Abra no Claude

Os agentes e os comandos já estão dentro da pasta `.claude/`. Não precisa instalar nada além disso: basta abrir o Claude Code dentro da pasta do projeto.

No terminal:

```bash
claude
```

No app desktop, vá na aba Code e escolha a pasta `design-systems-evolution` como pasta de trabalho.

Para conferir se carregou, digite `/` e veja se `criar-site` e `atualizar-referencias` aparecem na lista. No terminal, o comando `/agents` mostra os 13 agentes do projeto.

> Os agentes dependem das pastas `Referência/`, `templates/` e `docs/`, por isso funcionam melhor dentro deste projeto. Se quiser usar em outro lugar, copie a pasta inteira, não só o `.claude/`.

## Como usar

Digite `/criar-site` e descreva o site com as suas palavras. Quanto mais contexto, melhor, mas não precisa ter tudo pronto: o que faltar vira pergunta no briefing.

```
/criar-site Landing page para a Navalha, uma barbearia em Curitiba.
O objetivo é fazer o cliente agendar pelo WhatsApp. Público de 25 a 45 anos,
estilo clássico com um toque moderno. Tenho logo e umas 10 fotos do espaço.
```

A partir daí o diretor cria a pasta do site e vai chamando os agentes. Você acompanha pelos arquivos em `sites/<nome-do-site>/_projeto/` e responde quando ele parar para aprovação.

Para continuar um site em outro dia, é só chamar `/criar-site` de novo e citar o nome. O andamento fica salvo em `sites/<nome-do-site>/_projeto/estado.md` e ele retoma de onde parou.

Para pedir ajustes depois de pronto, fale normalmente ("o título do topo está grande demais no celular", "troca a cor dos botões"). O diretor manda cada correção para o agente responsável e roda a revisão de novo.

### O que você recebe

```
sites/navalha/
  _projeto/        briefing, referências escolhidas, arquitetura, textos,
                   direção visual, relatórios de qualidade e capturas de tela
  design-system/   tokens.css e o design system do site (abas Overview e Components)
  site/            o site pronto, abre direto no navegador
```

### Ver e atualizar as referências

Abra `Referência/galeria.html` no navegador para ver todos os modelos, filtrar por tema claro ou escuro e buscar por nome, fonte ou cor. A lista com fontes e paletas de cada um também está em `Referência/CATALOGO.md`.

Quando a galeria original publicar modelos novos, rode `/atualizar-referencias` no Claude ou o script `scripts/baixar_referencias.py` de novo. Ele baixa só o que falta.

## Estrutura

```
.claude/agents/   os 13 agentes especialistas
.claude/skills/   /criar-site (diretor) e /atualizar-referencias
Referência/       modelos baixados da galeria (não versionados) + catálogo
Evolução/         design systems criados pelos sites deste projeto
sites/            um diretório por site
templates/        modelos de briefing e de controle de andamento
docs/             fluxo detalhado e critérios de qualidade
scripts/          download das referências e geração do catálogo
```

O passo a passo de cada etapa, com os arquivos que cada agente lê e escreve, está em [docs/fluxo.md](docs/fluxo.md).

## Algumas regras que os agentes seguem

- As referências servem de base para estrutura, ritmo e acabamento. Logos, textos, fotos e fontes pagas dos modelos nunca vão para os sites criados.
- Nenhum agente inventa informação sobre o negócio. Depoimento, número ou prêmio que você não forneceu fica marcado como `[A CONFIRMAR]`.
- Nada é publicado, nenhum repositório é criado e nenhum push é feito sem você autorizar.

## Licença

O código e a documentação deste projeto (agentes, comandos, scripts, modelos e textos) estão sob a [licença MIT](LICENSE).

Os design systems baixados para `Referência/` vêm da galeria [ASIMOV Design Systems](https://ds.asimov.academy/) e continuam pertencendo aos seus autores. Eles não fazem parte deste repositório e não estão cobertos pela licença MIT.
