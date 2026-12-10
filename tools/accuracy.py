#!/usr/bin/env python3
"""TicketWhistle daily accuracy check (cheap version, runs on GitHub Actions).

For every sale opening in the next N days (or opened in the last 24 h) it re-reads the
official source page, asks a small Claude model (API, Borja's monthly credits) what the
page says, and then compares dates and times IN CODE. The model only reads; the verdict
is computed here, so a model slip cannot hide a mismatch.

Output: accuracy/latest.json, accuracy/YYYY-MM-DD.json and accuracy/latest.md.
The Claude scheduled task only needs to open these and fix what is flagged.

Rules kept from the old job: official sources only, honest user agent, robots.txt
respected, about 1 request per second per domain, never get around a block.
"""
import json, os, re, sys, time, datetime as dt
from collections import defaultdict
from urllib.parse import urlparse
from urllib import robotparser
from zoneinfo import ZoneInfo

import requests
from bs4 import BeautifulSoup

UA = "TicketWhistleBot/1.0 (+https://ticketwhistle.com)"
MODEL = os.environ.get("ACC_MODEL", "claude-haiku-5-5")
DAYS = int(os.environ.get("ACC_DAYS", "14"))
MAX_PAGES = int(os.environ.get("ACC_MAX_PAGES", "80"))
MAX_CHARS = 40000
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WINDOWS = os.path.join(ROOT, "public/api/v1/windows.json")
OUT = os.path.join(ROOT, "accuracy")

SYSTEM = (
    "You read official football club ticket pages. You are given the visible text of ONE page and a list of "
    "ticket sale windows that a website claims this page announces. For each claim, find what the page itself "
    "says. Never guess: if the page does not state it, say so. Report every claim with the report tool. "
    "Convert 12-hour times exactly (12 am = 00:00, 12 pm = 12:00).\n"
    "Use the page's own local time. If the page gives several phases, pick the one that matches the claim's phase "
    "(e.g. members, season ticket holders, general sale). If the page says the sale is postponed, sold out before "
    "opening, cancelled or moved, set cancelled_or_changed true and quote it."
)


_N = {"type": ["string", "null"]}
TOOL = {"name": "report", "description": "What the page says about each claim.",
        "input_schema": {"type": "object", "required": ["claims"], "properties": {"claims": {"type": "array", "items": {
            "type": "object", "required": ["id", "found"], "properties": {
                "id": {"type": "string"}, "found": {"type": "boolean"},
                "date": dict(_N, description="YYYY-MM-DD as stated on the page"),
                "time": dict(_N, description="HH:MM 24-hour, page local time"),
                "phase": _N, "match": _N, "cancelled_or_changed": {"type": "boolean"},
                "quote": dict(_N, description="up to 200 characters copied from the page")}}}}}}


def load_sales():
    d = json.load(open(WINDOWS))
    now = dt.datetime.now(dt.timezone.utc)
    out = []
    for x in d.get("upcoming", []) + d.get("recent", []):
        if not x.get("opens_at") or not x.get("source_url"):
            continue
        t = dt.datetime.fromisoformat(x["opens_at"])
        if now - dt.timedelta(hours=24) <= t <= now + dt.timedelta(days=DAYS):
            out.append(x)
    seen, uniq = set(), []
    for x in out:
        if x["id"] not in seen:
            seen.add(x["id"]); uniq.append(x)
    return uniq


_robots, _last_hit = {}, defaultdict(float)


def allowed(url):
    host = urlparse(url).scheme + "://" + urlparse(url).netloc
    if host not in _robots:
        rp = robotparser.RobotFileParser()
        try:
            r = requests.get(host + "/robots.txt", headers={"User-Agent": UA}, timeout=15)
            rp.parse(r.text.splitlines() if r.status_code == 200 else [])
        except Exception:
            rp.parse([])
        _robots[host] = rp
    return _robots[host].can_fetch(UA, url)


def page_text(url):
    """Returns (status, text). status: ok | blocked | robots | gone | error:<code>"""
    if not allowed(url):
        return "robots", ""
    host = urlparse(url).netloc
    wait = 1.0 - (time.time() - _last_hit[host])
    if wait > 0:
        time.sleep(wait)
    _last_hit[host] = time.time()
    try:
        r = requests.get(url, headers={"User-Agent": UA, "Accept-Language": "en,es;q=0.8"}, timeout=30)
    except Exception as e:
        return "error:" + type(e).__name__, ""
    if r.status_code in (404, 410):
        return "gone", ""
    if r.status_code in (202, 401, 403, 429):
        return "blocked", ""
    if r.status_code != 200:
        return "error:%d" % r.status_code, ""
    soup = BeautifulSoup(r.text, "html.parser")
    for s in soup(["script", "style", "noscript", "svg"]):
        s.decompose()
    text = re.sub(r"\n\s*\n+", "\n", soup.get_text("\n")).strip()
    if len(text) < 400:  # page drawn by JavaScript: read it like a visitor, same honest agent
        text = render(url) or text
    return "ok", text[:MAX_CHARS]


def render(url):
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            b = p.chromium.launch()
            pg = b.new_page(user_agent=UA)
            pg.goto(url, wait_until="networkidle", timeout=45000)
            t = pg.inner_text("body")
            b.close()
            return t
    except Exception:
        return ""


def ask(text, claims, usage):
    key = os.environ["ANTHROPIC_API_KEY"]
    body = {
        "model": MODEL,
        "max_tokens": 4000,
        "system": [{"type": "text", "text": SYSTEM, "cache_control": {"type": "ephemeral"}}],
        "tools": [TOOL], "tool_choice": {"type": "tool", "name": "report"},
        "messages": [{"role": "user", "content": "PAGE TEXT:\n" + text + "\n\nCLAIMS:\n" + json.dumps(claims, ensure_ascii=False)}],
    }
    for attempt in range(3):
        r = requests.post("https://api.anthropic.com/v1/messages", json=body, timeout=120,
                          headers={"x-api-key": key, "anthropic-version": "2023-06-01", "content-type": "application/json"})
        if r.status_code == 200:
            j = r.json()
            u = j.get("usage", {})
            for k in ("input_tokens", "output_tokens", "cache_read_input_tokens", "cache_creation_input_tokens"):
                usage[k] = usage.get(k, 0) + (u.get(k) or 0)
            for c in j.get("content", []):
                if c.get("type") == "tool_use":
                    return c.get("input") or {"claims": []}
            return {"claims": []}
        if r.status_code in (429, 500, 529):
            time.sleep(10 * (attempt + 1)); continue
        raise RuntimeError("API %d: %s" % (r.status_code, r.text[:300]))
    raise RuntimeError("API busy after 3 tries")


def judge(sale, ans):
    """Verdict computed in code from what the model read."""
    tz = ZoneInfo(sale.get("timezone") or "UTC")
    ours = dt.datetime.fromisoformat(sale["opens_at"]).astimezone(tz)
    if not ans or not ans.get("found"):
        return "NOT_ON_PAGE", None
    if ans.get("cancelled_or_changed"):
        return "CHANGED", None
    if not ans.get("date"):
        return "NOT_ON_PAGE", None
    if ans["date"] != ours.strftime("%Y-%m-%d"):
        return "MISMATCH", "date: ours %s, page %s" % (ours.strftime("%Y-%m-%d"), ans["date"])
    if sale.get("has_time") and ans.get("time") and ans["time"] != ours.strftime("%H:%M"):
        return "MISMATCH", "time: ours %s, page %s (%s)" % (ours.strftime("%H:%M"), ans["time"], sale.get("timezone"))
    return "VERIFIED", None


def main():
    if not os.environ.get("ANTHROPIC_API_KEY"):
        print("ANTHROPIC_API_KEY is not set: nothing to do.")
        return 0
    sales = load_sales()
    by_url = defaultdict(list)
    for s in sales:
        by_url[s["source_url"]].append(s)
    urls = list(by_url)[:MAX_PAGES]
    usage, rows = {}, []
    for url in urls:
        group = by_url[url]
        status, text = page_text(url)
        if status != "ok":
            v = {"gone": "GONE", "robots": "UNVERIFIABLE", "blocked": "UNVERIFIABLE"}.get(status, "UNVERIFIABLE")
            for s in group:
                rows.append({"id": s["id"], "club": s["club"], "title": s["title"], "opens_at": s["opens_at"],
                             "source_url": url, "verdict": v, "detail": status})
            continue
        claims = []
        for s in group:
            local = dt.datetime.fromisoformat(s["opens_at"]).astimezone(ZoneInfo(s.get("timezone") or "UTC"))
            claims.append({"id": s["id"], "match": s["title"], "phase": s.get("phase_label_en") or s.get("phase"),
                           "opens_local": local.strftime("%Y-%m-%d %H:%M") if s.get("has_time") else local.strftime("%Y-%m-%d"),
                           "timezone": s.get("timezone")})
        try:
            got = {c.get("id"): c for c in ask(text, claims, usage).get("claims", [])}
        except Exception as e:
            got = {}
            print("model error on", url, e)
        for s in group:
            a = got.get(s["id"])
            verdict, detail = judge(s, a) if got else ("UNVERIFIABLE", "model error")
            rows.append({"id": s["id"], "club": s["club"], "title": s["title"], "opens_at": s["opens_at"],
                         "source_url": url, "verdict": verdict, "detail": detail,
                         "quote": (a or {}).get("quote"), "page_phase": (a or {}).get("phase")})

    now = dt.datetime.now(dt.timezone.utc)
    counts = defaultdict(int)
    for r in rows:
        counts[r["verdict"]] += 1
    checked = len(rows) - counts["UNVERIFIABLE"]
    acc = round(100.0 * counts["VERIFIED"] / checked, 1) if checked else None
    soon = lambda r: dt.datetime.fromisoformat(r["opens_at"]) <= now + dt.timedelta(hours=72)
    problems = [r for r in rows if r["verdict"] in ("MISMATCH", "CHANGED", "GONE", "NOT_ON_PAGE")]
    for r in problems:
        r["severity"] = "CRITICAL" if soon(r) else "HIGH"
    report = {"run_at": now.isoformat(), "model": MODEL, "window_days": DAYS, "pages": len(urls),
              "sales_checked": len(rows), "counts": dict(counts), "accuracy_pct": acc, "usage": usage,
              "problems": sorted(problems, key=lambda r: (r["severity"] != "CRITICAL", r["opens_at"])), "all": rows}
    os.makedirs(OUT, exist_ok=True)
    for name in ("latest.json", now.strftime("%Y-%m-%d") + ".json"):
        json.dump(report, open(os.path.join(OUT, name), "w"), ensure_ascii=False, indent=1)
    md = ["# Accuracy check %s UTC" % now.strftime("%Y-%m-%d %H:%M"),
          "Sales checked: %d on %d pages · accuracy %s%% · %s" % (len(rows), len(urls), acc, dict(counts)),
          "Tokens: %s" % usage, "", "## Problems (fix these)"]
    md += ["- **%s** %s · %s · %s · %s · %s" % (r["severity"], r["verdict"], r["club"], r["title"], r.get("detail") or "", r["source_url"]) for r in report["problems"]] or ["- none"]
    open(os.path.join(OUT, "latest.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))
    return 0


if __name__ == "__main__":
    sys.exit(main())
