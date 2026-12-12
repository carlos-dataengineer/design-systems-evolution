"""Testes dos scripts de download e de catálogo, sem acessar a internet."""
import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "scripts"))
import baixar_referencias as br  # noqa: E402
import gerar_catalogo as gc  # noqa: E402

MANIFEST = [
    {"folder": "teste-ds", "name": "Teste DS", "path": "design-systems/teste-ds", "created": "2026-01-01T00:00:00Z",
     "files": ["design-system.html", "assets/overview/index.html"]},
    {"folder": "../fora", "name": "Malicioso", "path": "x", "files": ["a.html"]},
    {"folder": "outro", "name": "Caminho ruim", "path": "y", "files": ["../../escapa.txt"]},
    {"name": "incompleto"},
]


def galeria_falsa(url: str):
    if url.endswith("gallery-manifest.json"):
        return json.dumps(MANIFEST).encode()
    if url.endswith("preview.jpg"):
        return None
    return b"<html><title>ok</title></html>"


class TestDownload(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.destino = Path(self.tmp.name) / "Referência"

    def tearDown(self):
        self.tmp.cleanup()

    def rodar(self, baixar_fn, *extra):
        with redirect_stdout(io.StringIO()):
            return br.main([str(self.destino), *extra], baixar_fn=baixar_fn)

    def test_caminho_seguro_recusa_saidas(self):
        base = Path(self.tmp.name)
        for ruim in ("../x", "a/../../x", "", "/etc/passwd", "."):
            with self.subTest(ruim=ruim):
                with self.assertRaises(ValueError):
                    br.caminho_seguro(base, ruim)
        self.assertEqual(br.caminho_seguro(base, "a/b.txt"), (base / "a" / "b.txt").resolve())

    def test_download_completo_ignora_entradas_perigosas(self):
        self.assertEqual(self.rodar(galeria_falsa), 0)
        self.assertTrue((self.destino / "teste-ds" / "design-system.html").exists())
        self.assertFalse((self.destino.parent / "fora").exists())
        self.assertFalse((self.destino.parent.parent / "escapa.txt").exists())
        catalogo = json.loads((self.destino / "catalogo.json").read_text(encoding="utf-8"))
        self.assertEqual({c["pasta"] for c in catalogo}, {"teste-ds", "outro"})
        self.assertEqual(list(self.destino.rglob("*.parcial")), [])

    def test_segunda_rodada_pula_o_que_existe(self):
        self.rodar(galeria_falsa)
        chamadas = []

        def contar(url):
            chamadas.append(url)
            return galeria_falsa(url)

        self.assertEqual(self.rodar(contar), 0)
        self.assertTrue(all(u.endswith(("gallery-manifest.json", "preview.jpg")) for u in chamadas))

    def test_sem_internet_sai_com_codigo_2_sem_mexer_em_nada(self):
        self.assertEqual(self.rodar(lambda url: None), 2)
        self.assertFalse(self.destino.exists())

    def test_manifest_invalido_sai_com_codigo_2(self):
        self.assertEqual(self.rodar(lambda url: b"<html>erro</html>"), 2)

    def test_arquivo_que_falta_sai_com_codigo_1(self):
        def sem_overview(url):
            return None if url.endswith("overview/index.html") else galeria_falsa(url)

        self.assertEqual(self.rodar(sem_overview), 1)

    def test_falha_no_meio_nao_deixa_arquivo_pela_metade(self):
        alvo = Path(self.tmp.name) / "a" / "b.html"
        br.gravar_atomico(alvo, b"conteudo")
        self.assertEqual(alvo.read_bytes(), b"conteudo")
        self.assertFalse(alvo.with_name("b.html.parcial").exists())


class TestCatalogo(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.ref = Path(self.tmp.name) / "Referência"
        ds = self.ref / "exemplo-ds"
        (ds / "assets" / "overview").mkdir(parents=True)
        (ds / "assets" / "components").mkdir(parents=True)
        (ds / "design-system.html").write_text(
            '<title>Nome &lt;img src=x onerror=alert(1)&gt; | Teste</title>'
            '<link href="https://fonts.googleapis.com/css2?family=Space+Grotesk">', encoding="utf-8")
        (ds / "assets" / "overview" / "index.html").write_text(
            "<style>:root{--a:#FF0000;--b:#f00;--c:#00ff00} h1{font-family:'Fraunces', serif}</style>", encoding="utf-8")
        (ds / "assets" / "components" / "index.html").write_text("<p>x</p>", encoding="utf-8")
        (self.ref / "pasta-sem-ds").mkdir()

    def tearDown(self):
        self.tmp.cleanup()

    def gerar(self, *extra):
        with redirect_stdout(io.StringIO()):
            return gc.main([str(self.ref), *extra])

    def test_extrai_fontes_e_paleta(self):
        txt = gc.ler_textos(self.ref / "exemplo-ds")
        self.assertIn("Space Grotesk", gc.fontes(txt))
        self.assertIn("Fraunces", gc.fontes(txt))
        self.assertEqual(gc.paleta(txt)[0], "#ff0000")

    def test_gera_catalogo_e_galeria(self):
        self.assertEqual(self.gerar(), 0)
        fichas = json.loads((self.ref / "catalogo-detalhado.json").read_text(encoding="utf-8"))
        self.assertEqual([f["pasta"] for f in fichas], ["exemplo-ds"])
        self.assertEqual(fichas[0]["secoes"], ["components", "overview"])
        md = (self.ref / "CATALOGO.md").read_text(encoding="utf-8")
        self.assertIn("exemplo-ds/design-system.html", md)
        self.assertNotIn("| Teste]", md)  # a barra do nome não quebra a tabela

    def test_galeria_nao_injeta_html(self):
        self.gerar()
        html = (self.ref / "galeria.html").read_text(encoding="utf-8")
        self.assertIn("const esc=", html)
        self.assertIn("${esc(d.nome)}", html)
        self.assertNotIn("</script><img", html)

    def test_catalogo_corrompido_nao_quebra(self):
        (self.ref / "catalogo.json").write_text("{isto nao e json", encoding="utf-8")
        self.assertEqual(self.gerar(), 0)

    def test_tipo_da_colecao(self):
        self.gerar("--evolucao")
        self.assertIn("Evolução", (self.ref / "CATALOGO.md").read_text(encoding="utf-8"))

    def test_tema_sem_previa(self):
        self.assertEqual(gc.tema(self.ref / "exemplo-ds" / "assets" / "preview.jpg"), "?")


if __name__ == "__main__":
    unittest.main()
