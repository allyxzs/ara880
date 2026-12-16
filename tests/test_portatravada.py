import copy
import json
import os
import sys
import threading
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from portatravada import core
from portatravada.cli import main
from portatravada.server import fazer_handler

EXEMPLO = os.path.join(os.path.dirname(__file__), "..", "exemplo", "sala.json")


class TestAnalise(unittest.TestCase):
    def test_demo_caminho_critico(self):
        a = core.analisar_sala(core.sala_demo())
        self.assertEqual(a["soma_sequencial_min"], 52)
        self.assertEqual(a["caminho_critico_min"], 37)
        self.assertEqual(a["caminho_critico"],
                         ["fechadura-entrada", "relogio-parado",
                          "cofre-engrenagens", "porta-final"])
        self.assertEqual(a["tempo_estimado_min"], 40.8)
        self.assertEqual(a["folga_min"], 19.2)
        self.assertEqual(a["veredito"], "folgado")
        self.assertEqual(a["gargalo"]["id"], "cofre-engrenagens")
        self.assertEqual(a["nivel"], "avançado")

    def test_ordem_respeita_dependencias(self):
        sala = core.sala_demo()
        ordem = core.ordem_sugerida(sala["enigmas"])
        pos = {eid: i for i, eid in enumerate(ordem)}
        for e in sala["enigmas"]:
            for dep in e["depende_de"]:
                self.assertLess(pos[dep], pos[e["id"]])

    def test_veredito_estoura(self):
        sala = core.sala_demo()
        sala["tempo_limite_min"] = 30
        a = core.analisar_sala(sala)
        self.assertEqual(a["veredito"], "estoura o relógio")
        self.assertLess(a["folga_min"], 0)

    def test_ciclo_erro(self):
        sala = core.sala_demo()
        sala["enigmas"][0]["depende_de"] = ["porta-final"]
        with self.assertRaises(core.ErroFuga):
            core.analisar_sala(sala)

    def test_dependencia_inexistente_erro(self):
        sala = core.sala_demo()
        sala["enigmas"][1]["depende_de"] = ["fantasma"]
        with self.assertRaises(core.ErroFuga):
            core.analisar_sala(sala)

    def test_id_duplicado_e_dicas_erro(self):
        sala = core.sala_demo()
        sala["enigmas"][1]["id"] = "fechadura-entrada"
        with self.assertRaises(core.ErroFuga):
            core.validar_sala(sala)
        sala = core.sala_demo()
        sala["enigmas"][0]["dicas"] = ["só uma"]
        with self.assertRaises(core.ErroFuga):
            core.validar_sala(sala)

    def test_dificuldade_e_limite_erro(self):
        sala = core.sala_demo()
        sala["enigmas"][0]["dificuldade"] = 9
        with self.assertRaises(core.ErroFuga):
            core.validar_sala(sala)
        sala = core.sala_demo()
        sala["tempo_limite_min"] = 0
        with self.assertRaises(core.ErroFuga):
            core.validar_sala(sala)


class TestDicasESolucao(unittest.TestCase):
    def test_dica_graduada(self):
        sala = core.sala_demo()
        d1 = core.dica_graduada(sala, "cofre-engrenagens", 1)
        d3 = core.dica_graduada(sala, "cofre-engrenagens", 3)
        self.assertEqual((d1["rotulo"], d3["rotulo"]), ("leve", "entrega"))
        self.assertEqual(d1["custo_min"], 2)
        self.assertEqual(d3["dicas_restantes_neste_enigma"], 0)
        self.assertIn("8841", d3["dica"])
        with self.assertRaises(core.ErroFuga):
            core.dica_graduada(sala, "cofre-engrenagens", 4)
        with self.assertRaises(core.ErroFuga):
            core.dica_graduada(sala, "fantasma", 1)

    def test_normalizar_resposta(self):
        self.assertEqual(core.normalizar_resposta("  Latão! "), "latao")
        self.assertEqual(core.normalizar_resposta("23:59"), "23 59")

    def test_bloqueado_mesmo_com_resposta_certa(self):
        v = core.validar_solucao(core.sala_demo(),
                                 respostas={"porta-final": "liberdade"})
        self.assertEqual(v["estado_por_enigma"]["porta-final"], "bloqueado")
        self.assertEqual(v["cadeados_abertos"], 0)
        self.assertEqual(v["proximo_enigma"], "fechadura-entrada")
        self.assertFalse(v["escapou"])

    def test_incorreto_e_proxima_dica(self):
        v = core.validar_solucao(core.sala_demo(),
                                 respostas={"fechadura-entrada": "12"},
                                 dicas_usadas={"fechadura-entrada": 1})
        self.assertEqual(v["estado_por_enigma"]["fechadura-entrada"], "incorreto")
        self.assertEqual(v["proxima_dica"]["nivel"], 2)
        self.assertEqual(v["penalidade_dicas_min"], 2)

    def test_partida_completa_pontuacao(self):
        v = core.demo()["partida_simulada"]
        self.assertTrue(v["escapou"])
        self.assertEqual(v["cadeados_abertos"], 6)
        self.assertEqual(v["tempo_efetivo_min"], 52)
        self.assertEqual(v["pontuacao"], 1880)

    def test_tempo_estourado_nao_escapa(self):
        respostas = {e["id"]: e["resposta"] for e in core.sala_demo()["enigmas"]}
        v = core.validar_solucao(core.sala_demo(), respostas=respostas,
                                 tempo_gasto_min=61)
        self.assertEqual(v["cadeados_abertos"], 6)
        self.assertFalse(v["escapou"])
        self.assertEqual(v["bonus_tempo_pontos"], 0)

    def test_enigma_desconhecido_erro(self):
        with self.assertRaises(core.ErroFuga):
            core.validar_solucao(core.sala_demo(), respostas={"x": "y"})


class TestDemoGraficoCli(unittest.TestCase):
    def test_demo_deterministica_sem_respostas(self):
        d = core.demo()
        self.assertEqual(d, core.demo())
        for e in d["enigmas"]:
            self.assertNotIn("resposta", e)
            self.assertNotIn("dicas", e)
        self.assertEqual(d["analise"]["tempo_estimado_min"], 40.8)

    def test_grafico_deterministico(self):
        svg = core.grafico_svg()
        self.assertEqual(svg, core.grafico_svg())
        self.assertIn("caminho crítico 37 min", svg)
        self.assertIn("O cofre de engrenagens", svg)

    def test_cli_demo_exemplo_e_versao(self):
        self.assertEqual(main(["demo"]), 0)
        self.assertEqual(main(["analisar", EXEMPLO]), 0)
        self.assertEqual(main(["validar", EXEMPLO]), 0)
        self.assertEqual(main(["dica", EXEMPLO, "cofre-ancora", "2"]), 0)
        with self.assertRaises(SystemExit) as ctx:
            main(["--version"])
        self.assertEqual(ctx.exception.code, 0)

    def test_cli_erro(self):
        self.assertEqual(main(["analisar", "/nao/existe.json"]), 1)


class TestServidor(unittest.TestCase):
    def test_servidor(self):
        servidor = ThreadingHTTPServer(("127.0.0.1", 0), fazer_handler())
        porta = servidor.server_address[1]
        fio = threading.Thread(target=servidor.serve_forever, daemon=True)
        fio.start()
        try:
            with urllib.request.urlopen(
                    f"http://127.0.0.1:{porta}/api/health") as r:
                self.assertEqual(json.load(r),
                                 {"ok": True, "agente": "ara880", "porta": 8800})
            with urllib.request.urlopen(f"http://127.0.0.1:{porta}/api/demo") as r:
                d = json.load(r)
            self.assertEqual(d["analise"]["caminho_critico_min"], 37)
            with urllib.request.urlopen(f"http://127.0.0.1:{porta}/") as r:
                pagina = r.read().decode()
            self.assertIn("ESCAPE ROOMS", pagina)
            self.assertIn("cadeado", pagina)
            self.assertIn("relogio", pagina)

            def post(rota, corpo):
                pedido = urllib.request.Request(
                    f"http://127.0.0.1:{porta}{rota}",
                    data=json.dumps(corpo).encode(),
                    headers={"Content-Type": "application/json"})
                with urllib.request.urlopen(pedido) as r:
                    return json.load(r)

            sala = copy.deepcopy(core.sala_demo())
            resultado = post("/api/analisar",
                             {"sala": sala,
                              "respostas": {"fechadura-entrada": "13"}})
            self.assertEqual(resultado["analise"]["gargalo"]["id"],
                             "cofre-engrenagens")
            self.assertEqual(resultado["validacao"]["cadeados_abertos"], 1)
            v = post("/api/validar", {"respostas": {"fechadura-entrada": "13"}})
            self.assertEqual(v["estado_por_enigma"]["relogio-parado"], "aguardando")
            dica = post("/api/dica", {"enigma": "porta-final", "nivel": 1})
            self.assertEqual(dica["rotulo"], "leve")
            with self.assertRaises(urllib.error.HTTPError) as ctx:
                post("/api/analisar", {"sala": {"enigmas": []}})
            self.assertEqual(ctx.exception.code, 400)
        finally:
            servidor.shutdown()


if __name__ == "__main__":
    unittest.main()
