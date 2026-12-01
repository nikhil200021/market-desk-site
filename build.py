#!/usr/bin/env python3
"""Build The Market Desk by Nick into ./site

Usage:  python3 build.py
        python3 build.py --from-html OLD/public/index.html --reports OLD/public/reports \\
                         --launch-img OLD/launch-img --out /path/to/site
        (the second form is what the Friday routine uses: it reads the editions and
        launches straight out of the page its own pipeline builds)
Reads:  data/editions.json  (one object per edition, any order)
        data/launches.json  ({"updated": "...", "dubai": [...], "abudhabi": [...]})
        src/static/         (css, js, fonts, images, reports/*.pdf)
Writes: site/  (deploy this folder to Netlify)

Every page opens straight into a report, laid out as a stack of cards. A few cards
in, the reading is interrupted by the report form; the cards after it stay softly
locked until the visitor leaves their details (then the PDF downloads).
"""
import argparse
import hashlib
import html
import json
import re
import shutil
from datetime import date
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "site"
STATIC = ROOT / "src" / "static"
WA = "971507615216"
SITE_URL = "https://marketdeskbynick.netlify.app"
VER = hashlib.sha1((STATIC / "site.css").read_bytes() + (STATIC / "site.js").read_bytes()).hexdigest()[:8]

CITY = {
    "dubai": {"name": "Dubai", "cls": "c-dxb"},
    "abudhabi": {"name": "Abu Dhabi", "cls": "c-auh"},
}


def esc(s):
    return html.escape(str(s if s is not None else ""), quote=True)


def d_parse(s):
    y, m, d = map(int, s.split("-"))
    return date(y, m, d)


def short_date(s):
    d = d_parse(s)
    return f"{d.day} {d.strftime('%b')}"


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def ed_url(e):
    return f"/editions/{e['city']}-{e['date']}/"


def first_sentence(t):
    m = re.match(r"(.+?[.!?])(\s|$)", t)
    return m.group(1) if m else t


def wa_link(text):
    return f"https://wa.me/{WA}?text={quote(text)}"


def svg_chart(svg):
    return svg.replace("<svg ", '<svg role="img" class="chart" ', 1)


def read_minutes(e):
    words = len(re.findall(r"\w+", " ".join([e.get("take", ""), e.get("wide_d", ""), e.get("wide_cap", "")] +
                                          [s.get("d", "") for s in e.get("small", [])])))
    return max(2, round(words / 180) + 2)


RATES = json.loads((ROOT / "data" / "rates.json").read_text(encoding="utf-8")) if (ROOT / "data" / "rates.json").exists() else {}
PLACES = json.loads((ROOT / "data" / "places.json").read_text(encoding="utf-8")) if (ROOT / "data" / "places.json").exists() else []
SAT_CREDIT = "Satellite: Sentinel-2 cloudless 2016 by EOX IT Services GmbH (s2maps.eu), CC BY 4.0, contains modified Copernicus Sentinel data 2016 & 2017"


def pick_place(e):
    """The place a report talks about most; the city view when it names none."""
    text = " ".join([e.get("title", ""), e.get("badge_d", ""), e.get("take", ""), e.get("wide_t", ""), e.get("wide_d", "")] +
                    [k.get("label", "") + " " + k.get("note", "") for k in e.get("kpis", [])]).lower()
    best, score = None, 0
    for p in PLACES:
        if p["city"] != e.get("city") or not p.get("keys"):
            continue
        s = sum(text.count(k) for k in p["keys"])
        if s > score:
            best, score = p, s
    if not best:
        best = next((p for p in PLACES if p["id"] == e.get("city")), None)
    return best


def sat_layer(place, cap=True):
    if not place or not place.get("tiles"):
        return ""
    imgs = "".join(f'<img src="/assets/{t}" alt="" width="256" height="256" decoding="async">' for t in place["tiles"])
    caption = f'<span class="sat-cap">{esc(place["name"])} · satellite, 2016</span>' if cap else ""
    return f'<div class="sat" aria-hidden="true"><div class="sat-grid" style="--cols:{place["cols"]};--rows:{place["rows"]}">{imgs}</div></div>{caption}'


def chart_pairs(svg):
    """(label, value) pairs from an edition chart, in drawing order."""
    labels = re.findall(r'class="cl"[^>]*>([^<]+)<', svg)
    values = re.findall(r'class="cv"[^>]*>([^<]+)<', svg)
    out = []
    for l, v in zip(labels, values):
        try:
            out.append((html.unescape(l), html.unescape(v), float(re.sub(r"[^0-9.]", "", v) or "nan")))
        except ValueError:
            pass
    return [x for x in out if x[2] == x[2] and x[2] > 0]


def skyline(e):
    pairs = chart_pairs(e.get("wide_svg", ""))
    if len(pairs) < 2:
        return ""
    top = max(v for _, _, v in pairs)
    bars = "".join(f'<li style="--h:{max(6, round(v / top * 100))}%;--i:{i}"><span class="bv">{esc(raw)}</span><i></i><span class="bl">{esc(l)}</span></li>'
                   for i, (l, raw, v) in enumerate(pairs))
    return f'<ol class="skyline" aria-hidden="true">{bars}</ol>'


def ticker(e):
    items = "".join(f'<span class="tk"><b>{esc(k["label"])}</b>{esc(k["val"])}<small>{esc(k["unit"])}</small><em>{esc(k["sub"])}</em></span>' for k in e.get("kpis", []))
    items += "".join(f'<span class="tk"><b>Watch</b>{esc(a)}<em>{esc(b)}</em></span>' for a, b in e.get("watch", []))
    return f'<div class="ticker" aria-hidden="true"><div class="tk-track">{items}{items}</div></div>'


ICON_WA = '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2Zm0 18.2a8.2 8.2 0 0 1-4.2-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2Zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8-.2-.1-.4-.1-.6.1l-.8 1c-.1.2-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.3-.4.3-.4.8-1.4.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 0 0-.7.3 3 3 0 0 0-.9 2.2 5.2 5.2 0 0 0 1.1 2.7 11.8 11.8 0 0 0 4.5 4c1.7.7 2.3.8 3.2.6.5-.1 1.5-.6 1.7-1.2.2-.6.2-1.1.2-1.2-.1-.1-.3-.2-.5-.3Z"/></svg>'
ICON_ARROW = '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" d="M5 12h14M13 6l6 6-6 6"/></svg>'
ICON_LEFT = '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" d="M19 12H5M11 6l-6 6 6 6"/></svg>'
ICON_DL = '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" d="M12 4v11m0 0 4.5-4.5M12 15l-4.5-4.5M5 19h14"/></svg>'
ICON_LOCK = '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" d="M7 11V8a5 5 0 0 1 10 0v3M6 11h12v9H6z"/></svg>'
ICON_DOWN = '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" d="M12 5v14m0 0 6-6m-6 6-6-6"/></svg>'


PULSE = """<div class="pulse" aria-hidden="true"><svg viewBox="0 0 1000 260" preserveAspectRatio="none"><defs><linearGradient id="pl" x1="0" x2="1"><stop offset="0" stop-color="#3F72F2" stop-opacity="0"/><stop offset=".35" stop-color="#6E97FF"/><stop offset="1" stop-color="#DCE6FF"/></linearGradient><linearGradient id="pa" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3F72F2" stop-opacity=".35"/><stop offset="1" stop-color="#3F72F2" stop-opacity="0"/></linearGradient></defs><path class="ar" d="M0 230 C90 222 140 200 210 206 S330 168 400 176 S520 120 590 132 S700 96 770 88 S880 60 940 44 L1000 30 L1000 260 L0 260Z"/><path class="ln" d="M0 230 C90 222 140 200 210 206 S330 168 400 176 S520 120 590 132 S700 96 770 88 S880 60 940 44 L1000 30"/><circle class="dot" cx="1000" cy="30" r="4"/></svg></div>"""


# ------------------------------------------------------------------ layout
def page(title, desc, body, current="", path="/", report=False):
    nav = [("/editions/", "Reports", "editions"), ("/launches/", "Launches", "launches"), ("/calculator/", "Calculator", "calculator"), ("/#about", "About", "about")]
    links = "".join(f'<a href="{h}"{" aria-current=page" if k == current else ""}>{t}</a>' for h, t, k in nav)
    progress = '<div class="progress" aria-hidden="true"><i></i></div>' if report else ""
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:type" content="website">
<meta property="og:url" content="{SITE_URL}{path}">
<meta property="og:image" content="{SITE_URL}/assets/img/nick.jpg">
<meta name="theme-color" content="#050913">
<link rel="canonical" href="{SITE_URL}{path}">
<link rel="preload" href="/assets/fonts/cormorant-garamond-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/assets/fonts/inter-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/site.css?v={VER}">
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
<script>document.documentElement.classList.add('js')</script>
</head>
<body>
<div class="sky" aria-hidden="true"><i class="g1"></i><i class="g2"></i><i class="g3"></i><span class="grain"></span></div>
<header class="top">
  {progress}
  <div class="wrap">
    <a class="brand" href="/"><span class="mark" aria-hidden="true">M</span><span class="bt"><b>The Market Desk</b><i>by Nick</i></span></a>
    <nav aria-label="Main">{links}</nav>
    <a class="btn btn-sm" href="{wa_link("Hi Nick, I saw your market desk and would like to talk about investing in the UAE.")}" aria-label="Talk to Nick on WhatsApp">{ICON_WA}<span>Talk to Nick</span></a>
  </div>
</header>
<main>
{body}
</main>
<footer class="foot">
  <div class="wrap">
    <div class="foot-grid">
      <div>
        <a class="brand" href="/"><span class="mark" aria-hidden="true">M</span><span class="bt"><b>The Market Desk</b><i>by Nick</i></span></a>
        <p>Dubai and Abu Dhabi property, read from what is actually registered and announced. By Nikhil Suryakanth, Investment Consultant at Ownerss.</p>
      </div>
      <div>
        <h3>Read</h3>
        <ul><li><a href="/editions/#dubai">Dubai reports</a></li><li><a href="/editions/#abudhabi">Abu Dhabi reports</a></li><li><a href="/launches/">Upcoming launches</a></li></ul>
      </div>
      <div>
        <h3>Talk to Nick</h3>
        <ul><li><a href="{wa_link("Hi Nick, I'd like to book a private consultation with you. When would suit?")}">WhatsApp +971 50 761 5216</a></li><li><a href="/#report">Get the latest report</a></li></ul>
      </div>
    </div>
    <p class="fine">© {date.today().year} The Market Desk by Nick. Market commentary for information only, not financial advice. Figures are drawn from the published sources named in each report and dated accordingly. Abu Dhabi freehold for foreign owners applies only in designated investment zones; confirm the designation for any specific property. {SAT_CREDIT}.</p>
  </div>
</footer>
<script src="/assets/site.js?v={VER}" defer></script>
</body>
</html>
"""


# ------------------------------------------------------------------ report cards
def card(inner, cls="", attrs=""):
    return f'<section class="card reveal {cls}"{attrs}>{inner}</section>'


def sec(head, body, cls="", attrs=""):
    """An open band on the background: heading on the left, content on the right."""
    return card(f'<div class="sh">{head}</div><div class="sb">{body}</div>', f"sec {cls}", attrs)


def kpi_tile(k, extra=""):
    return f"""<div class="kpi tile float tilt{extra}" style="--k:{esc(k.get('col', '#8FB4FF'))}">
  <span class="kl">{esc(k['label'])}</span>
  <span class="kv"><b data-count="{esc(k['val'])}">{esc(k['val'])}</b><small>{esc(k['unit'])}</small></span>
  <span class="ks">{esc(k['sub'])}</span>
  <span class="kn">{esc(k['note'])}</span>
</div>"""


def hero_card(e):
    c = CITY[e["city"]]
    k = e["kpis"][0]
    place = pick_place(e)
    return card(f"""
  {sat_layer(place)}
  <span class="ghost-fig" aria-hidden="true">{esc(k['val'])}<small>{esc(k['unit'])}</small></span>
  <div class="chips"><span class="chip city {c['cls']}">{c['name']}</span>{f'<span class="chip">{esc(place["name"])}</span>' if place and place.get("keys") else ""}<span class="chip"><time datetime="{e['date']}">{esc(e['datelong'])}</time></span><span class="chip ghost">{read_minutes(e)} min read</span></div>
  <h1 class="display">{esc(e['title'])}</h1>
  <p class="strap">{esc(e['badge_d'])}</p>
  <div class="hero-cols">
    <div class="read"><p>{esc(e['take'])}</p>
      <div class="byline"><img src="/assets/img/nick.jpg" alt="" width="48" height="48"><div><b>Nick</b><span>Investment Consultant, Ownerss</span></div></div>
    </div>
    <aside class="hero-aside" aria-label="Headline figure">
      <div class="tile float tilt glance"><span class="kl">{esc(k['label'])}</span><span class="kv"><b data-count="{esc(k['val'])}">{esc(k['val'])}</b><small>{esc(k['unit'])}</small></span><span class="kn">{esc(k['sub'])}</span></div>
      <a class="cue" href="#numbers">Keep reading {ICON_DOWN}</a>
    </aside>
  </div>
  {skyline(e) or PULSE}""", "hero") + ticker(e)


def numbers_card(e):
    tiles = "".join(kpi_tile(k) for k in e["kpis"])
    return sec('<h2>The numbers</h2><p class="sub">The figures behind today\'s read, as published.</p>',
               f'<div class="kpis">{tiles}</div>', "numbers", ' id="numbers"')


def chart_card(e):
    legend = "".join(f'<li><i style="--c:{esc(col)}"></i>{esc(lbl)}</li>' for col, lbl in e.get("legend", []))
    return sec(f'<h2>{esc(e["wide_t"])}</h2><p class="sub">{esc(e["wide_d"])}</p>',
               f"""<div class="tile chart-tile"><ul class="legend">{legend}</ul>
<div class="chart-d">{svg_chart(e['wide_svg'])}</div>
<div class="chart-m">{svg_chart(e.get('wide_mob') or e['wide_svg'])}</div>
<p class="cap">{esc(e['wide_cap'])}</p></div>""", "chartcard stacked")


def gate_card(label, pdf=None, form="report-request", heading="The full report continues.",
              sub=None, button="Send me the full report", extra_hidden="", anchor="report", cover=None,
              perks=("Every chart and source", "New reports as they land", "No spam, reply STOP any time")):
    if sub is None:
        sub = ("You have read the summary. The full PDF has every chart, the sources behind each figure, and what I would do next. It is free."
               if pdf else "Leave your details and I will send you this report, usually the same day. It is free.")
    pdf_attr = f' data-pdf="/assets/{esc(pdf)}"' if pdf else ""
    done_dl = (f'<a class="btn" href="/assets/{esc(pdf)}" download>{ICON_DL}<span>Download the full report</span></a>' if pdf else "")
    done_text = ("Your report is downloading, and the rest of this page is now open. I will send you new reports as they land."
                 if pdf else ("Thank you. I will send you the details on WhatsApp or email, usually the same day." if form == "launch-interest"
                              else "Thank you. The rest of this page is now open, and I will send you the report on WhatsApp or email, usually the same day."))
    cc = "".join(f'<option value="{c}"{" selected" if c == "+971" else ""}>{n} {c}</option>' for n, c in [
        ("UAE", "+971"), ("UK", "+44"), ("India", "+91"), ("US/CA", "+1"), ("KSA", "+966"), ("Qatar", "+974"),
        ("Kuwait", "+965"), ("Bahrain", "+973"), ("Oman", "+968"), ("Pakistan", "+92"), ("Russia", "+7"),
        ("China", "+86"), ("Singapore", "+65"), ("Germany", "+49"), ("France", "+33"), ("S. Africa", "+27"),
        ("Australia", "+61"), ("Nigeria", "+234")])
    return f"""<section class="card reveal gate" id="{anchor}"{pdf_attr}>
  <div class="gate-glow" aria-hidden="true"></div>
  <div class="gate-copy">
    {cover or ""}
    <h2 class="display-2">{esc(heading)}</h2>
    <p>{esc(sub)}</p>
    <ul class="perks">{"".join(f"<li>{esc(p)}</li>" for p in perks)}</ul>
  </div>
  <form class="tile form-tile" name="{form}" method="POST" action="/thanks/" data-netlify="true" netlify-honeypot="company">
    <input type="hidden" name="form-name" value="{form}">
    <input type="hidden" name="report" value="{esc(label)}">
    {extra_hidden}
    <input type="hidden" name="phone" value="">
    <p class="hp" aria-hidden="true"><label>Company <input name="company" tabindex="-1" autocomplete="off"></label></p>
    <label class="field"><span>Name</span><input name="name" required autocomplete="name" placeholder="Your full name"></label>
    <div class="field"><span id="ph-{anchor}">Phone or WhatsApp</span>
      <div class="phone"><select name="cc" aria-label="Country code">{cc}</select><input name="num" type="tel" required autocomplete="tel-national" inputmode="tel" placeholder="50 123 4567" pattern="[0-9 ()\\-]{{5,16}}" aria-labelledby="ph-{anchor}"></div>
    </div>
    <label class="field"><span>Email</span><input name="email" type="email" required autocomplete="email" placeholder="you@example.com"></label>
    <label class="consent"><input type="checkbox" name="consent" value="yes" required><span>Nick may contact me about this and future market updates.</span></label>
    <button class="btn btn-lg" type="submit">{esc(button)} {ICON_ARROW}</button>
    <p class="form-err" role="alert" data-msg="That did not go through. Check your connection and try again, or message Nick on WhatsApp.">That did not go through. Check your connection and try again, or message Nick on WhatsApp.</p>
  </form>
  <div class="done" aria-live="polite">
    <h3 class="display-2">Thank you.</h3>
    <p>{done_text}</p>
    <div class="done-actions">{done_dl}<a class="btn btn-ghost" href="{wa_link('Hi Nick, I just requested ' + label + ' from your market desk.')}">{ICON_WA}<span>Message Nick</span></a></div>
  </div>
</section>"""


def locked_zone(e):
    smalls = "".join(f'<figure class="tile small tilt"><h3>{esc(s["t"])}</h3><p class="sub">{esc(s["d"])}</p>{svg_chart(s["svg"])}</figure>' for s in e.get("small", []))
    watch = "".join(f'<li><span class="n" aria-hidden="true"></span><div><b>{esc(a)}</b><span>{esc(b)}</span></div></li>' for a, b in e.get("watch", []))
    return f"""<div class="locked-zone" data-lock>
  {sec('<h2>The detail</h2><p class="sub">Four more charts from this report.</p>', f'<div class="smalls">{smalls}</div>', 'detail')}
  {sec('<h2>What I am watching next</h2>', f'<ul class="watch">{watch}</ul>', 'watchcard')}
  <a class="unlock-pill" href="#report">{ICON_LOCK}<span>Get the full report to open this section</span></a>
</div>"""


def cover_html(e):
    c = CITY[e["city"]]
    return (f'<div class="cover" aria-hidden="true"><i></i><i></i><b><small>The Market Desk · {c["name"]}</small>'
            f'<span><strong>{esc(e["title"])}</strong><u></u></span><em>{esc(e["datelong"])}</em></b></div>')


def report_flow(e, pdf):
    c = CITY[e["city"]]
    return (hero_card(e) + numbers_card(e) + chart_card(e) +
            gate_card(f"{c['name']} report, {e['datelong']}", pdf, cover=cover_html(e)) + locked_zone(e))


def neighbours_card(prev_e, next_e, city):
    def link(x, cls, word, icon_left):
        if not x:
            return '<span class="np-empty"></span>'
        inner = f'<small>{word}</small><b>{esc(x["title"])}</b><span>{short_date(x["date"])}</span>'
        return f'<a class="np tile {cls}" href="{ed_url(x)}">{ICON_LEFT if icon_left else ""}<span class="np-t">{inner}</span>{"" if icon_left else ICON_ARROW}</a>'
    return card(f'<nav class="neighbours" aria-label="{CITY[city]["name"]} reports">{link(prev_e, "pv", "Previous report", True)}{link(next_e, "nx", "Next report", False)}</nav>', "plain")


def launch_tile(x, city):
    s = x["status"]
    now = " now" if s.lower().startswith(("now", "just")) else ""
    img = f'<img src="/assets/{esc(x["img"])}" alt="" loading="lazy" width="640" height="440">' if x.get("img") else ""
    price = x["price"] if len(x["price"]) < 30 else "Pricing on request"
    return f"""<a class="ltile tile tilt" href="/launches/{slug(x['name'])}/">
  <span class="lph">{img}</span>
  <span class="lbody"><span class="chips"><span class="chip status{now}">{esc(s)}</span><span class="chip">{CITY[city]['name']}</span></span>
  <b class="lname">{esc(x['name'])}</b><span class="ldev">{esc(x['dev'])} · {esc(x['tag'])}</span><span class="lprice">{esc(price)}</span></span>
</a>"""


# ------------------------------------------------------------------ pages
def build_edition(e, eds_city, i):
    c = CITY[e["city"]]
    prev_e = eds_city[i - 1] if i > 0 else None
    next_e = eds_city[i + 1] if i + 1 < len(eds_city) else None
    body = f"""<div class="stack {c['cls']}">
  <a class="back reveal" href="/editions/">{ICON_LEFT}<span>All reports</span></a>
  {report_flow(e, e.get('pdf'))}
  {neighbours_card(prev_e, next_e, e['city'])}
</div>"""
    title = f"{e['title']} · {c['name']} report, {short_date(e['date'])} {d_parse(e['date']).year} · The Market Desk by Nick"
    return page(title, first_sentence(e["take"]), body, "editions", ed_url(e), report=True)


def build_home(eds, launches):
    latest = eds[0]
    c = CITY[latest["city"]]
    other_city = "abudhabi" if latest["city"] == "dubai" else "dubai"
    other = next((e for e in eds if e["city"] == other_city), None)
    same = [e for e in eds if e["city"] == latest["city"]]

    other_html = ""
    if other:
        oc = CITY[other_city]
        k = other["kpis"][0]
        other_html = sec(f"""<div class="chips"><span class="chip city {oc['cls']}">{oc['name']}</span><span class="chip">{esc(other['datelong'])}</span></div>
  <h2 class="display-2"><a href="{ed_url(other)}">{esc(other['title'])}</a></h2>
  <p class="sub">{esc(first_sentence(other['take']))}</p>
  <a class="link" href="{ed_url(other)}">Read the {oc['name']} report {ICON_ARROW}</a>""",
            f"""<div class="kpis">{''.join(kpi_tile(x) for x in other['kpis'][:2])}</div>""", f"teaser {oc['cls']}")

    all_l = [(x, "dubai") for x in launches.get("dubai", [])] + [(x, "abudhabi") for x in launches.get("abudhabi", [])]
    tiles = "".join(launch_tile(x, k) for x, k in all_l)
    launches_html = sec(f"""<h2>Upcoming launches</h2><p class="sub">New projects worth knowing about in Dubai and Abu Dhabi. Updated {esc(launches.get('updated', ''))}.</p><a class="link" href="/launches/">All {len(all_l)} launches {ICON_ARROW}</a>""",
        f"""<div class="rail" role="region" tabindex="0" aria-label="Upcoming launches">{tiles}</div>""", "launches stacked")

    recent = "".join(f'<li><a href="{ed_url(e)}"><time>{short_date(e["date"])}</time><span class="chip city {CITY[e["city"]]["cls"]}">{CITY[e["city"]]["name"]}</span><b>{esc(e["title"])}</b>{ICON_ARROW}</a></li>' for e in eds[1:9])
    recent_html = sec(f"""<h2>Recent reports</h2><p class="sub">Every report is dated and sourced.</p><a class="link" href="/editions/">All {len(eds)} reports {ICON_ARROW}</a>""", f'<ul class="list">{recent}</ul>', "recent")

    about_html = card(f"""<div class="about">
  <figure class="portrait tilt"><img src="/assets/img/nick.jpg" alt="Nick, investment consultant at Ownerss" loading="lazy" width="640" height="800"></figure>
  <div>
    <h2 class="display-2">I read the market from the developer's side.</h2>
    <p class="lede">For four years I worked inside some of Dubai's biggest developers, including Sobha, Binghatti and BnW. I've seen how launches are priced, how payment plans are built and what really happens to a unit between launch day and handover.</p>
    <p>Today I bring that inside view to investors directly as an investment consultant at Ownerss. My job is to put your capital into the right project, at the right entry, with a clear exit in mind. Just as often, it's steering you away from the ones that only look good in a brochure.</p>
    <div class="facts">
      <div class="tile float tilt"><b>AED 353.5M+</b><span>Capital consulted</span></div>
      <div class="tile float tilt"><b>10+</b><span>Nationalities</span></div>
      <div class="tile float tilt"><b>4 years</b><span>In Dubai real estate</span></div>
    </div>
    <a class="btn" href="{wa_link("Hi Nick, I'd like to book a private consultation with you. When would suit?")}">{ICON_WA}<span>Book a private consultation</span></a>
  </div>
</div>""", "aboutcard", ' id="about"')

    body = f"""<div class="stack {c['cls']}">
  {report_flow(latest, latest.get('pdf'))}
  {neighbours_card(same[1] if len(same) > 1 else None, None, latest['city'])}
  {other_html}
  {launches_html}
  {about_html}
  {recent_html}
</div>"""
    return page("The Market Desk by Nick · Dubai & Abu Dhabi property, read properly",
                "Nick reads what is actually registered and announced in Dubai and Abu Dhabi property and turns it into a short, sourced report for investors.",
                body, "home", "/", report=True)


def build_editions_index(eds):
    groups, month = [], None
    for e in eds:
        m = d_parse(e["date"]).strftime("%B %Y")
        if m != month:
            groups.append((m, []))
            month = m
        groups[-1][1].append(e)
    out = []
    for m, lst in groups:
        rows = "".join(f'''<li data-city="{e['city']}"><a href="{ed_url(e)}"><time datetime="{e['date']}"><b>{d_parse(e['date']).day}</b>{d_parse(e['date']).strftime('%b')}</time><span class="chip city {CITY[e['city']]['cls']}">{CITY[e['city']]['name']}</span><span class="lt"><b>{esc(e['title'])}</b><span>{esc(first_sentence(e['take']))}</span></span>{ICON_ARROW}</a></li>''' for e in lst)
        out.append(sec(f'<h2>{m.split()[0]}</h2><p class="sub">{m.split()[1]} · {len(lst)} reports</p>', f'<ul class="list big">{rows}</ul>', "month"))
    body = f"""<div class="stack">
  {card(sat_layer(next((p for p in PLACES if p["id"] == "dubai"), None), cap=False) + f'''<h1 class="display">Every report.</h1><p class="lede">{len(eds)} sourced reads on the Dubai and Abu Dhabi markets, newest first. What was registered or announced, what it means, and the numbers behind it.</p>
  <div class="tabs" role="group" aria-label="Filter by city"><button class="tab" type="button" data-city-tab="all" aria-pressed="true">All</button><button class="tab" type="button" data-city-tab="dubai" aria-pressed="false">Dubai</button><button class="tab" type="button" data-city-tab="abudhabi" aria-pressed="false">Abu Dhabi</button></div>''', 'hero')}
  {''.join(out)}
</div>"""
    return page("All reports · The Market Desk by Nick", "Every Dubai and Abu Dhabi market report, newest first.", body, "editions", "/editions/")


def build_launches_index(launches):
    secs = []
    for key in CITY:
        lst = launches.get(key, [])
        if lst:
            secs.append(sec(f'<h2>{CITY[key]["name"]}</h2><p class="sub">{len(lst)} projects</p>', f'<div class="lgrid">{"".join(launch_tile(x, key) for x in lst)}</div>', "launches"))
    body = f"""<div class="stack">
  {card(sat_layer(next((p for p in PLACES if p["id"] == "abudhabi"), None), cap=False) + f'<h1 class="display">Upcoming launches.</h1><p class="lede">New and upcoming projects in Dubai and Abu Dhabi worth knowing about. Pricing is often on request before launch; ask and I will send what the developer has released. Updated {esc(launches.get("updated", ""))}.</p>', 'hero')}
  {''.join(secs)}
</div>"""
    return page("Upcoming launches · The Market Desk by Nick", "New and upcoming property launches in Dubai and Abu Dhabi.", body, "launches", "/launches/")


def build_launch(x, city):
    c = CITY[city]
    pm = re.search(r"([0-9]+(?:\.[0-9]+)?)\s*(m|M|bn)", x.get("price", ""))
    cprice = int(float(pm.group(1)) * (1e9 if pm.group(2) == "bn" else 1e6)) if pm else ""
    calc_link = f'<a class="link" href="/calculator/?price={cprice}&amp;e={"auh" if city == "abudhabi" else "dxb-off"}">Work out the full cost {ICON_ARROW}</a>'
    m = x.get("map") or {}
    ll = f"{m.get('lat')},{m.get('lng')}" if m.get("lat") else ""
    mapcard = ""
    if ll:
        q = "q" if m.get("pin") else "ll"
        note = {"area": "Approximate area.", "tbc": "Location to be confirmed."}.get(x.get("acc"), "Plot position from published material.")
        mapcard = sec(f"""<h2>Where it sits</h2><p class="sub">{note} <a href="https://www.google.com/maps/search/?api=1&amp;query={ll}">Open in Google Maps</a></p>""", f"""<div class="mapbox tile"><iframe title="Map of {esc(x['name'])}" loading="lazy" referrerpolicy="no-referrer-when-downgrade" src="https://maps.google.com/maps?{q}={ll}&amp;z={m.get('z', 13)}&amp;t=k&amp;hl=en&amp;output=embed"></iframe></div>""")
    img = f'<img src="/assets/{esc(x["img"])}" alt="{esc(x["name"])}, {esc(x["tag"])}" width="1200" height="800">' if x.get("img") else ""
    s = x["status"]
    now = " now" if s.lower().startswith(("now", "just")) else ""
    essentials = sec('<h2>The essentials</h2>' + calc_link + '<p class="sub">I check every launch against the developer\'s delivery record, the payment plan and what similar units resell for. Ask and I will send you my read on this one, not just the brochure.</p>',
                     f'''<dl class="specs"><div class="tile tilt"><dt>Developer</dt><dd>{esc(x['dev'])}</dd></div><div class="tile tilt"><dt>Location</dt><dd>{esc(x['loc'])}</dd></div><div class="tile tilt"><dt>Type</dt><dd>{esc(x['type'])}</dd></div><div class="tile tilt"><dt>Price</dt><dd>{esc(x['price'])}</dd></div></dl>''')
    src_line = (f'<p class="cap">Source: <a href="{esc(x["_src"][1])}">{esc(x["_src"][0])}</a></p>' if x.get('_src') else '')
    hidden = f'<input type="hidden" name="project" value="{esc(x["name"])}">'
    body = f"""<div class="stack">
  <a class="back reveal" href="/launches/">{ICON_LEFT}<span>All launches</span></a>
  {card(f'''<div class="lhero-ph">{img}</div><div class="lhero-body"><div class="chips"><span class="chip status{now}">{esc(s)}</span><span class="chip">{c['name']}</span></div>
  <h1 class="display">{esc(x['name'])}</h1><p class="lede">{esc(x['note'])}</p>{src_line}</div>''', 'lhero')}
  {essentials}
  {mapcard}
  {gate_card(f"Launch details: {x['name']}", None, form="launch-interest", heading="Get the details first.", sub="Floor plans, pricing and the payment plan as soon as they are released, plus my honest read on the project.", button="Send me the details", extra_hidden=hidden, perks=("Floor plans and payment plan when released", "My read on the developer's delivery record", "No spam, reply STOP any time"))}
</div>"""
    return page(f"{x['name']} by {x['dev']} · Upcoming launch · The Market Desk by Nick",
                f"{x['name']} by {x['dev']}, {x['loc']}. {x['note']}", body, "launches", f"/launches/{slug(x['name'])}/")


def build_calculator():
    def num(name, label, value, step="any", suffix="", hint=""):
        em = f"<em>{suffix}</em>" if suffix else ""
        sm = f"<small>{hint}</small>" if hint else ""
        return (f'<label class="field"><span>{label}</span><div class="unit"><input type="number" inputmode="decimal" name="{name}" value="{value}" step="{step}" min="0">'
                f'{em}</div>{sm}</label>')
    hero = card('<h1 class="display">What it really costs.</h1><p class="lede">Put in the price and the payment plan. See every fee, each instalment by date, the yield, and all of it in your own currency. Fees, loan limits and bank rates come from the published sources listed below, dated; I confirm the exact numbers for your unit before you commit.</p>', 'hero')
    fields = "".join([
        num("price", "Price", 2500000, "1000", "AED"),
        num("size", "Size", 1200, "1", "sq ft"),
        num("booking", "On booking", 10, "1", "%"),
        num("during", "During construction", 50, "1", "%", "Spread evenly over the months below"),
        num("months", "Construction period", 30, "1", "months"),
        num("handover", "On handover", 40, "1", "%"),
        num("post", "After handover", 0, "1", "%", "Post-handover plans only"),
        num("postMonths", "Paid over", 0, "1", "months"),
        num("rent", "Expected annual rent", 180000, "1000", "AED", "Ask me for real rents in the building"),
        num("service", "Service charge", 18, "0.5", "AED / sq ft / yr"),
        num("fee", "Registration fee", 4, "0.1", "%", "Dubai 4%, sometimes waived by the developer. Abu Dhabi 2%"),
        '<label class="field"><span>Show in</span><select name="ccy"><option>AED</option><option>GBP</option><option>USD</option><option>INR</option><option>EUR</option></select></label>',
    ])
    ltv = num("ltv", "Loan", 80, "1", "% of price")
    lt = RATES.get("ltv", {})
    cats = "".join(f'<option value="{o["max"]}">{esc(o["label"])} (up to {o["max"]}%)</option>' for o in lt.get("options", []))
    bk = RATES.get("bank", {})
    bank_fixed, bank_fyears, bank_margin = bk.get("fixed_rate", 4), bk.get("fixed_years", 3), bk.get("margin", 2)
    gate = gate_card("Cost breakdown", None, form="calculator-request", heading="Get this breakdown checked.",
                     sub="I will check every figure against the developer's sheet and the current fee schedule, and send it back with real rents for the building.",
                     button="Send me the checked breakdown", extra_hidden='<input type="hidden" name="breakdown" value="">', anchor="report",
                     perks=("Fees confirmed for your exact unit", "Real rents and resale prices nearby", "No spam, reply STOP any time"))
    src = []
    if RATES:
        e, l = RATES["eibor"], RATES["ltv"]
        src.append(f'<li><b>EIBOR</b> 1-month {e["m1"]:.4f}%, 3-month {e["m3"]:.4f}%. <a href="{e["url"]}">{esc(e["source"])}</a></li>')
        src.append(f'<li><b>Loan limits and 25-year maximum term</b>. <a href="{l["url"]}">{esc(l["source"])}</a></li>')
        src.append(f'<li><b>Mortgage rate, margin and bank fees</b>: from {bk["fixed_rate"]}% fixed for {bk["fixed_years"]} years, then 1-month EIBOR + {bk["margin"]}%; processing up to {bk["processing_pct"]}% + VAT; valuation AED {bk["valuation"]:,} incl. VAT; early settlement {esc(bk["early_settlement"])}. <a href="{bk["url"]}">{esc(bk["source"])}</a>. Rates differ by bank and by borrower; change them above.</li>')
    src.append('<li><b>Registration and transfer fees</b>: Dubai 4% (DLD), Abu Dhabi 2%; title deed, trustee and mortgage registration are typical published figures. I confirm exact amounts for your unit.</li>')
    src.append('<li><b>Exchange rates</b>: live from the European Central Bank via Frankfurter; the dirham is pegged at 3.6725 to the US dollar.</li>')
    sources = "".join(src)
    rates_json = json.dumps(RATES).replace("</", "<\\/")
    body = f"""<script id="rates-data" type="application/json">{rates_json}</script>
<div class="stack calc-page">
  {hero}
  <section class="card reveal sec calc" id="calc" data-calc>
    <div class="sh">
      <h2>Your numbers</h2>
      <p class="sub">The starting numbers are an example. Put in your unit\'s price, plan and rent; the breakdown updates as you type.</p>
      <div class="tabs" role="group" aria-label="Emirate and stage">
        <button class="tab" type="button" data-set="dxb-off" aria-pressed="true">Dubai off-plan</button>
        <button class="tab" type="button" data-set="dxb-ready" aria-pressed="false">Dubai ready</button>
        <button class="tab" type="button" data-set="auh" aria-pressed="false">Abu Dhabi</button>
      </div>
    </div>
    <div class="sb">
      <form class="tile calc-form" onsubmit="return false">
        <div class="calc-grid">{fields}</div>
        <label class="consent calc-toggle"><input type="checkbox" name="mortgage"><span>I will use a mortgage</span></label>
        <div class="mort" hidden>
          <div class="calc-grid">
            <label class="field"><span>You and the property</span><select name="cat">{cats}</select><small>Central Bank loan limit for this case</small></label>
            {ltv}
            {num("years", "Loan term", 25, "1", "years", "Central Bank maximum: 25 years")}
            {num("fixed", "Introductory fixed rate", bank_fixed, "0.01", "% a year")}
            {num("fixedYears", "Fixed for", bank_fyears, "1", "years")}
            {num("margin", "Then EIBOR plus", bank_margin, "0.01", "%", "Margin over 1-month EIBOR")}
          </div>
        </div>
      </form>
      <div class="calc-out" aria-live="polite">
        <div class="kpis">
          <div class="kpi tile float tilt"><span class="kl">Total to own</span><span class="kv"><b data-out="total">–</b></span><span class="kn">Price plus fees</span></div>
          <div class="kpi tile float tilt"><span class="kl">Before the keys</span><span class="kv"><b data-out="before">–</b></span><span class="kn">Booking, construction and fees</span></div>
          <div class="kpi tile float tilt"><span class="kl">Gross yield</span><span class="kv"><b data-out="gross">–</b></span><span class="kn">Annual rent over price</span></div>
          <div class="kpi tile float tilt"><span class="kl">Net yield</span><span class="kv"><b data-out="net">–</b></span><span class="kn">After service charge</span></div>
        </div>
        <div class="tile tilt calc-table"><h3>Fees</h3><dl data-out="fees"></dl></div>
        <div class="tile tilt calc-table mort-out" hidden><h3>Your mortgage</h3><dl data-out="mort"></dl></div>
        <div class="tile tilt calc-table"><h3>Payment schedule</h3><ol class="sched" data-out="sched"></ol></div>
        <p class="cap" data-out="fx"></p>
        <div class="tile calc-sources"><h3>Where these figures come from</h3><ul>{sources}</ul></div>
      </div>
    </div>
  </section>
  {gate}
</div>"""
    return page("Dubai and Abu Dhabi property cost calculator · The Market Desk by Nick",
                "Every fee, each instalment by date and the yield for a Dubai or Abu Dhabi property, in your own currency.", body, "calculator", "/calculator/")


def build_thanks():
    body = f"""<div class="stack">{card('<h1 class="display">Thank you.</h1><p class="lede">Nick will be in touch, usually the same day. In the meantime, <a href="/editions/">read the latest reports</a>.</p>', 'hero')}</div>"""
    return page("Thank you · The Market Desk by Nick", "Thanks for getting in touch.", body, "", "/thanks/")


FAVICON = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#2D5BD8"/><stop offset="1" stop-color="#060B18"/></linearGradient></defs><rect width="64" height="64" rx="14" fill="url(#g)"/><text x="32" y="44" text-anchor="middle" font-family="Georgia,serif" font-size="34" fill="#fff">M</text></svg>'


def write(rel, text):
    p = OUT / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")


def read_blocks(path):
    s = Path(path).read_text(encoding="utf-8")
    def block(i):
        m = re.search(r'<script id="%s"[^>]*>(.*?)</script>' % i, s, re.S)
        if not m:
            raise SystemExit(f"{path}: no <script id=\"{i}\"> block found")
        return json.loads(m.group(1))
    return block("data"), block("launches-data")


def main():
    global OUT
    ap = argparse.ArgumentParser(description="Build The Market Desk site")
    ap.add_argument("--from-html", help="read editions and launches from this page's #data and #launches-data blocks")
    ap.add_argument("--reports", help="folder of edition PDFs to publish (default: src/static/reports)")
    ap.add_argument("--launch-img", help="folder of launch images (default: src/static/launch-img)")
    ap.add_argument("--out", help="output folder (default: ./site)")
    a = ap.parse_args()
    if a.out:
        OUT = Path(a.out).resolve()
    if a.from_html:
        eds, launches = read_blocks(a.from_html)
        (ROOT / "data").mkdir(exist_ok=True)
        (ROOT / "data" / "editions.json").write_text(json.dumps(eds, ensure_ascii=False, indent=1), encoding="utf-8")
        (ROOT / "data" / "launches.json").write_text(json.dumps(launches, ensure_ascii=False, indent=1), encoding="utf-8")
    else:
        eds = json.loads((ROOT / "data" / "editions.json").read_text(encoding="utf-8"))
        launches = json.loads((ROOT / "data" / "launches.json").read_text(encoding="utf-8"))
    eds.sort(key=lambda e: (e["date"], e["city"] == "dubai"), reverse=True)
    # Dated, sourced corrections to launch details (kept in the design repo, applied on every build).
    ov_path = ROOT / "data" / "launch-overrides.json"
    if ov_path.exists():
        ov = json.loads(ov_path.read_text(encoding="utf-8"))
        for k in CITY:
            for x in launches.get(k, []):
                fix = ov.get("launches", {}).get(x["name"])
                if fix:
                    for field in ("status", "price", "type", "note", "dev"):
                        if fix.get(field):
                            x[field] = fix[field]
                    if fix.get("source"):
                        x["_src"] = (fix["source"], fix.get("url", ""))
        if ov.get("updated"):
            launches["updated"] = ov["updated"]

    if OUT.exists():
        shutil.rmtree(OUT)
    shutil.copytree(STATIC, OUT / "assets", ignore=shutil.ignore_patterns(".DS_Store"))
    for flag, sub in ((a.reports, "reports"), (a.launch_img, "launch-img")):
        if flag:
            dst = OUT / "assets" / sub
            dst.mkdir(parents=True, exist_ok=True)
            for f in Path(flag).iterdir():
                if f.is_file():
                    shutil.copy2(f, dst / f.name)
    (OUT / "assets" / "favicon.svg").write_text(FAVICON, encoding="utf-8")
    # An edition whose PDF is not published gets the request form without a download.
    missing = 0
    for e in eds:
        if e.get("pdf") and not (OUT / "assets" / e["pdf"]).is_file():
            e["pdf"] = None
            missing += 1
    for k in CITY:
        for x in launches.get(k, []):
            if x.get("img") and not (OUT / "assets" / x["img"]).is_file():
                x["img"] = None

    write("index.html", build_home(eds, launches))
    write("editions/index.html", build_editions_index(eds))
    n = 0
    for key in CITY:
        lst = sorted([e for e in eds if e["city"] == key], key=lambda e: e["date"])
        for i, e in enumerate(lst):
            write(f"editions/{key}-{e['date']}/index.html", build_edition(e, lst, i))
            n += 1
    write("launches/index.html", build_launches_index(launches))
    for key in CITY:
        for x in launches.get(key, []):
            write(f"launches/{slug(x['name'])}/index.html", build_launch(x, key))
    write("thanks/index.html", build_thanks())
    write("calculator/index.html", build_calculator())
    # Old single-page links (reports/...) keep working.
    write("_redirects", "/reports/*  /assets/reports/:splat  301\n")
    urls = ["/", "/editions/", "/launches/", "/calculator/"] + [ed_url(e) for e in eds] + \
           [f"/launches/{slug(x['name'])}/" for k in CITY for x in launches.get(k, [])]
    write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' +
          "".join(f"<url><loc>{SITE_URL}{u}</loc></url>" for u in urls) + "</urlset>")
    write("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {SITE_URL}/sitemap.xml\n")
    print(f"Built {n} edition pages ({missing} without a published PDF), {sum(len(launches.get(k, [])) for k in CITY)} launch pages into {OUT}")


if __name__ == "__main__":
    main()
