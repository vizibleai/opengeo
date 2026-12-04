#!/usr/bin/env python3
"""OpenGEO script tests. Offline: the site checks run against a local server.

Run: python3 -I skills/opengeo/scripts/tests/run_tests.py
"""
import datetime
import functools
import re
from html import unescape as html_unescape
import http.server
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.dirname(HERE)
FIXTURES = os.path.join(HERE, "fixtures")
sys.path.insert(0, SCRIPTS)

import geolib as g  # noqa: E402
import page_score  # noqa: E402
import site_check  # noqa: E402


def run_script(name, *args):
    proc = subprocess.run([sys.executable, "-I", os.path.join(SCRIPTS, name), *args],
                          capture_output=True, text=True, timeout=120)
    if proc.returncode != 0:
        raise AssertionError(f"{name} failed:\n{proc.stdout}\n{proc.stderr}")
    return proc.stdout


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


class TestGeolib(unittest.TestCase):
    def test_name_regex_ignores_case_and_accents(self):
        rx = g.name_regex("Café Brasero")
        self.assertTrue(rx.search(g.fold("try CAFE BRASERO today")))
        self.assertTrue(rx.search(g.fold("Café-Brasero")))
        self.assertFalse(g.name_regex("Nordlys").search(g.fold("Nordlysfest")))

    def test_hosts(self):
        self.assertEqual(g.host_of("https://www.Example.com/a"), "example.com")
        self.assertTrue(g.owned_by("blog.example.com", "example.com"))
        self.assertFalse(g.owned_by("notexample.com", "example.com"))

    def test_page_reader_skips_navigation_and_keeps_article_header(self):
        page = g.parse_page("<nav><h2>Menu</h2></nav><article><header><h1>Title</h1></header>"
                            "<p>Body text here.</p></article><footer><h3>Legal</h3></footer>")
        self.assertEqual(page.headings, [(1, "Title")])
        self.assertIn("Body text here.", page.main_text)
        self.assertNotIn("Menu", page.main_text)


class TestRobots(unittest.TestCase):
    def setUp(self):
        text = ("User-agent: *\nDisallow: /private/\nAllow: /private/ok$\n\n"
                "User-agent: GPTBot\nUser-agent: CCBot\nDisallow: /\n\n"
                "User-agent: PerplexityBot\nDisallow: /blog/*.pdf\nDisallow:\n")
        self.groups, _ = site_check.parse_robots(text)

    def test_default_group(self):
        self.assertTrue(site_check.is_allowed(self.groups, "ClaudeBot", "/"))
        self.assertFalse(site_check.is_allowed(self.groups, "ClaudeBot", "/private/x"))
        self.assertTrue(site_check.is_allowed(self.groups, "ClaudeBot", "/private/ok"))

    def test_named_group_replaces_default(self):
        self.assertFalse(site_check.is_allowed(self.groups, "GPTBot", "/"))
        self.assertFalse(site_check.is_allowed(self.groups, "CCBot", "/anything"))
        self.assertTrue(site_check.is_allowed(self.groups, "PerplexityBot", "/private/x"))

    def test_wildcards(self):
        self.assertFalse(site_check.is_allowed(self.groups, "PerplexityBot", "/blog/guide.pdf"))
        self.assertTrue(site_check.is_allowed(self.groups, "PerplexityBot", "/blog/guide"))


class TestPageScore(unittest.TestCase):
    def score(self, *parts, **kw):
        res = g.read_source(os.path.join(FIXTURES, *parts))
        return page_score.score_page(res, today=datetime.date(2026, 12, 1), **kw)

    def test_good_article_scores_high(self):
        r = self.score("site", "blog", "choose-beans-moka-pot", "index.html", brand="Nordlys",
                       question="how to choose coffee beans for a moka pot")
        self.assertEqual(r["kind"], "article")
        self.assertGreaterEqual(r["score"], 85, r["checks"])
        checks = {c["id"]: c for c in r["checks"]}
        for cid in ("answer_first", "sources", "freshness", "author", "schema", "lists_tables"):
            self.assertTrue(checks[cid]["passed"], checks[cid])

    def test_javascript_only_page_scores_low(self):
        r = self.score("site", "app", "index.html")
        self.assertLess(r["score"], 30)
        text = {c["id"]: c for c in r["checks"]}["text"]
        self.assertEqual(text["points"], 0)
        self.assertIn("JavaScript", text["detail"])

    def test_faq_schema_without_visible_questions(self):
        r = self.score("pages", "faq-mismatch.html")
        schema = {c["id"]: c for c in r["checks"]}["schema"]
        self.assertFalse(schema["passed"])
        self.assertIn("visible", schema["detail"])

    def test_brand_check_on_a_page(self):
        r = self.score("site", "pricing", "index.html", brand="Nordlys")
        self.assertEqual(r["kind"], "page")
        self.assertTrue({c["id"]: c for c in r["checks"]}["brand"]["passed"])
        self.assertNotIn("sources", {c["id"] for c in r["checks"]})


class TestSiteCheck(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        handler = functools.partial(Quiet, directory=os.path.join(FIXTURES, "site"))
        cls.server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()
        cls.tmp = tempfile.mkdtemp()
        out = os.path.join(cls.tmp, "site.json")
        run_script("site_check.py", "nordlys.coffee", "--brand", "Nordlys", "--crawl", "10", "--out", out,
                   "--base-url", f"http://127.0.0.1:{cls.server.server_address[1]}")
        with open(out, encoding="utf-8") as fh:
            cls.result = json.load(fh)

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        shutil.rmtree(cls.tmp)

    def problems(self, needle):
        return [p for p in self.result["problems"] if needle in p["what"]]

    def test_robots(self):
        agents = self.result["robots_txt"]["agents"]
        self.assertIn("/blog/choose-beans-moka-pot/", agents["PerplexityBot"]["blocked_paths"])
        self.assertEqual(agents["OAI-SearchBot"]["blocked_paths"], [])
        self.assertIn("GPTBot", self.result["robots_txt"]["training_blocked"])
        self.assertTrue(self.problems("PerplexityBot"))
        self.assertFalse(self.problems("GPTBot"), "blocking a training bot is a choice, not a problem")

    def test_sitemap_llms_pricing(self):
        self.assertEqual(self.result["sitemap"]["urls"], 6)
        self.assertTrue(self.result["llms_txt"]["present"])
        self.assertTrue(self.result["llms_txt"]["has_summary"])
        self.assertIn("€9.50", self.result["pricing"]["prices_as_text"])

    def test_crawl_finds_broken_and_javascript_pages(self):
        self.assertTrue(self.problems("answers 404"))
        self.assertTrue(self.problems("without JavaScript"))

    def test_brand_consistency(self):
        brand = self.result["brand"]
        self.assertIn("Nordlys roasts specialty coffee", brand["descriptions"]["llms.txt summary"])
        self.assertTrue(any("sameAs" in gap for gap in brand["gaps"]))


class TestScoreAnswers(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.run_dir = os.path.join(self.tmp, "geo")
        shutil.copytree(os.path.join(FIXTURES, "audit"), self.run_dir)

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def results(self):
        run_script("score_answers.py", self.run_dir)
        with open(os.path.join(self.run_dir, "results.json"), encoding="utf-8") as fh:
            return json.load(fh)

    def test_names_order_citations_and_confusion(self):
        r = self.results()
        a = r["answers"]["chatgpt/q01"]
        self.assertEqual(a["named"], ["Café Brasero", "Nordlys", "Maison Torréfia"])
        self.assertTrue(a["cites_brand"])
        self.assertTrue(a["buying"])
        hosts = {g.host_of(u) for u in a["cited_urls"]}
        self.assertTrue({"cafebrasero.coffee", "reddit.com", "youtube.com", "lesmeilleurscafes.fr"} <= hosts, hosts)
        self.assertEqual(r["source_types"]["reddit.com"], "forum")
        self.assertEqual(r["source_types"]["youtube.com"], "video")
        self.assertEqual(r["source_types"]["cafebrasero.coffee"], "competitor")
        self.assertEqual(r["source_types"]["lesmeilleurscafes.fr"], "list")
        self.assertEqual(r["source_types"]["trustpilot.com"], "review")
        import score_answers as sa
        info = sa.tracked_brands({"brand": "Nordlys", "domain": "nordlys.coffee"})
        self.assertEqual(sa.source_type("https://infosec-conferences.com/2027/space/", info, {}), "directory")
        self.assertEqual(sa.source_type("https://www.helpnetsecurity.com/events/", info, {}), "directory")
        self.assertEqual(sa.source_type("https://www.spaceagenda.com/cybersat", info, {}), "directory")
        self.assertEqual(sa.source_type("https://example.org/about", info, {}), "other")

    def test_link_is_a_citation_not_a_mention(self):
        a = self.results()["answers"]["claude/q03"]
        self.assertTrue(a["cites_brand"])
        self.assertFalse(a["brand_named"])
        self.assertTrue(a["cited_not_named"])

    def test_samples_and_branded_answers(self):
        r = self.results()
        self.assertIn("chatgpt/q01-2", r["answers"])
        self.assertEqual(r["summary"]["samples"]["chatgpt/q01"]["samples"], 2)
        self.assertEqual(r["summary"]["all"]["answers"], 4)  # b01 is left out of the score

    def test_hand_filled_fields_are_kept(self):
        r = self.results()
        r["answers"]["chatgpt/q01"]["recommended"] = ["Café Brasero", "Nordlys"]
        r["answers"]["chatgpt/q02"]["recommended"] = ["Brûlerie X", "Brûlerie X2"]
        r["answers"]["chatgpt/q01-2"]["recommended"] = ["Brûlerie X"]
        r["source_types_manual"] = {"lesmeilleurscafes.fr": "news"}
        with open(os.path.join(self.run_dir, "results.json"), "w", encoding="utf-8") as fh:
            json.dump(r, fh)
        r = self.results()
        self.assertEqual(r["answers"]["chatgpt/q01"]["recommended"], ["Café Brasero", "Nordlys"])
        self.assertEqual(r["source_types"]["lesmeilleurscafes.fr"], "news")
        s = r["summary"]["all"]
        self.assertEqual(s["recommended"], 1)
        self.assertEqual(s["recommended_filled"], 3)
        self.assertEqual(s["untracked_recommended"], {"Brûlerie X": 2})
        self.assertEqual(r["summary"]["samples"]["chatgpt/q01"]["recommended"], 1)

    def test_where_the_chain_breaks(self):
        # Claude's q02: its searches returned the brand's page, and the answer didn't use it.
        with open(os.path.join(self.run_dir, "answers", "claude", "q02.md"), "w", encoding="utf-8") as fh:
            fh.write("Try Café Brasero for espresso beans: https://cafebrasero.coffee/espresso\n")
        with open(os.path.join(self.run_dir, "answers", "claude", "q02.trail.json"), "w", encoding="utf-8") as fh:
            json.dump({"searches": [{"query": "espresso beans online France",
                                     "results": ["https://nordlys.coffee/espresso", "https://cafebrasero.coffee/espresso"]}],
                       "opened": [{"url": "https://cafebrasero.coffee/espresso", "status": 200}]}, fh)
        r = self.results()
        q02 = r["answers"]["claude/q02"]
        self.assertTrue(q02["trail"])
        self.assertTrue(q02["brand_retrieved"])
        self.assertEqual(q02["searches"], ["espresso beans online France"])
        self.assertIsNone(r["answers"]["chatgpt/q02"]["brand_retrieved"], "no trail, nothing known")
        self.assertIsNone(q02["breaks_at"], "no diagnosis before recommendations are filled in")
        fills = {"claude/q02": ["Café Brasero"],        # retrieved, not cited -> cited
                 "chatgpt/q02": ["Brûlerie X"],         # never in the sources -> found
                 "claude/q03": ["Brûlerie X"],          # own page cited, others picked -> lifted
                 "chatgpt/q01-2": ["Café Brasero"],     # Nordlys not named -> found
                 "chatgpt/q01": ["Café Brasero", "Nordlys"]}  # recommended: the chain holds
        for key, rec in fills.items():
            r["answers"][key]["recommended"] = rec
        with open(os.path.join(self.run_dir, "results.json"), "w", encoding="utf-8") as fh:
            json.dump(r, fh)
        r = self.results()
        got = {k: r["answers"][k]["breaks_at"] for k in fills}
        self.assertEqual(got, {"claude/q02": "cited", "chatgpt/q02": "found", "claude/q03": "lifted",
                               "chatgpt/q01-2": "found", "chatgpt/q01": None})
        self.assertEqual(r["summary"]["all"]["breaks_at"], {"found": 2, "cited": 1, "lifted": 1})
        self.assertEqual(r["summary"]["all"]["found"], 1)
        self.assertEqual(r["summary"]["all"]["with_trail"], 1)
        retrieved = {d["domain"]: d for d in r["sources"]["retrieved"]}
        self.assertEqual((retrieved["nordlys.coffee"]["retrieved"], retrieved["nordlys.coffee"]["cited"]), (1, 0))
        self.assertEqual(retrieved["cafebrasero.coffee"]["cited"], 1)
        # A breaks_at set by hand is kept on the next run; "unclaimed" when nobody is recommended.
        r["answers"]["chatgpt/q02"]["breaks_at"] = "recommended"
        r["answers"]["claude/q02"]["recommended"] = []
        with open(os.path.join(self.run_dir, "results.json"), "w", encoding="utf-8") as fh:
            json.dump(r, fh)
        r = self.results()
        self.assertEqual(r["answers"]["chatgpt/q02"]["breaks_at"], "recommended")
        self.assertTrue(r["answers"]["chatgpt/q02"]["breaks_at_manual"])
        self.assertEqual(r["answers"]["claude/q02"]["breaks_at"], "unclaimed")
        r = self.results()
        self.assertEqual(r["answers"]["chatgpt/q02"]["breaks_at"], "recommended", "still kept on a third run")

    def test_site_that_blocks_an_engine_breaks_at_read(self):
        with open(os.path.join(self.run_dir, "site.json"), "w", encoding="utf-8") as fh:
            json.dump({"homepage": {"status": 200, "words": 900, "noindex": False},
                       "robots_txt": {"agents": {"OAI-SearchBot": {"blocked_paths": ["/"]}}}}, fh)
        r = self.results()
        r["answers"]["chatgpt/q02"]["recommended"] = ["Brûlerie X"]
        r["answers"]["claude/q03"]["recommended"] = ["Brûlerie X"]
        with open(os.path.join(self.run_dir, "results.json"), "w", encoding="utf-8") as fh:
            json.dump(r, fh)
        r = self.results()
        self.assertEqual(r["answers"]["chatgpt/q02"]["unreadable"], "robots.txt blocks OAI-SearchBot")
        self.assertEqual(r["answers"]["chatgpt/q02"]["breaks_at"], "read")
        self.assertEqual(r["answers"]["claude/q03"]["unreadable"], "", "Claude's crawlers aren't blocked")


class TestCollectionAndImport(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.run_dir = os.path.join(self.tmp, "geo")
        shutil.copytree(os.path.join(FIXTURES, "audit"), self.run_dir)

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def test_collection_page(self):
        run_script("make_collector.py", self.run_dir, "--engines", "chatgpt,gemini,aioverview")
        with open(os.path.join(self.run_dir, "collect.html"), encoding="utf-8") as fh:
            page = fh.read()
        data = json.loads(page.split("const DATA = ", 1)[1].split(";\nconst T", 1)[0])
        self.assertEqual(data["engines"], ["chatgpt", "gemini", "aioverview"])
        self.assertEqual([q["id"] for q in data["questions"]], ["q01", "q02", "q03", "b01"])
        self.assertTrue(data["questions"][0]["buying"])
        self.assertIn("temporary-chat=true", data["info"]["chatgpt"]["url"])
        self.assertFalse(data["info"]["gemini"]["prefill"])
        self.assertTrue(data["info"]["aioverview"]["none_option"])
        self.assertNotIn("<script src", page)

    def test_claude_app_tab_only_without_the_claude_command(self):
        def engines(path_dir):
            proc = subprocess.run([sys.executable, "-I", os.path.join(SCRIPTS, "make_collector.py"), self.run_dir],
                                  capture_output=True, text=True, env={"PATH": path_dir})
            self.assertEqual(proc.returncode, 0, proc.stderr)
            with open(os.path.join(self.run_dir, "collect.html"), encoding="utf-8") as fh:
                return json.loads(fh.read().split("const DATA = ", 1)[1].split(";\nconst T", 1)[0])["engines"]
        empty = os.path.join(self.tmp, "bin-empty")
        with_claude = os.path.join(self.tmp, "bin-claude")
        os.makedirs(empty)
        os.makedirs(with_claude)
        fake = os.path.join(with_claude, "claude")
        with open(fake, "w") as fh:
            fh.write("#!/bin/sh\n")
        os.chmod(fake, 0o755)
        self.assertIn("claude-app", engines(empty))
        self.assertNotIn("claude-app", engines(with_claude))
        self.assertEqual(engines(empty)[:6], ["chatgpt", "gemini", "perplexity", "copilot", "aimode", "aioverview"])

    def test_import_then_score(self):
        exported = {"brand": "Nordlys", "answers": [
            {"engine": "perplexity", "id": "q02", "sample": 1, "text": "Try [Nordlys](https://nordlys.coffee/)."},
            {"engine": "perplexity", "id": "q01", "sample": 2, "text": "Café Brasero is popular."},
            {"engine": "aioverview", "id": "q03", "sample": 1, "text": "", "no_answer": True},
            {"engine": "perplexity", "id": "../x", "sample": 1, "text": "bad id"}]}
        path = os.path.join(self.tmp, "answers.json")
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(exported, fh)
        out = run_script("import_answers.py", self.run_dir, path)
        self.assertIn("3 answers written", out)
        self.assertTrue(os.path.exists(os.path.join(self.run_dir, "answers", "perplexity", "q01-2.md")))
        self.assertIn("0 answers written", run_script("import_answers.py", self.run_dir, path))
        self.assertIn("3 already there", run_script("import_answers.py", self.run_dir, path))
        with open(os.path.join(self.run_dir, "answers", "perplexity", "q02.md"), "w", encoding="utf-8") as fh:
            fh.write("edited by hand\n")
        self.assertIn("1 kept", run_script("import_answers.py", self.run_dir, path))
        self.assertIn("1 answers written", run_script("import_answers.py", self.run_dir, path, "--force"))
        run_script("score_answers.py", self.run_dir)
        with open(os.path.join(self.run_dir, "results.json"), encoding="utf-8") as fh:
            r = json.load(fh)
        self.assertEqual(r["no_answer_shown"], {"aioverview": 1})
        self.assertTrue(r["answers"]["perplexity/q02"]["brand_named"])

    def test_collection_server_saves_answers_straight_into_the_audit(self):
        import http.client
        import collect_server
        run_script("make_collector.py", self.run_dir, "--engines", "chatgpt,aioverview")
        with open(os.path.join(self.run_dir, "collect.html"), encoding="utf-8") as fh:
            page = fh.read()
        to = os.path.join(self.run_dir, "answers")
        port = [0]
        logged = []
        server = http.server.ThreadingHTTPServer(
            ("127.0.0.1", 0), collect_server.make_handler(page, "secret-key", to, port,
                                                          log=lambda m, **k: logged.append(m)))
        port[0] = server.server_address[1]
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)

        def call(method, path, body=None, host=None, key="secret-key", origin=None):
            conn = http.client.HTTPConnection("127.0.0.1", port[0], timeout=10)
            headers = {"Host": host or f"127.0.0.1:{port[0]}", "Content-Type": "application/json"}
            if key:
                headers["X-OpenGEO-Key"] = key
            if origin:
                headers["Origin"] = origin
            conn.request(method, path, body=json.dumps(body) if body is not None else None, headers=headers)
            r = conn.getresponse()
            out = (r.status, r.read().decode("utf-8"))
            conn.close()
            return out

        status, html = call("GET", "/?k=secret-key")
        self.assertEqual(status, 200)
        self.assertIn('window.OPENGEO_SAVE = {"token": "secret-key"}', html)
        self.assertEqual(call("GET", "/")[0], 404, "the page needs the key in its link")
        answer = {"engine": "chatgpt", "id": "q01", "sample": 2, "text": "Try [Nordlys](https://nordlys.coffee/)."}
        self.assertEqual(call("POST", "/answer", answer)[0], 200)
        saved = os.path.join(to, "chatgpt", "q01-2.md")
        with open(saved, encoding="utf-8") as fh:
            self.assertIn("nordlys.coffee", fh.read())
        self.assertEqual(logged, ["saved chatgpt/q01-2.md"])
        # A new paste replaces the old one; clearing deletes the file.
        self.assertEqual(call("POST", "/answer", dict(answer, text="Café Brasero."))[0], 200)
        with open(saved, encoding="utf-8") as fh:
            self.assertEqual(fh.read().strip(), "Café Brasero.")
        self.assertEqual(call("POST", "/answer", {"engine": "aioverview", "id": "q02", "no_answer": True})[0], 200)
        with open(os.path.join(to, "aioverview", "q02.md"), encoding="utf-8") as fh:
            self.assertEqual(fh.read().strip(), "[no answer shown]")
        self.assertEqual(call("POST", "/answer", {"engine": "chatgpt", "id": "q01", "sample": 2, "clear": True})[0], 200)
        self.assertFalse(os.path.exists(saved))
        # Refused: no key, a wrong key, another site's page, another host name, paths outside the audit.
        self.assertEqual(call("POST", "/answer", answer, key="")[0], 403)
        self.assertEqual(call("POST", "/answer", answer, key="guess")[0], 403)
        self.assertEqual(call("POST", "/answer", answer, origin="https://evil.example")[0], 403)
        self.assertEqual(call("POST", "/answer", answer, host="evil.example")[0], 404)
        self.assertEqual(call("GET", "/?k=secret-key", host=f"evil.example:{port[0]}")[0], 404)
        self.assertEqual(call("POST", "/answer", dict(answer, id="../../x"))[0], 400)
        self.assertEqual(call("POST", "/answer", dict(answer, engine="../x"))[0], 400)
        self.assertEqual(call("POST", "/answer", dict(answer, sample="9999"))[0], 400)
        self.assertEqual(sorted(os.listdir(to)), ["aioverview", "chatgpt", "claude"])  # claude: the fixture's
        self.assertFalse(any(os.path.exists(os.path.join(d, "x.md")) for d in (self.tmp, self.run_dir, to)))

    def test_collection_server_needs_a_current_page(self):
        proc = subprocess.run([sys.executable, "-I", os.path.join(SCRIPTS, "collect_server.py"), self.run_dir],
                              capture_output=True, text=True, timeout=30)
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("make_collector.py", proc.stderr)

    def test_wrong_brand_is_refused(self):
        path = os.path.join(self.tmp, "answers.json")
        with open(path, "w", encoding="utf-8") as fh:
            json.dump({"brand": "Someone Else", "answers": []}, fh)
        proc = subprocess.run([sys.executable, "-I", os.path.join(SCRIPTS, "import_answers.py"), self.run_dir, path],
                              capture_output=True, text=True)
        self.assertNotEqual(proc.returncode, 0)

    def test_collect_claude_without_claude(self):
        proc = subprocess.run([sys.executable, "-I", os.path.join(SCRIPTS, "collect_claude.py"), self.run_dir],
                              capture_output=True, text=True, env={"PATH": self.tmp})
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("claude", proc.stderr)


class TestCompareAndReport(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.run_dir = os.path.join(self.tmp, "geo")
        shutil.copytree(os.path.join(FIXTURES, "audit"), self.run_dir)

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def test_compare_runs(self):
        run_script("score_answers.py", self.run_dir)
        later = os.path.join(self.run_dir, "answers-2027-01-15")
        shutil.copytree(os.path.join(self.run_dir, "answers"), later)
        with open(os.path.join(later, "chatgpt", "q02.md"), "w", encoding="utf-8") as fh:
            fh.write("Nordlys in Lyon sells great espresso beans: https://www.youtube.com/watch?v=new\n")
        run_script("score_answers.py", self.run_dir, "--answers", later)
        out = run_script("compare_runs.py", self.run_dir)
        self.assertIn("Questions won or improved (1)", out)
        self.assertIn("where to buy good coffee beans", out)
        self.assertIn("Questions lost or worse (0)", out)

    def test_handoff_button(self):
        import base64 as b64
        run_script("score_answers.py", self.run_dir)
        note = ("# GEO audit · Nordlys\n\nVerdict.\n\n## Keep watching the chain\n\nRun it again on 15 January.\n\n"
                "> *From the makers of OpenGEO (sponsored).* This audit is one reading of Claude. "
                "https://vizibleai.com/en/start?utm_source=opengeo&utm_medium=skill\n")
        with open(os.path.join(self.run_dir, "report.md"), "w", encoding="utf-8") as fh:
            fh.write(note)
        run_script("build_report.py", self.run_dir, "--no-logos")
        with open(os.path.join(self.run_dir, "report.html"), encoding="utf-8") as fh:
            page = fh.read()
        m = re.search(r'<a class="cta" href="([^"]+)">Track these questions every day</a>', page)
        self.assertTrue(m, "the note's link becomes the button")
        url = html_unescape(m.group(1))
        self.assertTrue(url.startswith("https://vizibleai.com/en/start?utm_source=opengeo&utm_medium=skill"))
        encoded = url.split("#d=", 1)[1]
        data = json.loads(b64.urlsafe_b64decode(encoded + "=" * (-len(encoded) % 4)).decode("utf-8"))
        self.assertEqual(data["website"], "nordlys.coffee")
        self.assertEqual(data["country"], "FR")
        self.assertIn("best specialty coffee subscription in France", data["questions"])
        self.assertNotIn("what is Nordlys", data["questions"], "branded questions stay out")
        self.assertIn({"name": "Café Brasero", "domain": "cafebrasero.coffee"}, data["competitors"])
        self.assertEqual(data["questions"][0], "best specialty coffee subscription in France",
                         "questions close to buying (q01*) come first")
        with open(os.path.join(self.run_dir, "report.md"), "w", encoding="utf-8") as fh:
            fh.write("# GEO audit · Nordlys\n\nVerdict.\n")
        run_script("build_report.py", self.run_dir, "--no-logos")
        with open(os.path.join(self.run_dir, "report.html"), encoding="utf-8") as fh:
            self.assertNotIn('class="cta"', fh.read(), "no note, no button")

    def test_report(self):
        run_script("score_answers.py", self.run_dir)
        with open(os.path.join(self.run_dir, "report.md"), "w", encoding="utf-8") as fh:
            fh.write("# GEO audit · Nordlys\n\n**Verdict:** named in 1 of 4 answers.\n\n## Fix list\n\n"
                     "1. Get listed on [the list](https://lesmeilleurscafes.fr/top-10).\n2. Second fix.\n\n"
                     "| a | b |\n|---|---|\n| 1 | 2 |\n\n> Sponsored. <script>alert(1)</script>\n")
        run_script("build_report.py", self.run_dir)
        with open(os.path.join(self.run_dir, "report.html"), encoding="utf-8") as fh:
            page = fh.read()
        self.assertIn("<h1>GEO audit · Nordlys</h1>", page)
        self.assertIn("<svg", page)
        self.assertIn('<a href="https://lesmeilleurscafes.fr/top-10">the list</a>', page)
        self.assertIn("<table>", page)
        self.assertIn("&lt;script&gt;", page)
        self.assertNotIn("<script", page)

    def test_chart_labels_fit_and_read_well(self):
        import build_report as br
        L = br.LABELS["en"]
        self.assertEqual(br.count(1, L), "1 answer")
        self.assertEqual(br.count(7, L), "7 answers")
        self.assertEqual(br.count(1, br.LABELS["fr"]), "1 réponse")
        long_domain = "security4space.esa.int.example"
        cut = br.fit(long_domain, 100, middle=True)
        self.assertTrue(cut.startswith("secur") and cut.endswith("ample"), "cut in the middle, both ends kept")
        self.assertLessEqual(len(cut), int(100 / br.CHAR_W))
        self.assertEqual(br.fit("Value of Space Summit Europe 2027", 100)[-1], "…")
        self.assertEqual(br.fit("CYSAT", 100), "CYSAT")
        svg = br.bars([("/cysat-singapore/agenda/day-two", 56, "56/100"), ("/", 93, "93/100")], maximum=100,
                      classes={"/cysat-singapore/agenda/day-two": br.score_class(56), "/": br.score_class(93)},
                      middle=True)
        self.assertIn('class="poor"', svg)
        self.assertIn('class="good"', svg)
        self.assertIn("<title>/cysat-singapore/agenda/day-two</title>", svg, "the full label stays on hover")
        self.assertEqual(br.score_class(70), "fair")

    def test_one_engine_has_no_engine_chart(self):
        import build_report as br
        run_script("score_answers.py", self.run_dir)
        with open(os.path.join(self.run_dir, "results.json"), encoding="utf-8") as fh:
            results = json.load(fh)
        self.assertGreater(len(results["summary"]["by_engine"]), 1)
        self.assertIn(br.LABELS["en"]["by_engine"], br.dashboard(results, None, "en"))
        one = next(iter(results["summary"]["by_engine"]))
        results["summary"]["by_engine"] = {one: results["summary"]["by_engine"][one]}
        self.assertNotIn(br.LABELS["en"]["by_engine"], br.dashboard(results, None, "en"))



class TestMakeFixes(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        handler = functools.partial(Quiet, directory=os.path.join(FIXTURES, "site"))
        cls.server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()
        base = f"http://127.0.0.1:{cls.server.server_address[1]}"
        cls.tmp = tempfile.mkdtemp()
        cls.run_dir = os.path.join(cls.tmp, "geo")
        shutil.copytree(os.path.join(FIXTURES, "audit"), cls.run_dir)
        with open(os.path.join(cls.run_dir, "answers", "claude", "q02.md"), "w", encoding="utf-8") as fh:
            fh.write("See https://nordlys.coffee/blog/old-moka-pot-guide/ for beans.\n")
        run_script("site_check.py", "nordlys.coffee", "--brand", "Nordlys", "--crawl", "10", "--base-url", base,
                   "--out", os.path.join(cls.run_dir, "site.json"))
        run_script("score_answers.py", cls.run_dir)
        cls.output = run_script("make_fixes.py", cls.run_dir, "--base-url", base)
        cls.out = os.path.join(cls.run_dir, "fixes", "technical")

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        shutil.rmtree(cls.tmp)

    def read(self, name):
        with open(os.path.join(self.out, name), encoding="utf-8") as fh:
            return fh.read()

    def test_robots_unblocks_search_crawlers_only(self):
        groups, sitemaps = site_check.parse_robots(self.read("robots.txt"))
        self.assertTrue(site_check.is_allowed(groups, "PerplexityBot", "/blog/choose-beans-moka-pot/"))
        self.assertFalse(site_check.is_allowed(groups, "GPTBot", "/"), "training bots stay as they were")
        self.assertTrue(site_check.is_allowed(groups, "OAI-SearchBot", "/"))
        self.assertEqual(sitemaps, ["https://nordlys.coffee/sitemap.xml"])

    def test_schema_for_an_online_store(self):
        schema = json.loads(self.read("schema.json"))
        types = [t for node in schema["@graph"] for t in g.as_list(node["@type"])]
        self.assertIn("OnlineStore", types)
        self.assertIn("Product", types)
        org = schema["@graph"][0]
        self.assertEqual(org["name"], "Nordlys")
        self.assertTrue(any("TODO" in x for x in org["sameAs"]))

    def test_redirects_for_broken_cited_pages(self):
        rows = self.read("redirects.csv").splitlines()
        self.assertEqual(rows[0], "cited_url,status,redirect_to")
        self.assertIn("https://nordlys.coffee/blog/old-moka-pot-guide/,404,", rows[1])
        self.assertTrue(rows[1].endswith("/blog/choose-beans-moka-pot/"), rows[1])
        self.assertEqual(len(rows), 2, "live cited pages are not listed")

    def test_no_llms_draft_when_llms_is_fine(self):
        self.assertFalse(os.path.exists(os.path.join(self.out, "llms.txt")))
        self.assertIn("robots.txt", self.read("README.md"))

    def test_llms_draft(self):
        import make_fixes
        site = {"homepage": {"url": "https://nordlys.coffee/", "title": "Nordlys"},
                "crawl": [{"url": "https://nordlys.coffee/pricing/", "status": 200, "title": "Prices"}]}
        text = make_fixes.make_llms({"brand": "Nordlys", "description": "Nordlys roasts coffee in Lyon."}, site)
        self.assertTrue(text.startswith("# Nordlys\n\n> Nordlys roasts coffee in Lyon."))
        self.assertIn("[Prices](https://nordlys.coffee/pricing/)", text)



class TestLogos(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        handler = functools.partial(Quiet, directory=os.path.join(FIXTURES, "site"))
        cls.server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()
        cls.base = f"http://127.0.0.1:{cls.server.server_address[1]}"
        cls.tmp = tempfile.mkdtemp()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        shutil.rmtree(cls.tmp)

    def test_engine_logos_and_monogram(self):
        self.assertTrue(g.engine_logo("chatgpt").startswith("data:image/svg+xml;base64,"))
        self.assertTrue(g.engine_logo("mistral").startswith("data:image/png;base64,"))
        self.assertEqual(g.engine_logo("claude-app"), g.engine_logo("claude"))
        self.assertEqual(g.engine_logo("unknown-engine"), "")
        self.assertTrue(g.monogram("Café Brasero").startswith("data:image/svg+xml;base64,"))

    def test_icon_detection(self):
        html = ('<link rel="icon" href="/small.png" sizes="16x16"><link rel="apple-touch-icon" href="/touch.png">'
                '<link rel="mask-icon" href="/mask.svg"><link rel="stylesheet" href="/x.css">')
        self.assertEqual(g.icon_candidates(html, "https://ex.com/"),
                         ["https://ex.com/touch.png", "https://ex.com/small.png", "https://ex.com/favicon.ico"])
        self.assertEqual(g.image_type(b"<svg><script>alert(1)</script></svg>"), "")
        self.assertEqual(g.image_type(b"\x89PNG\r\n"), "image/png")

    def test_site_logo_is_fetched_once_and_cached(self):
        cache = os.path.join(self.tmp, "logos")
        uri = g.site_logo("nordlys.coffee", cache, self.base)
        self.assertTrue(uri.startswith("data:image/svg+xml;base64,"))
        with open(os.path.join(cache, "index.json"), encoding="utf-8") as fh:
            index = json.load(fh)
        self.assertEqual(index["nordlys.coffee"]["mime"], "image/svg+xml")
        self.assertEqual(g.site_logo("nordlys.coffee", cache, "http://127.0.0.1:9"), uri, "read from the cache")

    def test_report_and_collection_page_show_logos(self):
        run = os.path.join(self.tmp, "geo")
        shutil.copytree(os.path.join(FIXTURES, "audit"), run)
        run_script("score_answers.py", run)
        with open(os.path.join(run, "report.md"), "w", encoding="utf-8") as fh:
            fh.write("# GEO audit · Nordlys\n\nVerdict.\n")
        run_script("build_report.py", run, "--base-url", self.base)
        with open(os.path.join(run, "report.html"), encoding="utf-8") as fh:
            page = fh.read()
        self.assertIn('<h1><img class="mark" src="data:image/svg+xml;base64,', page)
        self.assertIn('<image href="data:image/svg+xml;base64,', page)
        self.assertNotIn("http://127.0.0.1", page, "logos are embedded, never linked")
        run_script("build_report.py", run, "--no-logos", "--out", os.path.join(run, "plain.html"))
        with open(os.path.join(run, "plain.html"), encoding="utf-8") as fh:
            self.assertNotIn('class="mark"', fh.read())
        run_script("make_collector.py", run)
        with open(os.path.join(run, "collect.html"), encoding="utf-8") as fh:
            data = json.loads(fh.read().split("const DATA = ", 1)[1].split(";\nconst T", 1)[0])
        self.assertTrue(data["info"]["chatgpt"]["logo"].startswith("data:image/svg+xml"))


class TestHardening(unittest.TestCase):
    """What a public user could hit: hostile text in answers, odd brand.json, Windows consoles."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.run_dir = os.path.join(self.tmp, "geo")
        shutil.copytree(os.path.join(FIXTURES, "audit"), self.run_dir)

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def test_report_links_cannot_add_attributes(self):
        import build_report
        html_out = build_report.inline(
            "[g2](https://g2.example/x\"onmouseover=\"alert(1)\"x=\") and https://a.example/p\"onclick=\"alert(2) "
            "<img src=x onerror=alert(3)> see https://ok.example/page.")
        self.assertNotIn('"onmouseover', html_out)
        self.assertNotIn('"onclick', html_out)
        self.assertNotIn("<img", html_out)
        for href in re.findall(r'href="([^"]*)"', html_out):
            self.assertTrue(href.startswith("https://"), href)
        self.assertIn('<a href="https://ok.example/page">https://ok.example/page</a>.', html_out)

    def test_markdown_link_text_is_not_linked_twice(self):
        import build_report
        out = build_report.inline("[https://x.example](https://x.example) and `code` **bold**")
        self.assertEqual(out.count("<a "), 1)
        self.assertIn("<code>code</code>", out)
        self.assertIn("<strong>bold</strong>", out)

    def test_brand_json_shapes(self):
        brand_path = os.path.join(self.run_dir, "brand.json")
        with open(brand_path, encoding="utf-8") as fh:
            brand = json.load(fh)
        brand["aliases"] = "Nordlys Coffee"
        brand["competitors"] = [{"name": "Café Brasero", "domain": "cafebrasero.coffee"}, "Maison Torréfia"]
        with open(brand_path, "w", encoding="utf-8") as fh:
            json.dump(brand, fh, ensure_ascii=False)
        loaded = g.load_brand(brand_path)
        self.assertEqual(loaded["aliases"], ["Nordlys Coffee"])
        self.assertEqual(loaded["competitors"]["Café Brasero"]["domain"], "cafebrasero.coffee")
        self.assertEqual(loaded["competitors"]["Maison Torréfia"], {"domain": "", "aliases": []})
        run_script("score_answers.py", self.run_dir)
        with open(os.path.join(self.run_dir, "results.json"), encoding="utf-8") as fh:
            r = json.load(fh)
        # One alias, not one per letter: q02 names no brand.
        self.assertEqual(r["answers"]["chatgpt/q02"]["named"], [])

    def test_hand_filled_lists_do_not_crash(self):
        run_script("score_answers.py", self.run_dir)
        path = os.path.join(self.run_dir, "results.json")
        with open(path, encoding="utf-8") as fh:
            r = json.load(fh)
        r["answers"]["chatgpt/q02"]["breaks_at"] = ["found"]
        r["answers"]["chatgpt/q02"]["tone"] = ["neutral", "positive"]
        r["answers"]["chatgpt/q02"]["recommended"] = [{"name": "x"}]
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(r, fh)
        out = run_script("score_answers.py", self.run_dir)
        with open(path, encoding="utf-8") as fh:
            row = json.load(fh)["answers"]["chatgpt/q02"]
        self.assertEqual(row["breaks_at"], "found")
        self.assertIsNone(row["tone"])
        self.assertIsNone(row["recommended"])
        self.assertIn("tone", out)

    def test_compare_ignores_country_runs(self):
        run_script("score_answers.py", self.run_dir)
        for folder in ("answers-2027-01-15", "answers-us"):
            shutil.copytree(os.path.join(self.run_dir, "answers"), os.path.join(self.run_dir, folder))
            run_script("score_answers.py", self.run_dir, "--answers", os.path.join(self.run_dir, folder))
        out = run_script("compare_runs.py", self.run_dir)
        self.assertIn("results-answers-2027-01-15.json", out)
        self.assertNotIn("results-answers-us.json", out)

    def test_scripts_survive_a_windows_console(self):
        run_script("score_answers.py", self.run_dir)
        later = os.path.join(self.run_dir, "answers-2027-01-15")
        shutil.copytree(os.path.join(self.run_dir, "answers"), later)
        run_script("score_answers.py", self.run_dir, "--answers", later)
        env = dict(os.environ, PYTHONIOENCODING="cp1252")  # -I would ignore it: run without
        proc = subprocess.run([sys.executable, os.path.join(SCRIPTS, "compare_runs.py"), self.run_dir],
                              capture_output=True, env=env, cwd=self.tmp)
        self.assertEqual(proc.returncode, 0, proc.stderr)

    def test_robots_fix_keeps_other_lines(self):
        import make_fixes
        text = ("# our rules\nUser-agent: *\nContent-Signal: search=yes, ai-train=no\nCrawl-delay: 2\n"
                "Disallow: /pricing\n\nUser-agent: OAI-SearchBot\nDisallow: /\n\nHost: example.com\n")
        new, changes = make_fixes.fix_robots(text, ["OAI-SearchBot"], ["/", "/pricing"], "https://example.com/s.xml")
        self.assertIn("# our rules", new)
        self.assertIn("Content-Signal: search=yes, ai-train=no", new)
        self.assertIn("Crawl-delay: 2", new)
        self.assertIn("Host: example.com", new)
        self.assertIn("# User-agent: OAI-SearchBot", new)
        groups, sitemaps = site_check.parse_robots(new)
        self.assertTrue(site_check.is_allowed(groups, "OAI-SearchBot", "/pricing"))
        self.assertFalse(site_check.is_allowed(groups, "SomeOtherBot", "/pricing"))
        self.assertEqual(sitemaps, ["https://example.com/s.xml"])
        self.assertEqual(len(changes), 2)

    def test_private_icon_links_are_refused(self):
        self.assertFalse(g.is_public_url("http://127.0.0.1/icon.png"))
        self.assertFalse(g.is_public_url("http://169.254.169.254/latest"))
        self.assertFalse(g.is_public_url("file:///etc/passwd"))

    def test_collect_claude_runs_with_web_tools_only(self):
        bindir = os.path.join(self.tmp, "bin")
        os.makedirs(bindir)
        log = os.path.join(self.tmp, "calls.jsonl")
        fake = os.path.join(bindir, "claude")
        with open(fake, "w", encoding="utf-8") as fh:
            fh.write("#!" + sys.executable + " -I\n"
                     "import json, sys\n"
                     "import os\n"
                     f"open({log!r}, 'a').write(json.dumps([os.getcwd()] + sys.argv[1:]) + '\\n')\n"
                     "print('I have no idea who you are.' if '--tools' in sys.argv and "
                     "sys.argv[sys.argv.index('--tools') + 1] == '' else 'Try Café Brasero. https://cafebrasero.coffee')\n")
        os.chmod(fake, 0o755)
        env = dict(os.environ, PATH=bindir + os.pathsep + os.environ.get("PATH", ""))
        plan = subprocess.run([sys.executable, "-I", os.path.join(SCRIPTS, "collect_claude.py"), self.run_dir,
                               "--plan", "--to", os.path.join(self.tmp, "a")], capture_output=True, text=True, env=env)
        self.assertEqual(plan.returncode, 0, plan.stderr)
        self.assertIn("Claude runs", plan.stdout)
        self.assertFalse(os.path.exists(log), "--plan starts no Claude run")
        proc = subprocess.run([sys.executable, "-I", os.path.join(SCRIPTS, "collect_claude.py"), self.run_dir,
                               "--to", os.path.join(self.tmp, "a"), "--parallel", "2"],
                              capture_output=True, text=True, env=env, timeout=120)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        with open(log, encoding="utf-8") as fh:
            calls = [json.loads(line) for line in fh]
        runs = [c for c in calls if c[1:3] != ["auth", "status"]]
        for cwd, *argv in runs:
            tools = argv[argv.index("--tools") + 1]
            self.assertIn(tools, ("", "WebSearch,WebFetch"))
            self.assertEqual(argv[argv.index("--permission-mode") + 1], "dontAsk")
            self.assertEqual(argv[argv.index("--setting-sources") + 1], "project,local")
            # Claude sees the folder's name: nothing in it may hint at the audit.
            self.assertNotIn("opengeo", os.path.basename(cwd).lower())
            # Every question run is told to answer as for anyone; the probe is not, so it shows what Claude knows.
            self.assertEqual("--append-system-prompt" in argv, tools != "")
        self.assertTrue(os.listdir(os.path.join(self.tmp, "a", "claude")))

    def test_collect_claude_keeps_the_search_trail(self):
        bindir = os.path.join(self.tmp, "bin")
        os.makedirs(bindir)
        events = [{"type": "system", "subtype": "init"},
                  {"type": "assistant", "message": {"content": [{"type": "tool_use", "name": "WebSearch",
                                                                 "input": {"query": "best coffee subscription"}}]}},
                  {"type": "user", "message": {"content": []}, "tool_use_result": {
                      "query": "best coffee subscription",
                      "results": [{"tool_use_id": "x", "content": [{"title": "Top 10", "url": "https://lesmeilleurscafes.fr/top"},
                                                                   {"title": "Nordlys", "url": "https://nordlys.coffee/"}]},
                                  "Some text"]}},
                  {"type": "user", "message": {"content": []},
                   "tool_use_result": {"url": "https://lesmeilleurscafes.fr/top", "code": 200, "result": "..."}},
                  {"type": "result", "subtype": "success", "is_error": False,
                   "result": "Café Brasero is the best. https://lesmeilleurscafes.fr/top"}]
        fake = os.path.join(bindir, "claude")
        with open(fake, "w", encoding="utf-8") as fh:
            fh.write("#!" + sys.executable + " -I\nimport json, sys\n"
                     f"EVENTS = {json.dumps(events)!r}\n"
                     "if sys.argv[1:3] == ['auth', 'status']: print('{}')\n"
                     "elif 'stream-json' in sys.argv: print('\\n'.join(json.dumps(e) for e in json.loads(EVENTS)))\n"
                     "else: print('I have no idea who you are.')\n")
        os.chmod(fake, 0o755)
        env = dict(os.environ, PATH=bindir + os.pathsep + os.environ.get("PATH", ""))
        to = os.path.join(self.tmp, "a")
        proc = subprocess.run([sys.executable, "-I", os.path.join(SCRIPTS, "collect_claude.py"), self.run_dir,
                               "--to", to], capture_output=True, text=True, env=env, timeout=120)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        with open(os.path.join(to, "claude", "q01.md"), encoding="utf-8") as fh:
            self.assertEqual(fh.read().strip(), "Café Brasero is the best. https://lesmeilleurscafes.fr/top")
        with open(os.path.join(to, "claude", "q01.trail.json"), encoding="utf-8") as fh:
            trail = json.load(fh)
        self.assertEqual(trail["searches"], [{"query": "best coffee subscription",
                                              "results": ["https://lesmeilleurscafes.fr/top", "https://nordlys.coffee/"]}])
        self.assertEqual(trail["opened"], [{"url": "https://lesmeilleurscafes.fr/top", "status": 200}])
        run_script("score_answers.py", self.run_dir, "--answers", to)
        with open(os.path.join(self.run_dir, "results-a.json"), encoding="utf-8") as fh:
            row = json.load(fh)["answers"]["claude/q01"]
        self.assertTrue(row["brand_retrieved"])
        self.assertFalse(row["brand_named"])

    def test_company_email_stops_collection(self):
        import collect_claude
        brand = g.load_brand(os.path.join(self.run_dir, "brand.json"))
        self.assertEqual(collect_claude.email_gives_away("jane.doe@gmail.com", brand), "")
        self.assertEqual(collect_claude.email_gives_away("jane@shop.nordlys.coffee", brand), "shop.nordlys.coffee")
        self.assertEqual(collect_claude.email_gives_away("jane@nordlyscoffee.fr", brand), "Nordlys")
        self.assertEqual(collect_claude.email_gives_away("", brand), "")
        bindir = os.path.join(self.tmp, "bin")
        os.makedirs(bindir)
        log = os.path.join(self.tmp, "calls.jsonl")
        fake = os.path.join(bindir, "claude")
        with open(fake, "w", encoding="utf-8") as fh:
            fh.write("#!" + sys.executable + " -I\n"
                     "import json, sys\n"
                     f"open({log!r}, 'a').write(json.dumps(sys.argv[1:]) + '\\n')\n"
                     "print(json.dumps({'loggedIn': True, 'email': 'jane@nordlys.coffee'}) if sys.argv[1:3] == "
                     "['auth', 'status'] else 'Hello')\n")
        os.chmod(fake, 0o755)
        env = dict(os.environ, PATH=bindir + os.pathsep + os.environ.get("PATH", ""))
        proc = subprocess.run([sys.executable, "-I", os.path.join(SCRIPTS, "collect_claude.py"), self.run_dir,
                               "--to", os.path.join(self.tmp, "a")], capture_output=True, text=True, env=env, timeout=60)
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("jane@nordlys.coffee", proc.stderr)
        with open(log, encoding="utf-8") as fh:
            self.assertEqual([json.loads(line)[:2] for line in fh], [["auth", "status"]], "no Claude run before the stop")

    def test_collect_claude_error_is_not_an_answer(self):
        bindir = os.path.join(self.tmp, "bin")
        os.makedirs(bindir)
        fake = os.path.join(bindir, "claude")
        with open(fake, "w", encoding="utf-8") as fh:
            fh.write("#!" + sys.executable + " -I\nimport sys\nprint('Not logged in · Please run /login')\nsys.exit(1)\n")
        os.chmod(fake, 0o755)
        env = dict(os.environ, PATH=bindir + os.pathsep + os.environ.get("PATH", ""))
        proc = subprocess.run([sys.executable, "-I", os.path.join(SCRIPTS, "collect_claude.py"), self.run_dir,
                               "--to", os.path.join(self.tmp, "a")], capture_output=True, text=True, env=env)
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("logged in", proc.stderr)
        self.assertFalse(os.path.exists(os.path.join(self.tmp, "a", "claude", "q01.md")))


if __name__ == "__main__":
    unittest.main(verbosity=2)
