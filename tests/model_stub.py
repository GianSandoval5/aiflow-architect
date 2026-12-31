from http.server import BaseHTTPRequestHandler, HTTPServer
import json

class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        data = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        if self.path == "/api/embed":
            result = {"embeddings": [[1.0] + [0.0]*767]}
        elif self.path == "/api/chat":
            result = {"message":{"content":"Deterministic smoke-test answer"}}
        else:
            self.send_error(404)
            return
        body = json.dumps(result).encode()
        self.send_response(200)
        self.send_header("Content-Type","application/json")
        self.send_header("Content-Length",str(len(body)))
        self.end_headers()
        self.wfile.write(body)

HTTPServer(("0.0.0.0",11434),Handler).serve_forever()
