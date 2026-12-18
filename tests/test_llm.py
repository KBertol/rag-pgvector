import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

from app import config, llm

PASSAGES = [{"titulo": "Art. 1º", "conteudo": "Texto do artigo."}]


class FakeOllama(BaseHTTPRequestHandler):
    def do_POST(self):
        corpo = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        assert self.path == "/api/chat" and corpo["stream"] is False
        resposta = json.dumps({"message": {"content": "  Resposta de teste [1]  "}}).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(resposta)

    def log_message(self, *args):
        pass


def test_ollama_devolve_resposta(monkeypatch):
    servidor = HTTPServer(("127.0.0.1", 0), FakeOllama)
    threading.Thread(target=servidor.serve_forever, daemon=True).start()
    monkeypatch.setattr(config, "LLM_PROVIDER", "ollama")
    monkeypatch.setattr(config, "OLLAMA_URL", f"http://127.0.0.1:{servidor.server_port}")
    try:
        resposta, aviso = llm.generate("Pergunta?", PASSAGES)
    finally:
        servidor.shutdown()
    assert resposta == "Resposta de teste [1]" and aviso is None


def test_falha_do_llm_vira_aviso(monkeypatch):
    monkeypatch.setattr(config, "LLM_PROVIDER", "ollama")
    monkeypatch.setattr(config, "OLLAMA_URL", "http://127.0.0.1:1")  # porta sem serviço
    resposta, aviso = llm.generate("Pergunta?", PASSAGES)
    assert resposta is None and "Não foi possível gerar" in aviso


def test_provider_none_nao_gera(monkeypatch):
    monkeypatch.setattr(config, "LLM_PROVIDER", "none")
    assert llm.generate("Pergunta?", PASSAGES) == (None, None)
