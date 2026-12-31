"""Contract fixture for CI. This service is not an LLM."""

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        data = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        if self.path == "/api/embed":
            entries = data["input"]
            assert isinstance(entries, list)
            if any("FAIL_BATCH_FOR_TEST" in t for t in entries):
                self.send_error(503)
                return
            result = {"embeddings": [[1.0] + [0.0] * 767 for _ in entries]}
        elif self.path == "/api/chat":
            prompt = data["messages"][-1]["content"]
            answer = "Respuesta simulada de integración."
            if "18:30" in prompt:
                answer = "Prueba simulada · 18:30 [1]"
            result = {"message": {"content": answer}}
        else:
            self.send_error(404)
            return
        body = json.dumps(result).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    ThreadingHTTPServer(("0.0.0.0", 11434), Handler).serve_forever()
