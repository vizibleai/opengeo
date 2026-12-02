"""Shared helpers for the OpenGEO scripts. Python standard library only.

Fetching pages, reading HTML the way an AI crawler sees it (no JavaScript),
reading JSON-LD, and small text and domain helpers.
"""
import base64
import ipaddress
import os
import json
import re
import socket
import ssl
import sys
import time
import unicodedata
import urllib.error
import urllib.request
import zlib
from html.parser import HTMLParser
from urllib.parse import urljoin, urlparse

# A Windows console (cp1252) can't print every character of a page title or an answer: replace
# those instead of crashing after half the work is done.
for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(errors="replace")
    except (AttributeError, ValueError):
        pass

BROWSER_UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
              "(KHTML, like Gecko) Chrome/132.0 Safari/537.36")
_CTX = ssl.create_default_context()
MAX_DECODED = 20_000_000  # bytes, after decompression


# ---------------------------------------------------------------- fetching

def fetch(url, ua=BROWSER_UA, limit=4_000_000, timeout=20, tries=2):
    """GET a URL. Returns a dict: status, url (after redirects), headers, text, error.

    Never raises. status is 0 when the request failed before any response.
    """
    last = None
    for attempt in range(tries):
        last = _fetch_once(url, ua, limit, timeout)
        if last["status"] and last["status"] < 500 and last["status"] != 429:
            return last
        if attempt + 1 < tries:
            time.sleep(1.5)
    return last


def _fetch_once(url, ua, limit, timeout):
    req = urllib.request.Request(url, headers={
        "User-Agent": ua,
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,text/plain;q=0.8,*/*;q=0.5",
        "Accept-Language": "en,fr;q=0.8,*;q=0.5",
        "Accept-Encoding": "gzip, deflate",
    })
    out = {"status": 0, "url": url, "headers": {}, "text": "", "error": ""}
    try:
        resp = urllib.request.urlopen(req, timeout=timeout, context=_CTX)
    except urllib.error.HTTPError as e:
        resp = e
    except Exception as e:  # DNS, TLS, timeout, refused...
        out["error"] = f"{type(e).__name__}: {e}"[:300]
        _certificate_hint(out["error"])
        return out
    try:
        out["status"] = resp.getcode() or 0
        out["url"] = resp.geturl() or url
        out["headers"] = {k.lower(): v for k, v in resp.headers.items()}
        raw = resp.read(limit)
    except Exception as e:
        out["error"] = f"{type(e).__name__}: {e}"[:300]
        return out
    out["text"] = _decode(raw, out["headers"])
    return out


_HINTED = set()


def _certificate_hint(error):
    """Python from python.org on macOS ships without certificates: every https request then fails."""
    if "CERTIFICATE_VERIFY_FAILED" in error and "cert" not in _HINTED:
        _HINTED.add("cert")
        print("Note: this Python can't check https certificates, so every page fails to load. On a Mac with "
              "Python from python.org, run \"Install Certificates.command\" in its Applications folder, "
              "then run this again.", file=sys.stderr)


def _decode(raw, headers):
    enc = headers.get("content-encoding", "").lower()
    try:
        # Capped, and tolerant of a body cut at the read limit: keeps what could be read.
        if "gzip" in enc or raw[:2] == b"\x1f\x8b":
            raw = zlib.decompressobj(16 + zlib.MAX_WBITS).decompress(raw, MAX_DECODED)
        elif "deflate" in enc:
            try:
                raw = zlib.decompressobj().decompress(raw, MAX_DECODED)
            except zlib.error:
                raw = zlib.decompressobj(-zlib.MAX_WBITS).decompress(raw, MAX_DECODED)
    except Exception:
        pass
    charset = "utf-8"
    m = re.search(r"charset=([\w-]+)", headers.get("content-type", ""), re.I)
    if m:
        charset = m.group(1)
    else:
        m = re.search(rb"<meta[^>]+charset=[\"']?([\w-]+)", raw[:2048], re.I)
        if m:
            charset = m.group(1).decode("ascii", "ignore")
    try:
        return raw.decode(charset, errors="replace")
    except LookupError:
        return raw.decode("utf-8", errors="replace")


def read_source(target, **kw):
    """Fetch a URL, or read a local HTML file (for scoring drafts and tests)."""
    if re.match(r"https?://", target):
        return fetch(target, **kw)
    try:
        with open(target, encoding="utf-8", errors="replace") as fh:
            return {"status": 200, "url": target, "headers": {}, "text": fh.read(), "error": ""}
    except OSError as e:
        return {"status": 0, "url": target, "headers": {}, "text": "", "error": f"cannot read file: {e}"}


# ---------------------------------------------------------------- HTML

SKIP_TAGS = {"script", "style", "noscript", "template", "svg", "iframe", "canvas"}
CHROME_TAGS = {"nav", "header", "footer", "aside", "form"}
BLOCK_TAGS = {"p", "li", "td", "th", "h1", "h2", "h3", "h4", "h5", "h6", "dd", "dt",
              "blockquote", "figcaption", "div", "section", "article", "main", "br", "tr"}
VOID_TAGS = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta",
             "param", "source", "track", "wbr"}


class Page(HTMLParser):
    """What a crawler that doesn't run JavaScript can read from one HTML page."""

    def __init__(self, base_url=""):
        super().__init__(convert_charrefs=True)
        self.base_url = base_url
        self.lang = ""
        self.title = ""
        self.meta = {}           # name or property (lowercased) -> content
        self.canonical = ""
        self.hreflangs = []
        self.headings = []       # (level, text)
        self.paragraphs = []     # text of each <p> in the main content
        self.lists = 0
        self.tables = 0
        self.links = []          # (absolute href, text, in_main)
        self.images = 0
        self.images_with_alt = 0
        self.jsonld_raw = []
        self.times = []          # datetime attributes of <time>
        self.has_main = False
        self._stack = []
        self._skip = 0
        self._chrome = 0
        self._chrome_stack = []
        self._main_depth = 0
        self._in_title = False
        self._in_jsonld = False
        self._buf_jsonld = []
        self._cur = None         # (kind, parts) for headings, paragraphs, links
        self._link = None
        self._all_text = []
        self._main_text = []

    # -- parser callbacks
    def handle_starttag(self, tag, attrs):
        a = {k.lower(): (v or "") for k, v in attrs}
        if tag not in VOID_TAGS:
            self._stack.append(tag)
        if tag == "html" and a.get("lang"):
            self.lang = a["lang"]
        if tag == "title":
            self._in_title = True
        elif tag == "meta":
            key = (a.get("name") or a.get("property") or a.get("http-equiv") or "").lower()
            if key and "content" in a:
                self.meta.setdefault(key, a["content"].strip())
        elif tag == "link":
            rel = a.get("rel", "").lower().split()
            if "canonical" in rel and a.get("href"):
                self.canonical = urljoin(self.base_url, a["href"].strip())
            if "alternate" in rel and a.get("hreflang"):
                self.hreflangs.append(a["hreflang"])
        elif tag == "script":
            if "ld+json" in a.get("type", "").lower():
                self._in_jsonld = True
                self._buf_jsonld = []
            self._skip += 1
            return
        elif tag in SKIP_TAGS:
            self._skip += 1
            return
        if tag in CHROME_TAGS:
            # A <header> inside <main> or <article> holds the title and byline: keep it.
            counted = not (tag == "header" and self._main_depth)
            self._chrome_stack.append((tag, counted))
            if counted:
                self._chrome += 1
        if tag in ("main", "article"):
            self.has_main = True
            self._main_depth += 1
        if tag in ("ul", "ol") and not self._chrome:
            self.lists += 1
        elif tag == "table" and not self._chrome:
            self.tables += 1
        elif tag == "img":
            self.images += 1
            if a.get("alt", "").strip():
                self.images_with_alt += 1
        elif tag == "time" and a.get("datetime"):
            self.times.append(a["datetime"])
        elif tag in ("h1", "h2", "h3", "h4") and not self._skip and not self._chrome:
            self._cur = (tag, [])
        elif tag == "p" and not self._skip and not self._chrome and self._cur is None:
            self._cur = ("p", [])
        if tag == "a" and a.get("href"):
            self._link = (urljoin(self.base_url, a["href"].strip()), [])
        if tag in BLOCK_TAGS:
            self._add_text("\n")

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID_TAGS:
            self.handle_endtag(tag)

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False
        if tag == "script" or tag in SKIP_TAGS:
            if tag == "script" and self._in_jsonld:
                self.jsonld_raw.append("".join(self._buf_jsonld))
                self._in_jsonld = False
            self._skip = max(0, self._skip - 1)
            self._pop(tag)
            return
        if tag in CHROME_TAGS:
            for i in range(len(self._chrome_stack) - 1, -1, -1):
                if self._chrome_stack[i][0] == tag:
                    if self._chrome_stack.pop(i)[1]:
                        self._chrome = max(0, self._chrome - 1)
                    break
        if tag in ("main", "article"):
            self._main_depth = max(0, self._main_depth - 1)
        if self._cur and tag == self._cur[0]:
            text = _clean(" ".join(self._cur[1]))
            if tag == "p":
                if text:
                    self.paragraphs.append(text)
            elif text:
                self.headings.append((int(tag[1]), text))
            self._cur = None
        if tag == "a" and self._link:
            href, parts = self._link
            self.links.append((href, _clean(" ".join(parts)), not self._chrome))
            self._link = None
        if tag in BLOCK_TAGS:
            self._add_text("\n")
        self._pop(tag)

    def handle_data(self, data):
        if self._in_jsonld:
            self._buf_jsonld.append(data)
            return
        if self._in_title:
            self.title += data
            return
        if self._skip:
            return
        self._add_text(data)
        if self._cur is not None:
            self._cur[1].append(data)
        if self._link is not None:
            self._link[1].append(data)

    # -- helpers
    def _pop(self, tag):
        if tag in self._stack:
            while self._stack:
                if self._stack.pop() == tag:
                    break

    def _add_text(self, data):
        self._all_text.append(data)
        if not self._chrome:
            self._main_text.append(data)

    # -- results
    @property
    def text(self):
        """All readable text, including navigation and footer."""
        return _clean_block("".join(self._all_text))

    @property
    def main_text(self):
        """Readable text outside nav, header, footer, aside and forms."""
        return _clean_block("".join(self._main_text))

    @property
    def jsonld(self):
        """Every JSON-LD object on the page, with @graph flattened."""
        out = []
        for raw in self.jsonld_raw:
            try:
                data = json.loads(raw.strip())
            except ValueError:
                out.append({"@type": "__invalid__"})
                continue
            out.extend(_flatten_ld(data))
        return out

    @property
    def schema_types(self):
        types = set()
        for obj in self.jsonld:
            for t in as_list(obj.get("@type")):
                types.add(str(t))
        return sorted(types)

    @property
    def noindex(self):
        return "noindex" in self.meta.get("robots", "").lower()


def parse_page(html, base_url=""):
    page = Page(base_url)
    try:
        page.feed(html)
        page.close()
    except Exception:
        pass  # keep whatever was parsed before broken markup
    page.title = _clean(page.title)
    return page


def _flatten_ld(data):
    out = []
    if isinstance(data, list):
        for item in data:
            out.extend(_flatten_ld(item))
    elif isinstance(data, dict):
        if "@graph" in data:
            out.extend(_flatten_ld(data["@graph"]))
        if "@type" in data:
            out.append(data)
    return out


def as_list(value):
    if value is None:
        return []
    return value if isinstance(value, list) else [value]


# ---------------------------------------------------------------- text

def _clean(text):
    return re.sub(r"\s+", " ", text or "").strip()


def _clean_block(text):
    lines = [_clean(line) for line in (text or "").split("\n")]
    return "\n".join(line for line in lines if line)


def words(text):
    return re.findall(r"[^\W_]+(?:['’-][^\W_]+)*", text or "")


def fold(text):
    """Lowercase and strip accents, for matching names: 'Café' -> 'cafe'."""
    text = unicodedata.normalize("NFKD", text or "")
    return "".join(c for c in text if not unicodedata.combining(c)).lower()


def name_regex(name):
    """A regex that finds a brand name as a whole word, ignoring case and accents."""
    parts = [re.escape(p) for p in re.split(r"[\s\-]+", fold(name).strip()) if p]
    body = r"[\s\-]*".join(parts)
    return re.compile(r"(?<![\w.])" + body + r"(?![\w])")


def sentences(text):
    return [s for s in re.split(r"(?<=[.!?])\s+|\n+", text or "") if s.strip()]


# ---------------------------------------------------------------- domains

def host_of(url):
    try:
        host = urlparse(url if "://" in url else "http://" + url).hostname or ""
    except ValueError:
        return ""
    host = host.lower().rstrip(".")
    return host[4:] if host.startswith("www.") else host


def owned_by(host, domain):
    """True when host is domain or one of its subdomains."""
    host, domain = host_of(host), host_of(domain)
    return bool(domain) and (host == domain or host.endswith("." + domain))


def base_url(domain_or_url):
    if re.match(r"https?://", domain_or_url):
        p = urlparse(domain_or_url)
        return f"{p.scheme}://{p.netloc}"
    return "https://" + domain_or_url.strip().strip("/")


def load_json(path, default=None):
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return default


def as_names(value):
    """A list of non-empty names from a list or a single string ("Nordlys Coffee" is one alias)."""
    if isinstance(value, str):
        value = [value]
    if not isinstance(value, list):
        return []
    return [v.strip() for v in value if isinstance(v, str) and v.strip()]


def load_brand(path):
    """brand.json, tidied so every script reads it the same way, or None if it's missing or unusable.

    aliases: always a list. competitors: always {name: {"domain": ..., "aliases": [...]}}, from
    {name: domain}, {name: {...}} or a list of names or {"name": ..., "domain": ...} entries.
    """
    brand = load_json(path)
    if not isinstance(brand, dict) or not isinstance(brand.get("brand"), str) or not brand["brand"].strip():
        return None
    brand["brand"] = brand["brand"].strip()
    brand["aliases"] = as_names(brand.get("aliases"))
    raw = brand.get("competitors") or {}
    if isinstance(raw, list):
        items = []
        for entry in raw:
            if isinstance(entry, str):
                items.append((entry, {}))
            elif isinstance(entry, dict) and isinstance(entry.get("name"), str):
                items.append((entry["name"], entry))
    elif isinstance(raw, dict):
        items = list(raw.items())
    else:
        items = []
    competitors = {}
    for name, spec in items:
        if not isinstance(name, str) or not name.strip():
            continue
        if isinstance(spec, str):
            spec = {"domain": spec}
        elif not isinstance(spec, dict):
            spec = {}
        domain = spec.get("domain") if isinstance(spec.get("domain"), str) else ""
        competitors[name.strip()] = {"domain": domain.strip(), "aliases": as_names(spec.get("aliases"))}
    brand["competitors"] = competitors
    confused = brand.get("not_confused_with") or []
    brand["not_confused_with"] = confused if isinstance(confused, list) else [confused]
    return brand


def save_json(path, data):
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False, indent=2)
        fh.write("\n")


# ---------------------------------------------------------------- logos

ASSETS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets")
ENGINE_LOGOS = {"chatgpt": "chatgpt.svg", "gemini": "gemini.svg", "perplexity": "perplexity.svg",
                "copilot": "copilot.svg", "aimode": "aimode.svg", "aioverview": "aioverview.svg",
                "claude": "claude.svg", "claude-app": "claude.svg", "mistral": "mistral.png"}
IMAGE_MAGIC = ((b"\x89PNG", "image/png"), (b"\x00\x00\x01\x00", "image/x-icon"), (b"\xff\xd8", "image/jpeg"),
               (b"GIF8", "image/gif"), (b"RIFF", "image/webp"))
_ICON_LINK = re.compile(r"<link\b[^>]*>", re.I)


def data_uri(raw, mime):
    return f"data:{mime};base64,{base64.b64encode(raw).decode('ascii')}"


def image_type(raw):
    """The image's MIME type from its first bytes, or "" if it isn't a safe image."""
    for magic, mime in IMAGE_MAGIC:
        if raw.startswith(magic):
            return mime
    head = raw[:2000].lstrip().lower()
    if (head.startswith(b"<svg") or head.startswith(b"<?xml")) and b"<svg" in head and b"<script" not in raw.lower():
        return "image/svg+xml"
    return ""


def engine_logo(engine):
    """The AI product's logo as a data URI (assets/engines), or "" when the file is missing."""
    name = ENGINE_LOGOS.get(engine.split("-")[0] if engine not in ENGINE_LOGOS else engine)
    if not name:
        return ""
    try:
        with open(os.path.join(ASSETS, "engines", name), "rb") as fh:
            raw = fh.read()
    except OSError:
        return ""
    return data_uri(raw, image_type(raw) or "image/svg+xml")


def monogram(name, size=64):
    """A grey round tile with the name's initial, when no logo can be found."""
    letter = (fold(name).strip()[:1] or "?").upper()
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size} {size}">'
           f'<rect width="{size}" height="{size}" rx="{size // 4}" fill="#E5E7EB"/>'
           f'<text x="50%" y="54%" dominant-baseline="middle" text-anchor="middle" font-family="sans-serif" '
           f'font-size="{size * 0.5:.0f}" font-weight="600" fill="#4B5563">{html_escape(letter)}</text></svg>')
    return data_uri(svg.encode("utf-8"), "image/svg+xml")


def html_escape(text):
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def is_public_url(url):
    """True for an http(s) URL whose host resolves only to public addresses: never this computer
    or its local network. Used for links read from other people's pages (icons)."""
    try:
        parsed = urlparse(url)
        if parsed.scheme not in ("http", "https") or not parsed.hostname:
            return False
        infos = socket.getaddrinfo(parsed.hostname, parsed.port or (443 if parsed.scheme == "https" else 80))
    except (OSError, ValueError, UnicodeError):
        return False
    for info in infos:
        try:
            ip = ipaddress.ip_address(info[4][0].split("%", 1)[0])
        except ValueError:
            return False
        if not ip.is_global:
            return False
    return bool(infos)


def fetch_bytes(url, limit=300_000, timeout=15):
    """GET raw bytes (no decoding). Returns (status, bytes); status 0 on failure."""
    req = urllib.request.Request(url, headers={"User-Agent": BROWSER_UA, "Accept": "image/*,*/*;q=0.5"})
    try:
        resp = urllib.request.urlopen(req, timeout=timeout, context=_CTX)
    except urllib.error.HTTPError as e:
        return e.code, b""
    except Exception:
        return 0, b""
    try:
        return resp.getcode() or 0, resp.read(limit + 1)
    except Exception:
        return 0, b""


def icon_candidates(html, page_url):
    """The site's icons from its <link> tags, best first, then /favicon.ico."""
    found = []
    for tag in _ICON_LINK.findall(html or "")[:400]:
        rel = re.search(r'\brel\s*=\s*["\']?([^"\'>]+)', tag, re.I)
        href = re.search(r'\bhref\s*=\s*["\']?([^"\'\s>]+)', tag, re.I)
        if not rel or not href or "icon" not in rel.group(1).lower() or "mask-icon" in rel.group(1).lower():
            continue
        sizes = re.search(r'\bsizes\s*=\s*["\']?(\d+)', tag, re.I)
        size = int(sizes.group(1)) if sizes else 0
        url = urljoin(page_url, href.group(1))
        score = (3 if url.lower().split("?")[0].endswith(".svg") else 0) + \
                (2 if "apple-touch-icon" in rel.group(1).lower() else 0) + min(size, 256) / 128
        found.append((score, url))
    urls = [u for _, u in sorted(found, key=lambda x: -x[0])]
    return list(dict.fromkeys(urls + [urljoin(page_url, "/favicon.ico")]))


def site_logo(domain, cache_dir, base=None):
    """The icon of a website, read from its homepage, as a data URI ("" if none). Cached in cache_dir.

    Only the site itself is contacted: its homepage and the icon files it links to.
    """
    domain = host_of(domain)
    if not domain:
        return ""
    os.makedirs(cache_dir, exist_ok=True)
    index_path = os.path.join(cache_dir, "index.json")
    index = load_json(index_path, {}) or {}
    if domain in index:
        entry = index[domain]
        if not entry:
            return ""
        try:
            with open(os.path.join(cache_dir, entry["file"]), "rb") as fh:
                return data_uri(fh.read(), entry["mime"])
        except OSError:
            pass
    home = (base or base_url(domain)).rstrip("/") + "/"
    res = fetch(home, tries=1, timeout=15)
    if not res["status"]:  # unreachable right now (network, firewall): don't remember it, try again next time
        return ""
    result = ""
    for url in icon_candidates(res["text"] if res["status"] == 200 else "", res["url"] if res["status"] else home)[:4]:
        if base and not url.startswith(base):  # tests: keep everything on the local server
            url = base.rstrip("/") + urlparse(url).path
        elif not base and not is_public_url(url):  # an icon link pointing at a private address
            continue
        status, raw = fetch_bytes(url)
        mime = image_type(raw) if status == 200 and 0 < len(raw) <= 300_000 else ""
        if mime:
            ext = {"image/svg+xml": "svg", "image/x-icon": "ico"}.get(mime, mime.split("/")[1])
            name = re.sub(r"[^a-z0-9.-]", "_", domain) + "." + ext
            with open(os.path.join(cache_dir, name), "wb") as fh:
                fh.write(raw)
            index[domain] = {"file": name, "mime": mime, "from": url}
            result = data_uri(raw, mime)
            break
    else:
        index[domain] = None
    save_json(index_path, index)
    return result
