#!/usr/bin/env python3
"""Servidor estático local com rewrites equivalentes às rotas do Vercel."""
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit
import argparse, os

HOME_MODE = False\n\nROUTES = {"/criar","/biblioteca","/rotulos","/tampas","/animais","/editor-3d","/molde","/conferir","/projetos","/como-montar"}

class Handler(SimpleHTTPRequestHandler):
    def do_GET(self):
        parsed=urlsplit(self.path)
        path=parsed.path.rstrip("/") or "/"
        if path == "/" and not HOME_MODE:\n            self.path = "/atelie.html"\n        elif path in ROUTES:
            self.path="/atelie.html"+(("?"+parsed.query) if parsed.query else "")
        elif path=="/inicio":
            self.path="/"
        return super().do_GET()

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--port",type=int,default=8765)
    args=parser.parse_args()
    root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    os.chdir(root)
    server=ThreadingHTTPServer(("127.0.0.1",args.port),Handler)
    print(f"Henry Ateliê test server: http://127.0.0.1:{args.port}/",flush=True)
    try: server.serve_forever()
    except KeyboardInterrupt: pass
    finally: server.server_close()

if __name__=="__main__": main()
