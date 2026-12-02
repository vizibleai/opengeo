#!/usr/bin/env python3
"""Build geo/collect.html: the page that makes collecting AI answers by hand fast.

Usage:
  python3 -I make_collector.py geo [--engines chatgpt,gemini,perplexity,copilot,aimode,aioverview]
                                   [--samples 3] [--out geo/collect.html]

The user opens the page in their browser. For each question and engine, one click copies
the question and opens the engine (with the question already typed where the engine
allows it); one paste saves the answer, keeping the links of the sources. Work is kept in
the browser if the tab closes. Served by collect_server.py, each answer is also saved
straight into geo/answers/ as it's pasted. Opened as a file, one click downloads
answers.json at the end, which import_answers.py files into geo/answers/. Nothing is sent
anywhere else.

Claude isn't on the page by default: collect_claude.py asks it automatically. When the
`claude` command isn't installed, the page adds a Claude (claude.ai) tab instead.
"""
import argparse
import datetime
import hashlib
import json
import os
import pathlib
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import geolib as g  # noqa: E402
from score_answers import load_questions  # noqa: E402

# url: where one click goes; {q} is the URL-encoded question. prefill: the question is already
# typed there. private: how to keep the user's history and memory out of the answer.
ENGINES = {
    "chatgpt": {"name": "ChatGPT", "url": "https://chatgpt.com/?temporary-chat=true&hints=search&q={q}",
                "prefill": True,
                "private": {"en": "Opens in a temporary chat with web search, so your history and memory stay out.",
                            "fr": "S'ouvre en chat temporaire avec recherche web : votre historique et votre mémoire n'influencent pas la réponse."}},
    "gemini": {"name": "Gemini", "url": "https://gemini.google.com/app", "prefill": False,
               "private": {"en": "Turn on Temporary chat (or use a private window), then paste the question with Ctrl+V / Cmd+V.",
                           "fr": "Activez le Chat temporaire (ou une fenêtre privée), puis collez la question avec Ctrl+V / Cmd+V."}},
    "perplexity": {"name": "Perplexity", "url": "https://www.perplexity.ai/search?q={q}", "prefill": True,
                   "private": {"en": "Use Incognito mode in Perplexity's menu, or a private window.",
                               "fr": "Utilisez le mode Incognito de Perplexity, ou une fenêtre privée."}},
    "copilot": {"name": "Copilot", "url": "https://copilot.microsoft.com/", "prefill": False,
                "private": {"en": "Use a private window, then paste the question with Ctrl+V / Cmd+V.",
                            "fr": "Utilisez une fenêtre privée, puis collez la question avec Ctrl+V / Cmd+V."}},
    "aimode": {"name": "Google AI Mode", "url": "https://www.google.com/search?udm=50&q={q}", "prefill": True,
               "private": {"en": "Use a private window so your search history stays out.",
                           "fr": "Utilisez une fenêtre privée pour que votre historique de recherche n'influence pas la réponse."}},
    "aioverview": {"name": "AI Overviews", "url": "https://www.google.com/search?q={q}", "prefill": True,
                   "none_option": True,
                   "private": {"en": "Use a private window. Copy only the AI Overview at the top; if Google shows none, tick 'No answer shown'.",
                               "fr": "Utilisez une fenêtre privée. Copiez seulement l'aperçu IA en haut de page ; si Google n'en affiche pas, cochez « Pas de réponse affichée »."}},
    "claude-app": {"name": "Claude (app)", "url": "https://claude.ai/new?q={q}", "prefill": True,
                   "private": {"en": "Use Incognito chat in Claude, so your memory stays out.",
                               "fr": "Utilisez le chat incognito de Claude, pour que sa mémoire n'influence pas la réponse."}},
    "mistral": {"name": "Le Chat", "url": "https://chat.mistral.ai/chat", "prefill": False,
                "private": {"en": "Use a private window, then paste the question.",
                            "fr": "Utilisez une fenêtre privée, puis collez la question."}},
}
DEFAULT_ENGINES = ["chatgpt", "gemini", "perplexity", "copilot", "aimode", "aioverview"]

TEXT = {
    "en": {
        "title": "Collect AI answers", "intro": "For each question: click the button, wait for the full answer, "
        "copy it with the engine's copy button (or select it and copy), and paste it in the box. It saves itself.",
        "open": "Copy question and open", "typed": "the question is already typed", "paste_it": "paste the question there",
        "box": "Paste the answer here", "none": "No answer shown", "saved": "Saved", "sample": "sample",
        "done": "done", "export": "Download answers.json", "export_help": "When you're done (or want to stop for now), "
        "download the file and give it to your agent. You can come back to this page later: your answers stay in this browser.",
        "buying": "close to buying: 3 samples, each in a new chat", "clear": "Clear this answer",
        "copied": "Question copied", "links": "links kept", "all": "All engines",
        "live_ok": "Saved straight into the audit: your agent sees each answer as you paste it. Nothing to download.",
        "live_fail": "Direct saving stopped answering (the agent may have closed it). Your answers are kept in this "
        "browser: download answers.json and give it to your agent.",
        "file_mode": "When you're done, download answers.json and give it to your agent.",
    },
    "fr": {
        "title": "Collecter les réponses des IA", "intro": "Pour chaque question : cliquez sur le bouton, attendez la "
        "réponse complète, copiez-la avec le bouton copier de l'IA (ou sélectionnez-la et copiez), puis collez-la dans la case. "
        "Tout s'enregistre seul.",
        "open": "Copier la question et ouvrir", "typed": "la question est déjà tapée", "paste_it": "collez-y la question",
        "box": "Collez la réponse ici", "none": "Pas de réponse affichée", "saved": "Enregistré", "sample": "essai",
        "done": "fait", "export": "Télécharger answers.json", "export_help": "Quand vous avez fini (ou pour faire une "
        "pause), téléchargez le fichier et donnez-le à votre agent. Vous pouvez revenir sur cette page plus tard : vos réponses "
        "restent dans ce navigateur.",
        "buying": "proche de l'achat : 3 essais, chacun dans un nouveau chat", "clear": "Effacer cette réponse",
        "copied": "Question copiée", "links": "liens conservés", "all": "Toutes les IA",
        "live_ok": "Enregistré directement dans l'audit : votre agent voit chaque réponse dès que vous la collez. "
        "Rien à télécharger.",
        "live_fail": "L'enregistrement direct ne répond plus (l'agent l'a peut-être arrêté). Vos réponses restent dans ce "
        "navigateur : téléchargez answers.json et donnez-le à votre agent.",
        "file_mode": "Quand vous avez fini, téléchargez answers.json et donnez-le à votre agent.",
    },
}

PAGE = r"""<!doctype html>
<html lang="__LANG__">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>__TITLE__ · __BRAND__</title>
<style>
:root{--bg:#FFFFFF;--card:#FFFFFF;--field:#F9FAFB;--text:#111827;--muted:#6B7280;--line:rgba(17,24,39,.08);--strong:rgba(17,24,39,.14);--brand:#22C55E;--brand-text:#15803D;--ok:#15803D;--okbg:rgba(34,197,94,.10)}
@media (prefers-color-scheme:dark){:root{--bg:#0B0F14;--card:#111827;--field:#0B0F14;--text:#F3F4F6;--muted:#9CA3AF;--line:rgba(255,255,255,.08);--strong:rgba(255,255,255,.16);--brand:#22C55E;--brand-text:#4ADE80;--ok:#4ADE80;--okbg:rgba(34,197,94,.14)}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--text);font:15px/1.5 Geist,system-ui,-apple-system,"Segoe UI",sans-serif}
header{position:sticky;top:0;z-index:2;background:var(--bg);border-bottom:1px solid var(--line);padding:12px 16px}
.wrap{max-width:900px;margin:0 auto}
h1{font-size:20px;margin:0 0 4px}.muted{color:var(--muted)}
.bar{height:6px;background:var(--line);border-radius:3px;margin:8px 0;overflow:hidden}.bar i{display:block;height:100%;background:var(--brand);width:0}
nav{display:flex;flex-wrap:wrap;gap:6px;margin-top:8px}
nav button{border:1px solid var(--strong);background:var(--card);color:var(--text);border-radius:999px;padding:5px 12px;cursor:pointer;font:inherit;font-size:14px}
nav button{display:inline-flex;align-items:center;gap:7px}nav button img{width:16px;height:16px;object-fit:contain}
nav button.on{border-color:var(--brand);color:var(--brand-text);background:var(--okbg);font-weight:600}
main{padding:16px}.tip{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:10px 14px;margin-bottom:14px}
.card{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:12px 14px;margin-bottom:10px}
.card.done{border-color:var(--ok)}
.q{font-weight:600;margin-bottom:6px;word-break:break-word}.tag{font-size:12px;color:var(--muted);margin-left:6px;font-weight:400}
.row{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin-bottom:8px}
.open{background:var(--brand);color:#fff;font-weight:500;border:0;border-radius:8px;padding:7px 12px;cursor:pointer;font:inherit;font-size:14px}
textarea{width:100%;min-height:90px;border:1px solid var(--strong);border-radius:8px;padding:8px;background:var(--field);color:var(--text);font:13px/1.45 ui-monospace,Menlo,monospace;resize:vertical}
.ok{color:var(--ok);background:var(--okbg);border-radius:6px;padding:1px 8px;font-size:13px}
.small{font-size:13px}.link{background:none;border:0;color:var(--muted);text-decoration:underline;cursor:pointer;font:inherit;font-size:13px;padding:0}
#save{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin-top:6px}#save .export{padding:5px 12px;font-size:13px}
#save .warn{color:#B45309}
.export{background:var(--brand);color:#fff;border:0;border-radius:8px;padding:9px 14px;cursor:pointer;font:inherit;font-weight:600}
#toast{position:fixed;bottom:16px;left:50%;transform:translateX(-50%);background:var(--text);color:var(--bg);padding:6px 14px;border-radius:8px;opacity:0;transition:opacity .2s;pointer-events:none}
</style>
</head>
<body>
<header><div class="wrap">
  <h1>__TITLE__ · __BRAND__</h1>
  <div class="muted small" id="count"></div>
  <div id="save" class="small"><span id="saveState"></span><button class="export" id="exportTop" hidden></button></div>
  <div class="bar"><i id="progress"></i></div>
  <nav id="tabs"></nav>
</div></header>
<main class="wrap">
  <div class="tip"><span id="intro"></span><br><span class="muted small" id="private"></span></div>
  <div id="list"></div>
  <div class="tip" id="exportBox"><p id="exportHelp" class="small"></p><button class="export" id="export"></button></div>
</main>
<div id="toast"></div>
<script>
const DATA = __DATA__;
const T = DATA.text;
// Saved answers follow the audit, not the day the page was built: rebuilding it (another engine,
// a second day of collecting) keeps everything already pasted.
const KEY = "opengeo:" + DATA.brand + ":" + DATA.run + ":" + DATA.round;
let store = {};
try { store = JSON.parse(localStorage.getItem(KEY) || "{}"); } catch (e) { store = {}; }
const save = () => { try { localStorage.setItem(KEY, JSON.stringify(store)); } catch (e) {} };
let current = DATA.engines[0];
// Served by collect_server.py: every answer is also saved straight into the audit folder.
const LIVE = window.OPENGEO_SAVE || null;
let liveOk = !!LIVE;
const timers = {};
function push(t) {
  if (!LIVE) return;
  const v = store[t.key];
  const body = {engine: t.engine, id: t.q.id, sample: t.s};
  if (!v) body.clear = true; else if (v.none) body.no_answer = true; else body.text = v.text;
  fetch("/answer", {method: "POST", headers: {"Content-Type": "application/json", "X-OpenGEO-Key": LIVE.token},
                    body: JSON.stringify(body)})
    .then(r => { if (liveOk !== r.ok) { liveOk = r.ok; renderSave(); } })
    .catch(() => { if (liveOk) { liveOk = false; renderSave(); } });
}
function pushSoon(t) { clearTimeout(timers[t.key]); timers[t.key] = setTimeout(() => push(t), 800); }
function renderSave() {
  const done = tasks.filter(t => store[t.key]).length;
  const state = document.getElementById("saveState"), top = document.getElementById("exportTop");
  state.className = LIVE && !liveOk ? "warn" : "muted";
  state.textContent = LIVE ? (liveOk ? "\u2713 " + T.live_ok : T.live_fail) : T.file_mode;
  const showExport = !LIVE || !liveOk;
  top.hidden = !showExport; top.textContent = T.export + " (" + done + ")";
  document.getElementById("exportBox").hidden = !showExport;
}

const tasks = [];
for (const e of DATA.engines) for (const q of DATA.questions)
  for (let s = 1; s <= (q.buying ? DATA.samples : 1); s++) tasks.push({engine: e, q, s, key: e + "/" + q.id + (s > 1 ? "-" + s : "")});

function toast(msg) { const t = document.getElementById("toast"); t.textContent = msg; t.style.opacity = 1; setTimeout(() => t.style.opacity = 0, 1400); }

// Turn pasted HTML into text that keeps every link as [text](url).
function htmlToText(html) {
  const doc = new DOMParser().parseFromString(html, "text/html");
  const out = [];
  const walk = (node) => {
    if (node.nodeType === 3) { out.push(node.textContent.replace(/\s+/g, " ")); return; }
    if (node.nodeType !== 1) return;
    const tag = node.tagName.toLowerCase();
    if (["script", "style", "svg", "button", "noscript"].includes(tag)) return;
    if (tag === "a" && node.getAttribute("href") && /^https?:/.test(node.href)) {
      const label = node.textContent.replace(/\s+/g, " ").trim();
      out.push(label ? "[" + label + "](" + node.href + ")" : node.href + " "); return;
    }
    const block = /^(p|div|li|h[1-6]|tr|br|ul|ol|table|section|article|blockquote)$/.test(tag);
    if (block) out.push("\n");
    if (tag === "li") out.push("- ");
    if (/^h[1-6]$/.test(tag)) out.push("#".repeat(+tag[1]) + " ");
    if (tag === "td" || tag === "th") out.push(" | ");
    for (const c of node.childNodes) walk(c);
    if (block) out.push("\n");
  };
  walk(doc.body);
  return out.join("").replace(/[ \t]+\n/g, "\n").replace(/\n{3,}/g, "\n\n").trim();
}

function render() {
  const done = tasks.filter(t => store[t.key]).length;
  document.getElementById("count").textContent = done + " / " + tasks.length + " " + T.done;
  document.getElementById("progress").style.width = (100 * done / tasks.length) + "%";
  const tabs = document.getElementById("tabs"); tabs.innerHTML = "";
  for (const e of DATA.engines) {
    const mine = tasks.filter(t => t.engine === e), n = mine.filter(t => store[t.key]).length;
    const b = document.createElement("button");
    if (DATA.info[e].logo) { const i = document.createElement("img"); i.src = DATA.info[e].logo; i.alt = ""; b.appendChild(i); }
    b.append(DATA.info[e].name + " " + n + "/" + mine.length);
    if (e === current) b.className = "on";
    b.onclick = () => { current = e; render(); window.scrollTo(0, 0); };
    tabs.appendChild(b);
  }
  const info = DATA.info[current];
  document.getElementById("intro").textContent = T.intro;
  document.getElementById("private").textContent = info.name + " · " + info.private;
  const list = document.getElementById("list"); list.innerHTML = "";
  for (const t of tasks.filter(t => t.engine === current)) {
    const saved = store[t.key];
    const card = document.createElement("div"); card.className = "card" + (saved ? " done" : "");
    const q = document.createElement("div"); q.className = "q"; q.textContent = t.q.id + " · " + t.q.question;
    if (t.q.buying) { const s = document.createElement("span"); s.className = "tag"; s.textContent = T.sample + " " + t.s + "/" + DATA.samples + " · " + T.buying; q.appendChild(s); }
    card.appendChild(q);
    const row = document.createElement("div"); row.className = "row";
    const open = document.createElement("button"); open.className = "open";
    open.textContent = T.open + " " + info.name;
    open.onclick = () => {
      try { navigator.clipboard.writeText(t.q.question); toast(T.copied); } catch (e) {}
      window.open(info.url.replace("{q}", encodeURIComponent(t.q.question)), "_blank", "noopener");
    };
    row.appendChild(open);
    const hint = document.createElement("span"); hint.className = "muted small"; hint.textContent = info.prefill ? T.typed : T.paste_it;
    row.appendChild(hint);
    if (saved) { const ok = document.createElement("span"); ok.className = "ok"; ok.textContent = T.saved + (saved.links ? " · " + saved.links + " " + T.links : ""); row.appendChild(ok); }
    card.appendChild(row);
    const box = document.createElement("textarea"); box.placeholder = T.box; box.value = saved && !saved.none ? saved.text : "";
    box.addEventListener("paste", (ev) => {
      const html = ev.clipboardData && ev.clipboardData.getData("text/html");
      if (html) { ev.preventDefault(); box.value = htmlToText(html); keep(); }
    });
    const remember = () => {
      const text = box.value.trim();
      if (text) store[t.key] = {text, links: (text.match(/https?:\/\//g) || []).length, at: new Date().toISOString()};
      else delete store[t.key];
      save();
      pushSoon(t);
    };
    const keep = () => { remember(); render(); };
    box.addEventListener("input", remember);  // saved as you type, even if the tab closes
    box.addEventListener("change", keep);
    card.appendChild(box);
    const foot = document.createElement("div"); foot.className = "row small"; foot.style.marginTop = "6px";
    if (info.none_option) {
      const lab = document.createElement("label"); const cb = document.createElement("input"); cb.type = "checkbox";
      cb.checked = !!(saved && saved.none);
      cb.onchange = () => { if (cb.checked) store[t.key] = {text: "", none: true, at: new Date().toISOString()}; else delete store[t.key]; save(); push(t); render(); };
      lab.appendChild(cb); lab.append(" " + T.none); foot.appendChild(lab);
    }
    if (saved) { const c = document.createElement("button"); c.className = "link"; c.textContent = T.clear; c.onclick = () => { delete store[t.key]; save(); push(t); render(); }; foot.appendChild(c); }
    card.appendChild(foot);
    list.appendChild(card);
  }
  document.getElementById("exportHelp").textContent = T.export_help;
  document.getElementById("export").textContent = T.export + " (" + done + ")";
  renderSave();
}

function download() {
  const answers = tasks.filter(t => store[t.key]).map(t => ({engine: t.engine, id: t.q.id, sample: t.s,
    text: store[t.key].text, no_answer: !!store[t.key].none, collected_at: store[t.key].at}));
  const blob = new Blob([JSON.stringify({brand: DATA.brand, created: DATA.created, answers}, null, 2)], {type: "application/json"});
  const a = document.createElement("a"); a.href = URL.createObjectURL(blob); a.download = "answers.json"; a.click();
}
document.getElementById("export").onclick = download;
document.getElementById("exportTop").onclick = download;
render();
// Answers pasted before the page was served (or while saving was down) reach the audit too.
if (LIVE) for (const t of tasks) if (store[t.key]) push(t);
</script>
</body>
</html>
"""


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("run")
    ap.add_argument("--engines", default="",
                    help=f"comma-separated, from: {', '.join(ENGINES)} (default: {', '.join(DEFAULT_ENGINES)}, "
                         "plus claude-app when the claude command isn't installed)")
    ap.add_argument("--samples", type=int, default=3, help="samples for questions marked * (close to buying)")
    ap.add_argument("--out", default="")
    ap.add_argument("--round", default="answers",
                    help="the answers folder this collection is for, e.g. answers-2027-01-15 for a rerun: "
                         "answers pasted in the page are kept per round")
    args = ap.parse_args()

    brand = g.load_brand(os.path.join(args.run, "brand.json"))
    if not brand or not brand.get("brand"):
        sys.exit(f"{args.run}/brand.json is missing or has no 'brand'.")
    questions = load_questions(os.path.join(args.run, "questions.md"))
    if not questions:
        sys.exit(f"{args.run}/questions.md has no question table.")
    engines = [e.strip() for e in args.engines.split(",") if e.strip()] or list(DEFAULT_ENGINES)
    # Claude is collected automatically by collect_claude.py through the `claude` command. Without it,
    # nothing would collect Claude: add the claude.ai app to the page instead.
    if not args.engines and not shutil.which("claude"):
        engines.append("claude-app")
        print("The claude command isn't installed here, so the page also has a Claude (claude.ai) tab.")
    unknown = [e for e in engines if e not in ENGINES]
    if unknown:
        sys.exit(f"Unknown engines: {', '.join(unknown)}. Choose from: {', '.join(ENGINES)}")
    lang = "fr" if str(brand.get("language", "")).lower().startswith("fr") else "en"

    data = {
        "brand": brand["brand"],
        "created": datetime.date.today().isoformat(),
        # Which audit folder, as a short fingerprint: the page never shows the folder's path.
        "run": hashlib.sha256(os.path.abspath(args.run).encode("utf-8")).hexdigest()[:12],
        "round": args.round,
        "samples": max(1, args.samples),
        "engines": engines,
        "info": {e: {"name": ENGINES[e]["name"], "url": ENGINES[e]["url"], "prefill": ENGINES[e]["prefill"],
                     "logo": g.engine_logo(e),
                     "none_option": ENGINES[e].get("none_option", False), "private": ENGINES[e]["private"][lang]}
                 for e in engines},
        "questions": [{"id": qid, "question": q["question"], "buying": q["buying"]}
                      for qid, q in questions.items()],
        "text": TEXT[lang],
    }
    payload = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    html = (PAGE.replace("__DATA__", payload).replace("__LANG__", lang)
            .replace("__TITLE__", _esc(TEXT[lang]["title"])).replace("__BRAND__", _esc(brand["brand"])))
    out = args.out or os.path.join(args.run, "collect.html")
    with open(out, "w", encoding="utf-8") as fh:
        fh.write(html)
    n = sum(max(1, args.samples) if q["buying"] else 1 for q in questions.values()) * len(engines)
    print(f"Saved {out}: {len(questions)} questions x {len(engines)} engines = {n} answers to collect.")
    print(f"To save answers straight into the audit: collect_server.py {args.run} --open"
          + (f" --round {args.round}" if args.round != "answers" else "")
          + f" (or open {pathlib.Path(out).resolve().as_uri()} and download answers.json at the end).")


def _esc(text):
    return (text or "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


if __name__ == "__main__":
    main()
