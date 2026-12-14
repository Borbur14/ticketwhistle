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
    "You read ONE official football club ticket page. List EVERY ticket sale window the page announces: each "
    "phase (members, season ticket holders, ballot, general sale, away allocation...) for each match, with the "
    "opening date and time exactly as the page states. Never guess and never copy dates from the claims you are "
    "shown; they are only there to tell you which match the page is about. Dates as YYYY-MM-DD (the page may use "
    "US or UK order: use the page's language and context to read it right). Times as HH:MM 24-hour in the page's "
    "local time (12 am = 00:00, 12 pm = 12:00); null if the page gives no time. If the page says a sale is "
    "postponed, cancelled, closed or sold out, add it with status set. Report with the report tool."
)


_N = {"type": ["string", "null"]}
TOOL = {"name": "report", "description": "Every sale window on the page.",
        "input_schema": {"type": "object", "required": ["windows"], "properties": {"windows": {"type": "array", "items": {
            "type": "object", "required": ["date"], "properties": {
                "match": _N, "phase": _N,
                "date": dict(_N, description="YYYY-MM-DD"),
                "time": dict(_N, description="HH:MM 24-hour, page local time"),
                "status": dict(_N, description="null, or postponed / cancelled / closed / sold_out"),
                "quote": dict(_N, description="up to 160 characters copied from the page")}}}}}}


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


def _norm_title(t):
    t = (t or "").lower()
    t = t.split(" | ")[0]
    t = re.sub(r"\s+-\s+[^-]+$", "", t) if t.count(" - ") >= 2 else t
    t = re.sub(r"[^a-z0-9áéíóúüñçàèìòùâêîôûäöß]+", " ", t)
    return " ".join(t.split())


def find_duplicates():
    """Sales listed more than once (added 14 Dec 2026). Same club, same phase and same opening
    time, and either the same match (match_at) or the same title once site-name suffixes are
    removed (e.g. "Real Betis v Arsenal" vs "Real Betis Balompié v Arsenal", or "... | Athletic
    Club Website Oficial"). Fans see each copy in the club's list, and an upcoming copy can mean
    two alert emails. Reported only: the fix (merging in the engine) is for the accuracy task."""
    d = json.load(open(WINDOWS))
    items = list({x["id"]: x for x in d.get("upcoming", []) + d.get("recent", []) if x.get("id")}.values())
    groups = defaultdict(list)
    for x in items:
        if not x.get("opens_at"):
            continue
        base = (x.get("club_id"), x.get("phase"), x.get("opens_at"))
        if x.get("match_at"):
            groups[base + ("m", x["match_at"])].append(x)
        else:
            groups[base + ("t", _norm_title(x.get("match_name") or x.get("title")))].append(x)
    now = dt.datetime.now(dt.timezone.utc)
    out = []
    for g in groups.values():
        if len({x["id"] for x in g}) < 2:
            continue
        up = dt.datetime.fromisoformat(g[0]["opens_at"]) > now
        out.append({"club": g[0].get("club"), "phase": g[0].get("phase"), "opens_at": g[0]["opens_at"],
                    "upcoming": up, "ids": [x["id"] for x in g], "titles": [x.get("title") for x in g],
                    "source_urls": sorted({x.get("source_url") for x in g if x.get("source_url")})})
    return sorted(out, key=lambda r: (not r["upcoming"], r["opens_at"]))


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
        "messages": [{"role": "user", "content": "PAGE TEXT:\n" + text + "\n\nMATCHES THIS PAGE SHOULD COVER:\n" + json.dumps(claims, ensure_ascii=False)}],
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
                    return c.get("input") or {"windows": []}
            return {"windows": []}
        if r.status_code in (429, 500, 529):
            time.sleep(10 * (attempt + 1)); continue
        raise RuntimeError("API %d: %s" % (r.status_code, r.text[:300]))
    raise RuntimeError("API busy after 3 tries")


ISO = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def judge(sale, windows):
    """Verdict computed in code: does any window on the page carry our date (and time)?"""
    tz = ZoneInfo(sale.get("timezone") or "UTC")
    ours = dt.datetime.fromisoformat(sale["opens_at"]).astimezone(tz)
    day, hm = ours.strftime("%Y-%m-%d"), ours.strftime("%H:%M")
    ws = [w for w in windows if isinstance(w, dict) and isinstance(w.get("date"), str) and ISO.match(w["date"])]
    # pages often give "Wednesday 10 December" with no year and the model then guesses the year: match on month-day
    same_day = [w for w in ws if w["date"][5:] == day[5:]]  # year ignored: models guess it wrongly when the page omits it
    if same_day:
        if any(w.get("status") in ("postponed", "cancelled") for w in same_day):
            return "CHANGED", "page says %s" % same_day[0]["status"], same_day[0]
        if not sale.get("has_time") or any(not w.get("time") or w["time"] == hm for w in same_day):
            return "VERIFIED", None, same_day[0]
        return "MISMATCH", "time: ours %s, page %s (%s)" % (hm, "/".join(sorted({w["time"] for w in same_day})), sale.get("timezone")), same_day[0]
    if ws:
        return "CHECK", "our date %s not on page; page dates (MM-DD): %s" % (day, ", ".join(sorted({w["date"][5:] for w in ws})[:6])), None
    return "NOT_ON_PAGE", "page shows no dated sale", None


def main():
    if not os.environ.get("ANTHROPIC_API_KEY"):
        print("ANTHROPIC_API_KEY is not set: nothing to do.")
        return 0
    fresh = float(os.environ.get("ACC_SKIP_IF_FRESH_HOURS", "0"))
    try:
        last = dt.datetime.fromisoformat(json.load(open(os.path.join(OUT, "latest.json")))["run_at"])
        if fresh and dt.datetime.now(dt.timezone.utc) - last < dt.timedelta(hours=fresh):
            print("Already checked at %s: skipping this slot." % last.isoformat())
            return 0
    except Exception:
        pass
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
        claims = sorted({s["title"] for s in group})  # match names only: never show our dates to the model
        try:
            windows, ok = ask(text, claims, usage).get("windows", []), True
            if isinstance(windows, str):  # the model sometimes returns the list as a JSON string
                try:
                    windows = json.loads(windows)
                except Exception:
                    windows = []
            if not isinstance(windows, list):
                windows = []
        except Exception as e:
            windows, ok = [], False
            print("model error on", url, e)
        for s in group:
            verdict, detail, w = judge(s, windows) if ok else ("UNVERIFIABLE", "model error", None)
            rows.append({"id": s["id"], "club": s["club"], "title": s["title"], "phase": s.get("phase"),
                         "opens_at": s["opens_at"], "source_url": url, "verdict": verdict, "detail": detail,
                         "quote": (w or {}).get("quote"), "page_windows": windows if verdict != "VERIFIED" else None})

    now = dt.datetime.now(dt.timezone.utc)
    counts = defaultdict(int)
    for r in rows:
        counts[r["verdict"]] += 1
    checked = len(rows) - counts["UNVERIFIABLE"]
    acc = round(100.0 * counts["VERIFIED"] / checked, 1) if checked else None
    soon = lambda r: dt.datetime.fromisoformat(r["opens_at"]) <= now + dt.timedelta(hours=72)
    # a sale that already opened can no longer mislead a fan (clubs often rewrite the page after opening): not a problem
    upcoming = lambda r: dt.datetime.fromisoformat(r["opens_at"]) > now
    problems = [r for r in rows if r["verdict"] in ("MISMATCH", "CHANGED", "GONE", "NOT_ON_PAGE", "CHECK") and upcoming(r)]
    for r in problems:
        r["severity"] = "CRITICAL" if soon(r) else "HIGH"
    report = {"run_at": now.isoformat(), "model": MODEL, "window_days": DAYS, "pages": len(urls),
              "sales_checked": len(rows), "counts": dict(counts), "accuracy_pct": acc, "usage": usage,
              "problems": sorted(problems, key=lambda r: (r["severity"] != "CRITICAL", r["opens_at"])), "all": rows}
    try:
        report["duplicates"] = find_duplicates()
    except Exception as e:
        report["duplicates"] = []
        print("duplicate check failed:", e)
    os.makedirs(OUT, exist_ok=True)
    for name in ("latest.json", now.strftime("%Y-%m-%d") + ".json"):
        json.dump(report, open(os.path.join(OUT, name), "w"), ensure_ascii=False, indent=1)
    md = ["# Accuracy check %s UTC" % now.strftime("%Y-%m-%d %H:%M"),
          "Sales checked: %d on %d pages · accuracy %s%% · %s" % (len(rows), len(urls), acc, dict(counts)),
          "Tokens: %s" % usage, "", "## Problems (fix these)"]
    md += ["- **%s** %s · %s · %s · %s · %s · %s" % (r["severity"], r["verdict"], r["club"], r["title"], r.get("phase"), r.get("detail") or "", r["source_url"]) for r in report["problems"]] or ["- none"]
    dups = report["duplicates"]
    md += ["", "## Duplicates (merge these in the engine; upcoming ones first, they can send two alert emails)"]
    md += ["- %s%s · %s · %s · %d copies: %s · %s" % ("**UPCOMING** " if r["upcoming"] else "", r["club"], r["phase"], r["opens_at"], len(r["ids"]), " / ".join(t or "" for t in r["titles"]), " ".join(r["source_urls"])) for r in dups] or ["- none"]
    open(os.path.join(OUT, "latest.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))
    return 0


if __name__ == "__main__":
    sys.exit(main())
