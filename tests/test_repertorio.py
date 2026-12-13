"""Testes do repertório próprio (scripts/repertorio.py) e da sua entrada no catálogo."""
import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "scripts"))
import gerar_catalogo as gc  # noqa: E402
import repertorio as rp  # noqa: E402


def ficha(**extra):
    base = {
        "slug": "navalha", "versao": 1, "criado": "2026-12-01", "nome": "Lâmina Norte · landing page",
        "tipo": "landing page", "nicho": "barbearia", "atmosfera": ["editorial", "quente"],
        "tema": "escuro", "paleta": ["#1a1410", "#c8a165"], "fontes": ["Fraunces", "Inter"],
        "assinaturas": ["titulos com italico"], "tecnicas": ["marquee de logos"], "secoes": ["hero", "agenda"],
        "nota_qa": 90, "aprovado_de_primeira": True,
        "feedback": {"gostou": ["o hero"], "pediu_mudar": ["botão maior no celular"]},
        "aprendizados": {"funcionou": ["CTA fixo no celular"], "evitar": ["vídeo no hero derruba o LCP"]},
        "dados_ficticios": True, "unico": "Cartões em grade assimétrica",
    }
    base.update(extra)
    return base


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.evo = Path(self.tmp.name) / "Evolução"
        self.evo.mkdir()

    def tearDown(self):
        self.tmp.cleanup()

    def entrada(self, pasta: str, dados: dict | None, vitrine: str = "<p>Lâmina Norte · contato@exemplo.com · (11) 90000-0000</p>") -> Path:
        p = self.evo / pasta
        for rel in ("assets/overview", "assets/components", "assets/vitrine"):
            (p / rel).mkdir(parents=True, exist_ok=True)
        (p / "design-system.html").write_text("<title>x</title>", encoding="utf-8")
        (p / "assets/overview/index.html").write_text("<p>overview</p>", encoding="utf-8")
        (p / "assets/components/index.html").write_text("<p>components</p>", encoding="utf-8")
        (p / "assets/vitrine/index.html").write_text(vitrine, encoding="utf-8")
        if dados is not None:
            (p / "ficha.json").write_text(json.dumps(dados, ensure_ascii=False), encoding="utf-8")
        return p


class TestVersoes(Base):
    def test_primeira_e_proximas(self):
        self.assertEqual(rp.proxima_versao(self.evo, "navalha"), "navalha-v1-design-system")
        (self.evo / "navalha-v1-design-system").mkdir()
        (self.evo / "navalha-v3-design-system").mkdir()
        (self.evo / "navalha-premium-v9-design-system").mkdir()  # outro slug não conta
        self.assertEqual(rp.proxima_versao(self.evo, "navalha"), "navalha-v4-design-system")

    def test_slug_normalizado(self):
        self.assertEqual(rp.proxima_versao(self.evo, "Café São João"), "cafe-sao-joao-v1-design-system")


class TestValidacao(Base):
    def test_entrada_limpa_passa(self):
        p = self.entrada("navalha-v1-design-system", ficha())
        self.assertEqual(rp.validar(p, ["Barbearia Navalha", "(41) 98765-4321"]), [])

    def test_encontra_dados_reais(self):
        vitrine = ("<p>Barbearia Navalha · joao.silva@gmail.com · (41) 98765-4321 · CPF 123.456.789-09 · "
                   "CNPJ 12.345.678/0001-90 · key sk-abcdefghijklmnopqrstuvwx</p>")
        p = self.entrada("navalha-v1-design-system", ficha(), vitrine)
        erros = " | ".join(rp.validar(p, ["barbearia navalha"]))
        for esperado in ("e-mail real", "telefone", "CPF", "CNPJ", "chave de API", "dado real do cliente"):
            with self.subTest(esperado=esperado):
                self.assertIn(esperado, erros)

    def test_nome_proibido_sem_acento_e_maiusculas(self):
        p = self.entrada("x-v1-design-system", ficha(), "<h1>CAFÉ SÃO JOÃO</h1>")
        self.assertTrue(rp.validar(p, ["Cafe Sao Joao"]))

    def test_ficha_ausente_incompleta_ou_com_dados_reais(self):
        self.assertIn("ficha.json ausente ou inválida", rp.validar(self.entrada("a-v1-design-system", None), []))
        sem_nicho = ficha()
        del sem_nicho["nicho"]
        self.assertTrue(any("'nicho'" in e for e in rp.validar(self.entrada("b-v1-design-system", sem_nicho), [])))
        self.assertTrue(any("dados_ficticios" in e for e in rp.validar(self.entrada("c-v1-design-system", ficha(dados_ficticios=False)), [])))
        self.assertTrue(any("nota_qa" in e for e in rp.validar(self.entrada("d-v1-design-system", ficha(nota_qa=140)), [])))

    def test_falta_aba_vitrine(self):
        p = self.entrada("e-v1-design-system", ficha())
        (p / "assets/vitrine/index.html").unlink()
        self.assertIn("falta assets/vitrine/index.html", rp.validar(p, []))

    def test_linha_de_comando(self):
        p = self.entrada("f-v1-design-system", ficha(), "<p>(41) 98765-4321</p>")
        with redirect_stdout(io.StringIO()):
            self.assertEqual(rp.main(["validar", str(p)]), 1)
            self.assertEqual(rp.main(["validar", str(self.entrada("g-v1-design-system", ficha()))]), 0)


class TestRecomendacao(Base):
    def test_acervo_vazio(self):
        self.assertIn("primeira entrada", rp.recomendar(self.evo, "barbearia"))

    def test_parecida_vem_primeiro_e_nota_pesa(self):
        self.entrada("barbearia-v1-design-system", ficha(nota_qa=70, aprovado_de_primeira=False))
        self.entrada("barbearia-top-v1-design-system", ficha(nota_qa=96))
        self.entrada("dash-v1-design-system", ficha(tipo="dashboard", nicho="financeiro", atmosfera=["tecnico"],
                                                   assinaturas=["cartoes de indicador"], tecnicas=["graficos"], secoes=["kpis"]))
        texto = rp.recomendar(self.evo, "Landing page para uma barbearia clássica, editorial e quente")
        self.assertLess(texto.index("barbearia-top-v1"), texto.index("barbearia-v1-design-system ·"))
        self.assertNotIn("### dash-v1", texto)
        self.assertIn("vídeo no hero derruba o LCP", texto)

    def test_saturados(self):
        for i in range(4):
            self.entrada(f"s{i}-v1-design-system", ficha(criado=f"2026-11-0{i + 1}"))
        sat = rp.saturados(rp.fichas(self.evo))
        self.assertIn("fraunces", sat["fontes"])
        self.assertIn("#1a1410", sat["cor principal"])
        self.assertIn("Saturado", rp.recomendar(self.evo, "padaria"))

    def test_sem_semelhanca_sugere_as_melhores(self):
        self.entrada("a-v1-design-system", ficha())
        self.assertIn("inspiração livre", rp.recomendar(self.evo, "clínica odontológica"))


class TestConsolidacao(Base):
    def test_licoes_repetidas_sobem(self):
        self.entrada("a-v1-design-system", ficha())
        self.entrada("b-v1-design-system", ficha(slug="b", aprendizados={"funcionou": [], "evitar": ["Vídeo no hero derruba o LCP."]}))
        md = rp.consolidar(self.evo).read_text(encoding="utf-8")
        self.assertIn("**Criações:** 2", md)
        self.assertIn("vídeo no hero derruba o LCP (2 vezes)", md)
        self.assertIn("botão maior no celular (2 vezes)", md)

    def test_acervo_vazio(self):
        self.assertIn("Ainda vazio", rp.consolidar(self.evo).read_text(encoding="utf-8"))


class TestCatalogoDaEvolucao(Base):
    def test_catalogo_e_galeria_mostram_o_dna(self):
        self.entrada("navalha-v1-design-system", ficha())
        with redirect_stdout(io.StringIO()):
            gc.main([str(self.evo), "--evolucao"])
        md = (self.evo / "CATALOGO.md").read_text(encoding="utf-8")
        self.assertIn("| landing page | barbearia | 90 |", md)
        dados = json.loads((self.evo / "catalogo-detalhado.json").read_text(encoding="utf-8"))[0]
        self.assertEqual(dados["nome"], "Lâmina Norte · landing page")
        self.assertIn("vitrine", dados["secoes"])
        html = (self.evo / "galeria.html").read_text(encoding="utf-8")
        self.assertIn("assets/vitrine/index.html", html)


if __name__ == "__main__":
    unittest.main()
