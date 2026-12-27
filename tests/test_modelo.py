import json
import tempfile
import unittest
from pathlib import Path

from incidentes.modelo import RegistroIncidentes


class TestRegistroIncidentes(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.arquivo = Path(self.tmp.name) / "subpasta" / "incidentes.json"
        self.registro = RegistroIncidentes(self.arquivo)

    def tearDown(self):
        self.tmp.cleanup()

    def criar(self, titulo="Falha de acesso"):
        return self.registro.criar(titulo, "Conta de demonstração sem acesso.", "acesso", "alta")

    def test_cria_incidente_e_persiste_campos(self):
        item = self.criar()
        self.assertEqual(item.id, "INC-0001")
        self.assertEqual(item.status, "aberto")
        salvo = json.loads(self.arquivo.read_text(encoding="utf-8"))
        self.assertEqual(salvo[0]["titulo"], "Falha de acesso")
        self.assertTrue(item.criado_em.endswith("+00:00"))

    def test_identificadores_crescem(self):
        self.assertEqual(self.criar().id, "INC-0001")
        self.assertEqual(self.criar("Lentidão de rede").id, "INC-0002")

    def test_filtros_de_status_e_prioridade(self):
        primeiro = self.criar()
        self.registro.atualizar(primeiro.id, status="em_atendimento")
        self.registro.criar("Impressora", "Fila parada.", "impressao", "baixa")
        self.assertEqual([i.id for i in self.registro.listar(status="em_atendimento")], [primeiro.id])
        self.assertEqual([i.id for i in self.registro.listar(prioridade="baixa")], ["INC-0002"])

    def test_atualiza_status_e_prioridade(self):
        item = self.criar()
        atualizado = self.registro.atualizar(item.id, status="resolvido", prioridade="media")
        self.assertEqual((atualizado.status, atualizado.prioridade), ("resolvido", "media"))

    def test_valida_campos_e_enums(self):
        with self.assertRaisesRegex(ValueError, "obrigatórios"):
            self.registro.criar("  ", "desc", "rede", "baixa")
        with self.assertRaisesRegex(ValueError, "Prioridade inválida"):
            self.registro.criar("Título", "desc", "rede", "urgente")
        with self.assertRaisesRegex(ValueError, "ao menos"):
            self.registro.atualizar("INC-0001")

    def test_incidente_inexistente(self):
        with self.assertRaisesRegex(ValueError, "não encontrado"):
            self.registro.atualizar("INC-9999", status="resolvido")

    def test_json_corrompido_falha_com_mensagem_clara(self):
        self.arquivo.parent.mkdir(parents=True)
        self.arquivo.write_text("{quebrado", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "Arquivo de incidentes inválido"):
            self.registro.listar()


if __name__ == "__main__":
    unittest.main()
