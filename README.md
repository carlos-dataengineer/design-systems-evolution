# Design Systems Evolution

[![Testes](https://github.com/carlos-dataengineer/design-systems-evolution/actions/workflows/testes.yml/badge.svg)](https://github.com/carlos-dataengineer/design-systems-evolution/actions/workflows/testes.yml)

Uma equipe de agentes para o Claude Code que monta sites e dashboards completos, do briefing até a publicação, usando como base uma coleção de design systems de referência.

Eu criei este projeto porque cansei de pedir "faz um site bonito" para uma IA e receber sempre a mesma landing page genérica. O que faz um site parecer profissional é ter um ponto de partida visual forte e passar por várias mãos: alguém que entende o negócio, alguém que escreve, alguém que desenha, alguém que programa e alguém que revisa. Então separei cada uma dessas funções em um agente e dei a todos a mesma biblioteca de referências para consultar.

Funciona como um plugin do Claude Code. Você instala uma vez e esquece: em qualquer pasta, sempre que pedir um site ou um dashboard, o Claude pergunta se você quer usar o Design Systems Evolution antes de começar.

E ele aprende com o que faz. Cada site ou dashboard entregue vira uma referência nova, com os dados do cliente trocados por dados fictícios, e entra no repertório junto com a nota que recebeu na revisão, o que você aprovou, o que pediu para mudar e as lições do projeto. No próximo pedido, a equipe consulta esse repertório antes de começar. Daí o nome.

![Galeria de referências, temas escuros](docs/img/galeria-escuro.jpg)

![Galeria de referências, temas claros](docs/img/galeria-claro.jpg)

<sub>Galeria gerada pelo plugin no seu computador. As prévias são dos modelos da galeria [ASIMOV Design Systems](https://ds.asimov.academy/) e pertencem aos seus autores.</sub>

## Como funciona

Você descreve o site que quer. Um agente diretor organiza o trabalho e chama os especialistas na ordem certa. Cada um lê o que os anteriores produziram, faz a sua parte e salva o resultado em arquivo, então nada se perde entre uma etapa e outra.

O processo para em três momentos para você aprovar antes de seguir: depois do briefing e da escolha das referências, depois da definição visual e com o site pronto. No fim, a criação entra no repertório e o ciclo recomeça mais rico.

![Fluxo completo do Design Systems Evolution](docs/img/fluxo-completo.svg)

<sub>O mesmo fluxo em texto, com os arquivos que cada agente lê e escreve, está em [docs/fluxo.md](docs/fluxo.md).</sub>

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
| 11 | `publicador` | Prepara a entrega e publica, só com a sua autorização |
| 12 | `arquivista-de-evolucao` | Guarda a criação no repertório com dados fictícios, a ficha do projeto e as lições aprendidas |

Um site só é considerado pronto com nota 85 ou mais e nenhum problema grave. Os critérios estão em [docs/padrao-de-qualidade.md](docs/padrao-de-qualidade.md).

## Ele aprende com o próprio repertório

Aprendizado aqui não quer dizer treinar um modelo. É memória organizada: tudo que a equipe cria fica guardado de um jeito que os próximos projetos conseguem consultar, comparar e evitar repetir.

Ao final de cada projeto, o arquivista monta uma peça de acervo na pasta `Evolução`:

- **Vitrine:** o site inteiro com marca, contatos, depoimentos, preços e fotos trocados por versões fictícias. Um script confere que não sobrou nenhum e-mail, telefone, CPF, CNPJ, chave ou nome real antes de aceitar.
- **Design system:** no mesmo formato das referências, com uma terceira aba para abrir a vitrine.
- **Ficha:** o "DNA" da criação, com tipo, nicho, atmosfera, cores, fontes, assinaturas visuais, técnicas, nota da revisão, o que você elogiou, o que pediu para mudar e as lições do projeto.

No pedido seguinte, o curador recebe uma lista das criações anteriores ordenadas por semelhança com o briefing, pesando a nota e a sua aprovação. As boas viram ponto de partida, e as lições ("vídeo no topo deixou o celular lento") passam a valer para todos. Para cada site continuar único, o diretor de arte recebe também o que já está saturado nas últimas criações e precisa mudar pelo menos dois destes pontos em relação às mais parecidas: cor principal, fontes, assinaturas visuais e composição do topo. E sempre entra pelo menos uma referência de fora, para a equipe não ficar se copiando.

O resumo de tudo isso fica em `Evolução/REPERTORIO.md`: quantas criações, nota média, o que mais aparece, o que está saturado e as lições que mais se repetem.

## Roda bem em qualquer aparelho

Muitos modelos de referência usam 3D em tempo real, vídeo e desfoque de vidro. Num computador sem placa de vídeo, isso trava e faz a tela piscar. Os sites criados aqui não podem ter esse problema, então todos saem com um modo adaptativo:

- Ao abrir, o site estima a força do aparelho (memória, processador, placa de vídeo e conexão) e mede a fluidez real nos primeiros segundos.
- Ele escolhe um de três níveis: **alto** (todos os efeitos), **médio** (sem 3D nem vídeo de fundo) ou **leve** (só o essencial). Se o aparelho engasgar, o nível desce sozinho.
- A identidade é a mesma nos três: mesmas cores, fontes, layout e textos. Cada efeito caro tem uma versão leve com a mesma composição, como uma imagem no lugar do 3D ou cor sólida no lugar do vidro.
- Animações pausam fora da tela e com a aba escondida, e respeitam quem pediu menos movimento no sistema.
- Para testar, abra qualquer site criado com `?desempenho=leve`, `?desempenho=medio` ou `?desempenho=alto` no fim do endereço.

A revisão reprova o site que trava, pisca ou perde conteúdo no nível leve ou com o processador quatro vezes mais lento.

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
  Evolução/     o seu repertório: cada criação com vitrine fictícia, ficha e lições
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

Abra `galeria.html` na pasta `Referência` (caminho acima) para ver todos os modelos, filtrar por tema claro ou escuro e buscar por nome, fonte ou cor. Cada modelo tem uma etiqueta de peso: **leve**, **médio** ou **pesado**. Os pesados usam 3D, vídeo ou muitos arquivos, então a imagem deles abre só a prévia; o link "abrir ao vivo" fica à parte, para quando o computador aguentar. O filtro "Leves" mostra só os que abrem bem em qualquer máquina.

A pasta `Evolução` tem a sua própria `galeria.html`, com a nota, o tipo e o nicho de cada criação e um link direto para a vitrine. Quando a galeria original publicar modelos novos, rode `/design-systems-evolution:atualizar-referencias`. Ele baixa só o que falta.

## Estrutura do repositório

```
.claude-plugin/   manifesto do plugin, marketplace e ícone
agents/           os 14 agentes especialistas
skills/           criar-site (diretor) e atualizar-referencias
hooks/            detector de pedidos de site e dashboard
scripts/          download das referências, catálogo, repertório e diagrama
tests/            testes automáticos (rodam no GitHub a cada envio)
templates/        briefing, controle de andamento e o modo adaptativo dos sites
docs/             fluxo detalhado, critérios de qualidade e imagens
```

O passo a passo de cada etapa, com os arquivos que cada agente lê e escreve, está em [docs/fluxo.md](docs/fluxo.md). Quem quiser mexer no código encontra as orientações em [CONTRIBUTING.md](CONTRIBUTING.md).

## Algumas regras que os agentes seguem

- As referências servem de base para estrutura, ritmo e acabamento. Logos, textos, fotos e fontes pagas dos modelos nunca vão para os sites criados.
- Nenhum agente inventa informação sobre o negócio. Depoimento, número ou prêmio que você não forneceu fica marcado como `[A CONFIRMAR]`.
- Nada é publicado, nenhum repositório é criado e nenhum push é feito sem você autorizar.
- Nenhum dado real de cliente vai para o repertório. Se você não quiser guardar um projeto, é só dizer na última aprovação.

## Licença

O código e a documentação deste projeto (agentes, comandos, scripts, modelos e textos) estão sob a [licença MIT](LICENSE).

Os design systems da biblioteca de referências vêm da galeria [ASIMOV Design Systems](https://ds.asimov.academy/) e continuam pertencendo aos seus autores. Eles são baixados no seu computador, não fazem parte deste repositório e não estão cobertos pela licença MIT.
