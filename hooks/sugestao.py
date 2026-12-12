"""Hook UserPromptSubmit do plugin Design Systems Evolution (chamado por hooks/sugestao.sh).

Quando a mensagem do usuário pede para criar um site, landing page, dashboard
ou painel, injeta uma instrução para o Claude perguntar, antes de qualquer
coisa, se a pessoa quer usar o Design Systems Evolution.

Nunca bloqueia a mensagem: em qualquer erro, sai em silêncio.
"""
import json
import re
import sys
import unicodedata

PERGUNTA = "Deseja usar a tecnologia de criação de sites futuristas Design Systems Evolution?"

VERBOS = (
    r"cri|fa[zc]|fac[ao]|faca|mont|desenvolv|constru|ger[ae]|desenh|elabor|program|"
    r"quero|queria|preciso|precisava|gostaria|bol[ae]|refa[zc]|refaca|redesenh|"
    r"build|create|make|design|develop|code|need|want"
)
ALVOS = (
    r"sites?|websites?|web ?sites?|landing ?pages?|landings?|lps?|paginas? (web|de vendas|de captura|inicial)|"
    r"home ?pages?|homepages?|portfolios?|dashboards?|dashs?|paineis|painel|"
    r"web ?apps?|one ?pages?|onepages?|hotsites?|blogs?|lojas? virtu\w*|e-?commerce"
)
PADRAO = re.compile(rf"\b({VERBOS})\w*\b.{{0,80}}?\b({ALVOS})\b", re.S)
JA_CITADO = re.compile(r"design systems evolution|/criar-site", re.I)


def sem_acento(texto: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", texto) if unicodedata.category(c) != "Mn").lower()


def deve_perguntar(prompt: str) -> bool:
    """True quando a mensagem pede a criação de um site ou dashboard."""
    texto = (prompt or "").strip()
    if not texto or texto.startswith("/"):  # comando explícito: a pessoa já escolheu a ferramenta
        return False
    if JA_CITADO.search(texto):
        return False
    return bool(PADRAO.search(sem_acento(texto[:4000])))


def saida_hook() -> dict:
    contexto = (
        "[Design Systems Evolution] Esta mensagem parece pedir a criação de um site, landing page ou dashboard. "
        "Se nesta conversa o usuário ainda não respondeu sobre isso, antes de fazer qualquer outra coisa "
        f"responda apenas com esta pergunta, sozinha na última linha: \"{PERGUNTA}\" e espere a resposta. "
        "Se ele responder que sim, use a skill design-systems-evolution:criar-site. Se responder que não, siga normalmente. "
        "Se ele já respondeu nesta conversa, não pergunte de novo e siga a escolha dele."
    )
    return {"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": contexto}}


def main() -> None:
    try:
        dados = json.loads(sys.stdin.buffer.read().decode("utf-8", errors="ignore") or "{}")
        prompt = str(dados.get("prompt", ""))
    except Exception:
        return
    if deve_perguntar(prompt):
        sys.stdout.write(json.dumps(saida_hook()))


if __name__ == "__main__":
    main()
