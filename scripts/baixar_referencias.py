"""Baixa (ou atualiza) todos os design systems de https://ds.asimov.academy/.

Uso:
    python scripts/baixar_referencias.py <pasta-destino>            # baixa só o que falta
    python scripts/baixar_referencias.py <pasta-destino> --forcar   # baixa tudo de novo

No plugin, a pasta-destino é ${CLAUDE_PLUGIN_DATA}/Referência (sobrevive às atualizações).
Sem pasta-destino, usa ./Referência na pasta atual.

A galeria publica um manifest (gallery-manifest.json) com a lista completa de
arquivos de cada design system. O script lê esse manifest, baixa cada arquivo
mantendo a estrutura de pastas e grava um catalogo.json com nome, pasta e data.

Cada arquivo é gravado primeiro com a extensão .parcial e só depois renomeado,
então um download interrompido nunca deixa arquivo pela metade na biblioteca.

Códigos de saída: 0 tudo certo · 1 algum arquivo faltou ou deu erro · 2 não foi
possível ler o manifest (sem internet ou galeria fora do ar).
"""
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

BASE = "https://ds.asimov.academy/"
UA = {"User-Agent": "Mozilla/5.0 (design-systems-evolution downloader)"}


def baixar(url: str) -> bytes | None:
    """Baixa uma URL com até 3 tentativas. Devolve None em 404 ou falha persistente."""
    for tentativa in range(3):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
        except Exception:
            pass
        time.sleep(1.5 * (tentativa + 1))
    return None


def caminho_seguro(base: Path, relativo: str) -> Path:
    """Junta base e relativo, recusando qualquer caminho que saia da base."""
    if not relativo or Path(relativo).is_absolute():
        raise ValueError(f"caminho inválido: {relativo!r}")
    base = base.resolve()
    alvo = (base / relativo).resolve()
    if alvo == base or base not in alvo.parents:
        raise ValueError(f"caminho fora da pasta: {relativo!r}")
    return alvo


def longo_caminho(p: Path) -> Path:
    """No Windows, usa o prefixo \\\\?\\ para aceitar caminhos com mais de 260 caracteres."""
    s = str(p.resolve())
    if os.name == "nt" and not s.startswith("\\\\?\\"):
        s = "\\\\?\\" + s
    return Path(s)


def gravar_atomico(alvo: Path, dados: bytes) -> None:
    longo = longo_caminho(alvo)
    longo.parent.mkdir(parents=True, exist_ok=True)
    tmp = longo.with_name(longo.name + ".parcial")
    tmp.write_bytes(dados)
    os.replace(tmp, longo)


def validar_manifest(manifest) -> tuple[list[dict], list[str]]:
    """Separa as entradas válidas das inválidas (sem derrubar o processo inteiro)."""
    validos, problemas = [], []
    if not isinstance(manifest, list):
        return [], ["o manifest não é uma lista"]
    for i, ds in enumerate(manifest):
        if not isinstance(ds, dict) or not all(isinstance(ds.get(k), str) for k in ("folder", "name", "path")) \
                or not isinstance(ds.get("files"), list):
            problemas.append(f"entrada {i} incompleta")
            continue
        validos.append(ds)
    return validos, problemas


def montar_tarefas(manifest: list[dict], destino: Path) -> tuple[list[tuple[str, Path]], list[str]]:
    tarefas, recusados = [], []
    for ds in manifest:
        try:
            pasta = caminho_seguro(destino, ds["folder"])
        except ValueError as e:
            recusados.append(str(e))
            ds["_recusado"] = True
            continue
        for rel in list(ds["files"]) + ["assets/preview.jpg"]:  # a prévia é opcional
            try:
                alvo = caminho_seguro(pasta, str(rel))
            except ValueError as e:
                recusados.append(str(e))
                continue
            url = BASE + urllib.parse.quote(f"{ds['path']}/{rel}")
            tarefas.append((url, alvo))
    return tarefas, recusados


def executar(tarefa: tuple[str, Path], forcar: bool, baixar_fn=baixar) -> str:
    url, alvo = tarefa
    if longo_caminho(alvo).exists() and not forcar:
        return "pulado"
    dados = baixar_fn(url)
    if dados is None:
        return "sem-previa" if url.endswith("preview.jpg") else "faltou"
    try:
        gravar_atomico(alvo, dados)
    except OSError as e:
        print("  ERRO ao gravar:", alvo, e)
        return "erro"
    return "ok"


def gravar_catalogo(manifest: list[dict], destino: Path) -> None:
    catalogo = [
        {
            "nome": ds["name"],
            "pasta": ds["folder"],
            "criado": ds.get("created"),
            "arquivos": len(ds["files"]),
            "abrir": f"{ds['folder']}/design-system.html",
            "origem": BASE + ds["path"] + "/design-system.html",
        }
        for ds in sorted(manifest, key=lambda d: d["name"].lower())
        if not ds.get("_recusado")
    ]
    (destino / "catalogo.json").write_text(json.dumps(catalogo, ensure_ascii=False, indent=2), encoding="utf-8")


def main(argv: list[str] | None = None, baixar_fn=baixar) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    forcar = "--forcar" in argv
    args = [a for a in argv if not a.startswith("--")]
    destino = Path(args[0]).expanduser().resolve() if args else Path.cwd() / "Referência"
    print(f"Destino: {destino}")

    bruto = baixar_fn(BASE + "gallery-manifest.json")
    try:
        manifest = json.loads(bruto) if bruto else None
    except ValueError:
        manifest = None
    if manifest is None:
        print("Não foi possível ler a lista de design systems da galeria (sem internet ou site fora do ar).")
        print("Nada foi alterado. Tente de novo mais tarde.")
        return 2

    manifest, problemas = validar_manifest(manifest)
    destino.mkdir(parents=True, exist_ok=True)
    tarefas, recusados = montar_tarefas(manifest, destino)

    with ThreadPoolExecutor(max_workers=8) as pool:
        resultados = list(pool.map(lambda t: executar(t, forcar, baixar_fn), tarefas))

    gravar_catalogo(manifest, destino)

    contagem = Counter(resultados)
    print(f"{len(manifest)} design systems · {len(tarefas)} arquivos")
    for k, v in sorted(contagem.items()):
        print(f"  {k}: {v}")
    for p in problemas + recusados:
        print("  IGNORADO:", p)
    faltas = [t[0] for t, r in zip(tarefas, resultados) if r in ("faltou", "erro")]
    for u in faltas[:20]:
        print("  FALTOU:", u)
    if faltas:
        print("Rode de novo para tentar baixar o que faltou.")
    return 1 if faltas else 0


if __name__ == "__main__":
    sys.exit(main())
