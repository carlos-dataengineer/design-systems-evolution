"""Repertório próprio: o Design Systems Evolution aprendendo com o que ele mesmo criou.

Cada site ou dashboard entregue vira uma entrada em Evolução/, no mesmo formato das
referências, com três abas (Overview, Components e Vitrine, que é o site com dados
fictícios) e uma ficha.json com o "DNA" da criação: tipo, nicho, atmosfera, paleta,
fontes, assinaturas visuais, técnicas, nota do revisor, o que o usuário aprovou e o
que pediu para mudar, e as lições aprendidas.

Este script lê essas fichas e devolve o que a equipe precisa para o próximo projeto:

    python scripts/repertorio.py proxima-versao <EVOLUCAO> <slug>
        Nome da pasta da próxima versão (ex.: navalha-v2-design-system).

    python scripts/repertorio.py validar <pasta-da-entrada> [--proibido TEXTO ...]
        Confere a ficha, as três abas e procura dados reais esquecidos na vitrine
        (e-mails, telefones, CPF, CNPJ, chaves de API e os textos proibidos, como o
        nome real do cliente). Sai com 1 se encontrar algum problema.

    python scripts/repertorio.py recomendar <EVOLUCAO> --briefing <arquivo> [--n 5]
        Ordena as criações anteriores pela semelhança com o briefing, pesando a nota
        de qualidade e a aprovação do usuário, e lista o que está saturado (usado
        demais nas últimas criações) para a nova criação não repetir.

    python scripts/repertorio.py consolidar <EVOLUCAO>
        Gera <EVOLUCAO>/REPERTORIO.md: números do acervo, o que mais aparece, o que
        está saturado e as lições acumuladas (as repetidas sobem para o topo).

Só lê arquivos de texto; não executa nada das pastas que analisa.
"""
import json
import re
import sys
import unicodedata
from collections import Counter
from datetime import date
from pathlib import Path

OBRIGATORIOS = {
    "slug": str, "versao": int, "criado": str, "tipo": str, "nicho": str,
    "atmosfera": list, "paleta": list, "fontes": list, "assinaturas": list, "nota_qa": (int, float),
}
PESOS = {"tipo": 3.0, "nicho": 3.0, "atmosfera": 2.0, "assinaturas": 1.0, "tecnicas": 1.0, "secoes": 0.5, "fontes": 0.5}
RECENTES = 6       # quantas criações recentes contam para "saturado"
SATURADO = 3       # usado em pelo menos 3 das recentes
VAZIAS = {"de", "da", "do", "das", "dos", "para", "com", "sem", "uma", "que", "por", "em", "no", "na", "nos",
          "nas", "ou", "um", "os", "as", "ao", "aos", "the", "and", "for", "site", "pagina", "mais", "muito",
          "seu", "sua", "seus", "suas", "como", "sobre", "ate", "pelo", "pela", "ser", "ter", "tem", "nao"}
TEXTO = (".html", ".htm", ".css", ".js", ".mjs", ".json", ".md", ".txt", ".svg", ".xml", ".csv", ".webmanifest")
EMAILS_OK = re.compile(r"@(exemplo|example)\.(com|org|net)(\.br)?$|@[\w.-]+\.(test|example|invalid)$", re.I)


def sem_acento(texto: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", texto) if unicodedata.category(c) != "Mn").lower()


def termos(texto: str) -> set[str]:
    return {t for t in re.findall(r"[a-z0-9]{3,}", sem_acento(texto)) if t not in VAZIAS}


def ler_ficha(pasta: Path) -> dict | None:
    try:
        f = json.loads((pasta / "ficha.json").read_text(encoding="utf-8"))
        return f if isinstance(f, dict) else None
    except (OSError, ValueError):
        return None


def fichas(evolucao: Path) -> list[dict]:
    lista = []
    if not evolucao.is_dir():
        return lista
    for pasta in sorted(p for p in evolucao.iterdir() if p.is_dir()):
        f = ler_ficha(pasta)
        if f:
            f["_pasta"] = pasta.name
            lista.append(f)
    return lista


def recentes(lista: list[dict], n: int = RECENTES) -> list[dict]:
    return sorted(lista, key=lambda f: (str(f.get("criado", "")), f.get("versao", 0)), reverse=True)[:n]


# ---------------------------------------------------------------- versões

def proxima_versao(evolucao: Path, slug: str) -> str:
    slug = re.sub(r"[^a-z0-9-]+", "-", sem_acento(slug)).strip("-") or "site"
    usadas = [0]
    if evolucao.is_dir():
        for p in evolucao.iterdir():
            m = re.fullmatch(re.escape(slug) + r"-v(\d+)-design-system", p.name)
            if m:
                usadas.append(int(m.group(1)))
    return f"{slug}-v{max(usadas) + 1}-design-system"


# ---------------------------------------------------------------- validação

def problemas_da_ficha(ficha: dict | None) -> list[str]:
    if ficha is None:
        return ["ficha.json ausente ou inválida"]
    erros = []
    for campo, tipo in OBRIGATORIOS.items():
        if not isinstance(ficha.get(campo), tipo) or ficha.get(campo) in ("", []):
            erros.append(f"ficha.json: campo '{campo}' ausente ou vazio")
    if ficha.get("dados_ficticios") is not True:
        erros.append("ficha.json: 'dados_ficticios' precisa ser true (a vitrine só entra com dados fictícios)")
    nota = ficha.get("nota_qa")
    if isinstance(nota, (int, float)) and not 0 <= nota <= 100:
        erros.append("ficha.json: 'nota_qa' fora de 0 a 100")
    return erros


def vazamentos(texto: str, proibidos: list[str]) -> list[str]:
    achados = []
    for email in set(re.findall(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+", texto)):
        if not EMAILS_OK.search(email) and not re.search(r"\.(png|jpe?g|webp|avif|svg|gif)$", email, re.I):
            achados.append(f"e-mail real: {email}")
    for tel in set(re.findall(r"(?:\+?55\s?)?\(?\b\d{2}\)?\s?9?\d{4}[-\s]?\d{4}\b", texto)):
        digitos = re.sub(r"\D", "", tel)
        if 10 <= len(digitos) <= 13 and not digitos.endswith("0000") and len(set(digitos)) > 2:
            achados.append(f"telefone que parece real: {tel.strip()} (use um final 0000)")
    for cpf in set(re.findall(r"\b\d{3}\.\d{3}\.\d{3}-\d{2}\b", texto)):
        achados.append(f"CPF: {cpf}")
    for cnpj in set(re.findall(r"\b\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2}\b", texto)):
        achados.append(f"CNPJ: {cnpj}")
    for chave in set(re.findall(r"\b(?:sk-[A-Za-z0-9_-]{16,}|AKIA[0-9A-Z]{16}|AIza[0-9A-Za-z_-]{30,}|gh[pousr]_[A-Za-z0-9]{30,})", texto)):
        achados.append(f"chave de API: {chave[:8]}…")
    base = sem_acento(texto)
    for termo in proibidos:
        t = sem_acento(termo.strip())
        if len(t) >= 3 and t in base:
            achados.append(f"dado real do cliente: {termo.strip()}")
    return achados


def validar(pasta: Path, proibidos: list[str]) -> list[str]:
    erros = problemas_da_ficha(ler_ficha(pasta))
    for rel in ("design-system.html", "assets/overview/index.html", "assets/components/index.html", "assets/vitrine/index.html"):
        if not (pasta / rel).is_file():
            erros.append(f"falta {rel}")
    for arq in sorted(pasta.rglob("*")):
        if arq.is_file() and arq.suffix.lower() in TEXTO and arq.name != "ficha.json":
            try:
                texto = arq.read_text(encoding="utf-8", errors="ignore")
            except OSError:
                continue
            erros += [f"{arq.relative_to(pasta).as_posix()}: {a}" for a in vazamentos(texto, proibidos)]
    if (pasta / "ficha.json").is_file():
        texto = (pasta / "ficha.json").read_text(encoding="utf-8", errors="ignore")
        erros += [f"ficha.json: {a}" for a in vazamentos(texto, proibidos)]
    return erros


# ---------------------------------------------------------------- recomendação

def lista_de(ficha: dict, campo: str) -> list[str]:
    valor = ficha.get(campo) or []
    return [valor] if isinstance(valor, str) else [str(v) for v in valor]


def pontuar(ficha: dict, alvo: set[str]) -> tuple[float, list[str]]:
    sim, motivos = 0.0, []
    for campo, peso in PESOS.items():
        achou = set()
        for item in lista_de(ficha, campo):
            achou |= termos(item) & alvo
        if achou:
            sim += peso * len(achou)
            motivos.append(f"{campo}: {', '.join(sorted(achou))}")
    nota = ficha.get("nota_qa") if isinstance(ficha.get("nota_qa"), (int, float)) else 85
    qualidade = nota / 100 * (1.1 if ficha.get("aprovado_de_primeira") else 1.0)
    return round(sim * qualidade, 3), motivos


def saturados(lista: list[dict]) -> dict[str, list[str]]:
    ultimas = recentes(lista)
    saida = {}
    for campo in ("fontes", "assinaturas", "tecnicas", "atmosfera"):
        conta = Counter(sem_acento(v).strip() for f in ultimas for v in set(lista_de(f, campo)))
        saida[campo] = [v for v, n in conta.most_common() if n >= SATURADO]
    conta = Counter(lista_de(f, "paleta")[0].lower() for f in ultimas if lista_de(f, "paleta"))
    saida["cor principal"] = [c for c, n in conta.most_common() if n >= SATURADO]
    return {k: v for k, v in saida.items() if v}


def recomendar(evolucao: Path, briefing: str, n: int = 5) -> str:
    lista = fichas(evolucao)
    if not lista:
        return ("# Repertório próprio\n\nAinda não há criações anteriores em Evolução/. "
                "Use só a biblioteca de referências; este site será a primeira entrada do repertório.\n")
    alvo = termos(briefing)
    notas = sorted(((pontuar(f, alvo), f) for f in lista), key=lambda x: (-x[0][0], -float(x[1].get("nota_qa", 0))))
    linhas = ["# Repertório próprio: recomendação para este briefing", "",
              f"{len(lista)} criações no acervo. Ordem: semelhança com o briefing × nota de qualidade × aprovação do usuário.", ""]
    parecidas = [(p, f) for p, f in notas if p[0] > 0][:n]
    if parecidas:
        linhas += ["## Mais parecidas", ""]
        for (score, motivos), f in parecidas:
            ap = f.get("aprendizados") or {}
            linhas += [f"### {f['_pasta']} · {score} pontos · nota {f.get('nota_qa', '?')}",
                       f"- {f.get('tipo', '?')} · {f.get('nicho', '?')} · {', '.join(lista_de(f, 'atmosfera'))}",
                       f"- Por quê: {'; '.join(motivos)}",
                       f"- Assinaturas: {', '.join(lista_de(f, 'assinaturas')) or '-'}"]
            if ap.get("funcionou"):
                linhas.append(f"- Funcionou: {'; '.join(map(str, ap['funcionou']))}")
            if ap.get("evitar"):
                linhas.append(f"- Evitar: {'; '.join(map(str, ap['evitar']))}")
            linhas.append("")
    else:
        linhas += ["Nenhuma criação anterior parecida com este briefing. Melhores notas, para inspiração livre:", ""]
        for f in sorted(lista, key=lambda f: -float(f.get("nota_qa", 0)))[:3]:
            linhas.append(f"- {f['_pasta']} · nota {f.get('nota_qa', '?')} · {f.get('tipo', '?')} · {f.get('nicho', '?')}")
        linhas.append("")
    sat = saturados(lista)
    linhas += ["## Saturado nas últimas criações (não repita)", ""]
    linhas += [f"- {campo}: {', '.join(v)}" for campo, v in sat.items()] or ["- nada saturado ainda"]
    linhas += ["", "Regra de originalidade: a direção visual nova precisa diferir das 3 mais parecidas em pelo menos "
               "2 destes 4 pontos: cor principal, par de fontes, assinaturas visuais e composição do hero.", ""]
    return "\n".join(linhas)


# ---------------------------------------------------------------- consolidação

def consolidar(evolucao: Path) -> Path:
    lista = fichas(evolucao)
    linhas = ["# Repertório do Design Systems Evolution", "",
              f"Atualizado em {date.today().isoformat()} por `scripts/repertorio.py consolidar`. "
              "Cada entrada é uma criação própria com dados fictícios.", ""]
    if not lista:
        linhas.append("Ainda vazio. Cada site entregue entra aqui.")
    else:
        notas = [float(f["nota_qa"]) for f in lista if isinstance(f.get("nota_qa"), (int, float))]
        de_primeira = sum(1 for f in lista if f.get("aprovado_de_primeira"))
        linhas += [f"- **Criações:** {len(lista)}",
                   f"- **Nota média do revisor:** {sum(notas) / len(notas):.1f}" if notas else "- **Nota média:** -",
                   f"- **Aprovadas pelo usuário sem pedir mudanças:** {de_primeira} de {len(lista)}",
                   f"- **Tipos:** {', '.join(f'{t} ({n})' for t, n in Counter(f.get('tipo', '?') for f in lista).most_common())}",
                   "", "## O que mais aparece", ""]
        for campo in ("fontes", "assinaturas", "tecnicas", "atmosfera"):
            conta = Counter(v for f in lista for v in set(lista_de(f, campo)))
            if conta:
                linhas.append(f"- **{campo}:** {', '.join(f'{v} ({n})' for v, n in conta.most_common(8))}")
        sat = saturados(lista)
        linhas += ["", f"## Saturado nas últimas {RECENTES} criações", ""]
        linhas += [f"- {campo}: {', '.join(v)}" for campo, v in sat.items()] or ["- nada saturado"]
        for chave, titulo in (("funcionou", "Lições: o que funcionou"), ("evitar", "Lições: o que evitar")):
            conta, texto_original = Counter(), {}
            for f in lista:
                for item in (f.get("aprendizados") or {}).get(chave, []) or []:
                    k = sem_acento(str(item)).strip(" .")
                    conta[k] += 1
                    texto_original.setdefault(k, str(item).strip())
            if conta:
                linhas += ["", f"## {titulo}", ""]
                linhas += [f"- {texto_original[k]}" + (f" ({n} vezes)" if n > 1 else "") for k, n in conta.most_common(20)]
        feedback = Counter()
        for f in lista:
            for item in (f.get("feedback") or {}).get("pediu_mudar", []) or []:
                feedback[str(item).strip()] += 1
        if feedback:
            linhas += ["", "## O que o usuário mais pediu para mudar", ""]
            linhas += [f"- {k}" + (f" ({n} vezes)" if n > 1 else "") for k, n in feedback.most_common(15)]
        linhas += ["", "## Acervo", "", "| Criação | Tipo | Nicho | Nota | Data |", "|---|---|---|---|---|"]
        for f in recentes(lista, len(lista)):
            linhas.append(f"| [{f['_pasta']}]({f['_pasta']}/design-system.html) | {f.get('tipo', '?')} | "
                          f"{f.get('nicho', '?')} | {f.get('nota_qa', '?')} | {str(f.get('criado', ''))[:10]} |")
    destino = evolucao / "REPERTORIO.md"
    evolucao.mkdir(parents=True, exist_ok=True)
    destino.write_text("\n".join(linhas) + "\n", encoding="utf-8")
    return destino


# ---------------------------------------------------------------- linha de comando

def valor_de(argv: list[str], opcao: str) -> list[str]:
    return [argv[i + 1] for i, a in enumerate(argv[:-1]) if a == opcao]


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if len(argv) < 2:
        print(__doc__)
        return 2
    cmd, pasta = argv[0], Path(argv[1]).expanduser()
    if cmd == "proxima-versao" and len(argv) >= 3:
        print(proxima_versao(pasta, argv[2]))
        return 0
    if cmd == "validar":
        erros = validar(pasta, valor_de(argv, "--proibido"))
        for e in erros:
            print("  PROBLEMA:", e)
        print("Entrada pronta para o repertório." if not erros else f"{len(erros)} problema(s). Corrija e valide de novo.")
        return 1 if erros else 0
    if cmd == "recomendar":
        arquivos = valor_de(argv, "--briefing")
        briefing = ""
        for a in arquivos:
            try:
                briefing += Path(a).read_text(encoding="utf-8", errors="ignore") + "\n"
            except OSError:
                print(f"Não consegui ler o briefing: {a}")
                return 2
        n = int((valor_de(argv, "--n") or ["5"])[0])
        print(recomendar(pasta, briefing, n))
        return 0
    if cmd == "consolidar":
        print(f"Gerado: {consolidar(pasta)}")
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
