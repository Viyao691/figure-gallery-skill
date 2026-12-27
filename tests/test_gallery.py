"""Run from the repo root with python -m unittest discover -s tests."""
import http.client
import io
import json
from pathlib import Path
import sys
import tempfile
import threading
import unittest
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/figure-gallery/scripts"))
from gallery import Handler, ThreadingHTTPServer
from library import AXES, Library, bundled, example_path


class GalleryTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.lib = Library(self.root / "project")

    def add(self, title="Draft", image=b"<svg/>"):
        return self.lib.add(dict(title=title, kind="Test", series="Fig. 1"),
                            dict(image=("sample.svg", image), data=("d.csv", b"a,b\n1,2"),
                                 source=("demo.py", b"raise RuntimeError")))["id"]

    def test_read_only_catalog(self):
        self.assertEqual(len(bundled()), 617)
        for key, item in bundled().items():
            self.assertTrue(example_path(item, "image").stat().st_size)
            self.assertTrue(example_path(item, "source").stat().st_size)
            if item.get("grade"):
                self.assertTrue(item["reference"].startswith("https://"))
                self.assertEqual(item["source"], key + ".py")
            else:
                self.assertTrue(example_path(item, "data").stat().st_size)
        self.assertEqual([self.lib.browse(grade=g)["total"] for g in "ABCD"], [37, 236, 173, 6])
        self.assertEqual(self.lib.browse("预测区间")["items"][0]["id"], "forecast")
        self.assertEqual(self.lib.browse("n31")["total"], 1)
        self.assertEqual(self.lib.browse("N31")["items"][0]["id"], "N31")
        self.assertFalse(self.lib.folder.exists())

    def test_brief_and_export(self):
        picks = {"forecast": ["配色"], "N31": ["字体"]}
        self.lib.brief(picks, save=True)
        self.assertEqual(self.lib.browse()["preferences"], {})
        out = self.root / "brief"
        brief = self.lib.export(None, out)
        self.assertEqual(json.loads((out / "brief.json").read_text("utf-8")), brief)
        self.assertIn("--write-example", brief["references"][1]["prepare"])
        with zipfile.ZipFile(io.BytesIO(self.lib.archive(picks))) as z:
            self.assertEqual(z.read("brief.json"), (out / "brief.json").read_bytes())
            self.assertEqual(set(z.namelist()), {"brief.json", "forecast/forecast.svg", "forecast/draw.py",
                                                "forecast/data.json", "N31/N31.py", "N31/N31.png"})
        with self.assertRaises(FileExistsError):
            self.lib.export(None, out)
        for bad in ({}, {"x": ["字体"]}, {"N31": ["size"]}, {"forecast": ["字体"], "N31": ["字体"]}):
            with self.assertRaises(ValueError):
                self.lib.brief(bad)

    def test_shared_preference_conflicts(self):
        other = Library(self.lib.folder)
        choice = dict(id="heatmap", axes={a: dict(value="喜欢", note="example") for a in AXES})
        with self.assertRaises(ValueError):
            self.lib.change("prefer", choice)
        choice["confirm"] = True
        self.lib.change("prefer", choice)
        self.assertEqual(other.browse()["items"][0]["id"], "heatmap")
        with self.assertRaises(ValueError):
            other.change("prefer", choice)
        saved = other.browse()["preferences"]["heatmap"]
        self.assertEqual(len(saved["axes"]), 6)
        other.change("prefer", dict(choice, version=saved["version"], axes={"配色": dict(value="避开")}))
        self.assertEqual(self.lib.browse()["items"][-1]["id"], "heatmap")
        saved = self.lib.browse()["preferences"]["heatmap"]
        other.change("forget", dict(id="heatmap", version=saved["version"], confirm=True))
        self.assertEqual(self.lib.browse()["preferences"], {})

    def test_duplicates_and_drafts(self):
        a, b = self.add(), self.add("Second")
        matches = [r for r in self.lib.browse()["items"] if r["pack"] == "mine"]
        self.assertEqual(len(matches), 1)
        self.assertEqual({matches[0]["id"], *matches[0]["duplicates"]}, {a, b})
        self.assertEqual(self.lib.browse(series="Fig. 1")["total"], 2)
        self.assertEqual(self.lib.export({b: AXES}, self.root / "out")["references"][0]["columns"], ["a", "b"])
        review = dict(id=a, confirm=True, axis="字体", reason="larger")
        self.lib.change("review", review)
        self.assertEqual(self.lib.browse()["preferences"], {})
        self.assertEqual(self.lib.brief({b: AXES})["revision_notes"][0]["reason"], "larger")
        with self.assertRaises(ValueError):
            self.lib.change("publish", review)
        self.lib.change("review", dict(review, id=b, remember=True))
        self.assertEqual(list(self.lib.browse()["preferences"]), ["review-" + b])
        self.assertEqual(len(self.lib.brief({self.add("Third"): AXES})["team_preferences"]), 1)

    def test_feature_requires_a_work(self):
        operation = dict(id=self.add(), confirm=True)
        with self.assertRaises(ValueError):
            self.lib.change("feature", dict(operation, featured=True))
        self.lib.change("publish", operation)
        self.assertEqual(self.lib.browse(group="works")["total"], 1)
        self.assertEqual(self.lib.browse(group="featured")["total"], 0)
        for feature in (True, False):
            self.lib.change("feature", dict(operation, featured=feature))
            self.assertEqual(self.lib.browse(group="featured")["total"], int(feature))
        self.assertEqual(self.lib.browse(group="works")["total"], 1)
        self.assertEqual(self.lib.browse()["preferences"], {})

    def test_asset_boundaries(self):
        for key, slot in [("forecast", "../draw.py"), ("../", "source"), ("N31", "data")]:
            with self.assertRaises(ValueError):
                self.lib.asset(key, slot)
        with self.assertRaises(ValueError):
            self.lib.add({"title": "test"}, {"image": ("image.exe", b"test")})
        with self.assertRaises(ValueError):
            example_path(dict(pack="core", image="../SKILL.md"), "image")

    def test_loopback_api(self):
        server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        server.lib = self.lib
        self.addCleanup(server.server_close)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.shutdown)
        def request(path, headers=None, method="GET"):
            conn = http.client.HTTPConnection(*server.server_address, timeout=4)
            try:
                body = b'{"picks":{"forecast":["bad"]}}' if method == "POST" and headers else None
                conn.request(method, path, body, headers or {})
                response = conn.getresponse()
                return response.status, response.read(), response.headers
            finally:
                conn.close()
        self.assertEqual(request("/")[0], 200)
        self.assertEqual(request("/", {"Host": "other.invalid"})[0], 403)
        self.assertEqual(request("/../SKILL.md")[0], 404)
        self.assertEqual(request("/api/select", method="POST")[0], 403)
        headers = {"X-Gallery": "1", "Origin": "http://127.0.0.1:" + str(server.server_port)}
        self.assertEqual(request("/api/select", headers, "POST")[0], 400)
        self.assertIn("sandbox", request("/asset/forecast/image")[2]["Content-Security-Policy"])
        self.assertIn("attachment", request("/asset/forecast/source")[2]["Content-Disposition"])


if __name__ == "__main__":
    unittest.main()
