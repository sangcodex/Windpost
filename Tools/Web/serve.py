"""Serve the local Web player bundles from a loopback HTTP server."""
import argparse
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import os
from pathlib import Path
import threading
import webbrowser


class Handler(SimpleHTTPRequestHandler):
    def guess_type(self, path):
        key = str(path).removesuffix(".unityweb").removesuffix(".gz")
        if key.endswith(".wasm"):
            return "application/wasm"
        if key.endswith(".js"):
            return "application/javascript"
        if key.endswith(".data"):
            return "application/octet-stream"
        return super().guess_type(key)

    def end_headers(self):
        path = self.path.split("?")[0]
        if path.endswith((".unityweb", ".gz")):
            self.send_header("Content-Encoding", "gzip")
        self.send_header("Cache-Control", "no-cache")
        self.send_header("Cross-Origin-Opener-Policy", "same-origin")
        self.send_header("Cross-Origin-Embedder-Policy", "require-corp")
        super().end_headers()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--port",type=int,default=int(os.environ.get("WP_WEB_PORT", "18471")))
    parser.add_argument("--no-open",action="store_true")
    parser.add_argument("--root",type=Path,default=Path(__file__).resolve().parent/"Web")
    args = parser.parse_args()
    if not (args.root / "index.html").is_file():
        parser.error(f"Missing built Web player in {args.root}")
    with ThreadingHTTPServer(("127.0.0.1",args.port),partial(Handler,directory=str(args.root))) as server:
        address=f"http://127.0.0.1:{args.port}/"
        print("Windpost",address," -- press Control-C to stop",flush=True)
        if not args.no_open:
            threading.Timer(.31,webbrowser.open,args=(address,)).start()
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__=="__main__":
    main()
