#!/usr/bin/env python3
"""Serve geo/collect.html from this computer, so every pasted answer is saved straight into the audit.

Usage:
  python3 -I collect_server.py geo [--round answers] [--port 0] [--open] [--idle-hours 3]

Build the page first with make_collector.py. This serves it at http://127.0.0.1:<port>/ (this
computer only, with a random key in the link) and writes each answer the user pastes into
<run>/<round>/<engine>/<id>.md as soon as it's pasted: nothing to download or send back. Each
saved answer is printed, so the agent running this in the background sees answers arrive.
A later paste replaces the earlier one; clearing an answer in the page deletes its file.

It stops by itself after --idle-hours without a request, or with Ctrl+C. The page still works
without it (opened as a file): answers then stay in the browser until "Download answers.json".
"""
import argparse
import http.server
import json
import os
import secrets
import sys
import urllib.parse
import webbrowser

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from import_answers import answer_path, write_answer  # noqa: E402
from make_collector import ENGINES  # noqa: E402

MAX_BODY = 2_000_000  # one pasted answer, with its links, is a few kilobytes


def make_handler(page, token, to, port_holder, log=print):
    origins = set()

    class Handler(http.server.BaseHTTPRequestHandler):
        server_version = "OpenGEO"

        def log_message(self, *args):  # keep the output to saved answers only
            pass

        def _host_ok(self):
            # Refuse any other host name: a web page can't reach this server by pointing its own
            # domain at 127.0.0.1 (DNS rebinding).
            port = port_holder[0]
            if not origins:
                origins.update({f"http://127.0.0.1:{port}", f"http://localhost:{port}"})
            return self.headers.get("Host", "") in (f"127.0.0.1:{port}", f"localhost:{port}")

        def _send(self, code, body=b"", ctype="text/plain; charset=utf-8"):
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Referrer-Policy", "no-referrer")
            self.end_headers()
            if body:
                self.wfile.write(body)

        def do_GET(self):
            url = urllib.parse.urlsplit(self.path)
            key = urllib.parse.parse_qs(url.query).get("k", [""])[0]
            if not self._host_ok() or url.path != "/" or not secrets.compare_digest(key, token):
                return self._send(404, b"Not found")
            live = json.dumps({"token": token}).replace("</", "<\\/")
            html = page.replace("<head>", f"<head>\n<script>window.OPENGEO_SAVE = {live};</script>", 1)
            self._send(200, html.encode("utf-8"), "text/html; charset=utf-8")

        def do_POST(self):
            if not self._host_ok() or self.path != "/answer":
                return self._send(404, b"Not found")
            # The page sends its key in a header: another site's page can't set one without a CORS
            # preflight, which this server never answers.
            if not secrets.compare_digest(self.headers.get("X-OpenGEO-Key", ""), token):
                return self._send(403, b"Wrong key")
            origin = self.headers.get("Origin")
            if origin and origin not in origins:
                return self._send(403, b"Wrong origin")
            try:
                length = int(self.headers.get("Content-Length", "0"))
            except ValueError:
                length = -1
            if not 0 < length <= MAX_BODY:
                return self._send(413, b"Too large")
            try:
                answer = json.loads(self.rfile.read(length).decode("utf-8"))
            except (UnicodeDecodeError, json.JSONDecodeError):
                return self._send(400, b"Not JSON")
            if not isinstance(answer, dict) or answer.get("engine") not in ENGINES:
                return self._send(400, b"Unknown engine")
            path = answer_path(to, answer)
            if not path:
                return self._send(400, b"Unknown question")
            label = os.path.relpath(path, to)
            if answer.get("clear"):
                if os.path.exists(path):
                    os.remove(path)
                    log(f"cleared {label}", flush=True)
                return self._send(200, b"ok")
            status, _ = write_answer(to, answer, force=True)
            if status == "skipped":
                return self._send(400, b"Empty answer")
            if status == "written":
                log(f"saved {label}", flush=True)
            return self._send(200, b"ok")

    return Handler


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("run")
    ap.add_argument("--round", default="answers", help="answers folder in the run, e.g. answers-2027-01-15")
    ap.add_argument("--page", default="", help="the page to serve (default: <run>/collect.html)")
    ap.add_argument("--port", type=int, default=0, help="default: any free port")
    ap.add_argument("--open", action="store_true", help="open the page in the default browser")
    ap.add_argument("--idle-hours", type=float, default=3, help="stop after this long without a request")
    args = ap.parse_args()

    page_file = args.page or os.path.join(args.run, "collect.html")
    if not os.path.exists(page_file):
        sys.exit(f"{page_file} doesn't exist yet: run make_collector.py {args.run} first.")
    with open(page_file, encoding="utf-8") as fh:
        page = fh.read()
    if "OPENGEO_SAVE" not in page:
        sys.exit(f"{page_file} was built by an older OpenGEO: run make_collector.py {args.run} again.")
    to = os.path.join(args.run, args.round)
    token = secrets.token_urlsafe(24)
    port_holder = [0]
    server = http.server.ThreadingHTTPServer(("127.0.0.1", args.port),
                                             make_handler(page, token, to, port_holder))
    port_holder[0] = server.server_address[1]
    server.timeout = max(60.0, args.idle_hours * 3600)
    url = f"http://127.0.0.1:{port_holder[0]}/?k={token}"
    print(f"Collection page: {url}", flush=True)
    print(f"Answers are saved into {to}/<engine>/ as they're pasted. Ctrl+C to stop.", flush=True)
    if args.open:
        webbrowser.open(url)
    try:
        while True:
            # handle_request returns after one request, or after `timeout` with none: then stop.
            served = [False]
            server.handle_timeout = lambda: served.__setitem__(0, True)
            server.handle_request()
            if served[0]:
                print(f"No request for {args.idle_hours:g} hours: stopped. Run it again to go on.", flush=True)
                break
    except KeyboardInterrupt:
        print("Stopped.", flush=True)
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
