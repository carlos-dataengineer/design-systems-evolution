# Fluxo de criação de um site

```mermaid
flowchart TD
    U([Pedido de site ou dashboard]) --> PQ{Usar o Design<br/>Systems Evolution?}
    PQ -- sim --> D{{Diretor · criar-site}}
    D --> B[01 Estrategista de briefing]
    B --> R[02 Curador de referências<br/>Referência + Evolução]
    R --> A1([Aprovação A<br/>briefing + referências])
    A1 --> IA[03 Arquiteto de informação]
    IA --> C[04 Redator UX]
    C --> DA[05 Diretor de arte]
    DA --> DS[06 Designer de sistema]
    DA --> M[07 Especialista em mídia]
    DS --> A2([Aprovação B<br/>visual])
    A2 --> FE[08 Engenheiro frontend]
    M --> FE
    FE --> MO[09 Especialista em motion]
    MO --> AC[10a Acessibilidade]
    MO --> SEO[10b SEO e performance]
    MO --> QA[10c Revisor de qualidade]
    AC --> QA
    SEO --> QA
    QA -- reprovado --> D
    QA -- aprovado --> A3([Aprovação C<br/>site])
    A3 --> P[11 Publicador]
    P --> EV[(Evolução<br/>novo design system)]
    EV -. referência para o próximo site .-> R
```

## Arquivos por etapa

Os caminhos entre `<>` são resolvidos pelo diretor: `<PLUGIN>` é a pasta do plugin, `<DADOS>` a pasta de dados (com `Referência/` e `Evolução/`) e `<SITE>` a pasta do site. As colunas abaixo mostram caminhos dentro de `<SITE>`, salvo indicação.

| Etapa | Agente | Lê | Escreve |
|---|---|---|---|
| 01 | estrategista-de-briefing | pedido, `<PLUGIN>/templates/briefing.md` | `_projeto/00-briefing.md` |
| 02 | curador-de-referencias | 00, `<DADOS>/Referência/CATALOGO.md`, arquivos das referências | `_projeto/01-referencias.md` |
| 03 | arquiteto-de-informacao | 00, 01 | `_projeto/02-arquitetura.md` |
| 04 | redator-ux | 00, 02 | `_projeto/03-conteudo.md` |
| 05 | diretor-de-arte | 00–03, referências | `_projeto/04-direcao-visual.md` |
| 06 | designer-de-sistema | 02–04 | `design-system/` (tokens.css, design-system.html, overview, components) |
| 07 | especialista-em-midia | 02–04 | `site/assets/`, `_projeto/05-midia.md` |
| 08 | engenheiro-frontend | 02–05, design-system | `site/` |
| 09 | especialista-em-motion | 04, 01, site | `site/css/motion.css`, `site/js/motion.js`, `_projeto/06-motion.md` |
| 10a | auditor-de-acessibilidade | site | `_projeto/09-acessibilidade.md` |
| 10b | especialista-seo-performance | site, 03 | `_projeto/08-seo-performance.md` |
| 10c | revisor-de-qualidade | tudo | `_projeto/07-qa.md`, `_projeto/capturas/` |
| 11 | publicador | site aprovado | `entrega/`, `<DADOS>/Evolução/<slug>-design-system/`, `<DADOS>/REGISTRO.md` |
