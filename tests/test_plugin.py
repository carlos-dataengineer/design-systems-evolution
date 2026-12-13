"""Testes de consistência do plugin: manifestos, agentes, skills e hooks."""
import json
import re
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
PLUGIN = json.loads((RAIZ / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
MARKET = json.loads((RAIZ / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))


def frontmatter(arquivo: Path) -> dict:
    texto = arquivo.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n", texto, re.S)
    if not m:
        return {}
    campos = {}
    for linha in m.group(1).splitlines():
        if ":" in linha:
            chave, valor = linha.split(":", 1)
            campos[chave.strip()] = valor.strip()
    return campos


class TestManifestos(unittest.TestCase):
    def test_nome_e_versao_iguais(self):
        entrada = MARKET["plugins"][0]
        self.assertEqual(PLUGIN["name"], entrada["name"])
        self.assertEqual(PLUGIN["version"], entrada["version"])
        self.assertEqual(PLUGIN["version"], MARKET["metadata"]["version"])
        self.assertRegex(PLUGIN["version"], r"^\d+\.\d+\.\d+$")

    def test_icone_existe(self):
        self.assertTrue((RAIZ / PLUGIN["icon"]).is_file())


class TestAgentes(unittest.TestCase):
    AGENTES = sorted((RAIZ / "agents").glob("*.md"))

    def test_sao_14_com_nome_e_descricao(self):
        self.assertEqual(len(self.AGENTES), 14)
        for a in self.AGENTES:
            with self.subTest(agente=a.name):
                fm = frontmatter(a)
                self.assertEqual(fm.get("name"), a.stem)
                self.assertGreater(len(fm.get("description", "")), 60)

    def test_diretor_cita_todos_os_agentes(self):
        diretor = (RAIZ / "skills" / "criar-site" / "SKILL.md").read_text(encoding="utf-8")
        for a in self.AGENTES:
            with self.subTest(agente=a.stem):
                self.assertIn(f"`{a.stem}`", diretor)

    def test_sem_caminhos_do_projeto_antigo(self):
        for a in self.AGENTES:
            texto = a.read_text(encoding="utf-8").split("---", 2)[2]
            with self.subTest(agente=a.name):
                self.assertNotRegex(texto, r"sites/<slug>|\.claude/|py -3\.")

    def test_arquivos_do_plugin_citados_existem(self):
        textos = [p.read_text(encoding="utf-8") for p in list(self.AGENTES) + list((RAIZ / "skills").rglob("SKILL.md"))]
        for texto in textos:
            for rel in re.findall(r"<PLUGIN>/([\w./-]+\.\w+)", texto):
                with self.subTest(arquivo=rel):
                    self.assertTrue((RAIZ / rel).is_file(), rel)


class TestSkillsEHooks(unittest.TestCase):
    def test_skills_com_frontmatter(self):
        for s in ("criar-site", "atualizar-referencias"):
            with self.subTest(skill=s):
                fm = frontmatter(RAIZ / "skills" / s / "SKILL.md")
                self.assertEqual(fm.get("name"), s)
                self.assertTrue(fm.get("description"))

    def test_skill_usa_variaveis_do_plugin(self):
        texto = (RAIZ / "skills" / "criar-site" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("${CLAUDE_PLUGIN_ROOT}", texto)
        self.assertIn("${CLAUDE_PLUGIN_DATA}", texto)
        self.assertIn("Deseja usar a tecnologia de criação de sites futuristas Design Systems Evolution?", texto)

    def test_hook_aponta_para_arquivos_que_existem(self):
        hooks = json.loads((RAIZ / "hooks" / "hooks.json").read_text(encoding="utf-8"))
        comandos = [h["command"] for g in hooks["hooks"]["UserPromptSubmit"] for h in g["hooks"]]
        self.assertTrue(comandos)
        for c in comandos:
            for rel in re.findall(r"\$\{CLAUDE_PLUGIN_ROOT\}/([\w./-]+)", c):
                with self.subTest(arquivo=rel):
                    self.assertTrue((RAIZ / rel).is_file())

    def test_scripts_shell_com_fim_de_linha_unix(self):
        for sh in (RAIZ / "hooks").glob("*.sh"):
            with self.subTest(arquivo=sh.name):
                self.assertNotIn(b"\r\n", sh.read_bytes())

    def test_modelos_citados_existem(self):
        for rel in ("templates/briefing.md", "templates/estado.md", "docs/padrao-de-qualidade.md", "docs/fluxo.md"):
            with self.subTest(arquivo=rel):
                self.assertTrue((RAIZ / rel).is_file())


if __name__ == "__main__":
    unittest.main()
