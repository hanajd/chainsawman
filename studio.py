"""Local-only studio. Serve public UI resources and a bounded frame renderer."""

import io, re, webbrowser, argparse, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from mimetypes import guess_type
from urllib.parse import urlsplit
from mad import ROOT, c
from functools import lru_cache

lock = threading.Lock()


@lru_cache(24)
def still(frame, caption):
    im = (c.picture if caption else c.artwork)(frame)
    out = io.BytesIO()
    im.save(out, "JPEG", quality=95, subsampling=0)
    return out.getvalue()


class Studio(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.headers.get("Host") != f"127.0.0.1:{self.server.server_port}" or (
            self.headers.get("Sec-Fetch-Site") == "cross-site"
            and self.headers.get("Sec-Fetch-Mode") != "navigate"
        ):
            return self.send_error(403)
        path = urlsplit(self.path).path.lstrip("/") or "index.html"
        frame = re.fullmatch(r"frame/(\d{1,4})/([01])", path)
        if path == "studio-info":
            data = b"chainsawman-local-1"
            mime = "text/plain"
        elif frame and int(frame[1]) < 6332:
            with lock:
                data = still(int(frame[1]), int(frame[2]))
            mime = "image/jpeg"
        elif (
            re.fullmatch(
                r"index\.html|studio/(cards\.js|tools\.js|app\.js|style\.css|video\.js|library\.js|demo\.js)|assets/panels-\d\d\.zip|keyframes/(reference|clean)\.zip",
                path,
            )
            and (ROOT / path).is_file()
        ):
            data = (ROOT / path).read_bytes()
            mime = guess_type(path)[0] or "application/octet-stream"
        else:
            return self.send_error(404)
        self.send_response(200)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Cross-Origin-Resource-Policy", "same-origin")
        self.send_header("X-Frame-Options", "DENY")
        self.end_headers()
        try:
            self.wfile.write(data)
        except (BrokenPipeError, ConnectionResetError):
            pass


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-browser", action="store_true")
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    with ThreadingHTTPServer(("127.0.0.1", args.port), Studio) as server:
        url = f"http://127.0.0.1:{server.server_port}/"
        print(url, flush=True)
        if not args.no_browser:
            webbrowser.open(url)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
