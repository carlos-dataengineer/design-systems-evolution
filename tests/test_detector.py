"""Testes do detector de pedidos de site e dashboard (hooks/sugestao.py)."""
import json
import subprocess
import sys
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "hooks"))
import sugestao  # noqa: E402

DEVE_PERGUNTAR = [
    "cria um site para minha barbearia",
    "Quero uma landing page de vendas",
    "faz um dashboard de vendas em React",
    "preciso de um painel administrativo",
    "monta uma página de captura",
    "me faça um portfólio",
    "Crie um site institucional para um escritório de advocacia",
    "gostaria de um hotsite para o evento",
    "desenvolve uma loja virtual de roupas",
    "Build me a website for my bakery",
    "create a dashboard for our sales team",
]

NAO_DEVE_PERGUNTAR = [
    "o site está lento, por quê?",
    "edita o vídeo do TikTok",
    "abre o site do banco",
    "corrige o bug do dashboard",
    "qual a capital da França?",
    "/criar-site barbearia",
    "/outro-comando faz um site",
    "quero usar o Design Systems Evolution para um site",
    "",
    "   ",
]


class TestDetector(unittest.TestCase):
    def test_pedidos_de_criacao(self):
        for frase in DEVE_PERGUNTAR:
            with self.subTest(frase=frase):
                self.assertTrue(sugestao.deve_perguntar(frase))

    def test_outros_pedidos(self):
        for frase in NAO_DEVE_PERGUNTAR:
            with self.subTest(frase=frase):
                self.assertFalse(sugestao.deve_perguntar(frase))

    def test_saida_tem_a_pergunta(self):
        saida = sugestao.saida_hook()["hookSpecificOutput"]
        self.assertEqual(saida["hookEventName"], "UserPromptSubmit")
        self.assertIn(sugestao.PERGUNTA, saida["additionalContext"])
        self.assertIn("design-systems-evolution:criar-site", saida["additionalContext"])

    def rodar(self, entrada: bytes) -> subprocess.CompletedProcess:
        return subprocess.run([sys.executable, "-I", str(RAIZ / "hooks" / "sugestao.py")],
                              input=entrada, capture_output=True, timeout=20)

    def test_processo_com_pedido(self):
        r = self.rodar(json.dumps({"prompt": "cria um site pra minha loja"}).encode())
        self.assertEqual(r.returncode, 0)
        self.assertIn("additionalContext", json.loads(r.stdout)["hookSpecificOutput"])

    def test_processo_sem_pedido_fica_quieto(self):
        r = self.rodar(json.dumps({"prompt": "oi, tudo bem?"}).encode())
        self.assertEqual((r.returncode, r.stdout), (0, b""))

    def test_entrada_invalida_nunca_quebra(self):
        for entrada in (b"", b"isto nao e json", b"\xff\xfe\x00", b"[1, 2, 3]", b'{"prompt": null}'):
            with self.subTest(entrada=entrada):
                r = self.rodar(entrada)
                self.assertEqual((r.returncode, r.stdout), (0, b""))

    def test_acentos_e_maiusculas(self):
        self.assertTrue(sugestao.deve_perguntar("CRIE UM SITE PARA A PADARIA SÃO JOÃO"))
        self.assertTrue(sugestao.deve_perguntar("Faça uma Página de Vendas"))


if __name__ == "__main__":
    unittest.main()
