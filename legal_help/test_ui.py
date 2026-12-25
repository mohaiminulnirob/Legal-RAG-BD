"""Offline HTTP smoke tests against the existing trusted local index."""
import http.client
import json
import threading
import unittest

from .server import Handler, Library, ThreadingHTTPServer, bm25, public


class SearchTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        cls.addClassCleanup(cls.server.server_close)
        cls.server.library = Library(bm25.DEFAULT_INDEX.with_name("bm25_index_v2.pkl"))
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()
        cls.addClassCleanup(cls.server.shutdown)

    def post(self, value, path="/search", status=200, **headers):
        c = http.client.HTTPConnection(*self.server.server_address, timeout=15)
        try:
            c.request("POST", path, json.dumps(value), {"Content-Type": "application/json", **headers})
            response = c.getresponse()
            self.assertEqual(response.status, status)
            return json.loads(response.read())
        finally:
            c.close()

    def test_search_and_bookmark(self):
        r = self.post("Penal Code section 302")[0]
        self.assertIn("Penal Code", r["title"])
        self.assertEqual(r["section"], "302")
        self.assertEqual(self.post([r["id"]], "/saved"), [r])
        self.assertTrue(r["url"].startswith("https://bdlaws.minlaw.gov.bd/"))
        self.assertTrue(r["body"])

    def test_missing(self):
        self.assertEqual(self.post("xyzxxxyyyyzzz"), [])
        self.assertEqual(self.post(["unknown"], "/saved"), [])

    def test_invalid(self):
        for bad in ["   ", None, "a" * 401, {}]:
            self.post(bad, status=400)
        self.post("rent", status=403, Origin="https://example.org")
        self.post("rent", path="/.env", status=404)

    def test_source_restriction(self):
        row = next(iter(self.server.library.lookup.values()))
        self.assertFalse(public(dict(row, source_url="https://example.org/act-1.html"))["url"])

    def test_repeal_filter(self):
        self.assertFalse(any(r.get("is_repealed") for r in self.server.library.lookup.values()))
