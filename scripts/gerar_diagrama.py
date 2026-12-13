"""Gera docs/img/fluxo-completo.svg: o fluxograma de todo o Design Systems Evolution.

Uso (na raiz do repositório):
    python scripts/gerar_diagrama.py docs/img/fluxo-completo.svg

Rode de novo sempre que a esteira mudar (agentes, aprovações ou etapas).
"""
import sys
from html import escape

W = 1240
CX = 640            # eixo central
BW = 480            # largura padrão das caixas
BH = 62
GAP = 34
out = []
FONT = "font-family=\"'Segoe UI',system-ui,-apple-system,Helvetica,Arial,sans-serif\""

COR = {
    "ativ": ("#2dd4bf", "#0d2b29"),
    "ent": ("#818cf8", "#1b1d3d"),
    "cri": ("#f472b6", "#3a1830"),
    "con": ("#fbbf24", "#3a2c0c"),
    "apr": ("#34d399", "#0f3024"),
    "ok": ("#facc15", "#2f2a08"),
    "neu": ("#a1a1aa", "#1f1f24"),
}


def t(x, y, s, size=14, cor="#e4e4e7", peso=400, anchor="middle", extra=""):
    out.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{cor}" font-weight="{peso}" '
               f'text-anchor="{anchor}" {FONT} {extra}>{escape(s)}</text>')


def caixa(cx, y, titulo, sub="", fase="ent", w=BW, h=BH, num="", forma="box", tracejada=False):
    cor, fundo = COR[fase]
    x = cx - w / 2
    r = h / 2 if forma == "pill" else 12
    dash = ' stroke-dasharray="7 5"' if tracejada else ""
    out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fundo}" stroke="{cor}" stroke-width="1.6"{dash}/>')
    tx = cx
    if num:
        out.append(f'<circle cx="{x + 30}" cy="{y + h / 2}" r="17" fill="{cor}"/>')
        t(x + 30, y + h / 2 + 5, num, 13, "#0b0b10", 700)
        tx = cx + 14
    if sub:
        t(tx, y + h / 2 - 4, titulo, 15.5, "#fafafa", 650)
        t(tx, y + h / 2 + 16, sub, 12.5, "#a1a1aa")
    else:
        t(tx, y + h / 2 + 5, titulo, 15.5, "#fafafa", 650)
    return {"cx": cx, "top": y, "bot": y + h, "l": x, "r": x + w, "my": y + h / 2}


def seta(pontos, cor="#71717a", tracejada=False, rotulo="", rx=None, ry=None, ranchor="start"):
    d = "M" + " L".join(f"{a},{b}" for a, b in pontos)
    dash = ' stroke-dasharray="6 5"' if tracejada else ""
    mid = "seta-" + cor.strip("#")
    out.append(f'<path d="{d}" fill="none" stroke="{cor}" stroke-width="1.8"{dash} marker-end="url(#{mid})"/>')
    if rotulo:
        t(rx, ry, rotulo, 12.5, cor, 600, ranchor)


def desce(a, b, cor="#71717a"):
    """Liga a parte de baixo de a ao topo de b, com cotovelo se não estiverem alinhadas."""
    if abs(a["cx"] - b["cx"]) < 1:
        seta([(a["cx"], a["bot"]), (b["cx"], b["top"] - 2)], cor)
    else:
        meio = (a["bot"] + b["top"]) / 2
        seta([(a["cx"], a["bot"]), (a["cx"], meio), (b["cx"], meio), (b["cx"], b["top"] - 2)], cor)


faixas = []
y = 120


def faixa_inicio(nome, fase):
    global y
    faixas.append([nome, fase, y - 22, None])
    y += 24


def faixa_fim():
    faixas[-1][3] = y - GAP + 22


def prox(h=BH):
    global y
    atual = y
    y += h + GAP
    return atual


# ---------------------------------------------------------------- 1. ativação
faixa_inicio("1 · Ativação automática", "ativ")
pedido = caixa(CX, prox(56), "Você pede um site ou dashboard", "em qualquer pasta, em qualquer conversa", "ativ", h=56, forma="pill")
hook = caixa(CX, prox(), "Detector do plugin (hook)", "reconhece pedidos de criação; ignora dúvidas, bugs e /comandos", "ativ")
perg = caixa(CX, prox(70), "Deseja usar a tecnologia de criação de sites", "futuristas Design Systems Evolution?", "ok", w=520, h=70)
faixa_fim()
nao = caixa(170, perg["top"] + 4, "Não", "Claude segue normal", "neu", w=200, h=62)

# ---------------------------------------------------------------- 2. entender
faixa_inicio("2 · Entender o pedido", "ent")
diretor = caixa(CX, prox(), "Diretor (skill criar-site)", "define a pasta do site e anota tudo em _projeto/estado.md", "ent")
brief = caixa(CX, prox(), "Briefing", "negócio, público, objetivo, tom e o que falta saber", "ent", num="01")
cur = caixa(CX, prox(70), "Curador de referências", "escolhe 2 a 4 modelos e diz o que levar de cada um", "ent", num="02", h=70)
okA = caixa(CX, prox(50), "Você aprova  A", "", "ok", w=260, h=50, forma="pill")
faixa_fim()
ref = caixa(170, cur["top"] - 6, "Referência", "40 modelos · leve, médio ou pesado", "neu", w=250, h=82)
down = caixa(170, diretor["top"], "1ª vez: download", "≈260 MB, uma vez só", "neu", w=250, h=62, tracejada=True)

# ---------------------------------------------------------------- 3. criar
faixa_inicio("3 · Planejar e criar o visual", "cri")
yl = prox()
arq = caixa(CX - 130, yl, "Arquitetura", "páginas e seções", "cri", w=230, num="03")
txt = caixa(CX + 130, yl, "Textos", "títulos, botões, SEO", "cri", w=230, num="04")
arte = caixa(CX, prox(70), "Direção de arte", "cores, fontes, layout · diferente das criações anteriores", "cri", num="05", h=70)
yl = prox()
ds = caixa(CX - 130, yl, "Design system", "tokens e componentes", "cri", w=230, num="06")
mid = caixa(CX + 130, yl, "Imagens e ícones", "otimizadas e licenciadas", "cri", w=230, num="07")
okB = caixa(CX, prox(50), "Você aprova  B", "", "ok", w=260, h=50, forma="pill")
faixa_fim()

# ---------------------------------------------------------------- 4. construir e revisar
faixa_inicio("4 · Construir e revisar", "con")
fe = caixa(CX, prox(70), "Código do site", "HTML, CSS e JS, do celular ao monitor grande", "con", num="08", h=70)
adapt = caixa(1030, fe["top"] - 4, "Modo adaptativo", "alto, médio ou leve", "con", w=210, h=78, tracejada=True)
mo = caixa(CX, prox(), "Animações", "entrada, rolagem e interação", "con", num="09")
yl = prox(70)
ac = caixa(CX - 250, yl, "Acessibilidade", "WCAG 2.2 AA", "con", w=230, h=70, num="10")
seo = caixa(CX, yl, "SEO e velocidade", "inclusive em aparelho fraco", "con", w=230, h=70, num="10")
qa = caixa(CX + 250, yl, "Revisor de qualidade", "nota de 0 a 100", "con", w=230, h=70, num="10")
okC = caixa(CX, prox(50), "Você aprova  C", "", "ok", w=260, h=50, forma="pill")
faixa_fim()

# ---------------------------------------------------------------- 5. entregar e aprender
faixa_inicio("5 · Entregar e aprender (fator X)", "apr")
yl = prox(70)
pub = caixa(CX - 140, yl, "Publicação", "só com o seu sim", "apr", w=250, h=70, num="11", tracejada=True)
arqv = caixa(CX + 140, yl, "Arquivista de evolução", "sempre, ao final", "apr", w=250, h=70, num="12")
vit = caixa(CX + 140, prox(), "Vitrine com dados fictícios", "site + design system + ficha.json", "apr", w=330)
val = caixa(CX + 140, prox(), "Validação automática", "nenhum nome, contato ou foto real", "apr", w=330)
evo = caixa(CX + 140, prox(82), "Evolução + REPERTORIO.md", "notas, lições, feedback e o que está saturado", "apr", w=360, h=82)
faixa_fim()
entrega = caixa(CX - 300, vit["top"], "Você recebe", "sites/<nome>/: site, design system e docs", "neu", w=300, h=BH)

H = y + 120

# ---------------------------------------------------------------- setas
desce(pedido, hook)
desce(hook, perg)
seta([(perg["l"], perg["my"]), (nao["r"] + 2, perg["my"])], "#a1a1aa", rotulo="não", rx=(perg["l"] + nao["r"]) / 2, ry=perg["my"] - 8, ranchor="middle")
seta([(perg["cx"], perg["bot"]), (diretor["cx"], diretor["top"] - 2)], COR["ok"][0], rotulo="sim", rx=perg["cx"] + 10, ry=perg["bot"] + 22)
seta([(diretor["l"], diretor["my"]), (down["r"] + 2, diretor["my"])], "#a1a1aa", tracejada=True)
seta([(down["cx"], down["bot"]), (ref["cx"], ref["top"] - 2)], "#a1a1aa", tracejada=True)
desce(diretor, brief)
desce(brief, cur)
seta([(ref["r"], cur["my"]), (cur["l"] - 2, cur["my"])], "#a1a1aa")
desce(cur, okA)
desce(okA, arq)
seta([(arq["r"], arq["my"]), (txt["l"] - 2, arq["my"])])
seta([(txt["cx"], txt["bot"]), (txt["cx"], (txt["bot"] + arte["top"]) / 2), (CX, (txt["bot"] + arte["top"]) / 2), (CX, arte["top"] - 2)])
desce(arte, ds)
desce(arte, mid)
desce(ds, okB)
desce(mid, okB)
seta([(adapt["l"], fe["my"]), (fe["r"] + 2, fe["my"])], COR["con"][0], tracejada=True)
desce(okB, fe)
desce(fe, mo)
for b in (ac, seo, qa):
    desce(mo, b)
for b in (ac, seo, qa):
    desce(b, okC)
# reprovado volta ao código
rx = 70
seta([(ac["l"], ac["my"]), (rx, ac["my"]), (rx, fe["my"]), (fe["l"] - 2, fe["my"])], "#fb7185",
     rotulo="reprovou: cada correção", rx=rx + 12, ry=fe["my"] + 40)
t(rx + 12, fe["my"] + 58, "vai ao agente certo e", 12.5, "#fb7185", 600, "start")
t(rx + 12, fe["my"] + 76, "a revisão roda de novo", 12.5, "#fb7185", 600, "start")
desce(okC, pub)
desce(okC, arqv)
seta([(pub["r"], pub["my"]), (arqv["l"] - 2, pub["my"])], COR["apr"][0])
desce(arqv, vit, COR["apr"][0])
desce(vit, val, COR["apr"][0])
desce(val, evo, COR["apr"][0])
seta([(pub["cx"], pub["bot"]), (entrega["cx"], entrega["top"] - 2)] if abs(pub["cx"] - entrega["cx"]) < 1 else
     [(pub["cx"], pub["bot"]), (pub["cx"], pub["bot"] + 17), (entrega["cx"], pub["bot"] + 17), (entrega["cx"], entrega["top"] - 2)], "#a1a1aa")
# laço de aprendizado
lx = W - 60
verde = COR["apr"][0]
seta([(evo["r"], evo["my"]), (lx, evo["my"]), (lx, cur["my"]), (cur["r"] + 2, cur["my"])], verde)
seta([(lx, arte["my"]), (arte["r"] + 2, arte["my"])], verde)
out.append(f'<g transform="translate({lx - 14},{(cur["my"] + evo["my"]) / 2}) rotate(-90)">')
t(0, 0, "O PRÓXIMO SITE APRENDE COM ESTE", 13, verde, 700, "middle", 'letter-spacing="2"')
out.append("</g>")
t(lx - 8, cur["my"] - 12, "recomenda as mais parecidas", 12, verde, 600, "end")
t(lx - 8, arte["my"] - 12, "evita repetir o saturado", 12, verde, 600, "end")

# ---------------------------------------------------------------- montagem
corpo = "\n".join(out)
fx = []
for nome, fase, y0, y1 in faixas:
    cor, _ = COR[fase]
    fx.append(f'<rect x="24" y="{y0}" width="{W - 48}" height="{y1 - y0}" rx="18" fill="{cor}" fill-opacity="0.045" stroke="{cor}" stroke-opacity="0.22"/>')
    fx.append(f'<text x="44" y="{y0 + 26}" font-size="13" fill="{cor}" font-weight="700" letter-spacing="1.5" {FONT}>{escape(nome.upper())}</text>')
marcadores = "".join(
    f'<marker id="seta-{c.strip("#")}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
    f'<path d="M0,0 L10,5 L0,10 z" fill="{c}"/></marker>'
    for c in {"#71717a", "#a1a1aa", "#fb7185", COR["apr"][0], COR["ok"][0], COR["con"][0]})
leg_y = H - 62
legenda = (f'<text x="{W / 2}" y="{leg_y}" font-size="12.5" fill="#71717a" text-anchor="middle" {FONT}>'
           "Caixas numeradas: os 14 agentes · amarelo: pontos em que você decide · tracejado: automático ou opcional · "
           "Referência e Evolução ficam na pasta de dados do plugin</text>")
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-labelledby="titulo desc">
<title id="titulo">Fluxo completo do Design Systems Evolution</title>
<desc id="desc">Do pedido de um site até a entrega, com a equipe de 14 agentes, as três aprovações do usuário e o laço de aprendizado em que cada criação entra no repertório com dados fictícios.</desc>
<defs>{marcadores}
<pattern id="grade" width="32" height="32" patternUnits="userSpaceOnUse"><path d="M32 0H0V32" fill="none" stroke="#ffffff" stroke-opacity="0.035"/></pattern></defs>
<rect width="{W}" height="{H}" rx="24" fill="#0b0c12"/>
<rect width="{W}" height="{H}" rx="24" fill="url(#grade)"/>
<text x="44" y="62" font-size="26" fill="#fafafa" font-weight="700" {FONT}>Design Systems Evolution · como tudo funciona</text>
<text x="44" y="88" font-size="14" fill="#a1a1aa" {FONT}>Do pedido à entrega, e como cada site entregue ensina o próximo.</text>
{"".join(fx)}
{corpo}
{legenda}
</svg>
'''
open(sys.argv[1] if len(sys.argv) > 1 else "docs/img/fluxo-completo.svg", "w", encoding="utf-8", newline="\n").write(svg)
print("ok", W, H)
