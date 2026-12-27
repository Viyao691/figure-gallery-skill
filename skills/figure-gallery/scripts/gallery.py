"""Figure Gallery • local browser and CLI. Run with --help."""
import argparse
import base64
import json
import re
import sqlite3
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, quote, urlsplit

from library import AXES, MAX_BYTES, PACKS, ROOT, Library, require

WEB = ROOT / "web"
TYPES = {".svg": "image/svg+xml", ".jpg": "image/jpeg", ".jpeg": "image/jpeg",
         ".png": "image/png", ".webp": "image/webp", ".html": "text/html; charset=utf-8",
         ".js": "text/javascript; charset=utf-8", ".css": "text/css; charset=utf-8"}


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def reply(self, payload, mime="application/json; charset=utf-8", status=200, download=None):
        if not isinstance(payload, bytes):
            payload = json.dumps(payload, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(payload)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Cross-Origin-Resource-Policy", "same-origin")
        self.send_header("Cache-Control", "no-store")
        csp = "default-src 'self'; img-src 'self' data:; frame-ancestors 'none'; base-uri 'none'; form-action 'none'"
        if mime.startswith("image/") or download:
            csp = "sandbox; default-src 'none'; style-src 'unsafe-inline'"
        self.send_header("Content-Security-Policy", csp)
        if download:
            self.send_header("Content-Disposition", "attachment; filename*=UTF-8''" + quote(download))
        self.end_headers()
        self.wfile.write(payload)

    def do_GET(self):
        self.dispatch(False)

    def do_POST(self):
        self.dispatch(True)

    def dispatch(self, write):
        host = f"127.0.0.1:{self.server.server_port}"
        if self.headers.get("Host") != host or (write and (
            self.headers.get("Origin") != "http://" + host or self.headers.get("X-Gallery") != "1"
        )):
            return self.reply({"error": "请从本机例馆操作"}, status=403)
        try:
            url = urlsplit(self.path)
            if write:
                length = int(self.headers.get("Content-Length", "0"))
                require(0 < length <= MAX_BYTES * 1.4, "请求过大或为空")
                body = json.loads(self.rfile.read(length))
                require(isinstance(body, dict), "需要 JSON 对象")
                self.post(url.path, body)
            else:
                self.get(url.path, {k: v[-1] for k, v in parse_qs(url.query).items()})
        except (KeyError, TypeError, AttributeError, IndexError):
            self.reply({"error": "参数有误，请检查输入"}, status=400)
        except ValueError as exc:
            self.reply({"error": str(exc)}, status=400)
        except sqlite3.Error:
            self.reply({"error": "项目库不可用，请检查目录权限或稍后重试"}, status=503)
        except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
            pass

    def get(self, path, query):
        lib = self.server.lib
        if path in ("/", "/gallery.css", "/gallery.js"):
            file = WEB / (path[1:] or "index.html")
            return self.reply(file.read_bytes(), TYPES[file.suffix])
        if path == "/api/items":
            return self.reply(lib.browse(query.get("q", ""), query.get("group", "all"),
                                         query.get("grade", ""), query.get("series", "")))
        m = re.fullmatch(r"/asset/([A-Za-z0-9-]+)/(image|source|data)", path)
        if m:
            name, data = lib.asset(m[1], m[2])
            if m[2] == "image":
                return self.reply(data, TYPES[Path(name).suffix.lower()])
            return self.reply(data, "application/octet-stream", download=name)
        self.reply({"error": "没有此资源"}, status=404)

    def post(self, path, body):
        lib = self.server.lib
        if path == "/api/add":
            files = {key: (f["name"], base64.b64decode(f["bytes"], validate=True))
                     for key, f in body["files"].items()}
            return self.reply(lib.add(body, files))
        if path == "/api/select":
            return self.reply(lib.brief(body["picks"], save=True))
        if path == "/api/archive":
            return self.reply(lib.archive(body["picks"]), "application/zip", download="figure-brief.zip")
        if path in ("/api/prefer", "/api/forget", "/api/review", "/api/publish", "/api/feature"):
            lib.change(path[5:], body)
            return self.reply({"ok": True})
        self.reply({"error": "没有此操作"}, status=404)


def serve(lib, port):
    with ThreadingHTTPServer(("127.0.0.1", port), Handler) as server:
        server.lib = lib
        print(f"http://127.0.0.1:{server.server_port}/", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--library", type=Path, default=Path.cwd() / ".figure-gallery",
                        help="Project library folder, default .figure-gallery in the working directory")
    subs = parser.add_subparsers(dest="command", required=True)
    web = subs.add_parser("serve", help="Start the local gallery")
    web.add_argument("--port", type=int, default=8769, help="Default 8769. Use 0 for a free local port")
    search = subs.add_parser("search", help="Find examples by purpose, chart type or ID")
    search.add_argument("query", nargs="?", default="")
    search.add_argument("--group", choices=["all", "mine", "works", "featured", "core", *filter(bool, PACKS)], default="all")
    search.add_argument("--grade", choices=list("ABCD"), default="")
    search.add_argument("--limit", type=int, default=6)
    brief = subs.add_parser("brief", help="Read or export the last browser selection, or specify an ID")
    brief.add_argument("id", nargs="?")
    brief.add_argument("--parts", nargs="+", choices=AXES)
    brief.add_argument("--out", type=Path, help="Create a NEW directory with a JSON brief and the selected files")
    add = subs.add_parser("add", help="Import a reference or new version without running attached code")
    add.add_argument("image", type=Path)
    for field in ("title", "kind", "tags", "description", "series"):
        add.add_argument("--" + field, default="")
    for field in ("data", "source"):
        add.add_argument("--" + field, type=Path)
    args = parser.parse_args()
    lib = Library(args.library)
    if args.command == "serve":
        return serve(lib, args.port)
    if args.command == "search":
        require(args.limit > 0, "limit must be positive")
        result = lib.browse(args.query, args.group, args.grade)
        result = dict(total=result["total"], items=result["items"][:args.limit])
    elif args.command == "add":
        args.title = args.title or args.image.stem
        paths = {k: v for k, v in vars(args).items() if k in ("image", "source", "data") and v}
        require(sum(p.stat().st_size for p in paths.values()) <= MAX_BYTES, "附件过大")
        result = lib.add(vars(args), {k: (p.name, p.read_bytes()) for k, p in paths.items()})
    else:
        require(args.id or not args.parts, "--parts requires an ID")
        picks = {args.id: args.parts or AXES} if args.id else None
        result = lib.export(picks, args.out) if args.out else lib.brief(picks)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    try:
        main()
    except (OSError, ValueError, sqlite3.Error) as exc:
        sys.exit(str(exc))
