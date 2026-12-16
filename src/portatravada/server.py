import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from . import core
from .web import PAGINA


def fazer_handler():
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def _enviar(self, codigo, corpo, tipo="application/json; charset=utf-8"):
            dados = corpo.encode("utf-8") if isinstance(corpo, str) else corpo
            self.send_response(codigo)
            self.send_header("Content-Type", tipo)
            self.send_header("Content-Length", str(len(dados)))
            self.end_headers()
            self.wfile.write(dados)

        def _json(self, codigo, obj):
            self._enviar(codigo, json.dumps(obj, ensure_ascii=False))

        def do_GET(self):
            try:
                if self.path == "/":
                    self._enviar(200, PAGINA, "text/html; charset=utf-8")
                elif self.path == "/api/health":
                    self._json(200, {"ok": True, "agente": "ara880", "porta": 8800})
                elif self.path == "/api/demo":
                    self._json(200, core.demo())
                else:
                    self._json(404, {"erro": "rota não encontrada"})
            except core.ErroFuga as e:
                self._json(400, {"erro": str(e)})

        def do_POST(self):
            if self.path not in ("/api/analisar", "/api/validar", "/api/dica"):
                return self._json(404, {"erro": "rota não encontrada"})
            try:
                tamanho = int(self.headers.get("Content-Length") or 0)
                if tamanho > 262144:
                    raise core.ErroFuga("corpo grande demais")
                corpo = json.loads(self.rfile.read(tamanho) or b"{}")
                if not isinstance(corpo, dict):
                    raise core.ErroFuga("corpo deve ser um objeto JSON")
                sala = corpo.get("sala") or core.sala_demo()
                if self.path == "/api/analisar":
                    resultado = {"analise": core.analisar_sala(sala)}
                    if "respostas" in corpo:
                        resultado["validacao"] = core.validar_solucao(
                            sala, respostas=corpo.get("respostas"),
                            dicas_usadas=corpo.get("dicas_usadas"),
                            tempo_gasto_min=corpo.get("tempo_gasto_min", 0))
                    self._json(200, resultado)
                elif self.path == "/api/validar":
                    self._json(200, core.validar_solucao(
                        sala, respostas=corpo.get("respostas"),
                        dicas_usadas=corpo.get("dicas_usadas"),
                        tempo_gasto_min=corpo.get("tempo_gasto_min", 0)))
                else:
                    self._json(200, core.dica_graduada(
                        sala, str(corpo.get("enigma") or ""),
                        int(corpo.get("nivel") or 1)))
            except (ValueError, core.ErroFuga) as e:
                self._json(400, {"erro": str(e)})

        def do_PUT(self):
            self._json(405, {"erro": "método não permitido"})

        do_DELETE = do_PUT
        do_PATCH = do_PUT

    return Handler


def servir(porta=8800):
    servidor = ThreadingHTTPServer(("127.0.0.1", porta), fazer_handler())
    print(f"ARA 880 Escape Rooms em http://127.0.0.1:{porta} (Ctrl+C para parar)")
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        pass
