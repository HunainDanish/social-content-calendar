"""Social media content calendar: check a post plan against each platform's limits, then build
a CSV (for schedulers / spreadsheets), an .ics calendar (Google/Outlook/Apple) and a printable
HTML month view.

  check  plan.json            limits, hook length, hashtag counts, gaps, duplicates, pillar mix
  build  plan.json --outdir calendar

plan.json: [{"date": "2027-01-04", "time": "09:00", "platform": "linkedin", "pillar": "tips",
             "format": "carousel", "hook": "...", "caption": "...", "hashtags": ["a", "b"],
             "cta": "...", "visual": "brief for the image/video"}]
A CSV with the same column names also works. Standard library only.
"""
import argparse
import csv
import html
import json
import re
import sys
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

# characters: text limit, visible-before-"more" (approx), max hashtags (None = no hard limit)
LIMITS = {
    "x":         dict(text=280, fold=280, tags=None, label="X / Twitter"),
    "linkedin":  dict(text=3000, fold=210, tags=None, label="LinkedIn"),
    "instagram": dict(text=2200, fold=125, tags=5, label="Instagram"),
    "facebook":  dict(text=63206, fold=250, tags=None, label="Facebook"),
    "tiktok":    dict(text=4000, fold=100, tags=None, label="TikTok"),
    "threads":   dict(text=500, fold=500, tags=1, label="Threads"),
    "bluesky":   dict(text=300, fold=300, tags=None, label="Bluesky"),
    "youtube":   dict(text=100, fold=100, tags=None, label="YouTube Shorts title"),
    "pinterest": dict(text=500, fold=500, tags=None, label="Pinterest"),
}
ALIASES = {"twitter": "x", "ig": "instagram", "insta": "instagram", "fb": "facebook", "li": "linkedin",
           "yt": "youtube", "shorts": "youtube", "youtube shorts": "youtube", "tt": "tiktok"}
COLORS = {"x": "#111827", "linkedin": "#0a66c2", "instagram": "#d62976", "facebook": "#1877f2",
          "tiktok": "#00a3a3", "threads": "#444", "bluesky": "#1185fe", "youtube": "#e11d48", "pinterest": "#bd081c"}


def load(path):
    p = Path(path)
    if p.suffix.lower() == ".csv":
        with open(p, newline="", encoding="utf-8-sig") as f:
            posts = [dict(r) for r in csv.DictReader(f)]
    else:
        posts = json.loads(p.read_text(encoding="utf-8"))
    for i, x in enumerate(posts, 1):
        x["_n"] = i
        plat = str(x.get("platform", "")).strip().lower()
        x["platform"] = ALIASES.get(plat, plat)
        tags = x.get("hashtags") or []
        if isinstance(tags, str):
            tags = [t for t in re.split(r"[\s,]+", tags) if t]
        x["hashtags"] = ["#" + t.lstrip("#") for t in tags]
        try:
            x["_d"] = datetime.strptime(str(x["date"]).strip(), "%Y-%m-%d").date()
        except (KeyError, ValueError):
            sys.exit(f"post {i}: date must be YYYY-MM-DD")
        x["time"] = str(x.get("time") or "09:00").strip()
    posts.sort(key=lambda x: (x["_d"], x["time"]))
    return posts


def full_text(x):
    parts = [str(x.get("hook") or "").strip(), str(x.get("caption") or "").strip()]
    if x.get("cta"):
        parts.append(str(x["cta"]).strip())
    body = "\n\n".join(p for p in parts if p)
    if x["hashtags"]:
        body += "\n\n" + " ".join(x["hashtags"])
    return body


def cmd_check(a):
    posts = load(a.plan)
    errors = warns = 0
    texts = Counter()
    for x in posts:
        lim = LIMITS.get(x["platform"])
        tag = f"#{x['_n']} {x['_d']} {x['platform']}"
        if not lim:
            print(f"WARN  {tag}: unknown platform (known: {', '.join(LIMITS)})"); warns += 1
            continue
        t = full_text(x)
        n = len(t)
        if n > lim["text"]:
            print(f"ERROR {tag}: {n} chars, limit {lim['text']} ({lim['label']})"); errors += 1
        hook = str(x.get("hook") or t.split("\n")[0])
        if len(hook) > lim["fold"]:
            print(f"WARN  {tag}: hook is {len(hook)} chars; only ~{lim['fold']} show before 'more'"); warns += 1
        if lim["tags"] is not None and len(x["hashtags"]) > lim["tags"]:
            print(f"WARN  {tag}: {len(x['hashtags'])} hashtags; {lim['label']} allows/recommends {lim['tags']}"); warns += 1
        if x["platform"] in ("linkedin", "x", "threads", "bluesky") and len(x["hashtags"]) > 3:
            print(f"WARN  {tag}: {len(x['hashtags'])} hashtags - 0-3 reads better here"); warns += 1
        if not x.get("hook"):
            print(f"WARN  {tag}: no hook"); warns += 1
        if not x.get("visual") and x["platform"] in ("instagram", "tiktok", "youtube", "pinterest"):
            print(f"WARN  {tag}: visual platform but no 'visual' brief"); warns += 1
        key = re.sub(r"\W+", " ", hook.lower()).strip()
        texts[key] += 1
    for k, v in texts.items():
        if v > 1 and k:
            print(f"WARN  same hook used {v} times: '{k[:60]}'"); warns += 1
    # gaps and mix
    by_plat = defaultdict(list)
    for x in posts:
        by_plat[x["platform"]].append(x["_d"])
    for p, ds in by_plat.items():
        gaps = [(b - a_).days for a_, b in zip(ds, ds[1:])]
        if gaps and max(gaps) > 7:
            print(f"INFO  {p}: gap of {max(gaps)} days between two posts")
    pillars = Counter(str(x.get("pillar") or "none").lower() for x in posts)
    span = (posts[-1]["_d"] - posts[0]["_d"]).days + 1
    print(f"\n{len(posts)} posts over {span} days: " + ", ".join(f"{p} {len(d)}" for p, d in by_plat.items()))
    print("pillar mix: " + ", ".join(f"{k} {v / len(posts):.0%}" for k, v in pillars.most_common()))
    top = pillars.most_common(1)[0]
    if len(pillars) > 1 and top[1] / len(posts) > 0.6:
        print(f"INFO  '{top[0]}' is over 60% of posts - mix in other pillars")
    print("OK - no errors" if not errors else f"{errors} error(s), {warns} warning(s)")
    return errors


def ics_escape(s):
    return s.replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\n", "\\n")


def fold(line):
    out, b = [], line.encode("utf-8")
    while len(b) > 74:
        cut = 74
        while (b[cut] & 0xC0) == 0x80:
            cut -= 1
        out.append(b[:cut].decode("utf-8"))
        b = b[cut:]
    out.append(b.decode("utf-8"))
    return "\r\n ".join(out)


def cmd_build(a):
    posts = load(a.plan)
    out = Path(a.outdir)
    out.mkdir(parents=True, exist_ok=True)
    # CSV
    with open(out / "calendar.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["date", "time", "platform", "pillar", "format", "text", "chars", "visual", "status"])
        for x in posts:
            t = full_text(x)
            w.writerow([x["_d"].isoformat(), x["time"], x["platform"], x.get("pillar", ""), x.get("format", ""),
                        t, len(t), x.get("visual", ""), x.get("status", "draft")])
    # ICS
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//content-calendar//EN", "CALSCALE:GREGORIAN",
             f"X-WR-CALNAME:{ics_escape(a.name)}"]
    for x in posts:
        hh, mm = (x["time"].split(":") + ["00"])[:2]
        start = datetime.combine(x["_d"], datetime.min.time()).replace(hour=int(hh), minute=int(mm))
        end = start + timedelta(minutes=30)
        title = f"[{LIMITS.get(x['platform'], {}).get('label', x['platform'])}] {str(x.get('hook') or '')[:60]}"
        desc = full_text(x) + (f"\n\nVISUAL: {x['visual']}" if x.get("visual") else "")
        lines += ["BEGIN:VEVENT", f"UID:post-{x['_n']}-{x['_d']:%Y%m%d}@content-calendar", f"DTSTAMP:{stamp}",
                  f"DTSTART:{start:%Y%m%dT%H%M%S}", f"DTEND:{end:%Y%m%dT%H%M%S}",
                  fold("SUMMARY:" + ics_escape(title)), fold("DESCRIPTION:" + ics_escape(desc)), "END:VEVENT"]
    lines.append("END:VCALENDAR")
    (out / "calendar.ics").write_text("\r\n".join(lines) + "\r\n", encoding="utf-8")
    # HTML month view
    by_day = defaultdict(list)
    for x in posts:
        by_day[x["_d"]].append(x)
    months = sorted({(d.year, d.month) for d in by_day})
    parts = []
    for y, m in months:
        first = date(y, m, 1)
        start = first - timedelta(days=first.weekday())
        cells = []
        d = start
        while True:
            items = "".join(
                f'<div class="p" style="border-color:{COLORS.get(x["platform"], "#888")}"><b>{html.escape(x["time"])} '
                f'{html.escape(x["platform"])}</b> <i>{html.escape(str(x.get("pillar", "")))}</i><br>{html.escape(str(x.get("hook") or "")[:110])}</div>'
                for x in by_day.get(d, []))
            cells.append(f'<td class="{"o" if d.month != m else ""}"><span class="n">{d.day}</span>{items}</td>')
            d += timedelta(days=1)
            if d.weekday() == 0 and (d.month != m or d.year != y) and d > first:
                break
        rows = "".join("<tr>" + "".join(cells[i:i + 7]) + "</tr>" for i in range(0, len(cells), 7))
        parts.append(f"<h2>{first:%B %Y}</h2><table><tr>" + "".join(f"<th>{w}</th>" for w in
                     ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")) + f"</tr>{rows}</table>")
    legend = " ".join(f'<span class="lg" style="background:{COLORS[p]}">{LIMITS[p]["label"]}</span>'
                      for p in dict.fromkeys(x["platform"] for x in posts) if p in COLORS)
    detail = "".join(
        f'<article><h3>{x["_d"]:%a %d %b} · {html.escape(x["time"])} · {html.escape(x["platform"])}'
        f' · {html.escape(str(x.get("format", "")))}</h3><pre>{html.escape(full_text(x))}</pre>'
        + (f'<p class="v"><b>Visual:</b> {html.escape(str(x["visual"]))}</p>' if x.get("visual") else "") + "</article>"
        for x in posts)
    page = f"""<!doctype html><meta charset="utf-8"><title>{html.escape(a.name)}</title>
<style>body{{font:14px system-ui,Segoe UI,sans-serif;margin:28px;color:#111}}h1{{margin:0 0 6px}}
table{{border-collapse:collapse;width:100%;table-layout:fixed;margin-bottom:28px}}th{{background:#f3f4f6;padding:6px;font-size:12px}}
td{{border:1px solid #e5e7eb;vertical-align:top;height:110px;padding:4px}}td.o{{background:#fafafa;color:#bbb}}
.n{{font-size:12px;color:#6b7280}}.p{{border-left:4px solid;padding:3px 5px;margin:3px 0;background:#f9fafb;font-size:11.5px;line-height:1.3;overflow-wrap:anywhere}}
.lg{{color:#fff;padding:2px 8px;border-radius:9px;font-size:12px;margin-right:4px}}
article{{border-top:1px solid #e5e7eb;padding:10px 0;break-inside:avoid}}pre{{white-space:pre-wrap;font:13px/1.45 system-ui,sans-serif;margin:6px 0}}
.v{{color:#4b5563;font-size:13px}}@media print{{body{{margin:8mm}}}}</style>
<h1>{html.escape(a.name)}</h1><p>{len(posts)} posts · {legend}</p>{''.join(parts)}<h2>All posts</h2>{detail}"""
    (out / "calendar.html").write_text(page, encoding="utf-8")
    print(f"wrote {out / 'calendar.csv'}, calendar.ics ({len(posts)} events), calendar.html")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("check"); p.add_argument("plan"); p.set_defaults(fn=cmd_check)
    p = sub.add_parser("build"); p.add_argument("plan"); p.add_argument("--outdir", default="calendar")
    p.add_argument("--name", default="Content calendar"); p.set_defaults(fn=cmd_build)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
