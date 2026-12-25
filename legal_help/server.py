"""Loopback-only statute search with opt-in case guidance."""
import argparse
import json
import re
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer as HTTPServer
from pathlib import Path
from urllib.parse import urlsplit

from src.retrieval import bm25
from . import case

WEB = Path(__file__).parent / "web"
ASSETS = {"/": ("index.html", "text/html"), "/style.css": ("style.css", "text/css"),
          "/app.js": ("app.js", "text/javascript"), "/court.svg": ("court.svg", "image/svg+xml")}
STOP = set("a an the what who how where can i if is for of and or in to do does did by my me about when are has have at with on should would could under as it be this that there someone legal law bangladesh which".split())


class ThreadingHTTPServer(HTTPServer):
    # Reusing a listening address can create two concurrent servers on Windows.
    allow_reuse_address = False


class Library:
    def __init__(self, index):
        data = bm25.load_index(index)
        self.docs = data["documents"]
        self.lookup = {r["chunk_id"]: r for r in self.docs if not r.get("is_repealed")}
        self.engine = data["bm25"]
        self.lock = threading.Lock()

    def search(self, question):
        tokens = list(dict.fromkeys(t for t in bm25.tokenize(question) if t not in STOP))
        if not tokens or len(tokens) > 48:
            raise ValueError("Please enter a shorter question with a specific topic or Act name.")
        if not any(t in self.engine.idf for t in tokens):
            return []
        with self.lock:
            scores = self.engine.get_scores(tokens)
        section = re.search(r"\b(?:section|sec\.?)\s*(\d+[a-z]?)\b", question, re.I)
        order = scores.argsort(kind="stable")[::-1]
        found = []
        for i in order:
            if scores[i] <= 0:
                break
            r = self.docs[i]
            if r["chunk_id"] not in self.lookup:
                continue
            if section and str(r["section_id"]).lower() != section[1].lower():
                continue
            found.append(public(r))
            if len(found) == 10:
                break
        return found


def public(row):
    url = urlsplit(row.get("source_url") or "")
    source = ""
    if url.hostname == "bdlaws.minlaw.gov.bd" and re.fullmatch(r"/act(?:-print)?-\d+\.html", url.path):
        source = "https://bdlaws.minlaw.gov.bd" + url.path
    label = str(row.get("section_id") or "")
    if row["chunk_id"] == "act_act-print-11_section_0342":
        label = "300 · Exceptions (check original)"
    return dict(id=row["chunk_id"], title=row["act_title"], section=label,
                body=row["section_content"], url=source)


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def reply(self, payload, status=200, mime="application/json"):
        if not isinstance(payload, bytes):
            payload = json.dumps(payload, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("Content-Type", mime + "; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(payload)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Content-Security-Policy", "default-src 'self'; frame-ancestors 'none'; object-src 'none'; base-uri 'none'; form-action 'none'")
        self.end_headers()
        self.wfile.write(payload)

    def do_GET(self):
        if self.path == "/configuration":
            return self.reply({"configured": bool(case.key())})
        if self.path not in ASSETS:
            return self.reply({}, 404)
        name, mime = ASSETS[self.path]
        self.reply((WEB / name).read_bytes(), mime=mime)

    def do_POST(self):
        try:
            size = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            size = 0
        if not 0 < size <= 16384:
            return self.reply({"error": "Invalid request size."}, 400)
        body = self.rfile.read(size)
        if self.path not in ("/search", "/saved", "/case"):
            return self.reply({}, 404)
        port = self.server.server_port
        hosts = {f"127.0.0.1:{port}", f"localhost:{port}"}
        if (self.headers.get("Host") not in hosts or
                self.headers.get("Origin") not in {None, "http://" + self.headers["Host"]} or
                self.headers.get_content_type() != "application/json"):
            return self.reply({}, 403)
        try:
            content = json.loads(body)
            library = self.server.library
            if self.path == "/case":
                if not self.headers.get("Origin"):
                    return self.reply({}, 403)
                try:
                    rows = case.analyze(content, library)
                except case.Problem as exc:
                    return self.reply({"error": str(exc)}, exc.status)
                except Exception:
                    return self.reply({"error": "Case analysis failed. Use local search or contact legal aid."}, 500)
            elif self.path == "/saved":
                if not isinstance(content, list) or len(content) > 100 or not all(isinstance(k, str) for k in content):
                    raise ValueError
                rows = [public(library.lookup[k]) for k in content if k in library.lookup]
            else:
                if not isinstance(content, str) or not 1 <= len(content.strip()) <= 400:
                    raise ValueError
                rows = library.search(content)
        except (ValueError, RecursionError):
            return self.reply({"error": "Use a short question with specific keywords, up to 400 characters."}, 400)
        self.reply(rows)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    index = bm25.DEFAULT_INDEX.with_name("bm25_index_v2.pkl")
    if not index.exists():
        parser.error("Missing data/processed/bm25_index_v2.pkl. See legal_help/README.md.")
    with ThreadingHTTPServer(("127.0.0.1", args.port), Handler) as server:
        server.library = Library(index)
        print(f"AinPath ready at http://127.0.0.1:{server.server_port}", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
