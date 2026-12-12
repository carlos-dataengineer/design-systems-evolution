# Design Systems Evolution

[![Testes](https://github.com/carlos-dataengineer/design-systems-evolution/actions/workflows/testes.yml/badge.svg)](https://github.com/carlos-dataengineer/design-systems-evolution/actions/workflows/testes.yml)

Uma equipe de agentes para o Claude Code que monta sites e dashboards completos, do briefing até a publicação, usando como base uma coleção de design systems de referência.

Eu criei este projeto porque cansei de pedir "faz um site bonito" para uma IA e receber sempre a mesma landing page genérica. O que faz um site parecer profissional é ter um ponto de partida visual forte e passar por várias mãos: alguém que entende o negócio, alguém que escreve, alguém que desenha, alguém que programa e alguém que revisa. Então separei cada uma dessas funções em um agente e dei a todos a mesma biblioteca de referências para consultar.

Funciona como um plugin do Claude Code. Você instala uma vez e esquece: em qualquer pasta, sempre que pedir um site ou um dashboard, o Claude pergunta se você quer usar o Design Systems Evolution antes de começar.

Cada site entregue deixa um design system novo na coleção `Evolução`. Com o tempo, a biblioteca cresce e os próximos projetos ficam com mais opções de referência. Daí o nome.

![Galeria de referências, temas escuros](docs/img/galeria-escuro.jpg)

![Galeria de referências, temas claros](docs/img/galeria-claro.jpg)

<sub>Galeria gerada pelo plugin no seu computador. As prévias são dos modelos da galeria [ASIMOV Design Systems](https://ds.asimov.academy/) e pertencem aos seus autores.</sub>

## Como funciona

Você descreve o site que quer. Um agente diretor organiza o trabalho e chama os especialistas na ordem certa. Cada um lê o que os anteriores produziram, faz a sua parte e salva o resultado em arquivo, então nada se perde entre uma etapa e outra.

O processo para em três momentos para você aprovar antes de seguir: depois do briefing e da escolha das referências, depois da definição visual e com o site pronto.

```mermaid
flowchart TD
    A([Você pede um site<br/>ou dashboard]) --> Q{Usar o Design<br/>Systems Evolution?}
    Q -- não --> N([Claude segue normal])
    Q -- sim --> D{{Diretor}}
    D --> B[Briefing]
    B --> R[Escolha das referências<br/>biblioteca + Evolução]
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
    P --> EV[(Evolução<br/>novo design system)]
    EV -. vira referência .-> R
```

## A equipe

| Etapa | Agente | O que faz |
|---|---|---|
| | Diretor (skill `criar-site`) | Conversa com você, distribui as tarefas, confere cada entrega e anota o andamento |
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
| 11 | `publicador` | Prepara a entrega, publica (só com a sua autorização) e guarda o design system na coleção `Evolução` |

Um site só é considerado pronto com nota 85 ou mais e nenhum problema grave. Os critérios estão em [docs/padrao-de-qualidade.md](docs/padrao-de-qualidade.md).

## Instalação

Você precisa do [Claude Code](https://claude.com/claude-code) (terminal, app desktop na aba Code ou extensão de IDE) e do Python 3.10 ou mais novo. Node.js e FFmpeg são opcionais: o primeiro roda o Lighthouse nas revisões e o segundo ajuda a tratar imagens.

Dentro do Claude Code, rode:

```
/plugin marketplace add carlos-dataengineer/design-systems-evolution
/plugin install design-systems-evolution@design-systems-evolution
```

Nas versões mais novas do Claude Code dá para fazer em um passo só:

```
/plugin install design-systems-evolution --marketplace carlos-dataengineer/design-systems-evolution
```

Prefere o terminal? O equivalente é:

```bash
claude plugin marketplace add carlos-dataengineer/design-systems-evolution
claude plugin install design-systems-evolution@design-systems-evolution
```

Pronto. Abra uma sessão nova e está ativo em todas as pastas. Não tem mais nada para configurar.

Para gerar a galeria com o tema de cada modelo, instale também o Pillow (`pip install pillow`). Sem ele tudo funciona, só a galeria fica sem a marcação de claro e escuro.

### Primeiro uso

Na primeira vez que você aceitar usar o Design Systems Evolution, o plugin baixa a biblioteca de referências direto da galeria original. São cerca de 40 design systems e 260 MB, baixados uma vez só. Enquanto isso, a equipe já começa o briefing.

Os modelos não vêm dentro do plugin porque não são meus. Eles ficam na pasta de dados do plugin, que não é apagada quando o plugin atualiza:

```
~/.claude/plugins/data/design-systems-evolution-design-systems-evolution/
  Referência/   biblioteca de modelos, CATALOGO.md e galeria.html
  Evolução/     design systems dos sites que você já entregou
```

### Atualizar e desinstalar

Quando eu publicar uma versão nova, atualize pelo menu `/plugin` ou pelo terminal, em dois passos (o primeiro busca a lista nova, o segundo instala):

```bash
claude plugin marketplace update design-systems-evolution
claude plugin update design-systems-evolution@design-systems-evolution
```

O que mudou em cada versão está no [CHANGELOG.md](CHANGELOG.md).

Para desligar sem remover, use o menu `/plugin`.

Para remover e manter a biblioteca de referências e a sua coleção `Evolução` (assim, se você reinstalar, nada precisa ser baixado de novo):

```bash
claude plugin uninstall design-systems-evolution@design-systems-evolution --keep-data
```

Sem o `--keep-data`, a desinstalação apaga também a pasta de dados, inclusive os design systems que você criou.

## Como usar

Peça o site ou o dashboard do jeito que você pediria para uma pessoa, em qualquer pasta. O Claude responde com uma pergunta só:

```
Deseja usar a tecnologia de criação de sites futuristas Design Systems Evolution?
```

Respondeu sim, a equipe entra em ação. Respondeu não, o Claude faz do jeito normal e não pergunta de novo naquela conversa. Pedidos que não são de criação, como "o site está lento" ou "corrige o bug do dashboard", passam direto, sem pergunta.

Também dá para chamar direto, sem esperar a pergunta:

```
/design-systems-evolution:criar-site Landing page para a Navalha, uma barbearia em Curitiba.
O objetivo é fazer o cliente agendar pelo WhatsApp. Público de 25 a 45 anos,
estilo clássico com um toque moderno. Tenho logo e umas 10 fotos do espaço.
```

Quanto mais contexto, melhor, mas não precisa ter tudo pronto: o que faltar vira pergunta no briefing. O diretor avisa onde vai criar o site (normalmente em `sites/<nome>/` na pasta em que você está, ou dentro do seu projeto, se for o caso) e para nos três pontos de aprovação.

Para continuar outro dia, peça para continuar o site pelo nome. O andamento fica salvo em `_projeto/estado.md` e ele retoma de onde parou. Para ajustes, fale normalmente ("o título do topo está grande demais no celular", "troca a cor dos botões"): o diretor manda cada correção para o agente certo e roda a revisão de novo.

### O que você recebe

```
sites/navalha/
  _projeto/        briefing, referências escolhidas, arquitetura, textos,
                   direção visual, relatórios de qualidade e capturas de tela
  design-system/   tokens.css e o design system do site (abas Overview e Components)
  site/            o site pronto, abre direto no navegador
```

### Ver e atualizar as referências

Abra `galeria.html` na pasta `Referência` (caminho acima) para ver todos os modelos, filtrar por tema claro ou escuro e buscar por nome, fonte ou cor. Quando a galeria original publicar modelos novos, rode `/design-systems-evolution:atualizar-referencias`. Ele baixa só o que falta.

## Estrutura do repositório

```
.claude-plugin/   manifesto do plugin, marketplace e ícone
agents/           os 13 agentes especialistas
skills/           criar-site (diretor) e atualizar-referencias
hooks/            detector de pedidos de site e dashboard
scripts/          download das referências e geração do catálogo
tests/            testes automáticos (rodam no GitHub a cada envio)
templates/        modelos de briefing e de controle de andamento
docs/             fluxo detalhado, critérios de qualidade e imagens
```

O passo a passo de cada etapa, com os arquivos que cada agente lê e escreve, está em [docs/fluxo.md](docs/fluxo.md). Quem quiser mexer no código encontra as orientações em [CONTRIBUTING.md](CONTRIBUTING.md).

## Algumas regras que os agentes seguem

- As referências servem de base para estrutura, ritmo e acabamento. Logos, textos, fotos e fontes pagas dos modelos nunca vão para os sites criados.
- Nenhum agente inventa informação sobre o negócio. Depoimento, número ou prêmio que você não forneceu fica marcado como `[A CONFIRMAR]`.
- Nada é publicado, nenhum repositório é criado e nenhum push é feito sem você autorizar.

## Licença

O código e a documentação deste projeto (agentes, comandos, scripts, modelos e textos) estão sob a [licença MIT](LICENSE).

Os design systems da biblioteca de referências vêm da galeria [ASIMOV Design Systems](https://ds.asimov.academy/) e continuam pertencendo aos seus autores. Eles são baixados no seu computador, não fazem parte deste repositório e não estão cobertos pela licença MIT.
