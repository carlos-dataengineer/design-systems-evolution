"""Baixa (ou atualiza) todos os design systems de https://ds.asimov.academy/.

Uso:
    python scripts/baixar_referencias.py <pasta-destino>            # baixa só o que falta
    python scripts/baixar_referencias.py <pasta-destino> --forcar   # baixa tudo de novo

No plugin, a pasta-destino é ${CLAUDE_PLUGIN_DATA}/Referência (sobrevive às atualizações).
Sem pasta-destino, usa ./Referência na pasta atual.

A galeria publica um manifest (gallery-manifest.json) com a lista completa de
arquivos de cada design system. O script lê esse manifest, baixa cada arquivo
mantendo a estrutura de pastas e grava um catalogo.json com nome, pasta e data.
"""
import json
import os
import sys
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

BASE = "https://ds.asimov.academy/"
UA = {"User-Agent": "Mozilla/5.0 (design-systems-evolution downloader)"}


def baixar(url: str) -> bytes | None:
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
    alvo = (base / relativo).resolve()
    if base.resolve() not in alvo.parents:
        raise ValueError(f"caminho fora da pasta: {relativo}")
    return alvo


def longo_caminho(p: Path) -> str:
    s = str(p.resolve())
    if os.name == "nt" and not s.startswith("\\\\?\\"):
        return "\\\\?\\" + s
    return s


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    forcar = "--forcar" in sys.argv
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    DESTINO = Path(args[0]).expanduser().resolve() if args else Path.cwd() / "Referência"
    print(f"Destino: {DESTINO}")
    manifest = json.loads(baixar(BASE + "gallery-manifest.json"))
    DESTINO.mkdir(parents=True, exist_ok=True)

    tarefas = []
    for ds in manifest:
        pasta = DESTINO / ds["folder"]
        arquivos = list(ds["files"]) + ["assets/preview.jpg"]  # prévia é opcional
        for rel in arquivos:
            url = BASE + urllib.parse.quote(f"{ds['path']}/{rel}")
            tarefas.append((url, caminho_seguro(pasta, rel)))

    def executar(t):
        url, alvo = t
        longo = Path(longo_caminho(alvo))  # Windows: aceita caminhos > 260 caracteres
        if longo.exists() and not forcar:
            return "pulado"
        dados = baixar(url)
        if dados is None:
            return "faltou" if not url.endswith("preview.jpg") else "sem-previa"
        try:
            longo.parent.mkdir(parents=True, exist_ok=True)
            longo.write_bytes(dados)
        except OSError as e:
            print("  ERRO ao gravar:", alvo, e)
            return "erro"
        return "ok"

    with ThreadPoolExecutor(max_workers=8) as pool:
        resultados = list(pool.map(executar, tarefas))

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
    ]
    (DESTINO / "catalogo.json").write_text(
        json.dumps(catalogo, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    from collections import Counter
    c = Counter(resultados)
    print(f"{len(manifest)} design systems · {len(tarefas)} arquivos")
    for k, v in c.items():
        print(f"  {k}: {v}")
    faltas = [t[0] for t, r in zip(tarefas, resultados) if r == "faltou"]
    for u in faltas[:20]:
        print("  FALTOU:", u)


if __name__ == "__main__":
    main()
