#!/usr/bin/env python3
"""Private client pages: one unlisted page per client.

Usage:  python3 build_clients.py
Reads:  clients/*.json   (never committed to the public repo; only the fictional sample is)
Writes: client-pages/c/<token>/index.html  plus the shared assets

Each page is unlisted (not linked anywhere, noindex) and reachable only by its
link, like a shared document link. Use a long random token per client.
"""
import json
from datetime import date
from pathlib import Path

import importlib.util
ROOT = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("site_build", ROOT / "build.py")
sb = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sb)
esc, card, sec, sat_layer, PLACES, page = sb.esc, sb.card, sb.sec, sb.sat_layer, sb.PLACES, sb.page
OUT = ROOT / "client-pages"
SYM = {"GBP": "£", "USD": "$", "EUR": "€", "INR": "₹", "AED": "AED "}


def d(s):
    y, m, dd = map(int, s.split("-"))
    return date(y, m, dd)


def nice(s):
    x = d(s)
    return f"{x.day} {x.strftime('%b %Y')}"


def build_client(c):
    today = date.today()
    place = next((p for p in PLACES if p["id"] == c.get("place")), None) or next((p for p in PLACES if p["id"] == c.get("city")), None)
    rate = float(c.get("aed_per_home") or 0)
    hs = SYM.get(c.get("home_ccy", ""), "")

    def both(aed):
        s = f"AED {aed:,.0f}"
        return s + (f" <small>≈ {hs}{aed / rate:,.0f}</small>" if rate and c.get("home_ccy") != "AED" else "")

    pays = c.get("payments", [])
    paid = sum(p["amount"] for p in pays if p.get("paid"))
    total = sum(p["amount"] for p in pays)
    nxt = next((p for p in pays if not p.get("paid")), None)
    days_to_handover = (d(c["handover"]) - today).days
    days_to_next = (d(nxt["due"]) - today).days if nxt else None
    span = max(1, (d(c["handover"]) - d(c["booked"])).days)
    progress = min(100, max(0, round((today - d(c["booked"])).days / span * 100)))

    sample = '<p class="sample-note">Sample page with fictional data, for review only.</p>' if c.get("sample") else ""
    hero = card(f"""{sat_layer(place, cap=False)}
  {sample}
  <div class="chips"><span class="chip">Private page for {esc(c['client'])}</span><span class="chip">{esc(c['project'])}</span></div>
  <h1 class="display">Hello {esc(c['first_name'])}. Here is where your home stands.</h1>
  <p class="strap">{esc(c['unit'])} · {esc(c['type'])}</p>
  <div class="client-glance kpis">
    <div class="kpi tile float tilt"><span class="kl">Handover in</span><span class="kv"><b>{max(0, days_to_handover):,}</b><small>days</small></span><span class="kn">Expected {nice(c['handover'])}</span></div>
    <div class="kpi tile float tilt"><span class="kl">Paid so far</span><span class="kv"><b>{round(paid / total * 100) if total else 0}</b><small>%</small></span><span class="kn">{both(paid)}</span></div>
    <div class="kpi tile float tilt"><span class="kl">Next payment</span><span class="kv"><b>{(str(days_to_next) if days_to_next is not None and days_to_next >= 0 else 'Due') if nxt else 'None'}</b><small>{'days' if nxt and days_to_next is not None and days_to_next >= 0 else ''}</small></span><span class="kn">{(esc(nxt['label']) + ', ' + nice(nxt['due'])) if nxt else 'All paid'}</span></div>
  </div>
  <div class="build-bar" aria-label="Time from booking to handover"><i style="width:{progress}%"></i><span>Booked {nice(c['booked'])}</span><span>Handover {nice(c['handover'])}</span></div>""", "hero client-hero")

    rows = "".join(f"""<li class="{'paid' if p.get('paid') else ('due' if p is nxt else '')}"><time>{nice(p['due'])}</time><span>{esc(p['label'])}</span><b>{both(p['amount'])}</b><em>{'Paid' if p.get('paid') else ('Next' if p is nxt else 'Upcoming')}</em></li>""" for p in pays)
    schedule = sec('<h2>Your payments</h2><p class="sub">Every instalment by date. I will message you two weeks before each one is due.</p>',
                   f'<div class="tile calc-table"><ol class="sched pay">{rows}</ol></div>')
    docs = "".join(f'<li class="{"done" if x.get("done") else ""}"><i aria-hidden="true"></i>{esc(x["name"])}</li>' for x in c.get("documents", []))
    documents = sec('<h2>Your documents</h2><p class="sub">What is done and what is still to come.</p>', f'<ul class="tile docs">{docs}</ul>')
    ups = "".join(f'<li><time>{nice(u["date"])}</time><p>{esc(u["text"])}</p></li>' for u in c.get("updates", []))
    updates = sec('<h2>Updates from me</h2>', f'<ul class="watch updates">{ups}</ul>') if ups else ""
    contact = sec('<h2>Questions?</h2><p class="sub">Message me any time; I usually reply the same day.</p>',
                  f'<a class="btn" href="{sb.wa_link("Hi Nick, a question about " + c["project"] + " " + c["unit"] + ".")}">{sb.ICON_WA}<span>Message Nick on WhatsApp</span></a>')
    body = f'<div class="stack c-dxb">{hero}{schedule}{documents}{updates}{contact}</div>'
    html = page(f"{c['client']} · {c['project']} {c['unit']} · The Market Desk by Nick", "Private client page.", body, "", f"/c/{c['token']}/")
    html = html.replace('<meta name="viewport"', '<meta name="robots" content="noindex, nofollow">\n<meta name="viewport"', 1)
    html = html.replace('<link rel="canonical"', '<link rel="x-no-canonical"', 1)
    return html


def main():
    import shutil
    if OUT.exists():
        shutil.rmtree(OUT)
    shutil.copytree(sb.STATIC, OUT / "assets", ignore=shutil.ignore_patterns(".DS_Store", "reports"))
    (OUT / "assets" / "favicon.svg").write_text(sb.FAVICON, encoding="utf-8")
    n = 0
    for f in sorted((ROOT / "clients").glob("*.json")):
        c = json.loads(f.read_text(encoding="utf-8"))
        p = OUT / "c" / c["token"] / "index.html"
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(build_client(c), encoding="utf-8")
        print("built", f"/c/{c['token']}/", "for", c["client"])
        n += 1
    (OUT / "robots.txt").write_text("User-agent: *\nDisallow: /\n", encoding="utf-8")
    print(n, "client page(s) in", OUT)


if __name__ == "__main__":
    main()
