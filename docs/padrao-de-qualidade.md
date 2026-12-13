# Padrão de qualidade: rubrica de 100 pontos

Um site só é entregue com **≥ 85 pontos e nenhum item bloqueante**. Quem aplica é o `revisor-de-qualidade`, usando também os relatórios de acessibilidade e de SEO/performance.

| Critério | Pontos | O que se espera |
|---|---|---|
| **Clareza da mensagem** | 12 | Em 5s no hero: o que é, para quem, qual ação. Cada seção tem uma ideia. |
| **Direção visual e acabamento** | 16 | Identidade própria e coerente com a direção; hierarquia tipográfica forte; espaçamento consistente; alinhamentos limpos; nível de acabamento à altura das referências usadas. |
| **Fidelidade ao design system** | 8 | Tudo vem dos tokens; componentes iguais se comportam igual; estados (hover, foco, erro) desenhados. |
| **Responsividade** | 12 | Impecável de 360 a 1920px; composição mobile pensada (não encolhida); sem rolagem horizontal; títulos sem quebras feias. |
| **Conteúdo e texto** | 10 | Sem lorem ipsum, sem erros de português, CTAs específicos, nada inventado. |
| **Mídia** | 6 | Imagens nítidas, coerentes com a linguagem visual, otimizadas, com licença e alt. |
| **Movimento e interação** | 8 | Animações com propósito, suaves (60fps), curtas; `prefers-reduced-motion` respeitado; feedback em toda interação. |
| **Acessibilidade (WCAG 2.2 AA)** | 12 | Contraste, teclado, foco visível, semântica, formulários acessíveis. |
| **Performance** | 10 | LCP ≤ 2,5s, CLS ≤ 0,1, INP ≤ 200ms no mobile; Lighthouse ≥ 90 nas quatro categorias; fluido nos três níveis de desempenho (alto, médio e leve) e com CPU 4× mais lenta. |
| **SEO técnico** | 6 | Title/meta/OG/canonical, JSON-LD real, sitemap, robots, 404. |

## Bloqueantes (reprovam independentemente da nota)
- Link ou CTA principal quebrado; formulário que não envia ou não dá retorno.
- Erro no console que quebra funcionalidade.
- Contraste abaixo de 4,5:1 em texto de corpo; site inoperável por teclado.
- Rolagem horizontal em 360px.
- Site que trava, pisca ou perde conteúdo no nível leve (`?desempenho=leve`) ou com a CPU 4× mais lenta; efeito caro sem equivalente leve.
- Conteúdo, logo ou imagem copiado das referências; fato inventado sobre o negócio.
- Chave secreta exposta no código.

## Sinais de "site bem elaborado"
- Pelo menos 2–3 **assinaturas visuais** consistentes (ver direção visual).
- Ritmo: alternância de densidade entre seções (cheia → respiro → cheia), não uma pilha de blocos iguais.
- Detalhes: favicon, OG image, 404 desenhada, estados de formulário, seleção de texto e scrollbar coerentes com a marca, foco bonito.
- Tipografia trabalhada: escala fluida, tracking nos títulos, sem viúvas nos títulos principais (`text-wrap: balance`).
