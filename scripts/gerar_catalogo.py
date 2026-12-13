"""Gera CATALOGO.md e galeria.html (em Referência/ ou Evolução/): uma ficha por design system com tema (claro/escuro),
fontes, paleta principal e seções, para os agentes escolherem referências rápido.

Uso:
    python scripts/gerar_catalogo.py <pasta> [--referencia | --evolucao]
A pasta é a Referência/ ou a Evolução/ (no plugin, dentro de ${CLAUDE_PLUGIN_DATA}).
Sem a opção, o tipo é deduzido pelo nome da pasta. O Pillow é opcional: sem ele,
o tema (claro/escuro) aparece como "?".
Só lê arquivos (HTML/CSS/JS como texto e a prévia JPG); não executa nada das referências.
"""
import html as html_lib
import json
import os
import re
import sys
from collections import Counter
from pathlib import Path


GENERICAS = {"sans-serif", "serif", "monospace", "system-ui", "inherit", "initial",
             "-apple-system", "blinkmacsystemfont", "segoe ui", "arial", "helvetica",
             "helvetica neue", "roboto", "ui-monospace", "ui-sans-serif", "cursive",
             "var", "apple color emoji", "segoe ui emoji", "menlo", "consolas",
             "courier new", "sfmono-regular", "monaco", "liberation mono", "georgia",
             "times new roman", "noto sans", "ui-serif", "emoji", "fantasy", "math"}


def longo(p: Path) -> str:
    s = str(p.resolve())
    return "\\\\?\\" + s if os.name == "nt" and not s.startswith("\\\\?\\") else s


def ler_textos(pasta: Path) -> str:
    partes = []
    for raiz, _, arquivos in os.walk(longo(pasta)):
        for a in arquivos:
            if a.lower().endswith((".html", ".css", ".js", ".md")):
                try:
                    partes.append(Path(raiz, a).read_text(encoding="utf-8", errors="ignore"))
                except OSError:
                    pass
    return "\n".join(partes)


def tema(previa: Path) -> str:
    try:
        from PIL import Image
        with Image.open(longo(previa)) as im:
            peq = im.convert("L").resize((32, 20))
            ler = getattr(peq, "get_flattened_data", None) or peq.getdata  # Pillow novo ou antigo
            px = list(ler())
        return "escuro" if sum(px) / len(px) / 255 < 0.5 else "claro"
    except Exception:
        return "?"


def fontes(txt: str) -> list[str]:
    nomes = Counter()
    for fam in re.findall(r"family=([A-Za-z0-9+]+)", txt):
        nomes[fam.replace("+", " ")] += 5
    for bloco in re.findall(r"font-family\s*:\s*([^;}{]+)", txt, re.I):
        for n in bloco.split(","):
            n = n.replace("!important", "").strip().strip("'\"").strip()
            if re.search(r"[()<>&;=+$\\{}\"']|^\d|^__|\d(px|rem|em)\b|^(unset|no outline|none)$|fallback|placeholder|icons|emoji|symbol", n, re.I):
                continue
            if n and n.lower() not in GENERICAS and not n.startswith(("var(", "$", "${")) and len(n) < 40:
                nomes[n] += 1
    return [n for n, _ in nomes.most_common(4)]


def paleta(txt: str) -> list[str]:
    cores = Counter()
    for h in re.findall(r"#(?:[0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b", txt):
        h = h.lower()
        if len(h) == 4:
            h = "#" + "".join(c * 2 for c in h[1:])
        cores[h] += 1
    return [c for c, _ in cores.most_common(8)]


PESADO = {  # técnica: (expressão, rótulo)
    "3d": (r"getContext\(\s*[\"'](?:webgl2?|experimental-webgl)|WebGLRenderer|three\.module|new\s+THREE\.|createShader\(", "3D em tempo real (WebGL)"),
    "video": (r"<video", "vídeo"),
    "vidro": (r"backdrop-filter\s*:\s*(?!none)[^;}]*blur", "desfoque de vidro"),
    "loop": (r"requestAnimationFrame\(", "animação contínua por script"),
    "infinito": (r"animation(?:-iteration-count)?\s*:[^;}]*infinite", "animação CSS infinita"),
}


def tamanho_kb(pasta: Path) -> int:
    total = 0
    for raiz, _, arquivos in os.walk(longo(pasta)):
        for a in arquivos:
            try:
                total += os.path.getsize(os.path.join(raiz, a))
            except OSError:
                pass
    return total // 1024


def peso(txt: str, kb: int) -> tuple[str, list[str]]:
    """Classifica o quanto o modelo exige do computador ao abrir ao vivo: leve, médio ou pesado."""
    n = {k: len(re.findall(rx, txt, re.I)) for k, (rx, _) in PESADO.items()}
    motivos = [PESADO[k][1] for k in ("3d", "video") if n[k]]
    if n["vidro"] >= 5:
        motivos.append(PESADO["vidro"][1])
    if n["loop"] >= 10 or n["infinito"] >= 5:
        motivos.append("muita animação contínua")
    if kb >= 15 * 1024:
        motivos.append(f"{kb // 1024} MB de arquivos")
    if n["3d"] or n["video"] or kb >= 15 * 1024:
        return "pesado", motivos
    if motivos or kb >= 6 * 1024:
        return "médio", motivos or [f"{kb // 1024} MB de arquivos"]
    return "leve", []


def secoes(pasta: Path) -> list[str]:
    a = Path(longo(pasta / "assets"))
    if not a.exists():
        return []
    return sorted(p.name for p in a.iterdir() if p.is_dir() and (p / "index.html").exists())


def ler_ficha(pasta: Path) -> dict:
    """ficha.json das criações próprias (Evolução). Nas referências não existe."""
    try:
        f = json.loads(Path(longo(pasta / "ficha.json")).read_text(encoding="utf-8"))
        return f if isinstance(f, dict) else {}
    except (OSError, ValueError):
        return {}


def titulo(pasta: Path) -> str:
    try:
        html = Path(longo(pasta / "design-system.html")).read_text(encoding="utf-8", errors="ignore")
        m = re.search(r"<title>(.*?)</title>", html, re.S)
        return html_lib.unescape(m.group(1).strip()) if m else pasta.name
    except OSError:
        return pasta.name


GALERIA = """<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>__TITULO__</title>
<style>
*{box-sizing:border-box;margin:0}body{font-family:system-ui,-apple-system,'Segoe UI',sans-serif;background:#f4f4f5;color:#18181b}
header{position:sticky;top:0;z-index:5;display:flex;gap:12px;align-items:center;flex-wrap:wrap;padding:14px 24px;background:rgba(255,255,255,.9);backdrop-filter:blur(10px);border-bottom:1px solid #e4e4e7}
h1{font-size:17px;margin-right:auto}input{height:34px;border:1px solid #d4d4d8;border-radius:8px;padding:0 12px;min-width:240px}
button{height:34px;border:1px solid #d4d4d8;background:#fff;border-radius:999px;padding:0 14px;cursor:pointer}button.on{background:#18181b;color:#fff;border-color:#18181b}
main{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:18px;padding:24px}
.card{background:#fff;border:1px solid #e4e4e7;border-radius:12px;overflow:hidden;display:flex;flex-direction:column}
.card a.img{display:block;aspect-ratio:16/10;background:#e4e4e7 center/cover no-repeat}
.body{padding:12px 14px;display:grid;gap:8px;font-size:13px}.nome{font-weight:650;font-size:14px}.meta{color:#71717a}
.cores{display:flex;gap:4px}.cores span{width:20px;height:20px;border-radius:5px;border:1px solid rgba(0,0,0,.12)}
.pasta{font-family:ui-monospace,monospace;font-size:11px;color:#a1a1aa}.pasta a{color:#4f46e5}
.nota{display:inline-block;margin-left:6px;padding:1px 7px;border-radius:999px;background:#18181b;color:#fff;font-size:11px;font-weight:600}
.unico{font-style:italic;color:#52525b}
.peso{display:inline-block;padding:1px 7px;border-radius:999px;font-size:11px;font-weight:600;color:#fff;background:#16a34a}
.peso.médio{background:#d97706}.peso.pesado{background:#dc2626}
.aviso{margin:0;padding:10px 24px;background:#fef3c7;color:#78350f;font-size:13px;border-bottom:1px solid #fde68a}
</style></head><body>
<header><h1>__TITULO__ · <span id="n"></span></h1>
<input id="q" placeholder="Buscar por nome, tipo, nicho, fonte ou cor…">
<button class="on" data-t="">Todos</button><button data-t="escuro">Escuros</button><button data-t="claro">Claros</button>
<button data-t="leve">Leves</button></header>
<p class="aviso">Modelos marcados como <b>pesado</b> usam 3D, vídeo ou muitos arquivos e podem travar ou piscar em computadores sem placa de vídeo. Por isso a imagem deles abre só a prévia; use "abrir ao vivo" se o seu computador aguentar.</p>
<main id="g"></main>
<script>
const D=__DADOS__;let tema=new URLSearchParams(location.search).get('tema')||'',q='';
const g=document.getElementById('g');
const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const cor=c=>/^#[0-9a-f]{6}$/i.test(c)?c:'transparent';
function render(){const l=D.filter(d=>(!tema||d.tema===tema||(tema==='leve'&&d.peso==='leve'))&&(!q||JSON.stringify(d).toLowerCase().includes(q)));
document.getElementById('n').textContent=l.length+' de '+D.length;
g.innerHTML=l.map(d=>{const p=encodeURIComponent(d.pasta);const pesado=d.peso==='pesado';const vivo=`${p}/design-system.html`;
return `<div class="card"><a class="img" href="${pesado?p+'/assets/preview.jpg':vivo}" target="_blank" rel="noopener" style="background-image:url('${p}/assets/preview.jpg')"></a>
<div class="body"><div class="nome">${esc(d.nome)}${d.nota!=null?` <span class="nota">${esc(d.nota)}</span>`:''}</div>
${d.tipo?`<div class="meta">${esc(d.tipo)} · ${esc(d.nicho||'-')}${d.criado?' · '+esc(d.criado):''}</div>`:''}
<div class="meta">${esc(d.tema)} · ${esc(d.fontes.join(', ')||'-')}</div>
${d.peso?`<div class="meta"><span class="peso ${esc(d.peso)}" title="${esc(d.peso_motivos.join(', '))}">${esc(d.peso)}</span> ${esc(d.peso_motivos.join(' · '))}${pesado?` · <a href="${vivo}" target="_blank" rel="noopener">abrir ao vivo</a>`:''}</div>`:''}
${d.unico?`<div class="unico">${esc(d.unico)}</div>`:''}
<div class="cores">${d.paleta.slice(0,8).map(c=>`<span title="${esc(c)}" style="background:${cor(c)}"></span>`).join('')}</div>
<div class="pasta">${esc(d.pasta)}${d.secoes.includes('vitrine')?` · <a href="${p}/assets/vitrine/index.html" target="_blank" rel="noopener">vitrine</a>`:''}</div></div></div>`}).join('')||'<p>Nenhum design system encontrado.</p>';}
document.getElementById('q').oninput=e=>{q=e.target.value.trim().toLowerCase();render()};
document.querySelectorAll('button').forEach(b=>b.classList.toggle('on',b.dataset.t===tema));
document.querySelectorAll('button').forEach(b=>b.onclick=()=>{tema=b.dataset.t;document.querySelectorAll('button').forEach(x=>x.classList.toggle('on',x===b));render()});
render();
</script></body></html>
"""


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    args = [a for a in argv if not a.startswith("--")]
    pasta_alvo = Path(args[0] if args else "Referência").expanduser().resolve()
    pasta_alvo.mkdir(parents=True, exist_ok=True)
    if "--evolucao" in argv:
        origem = "Evolução"
    elif "--referencia" in argv:
        origem = "Referência"
    else:
        origem = "Referência" if pasta_alvo.name.lower().startswith("refer") else "Evolução"
    arq_cat = pasta_alvo / "catalogo.json"
    try:
        cat = {c["pasta"]: c for c in json.loads(arq_cat.read_text(encoding="utf-8"))} if arq_cat.exists() else {}
    except (ValueError, KeyError, TypeError):
        cat = {}  # catálogo antigo corrompido: segue sem as datas
    fichas = []
    for pasta in sorted(p for p in pasta_alvo.iterdir() if p.is_dir() and (p / "design-system.html").exists()):
        txt = ler_textos(pasta)
        dna = ler_ficha(pasta)
        lista = lambda v: [str(x) for x in v] if isinstance(v, list) else []
        ficha = {
            "pasta": pasta.name,
            "nome": str(dna.get("nome") or titulo(pasta)),
            "tema": str(dna.get("tema") or tema(pasta / "assets" / "preview.jpg")),
            "fontes": lista(dna.get("fontes")) or fontes(txt),
            "paleta": [c for c in lista(dna.get("paleta")) if re.fullmatch(r"#[0-9a-fA-F]{6}", c)] or paleta(txt),
            "secoes": secoes(pasta),
            "peso": "",
            "peso_motivos": [],
            "arquivos": cat.get(pasta.name, {}).get("arquivos"),
            "criado": str(dna.get("criado") or cat.get(pasta.name, {}).get("criado") or "")[:10],
        }
        ficha["peso"], ficha["peso_motivos"] = peso(ler_textos(pasta / "assets"), tamanho_kb(pasta))
        if dna:
            nota = dna.get("nota_qa")
            ficha.update({
                "tipo": str(dna.get("tipo", "")), "nicho": str(dna.get("nicho", "")),
                "nota": nota if isinstance(nota, (int, float)) else None,
                "atmosfera": lista(dna.get("atmosfera")), "assinaturas": lista(dna.get("assinaturas")),
                "unico": str(dna.get("unico", "")),
            })
        fichas.append(ficha)
    if origem == "Evolução":
        fichas.sort(key=lambda f: f["criado"], reverse=True)

    (pasta_alvo / "catalogo-detalhado.json").write_text(json.dumps(fichas, ensure_ascii=False, indent=2), encoding="utf-8")

    titulo_pag = "Referências · Design Systems" if origem == "Referência" else "Evolução · Design Systems próprios"
    fonte = ("copiados de https://ds.asimov.academy/ (atualize com /design-systems-evolution:atualizar-referencias)"
             if origem == "Referência" else "criados pelo Design Systems Evolution, um por site entregue")
    linhas = [
        f"# {titulo_pag}",
        "",
        f"{len(fichas)} design systems {fonte}.",
        "Gerado por `scripts/gerar_catalogo.py`: fontes e paleta são extraídas automaticamente,",
        "confira no próprio design system antes de decidir.",
        "",
        "- **Galeria visual:** abra `galeria.html` desta pasta (filtro claro/escuro e busca por nome, fonte ou cor).",
        "- **Cada design system:** abra `<pasta>/design-system.html` (abas Overview e Components).",
        "- **Peso:** quanto o modelo exige do computador ao abrir ao vivo. Os `pesado` usam 3D, vídeo ou muitos arquivos e podem",
        "  travar ou piscar em computadores sem placa de vídeo: veja a prévia e leia o código como texto, sem abrir ao vivo.",
        "- Se alguma página não carregar direto do disco, sirva a pasta: `python -m http.server 4321` e abra http://localhost:4321/",
        "",
    ]
    proprio = origem == "Evolução"
    if proprio:
        linhas += ["- **Repertório:** lições acumuladas e o que está saturado em `REPERTORIO.md`.", "",
                   "| Criação | Tipo | Nicho | Nota | Peso | Tema | Fontes | Paleta principal | Data |",
                   "|---|---|---|---|---|---|---|---|---|"]
    else:
        linhas += ["| Design system | Peso | Tema | Fontes | Paleta principal | Seções | Prévia |", "|---|---|---|---|---|---|---|"]
    limpa = lambda t: str(t).replace("|", "/").replace("[", "(").replace("]", ")")
    for f in fichas:
        cores = " ".join(f"`{c}`" for c in f["paleta"][:6])
        nome = limpa(f["nome"])
        if proprio:
            linhas.append(
                f"| [{nome}]({f['pasta']}/design-system.html) | {limpa(f.get('tipo') or '-')} | {limpa(f.get('nicho') or '-')} | "
                f"{f.get('nota') if f.get('nota') is not None else '-'} | {f['peso']} | {f['tema']} | {', '.join(f['fontes']) or '-'} | {cores} | {f['criado'] or '-'} |")
        else:
            linhas.append(
                f"| [{nome}]({f['pasta']}/design-system.html) | {f['peso']} | {f['tema']} | "
                f"{', '.join(f['fontes']) or '-'} | {cores} | {', '.join(f['secoes']) or '-'} | "
                f"[ver]({f['pasta']}/assets/preview.jpg) |"
            )
    (pasta_alvo / "CATALOGO.md").write_text("\n".join(linhas) + "\n", encoding="utf-8")
    dados = json.dumps(fichas, ensure_ascii=False).replace("</", "<\\/")
    (pasta_alvo / "galeria.html").write_text(
        GALERIA.replace("__TITULO__", titulo_pag).replace("__DADOS__", dados), encoding="utf-8")
    print(f"{origem}: CATALOGO.md e galeria.html com {len(fichas)} design systems")
    return 0


if __name__ == "__main__":
    sys.exit(main())
