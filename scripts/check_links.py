#!/usr/bin/env python3
"""Check every source URL in data/sources.json and report broken or moved links.

For each URL it follows redirects and sorts the result into:
  broken   404 / 410, a "page not found" page, or a host that doesn't resolve
  moved    a permanent redirect (301 / 308) to a different page; update the URL
  blocked  the site refused an automated check (401 / 403 / 429, a captcha page,
           a timeout or a 5xx). Not an error: open it by hand if it stays blocked.
  ok       everything else

Usage:
    python3 scripts/check_links.py                  # Markdown report on stdout
    python3 scripts/check_links.py --json out.json  # also write the raw results
    python3 scripts/check_links.py --only ncbi      # only URLs containing "ncbi"

Exit code is 0 even when links are broken; the weekly workflow
(.github/workflows/source-links.yml) turns the report into one GitHub issue.
Stdlib only, polite: at most 2 requests at a time per host.
"""
import argparse
import json
import re
import socket
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
UA = "Mozilla/5.0 (compatible; source-link-check/1.0)"
TIMEOUT = 25
NOT_FOUND = re.compile(r"<title>[^<]*(page not found|404|not found|no longer available)[^<]*</title>", re.I)
CAPTCHA = re.compile(r"recaptcha|captcha|cf-challenge|challenge-platform|access denied|are you a robot", re.I)

# Hosts that answer automated clients with a 404 even when the page exists (seen on GitHub runners).
# A 404 from these is reported as "couldn't check", not broken. Confirm such links by hand.
BOT_404_HOSTS = {"www.ftc.gov", "ftc.gov"}

_host_locks = defaultdict(lambda: threading.Semaphore(2))


class Recorder(urllib.request.HTTPRedirectHandler):
    """Follow redirects, remembering each hop's status code."""

    def __init__(self):
        self.hops = []

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        self.hops.append((code, newurl))
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def same_page(a, b):
    """True when two URLs differ only in scheme, a leading www., a trailing slash or a fragment."""
    def norm(u):
        p = urllib.parse.urlsplit(u)
        host = p.netloc.lower().removeprefix("www.")
        return host, p.path.rstrip("/") or "/", p.query
    return norm(a) == norm(b)


def fetch(url):
    rec = Recorder()
    opener = urllib.request.build_opener(rec)
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html,application/pdf,*/*;q=0.8",
                                               "Accept-Language": "en"})
    try:
        with opener.open(req, timeout=TIMEOUT) as r:
            body = r.read(200_000) if "html" in (r.headers.get("Content-Type") or "") else b""
            return r.status, r.geturl(), rec.hops, body.decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        body = ""
        try:
            body = e.read(50_000).decode("utf-8", "replace")
        except Exception:
            pass
        return e.code, e.geturl() or url, rec.hops, body


def check(src):
    url = src.get("url", "")
    host = urllib.parse.urlsplit(url).netloc
    res = {"id": src["id"], "url": url, "title": src.get("title", "")}
    if not url.startswith(("http://", "https://")):
        return {**res, "result": "broken", "detail": "not an http(s) URL"}
    with _host_locks[host]:
        last = None
        for attempt in range(2):
            try:
                code, final, hops, body = fetch(url)
                break
            except (urllib.error.URLError, socket.timeout, TimeoutError, ConnectionError, OSError) as e:
                last = e
                reason = getattr(e, "reason", e)
                if isinstance(reason, socket.gaierror):
                    return {**res, "result": "broken", "detail": f"host does not resolve ({host})"}
                time.sleep(3)
        else:
            return {**res, "result": "blocked", "detail": f"no response: {str(getattr(last, 'reason', last))[:80]}"}
        time.sleep(0.5)
    res["status"] = code
    if code == 404 and host.lower() in BOT_404_HOSTS:
        return {**res, "result": "blocked", "detail": "HTTP 404 (site hides pages from bots)"}
    if code in (404, 410):
        return {**res, "result": "broken", "detail": f"HTTP {code}", "final": final}
    if code in (401, 403, 429) or code >= 500:
        return {**res, "result": "blocked", "detail": f"HTTP {code}"}
    if CAPTCHA.search(body[:20000]) and len(body) < 60000 and not re.search(r"<h1", body, re.I):
        return {**res, "result": "blocked", "detail": "captcha or bot check"}
    if NOT_FOUND.search(body):
        return {**res, "result": "broken", "detail": "page says not found", "final": final}
    final = re.sub(r"^(https://[^/]+):443(?=/)", r"\1", final)  # some redirects spell out the default port
    permanent = [h for h in hops if h[0] in (301, 308)]
    if permanent and not same_page(url, final):
        return {**res, "result": "moved", "detail": f"HTTP {permanent[0][0]}", "final": final}
    if hops and not same_page(url, final):
        return {**res, "result": "ok", "detail": f"temporary redirect to {final}"}
    return {**res, "result": "ok"}


def report(results, total):
    groups = defaultdict(list)
    for r in results:
        groups[r["result"]].append(r)
    b, m, k = len(groups["broken"]), len(groups["moved"]), len(groups["blocked"])
    out = [f"Checked {total} source URLs from `data/sources.json`: **{b} broken, {m} moved**, "
           f"{k} couldn't be checked automatically, {len(groups['ok'])} OK.", ""]
    if b:
        out += ["### Broken", "Find a replacement source (or the page's new address), update `data/sources.json` "
                "and the items citing it, with today's access date.", "", "| Source id | URL | Problem |", "|---|---|---|"]
        out += [f"| `{r['id']}` | {r['url']} | {r['detail']} |" for r in groups["broken"]]
        out.append("")
    if m:
        out += ["### Moved", "The site redirects permanently. Check the new page says the same thing, then update the URL.",
                "", "| Source id | Old URL | Now at |", "|---|---|---|"]
        out += [f"| `{r['id']}` | {r['url']} | {r['final']} |" for r in groups["moved"]]
        out.append("")
    if k:
        by = defaultdict(list)
        for r in groups["blocked"]:
            by[r["detail"]].append(r)
        out += ["<details><summary>Couldn't check automatically (" + str(k) + ")</summary>", "",
                "These sites refused or timed out on a bot request. That is common (NCBI and some publishers "
                "challenge automated clients) and doesn't mean the page is gone.", ""]
        for detail, rs in sorted(by.items()):
            out.append(f"- **{detail}** ({len(rs)}): " + ", ".join(f"`{r['id']}`" for r in rs[:40])
                       + (" …" if len(rs) > 40 else ""))
        out += ["", "</details>"]
    return "\n".join(out), b, m


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--json", help="write raw results here")
    ap.add_argument("--only", help="only URLs containing this text")
    args = ap.parse_args()
    sources = json.loads((ROOT / "data" / "sources.json").read_text(encoding="utf-8"))["sources"]
    if args.only:
        sources = [s for s in sources if args.only in s.get("url", "")]
    with ThreadPoolExecutor(max_workers=12) as pool:
        results = list(pool.map(check, sources))
    text, broken, moved = report(results, len(sources))
    print(text)
    if args.json:
        Path(args.json).write_text(json.dumps({"broken": broken, "moved": moved, "results": results}, indent=1),
                                   encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
