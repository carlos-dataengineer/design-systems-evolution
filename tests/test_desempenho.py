"""Testes do peso das referências e do desempenho adaptativo dos sites."""
import io
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "scripts"))
import gerar_catalogo as gc  # noqa: E402

SITE = RAIZ / "templates" / "site"


class TestPeso(unittest.TestCase):
    def test_classificacao(self):
        self.assertEqual(gc.peso("<p>simples</p>", 800), ("leve", []))
        nivel, motivos = gc.peso("canvas.getContext('webgl')", 900)
        self.assertEqual(nivel, "pesado")
        self.assertIn("3D em tempo real (WebGL)", motivos)
        self.assertEqual(gc.peso("<video src=x>", 500)[0], "pesado")
        self.assertEqual(gc.peso("<p>x</p>", 20 * 1024)[0], "pesado")
        vidro = "a{backdrop-filter: blur(10px)}" * 5
        self.assertEqual(gc.peso(vidro, 900), ("médio", ["desfoque de vidro"]))
        self.assertEqual(gc.peso("a{backdrop-filter: none}" * 9, 900)[0], "leve")

    def test_galeria_protege_modelos_pesados(self):
        with tempfile.TemporaryDirectory() as tmp:
            ref = Path(tmp) / "Referência"
            ds = ref / "pesado-ds" / "assets" / "overview"
            ds.mkdir(parents=True)
            (ref / "pesado-ds" / "design-system.html").write_text("<title>Pesado</title>", encoding="utf-8")
            (ds / "index.html").write_text("<script>new THREE.WebGLRenderer()</script>", encoding="utf-8")
            with redirect_stdout(io.StringIO()):
                gc.main([str(ref)])
            md = (ref / "CATALOGO.md").read_text(encoding="utf-8")
            self.assertIn("| pesado |", md)
            html = (ref / "galeria.html").read_text(encoding="utf-8")
            self.assertIn("abrir ao vivo", html)
            self.assertIn("pesado?p+'/assets/preview.jpg':vivo", html)


class TestAdaptativo(unittest.TestCase):
    def test_arquivos_existem(self):
        for nome in ("adaptativo.js", "adaptativo.css", "exemplo-adaptativo.html"):
            with self.subTest(arquivo=nome):
                self.assertTrue((SITE / nome).is_file())

    def test_api_e_niveis(self):
        js = (SITE / "adaptativo.js").read_text(encoding="utf-8")
        for trecho in ("data-desempenho", "nivel:", "permite:", "dpr:", "aoMudar:", "prefers-reduced-motion",
                       "visibilitychange", "IntersectionObserver", "failIfMajorPerformanceCaveat"):
            with self.subTest(trecho=trecho):
                self.assertIn(trecho, js)
        css = (SITE / "adaptativo.css").read_text(encoding="utf-8")
        for nivel in ('[data-desempenho="alto"]', '[data-desempenho="medio"]', '[data-desempenho="leve"]'):
            with self.subTest(nivel=nivel):
                self.assertIn(nivel, css)

    def test_equipe_conhece_o_modo_adaptativo(self):
        for agente in ("engenheiro-frontend", "especialista-em-motion", "diretor-de-arte",
                       "especialista-seo-performance", "revisor-de-qualidade"):
            with self.subTest(agente=agente):
                texto = (RAIZ / "agents" / f"{agente}.md").read_text(encoding="utf-8")
                self.assertRegex(texto, r"desempenho|equivalente leve")
        rubrica = (RAIZ / "docs" / "padrao-de-qualidade.md").read_text(encoding="utf-8")
        self.assertIn("?desempenho=leve", rubrica)


if __name__ == "__main__":
    unittest.main()
