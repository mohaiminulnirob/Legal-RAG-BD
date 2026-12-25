"""Open the local UI once the index is loaded."""
import http.client
import webbrowser
from .server import Handler, Library, ThreadingHTTPServer, bm25


def launch():
    url = "http://127.0.0.1:8765/"
    try:
        server = ThreadingHTTPServer(("127.0.0.1", 8765), Handler)
    except OSError:
        client = http.client.HTTPConnection("127.0.0.1", 8765, timeout=5)
        try:
            client.request("GET", "/")
            if b"<title>AinPath" not in client.getresponse().read(1024):
                raise SystemExit("Port 8765 in use. See legal_help/README.md.")
        finally:
            client.close()
        webbrowser.open(url)
        return
    with server:
        print("Loading the local legal index...")
        server.library = Library(bm25.DEFAULT_INDEX.with_name("bm25_index_v2.pkl"))
        print(f"Open {url} and keep this window open. Press Ctrl+C to stop.")
        webbrowser.open(url)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    launch()
