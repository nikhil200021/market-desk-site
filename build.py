#!/usr/bin/env python3
"""Build The Market Desk by Nick into ./site

Usage:  python3 build.py
        python3 build.py --from-html OLD/public/index.html --reports OLD/public/reports \
                         --launch-img OLD/launch-img --out /path/to/site
        (the second form is what the Friday routine uses: it reads the editions and
        launches straight out of the page its own pipeline builds)
Reads:  data/editions.json  (one object per edition, newest first or any order)
        data/launches.json  ({"updated": "...", "dubai": [...], "abudhabi": [...]})
        src/static/         (css, js, fonts, images, reports/*.pdf)
Writes: site/  (deploy this folder to Netlify)

To add an edition: append it to data/editions.json with the same fields as the
others, put its PDF in src/static/reports/, run this script, deploy site/.
"""
import argparse
import hashlib
import html
import json
import re
import shutil
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "site"
STATIC = ROOT / "src" / "static"
WA = "971507615216"
SITE_URL = "https://marketdeskbynick.netlify.app"
VER = hashlib.sha1((ROOT / "src" / "static" / "site.css").read_bytes() + (ROOT / "src" / "static" / "site.js").read_bytes()).hexdigest()[:8]

CITY = {
    "dubai": {"name": "Dubai", "ar": "دبي", "cls": "city-dxb", "line": "Dubai line", "code": "DXB"},
    "abudhabi": {"name": "Abu Dhabi", "ar": "أبوظبي", "cls": "city-auh", "line": "Abu Dhabi line", "code": "AUH"},
}

# Chart inks: the editions' own data colours, darkened to read on a light ground.
CHART_INK = {
    "#E0C68E": "#C9A04A",  # gold
    "#D6B87C": "#BE9545",  # deeper gold / sand
    "#7FB0A3": "#4F9584",  # teal
    "#8FBF9F": "#5FA37A",  # green-teal
    "#9C9184": "#9A938A",  # grey
    "#CC8659": "#BA6B3C",  # copper
    "#171310": "#14171A",  # value text
    "#F1EBE1": "#FFFFFF",
}
INK = "#14171A"


def esc(s):
    return html.escape(str(s if s is not None else ""), quote=True)


def chart_colour(h):
    return CHART_INK.get(h.upper(), h)


def recolour_svg(svg):
    # value labels drawn outside short bars used the bar colour; on a light ground they must be ink
    svg = re.sub(r'(<text[^>]*class="cv"[^>]*fill=")(#[0-9A-Fa-f]{6})(")',
                 lambda m: m.group(1) + (INK if m.group(2).upper() != "#171310" else INK) + m.group(3), svg)
    svg = re.sub(r"#[0-9A-Fa-f]{6}", lambda m: chart_colour(m.group(0)), svg)
    return svg.replace('<svg ', '<svg role="img" ', 1)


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


ICON_WA = '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2Zm0 18.2a8.2 8.2 0 0 1-4.2-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2Zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8-.2-.1-.4-.1-.6.1l-.8 1c-.1.2-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.3-.4.3-.4.8-1.4.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 0 0-.7.3 3 3 0 0 0-.9 2.2 5.2 5.2 0 0 0 1.1 2.7 11.8 11.8 0 0 0 4.5 4c1.7.7 2.3.8 3.2.6.5-.1 1.5-.6 1.7-1.2.2-.6.2-1.1.2-1.2-.1-.1-.3-.2-.5-.3Z"/></svg>'
ICON_ARROW = '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" d="M5 12h14M13 6l6 6-6 6"/></svg>'
ICON_DL = '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" d="M12 4v11m0 0 4.5-4.5M12 15l-4.5-4.5M5 19h14"/></svg>'


def wa_link(text):
    from urllib.parse import quote
    return f"https://wa.me/{WA}?text={quote(text)}"


# ------------------------------------------------------------------ layout
def page(title, desc, body, current="", path="/", extra_head=""):
    nav = [("/editions/", "Editions", '<i class="pip two"></i>', "editions"),
           ("/launches/", "Launches", '<i class="pip" style="--c:var(--new)"></i>', "launches"),
           ("/#about", "About Nick", "", "about")]
    def links():
        return "".join(
            f'<a href="{h}"{" aria-current=page" if k == current else ""}>{p}{t}</a>' for h, t, p, k in nav)
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:type" content="website">
<meta property="og:url" content="{SITE_URL}{path}">
<meta property="og:image" content="{SITE_URL}/assets/img/nick.jpg">
<meta name="theme-color" content="#14171A">
<link rel="canonical" href="{SITE_URL}{path}">
<link rel="preload" href="/assets/fonts/barlow-condensed-700-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/assets/fonts/barlow-400-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/site.css?v={VER}">
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
{extra_head}
</head>
<body>
<header class="mast">
  <div class="wrap">
    <a class="brand" href="/"><b>The Market Desk</b><span>by Nick</span></a>
    <nav aria-label="Main">{links()}</nav>
    <a class="btn cta" aria-label="Talk to Nick on WhatsApp" href="{wa_link("Hi Nick, I saw your market desk and would like to talk about investing in the UAE.")}">{ICON_WA}<span>Talk to Nick</span></a>
  </div>
</header>
<nav class="navrow" aria-label="Main"><div class="wrap">{links()}</div></nav>
<main>
{body}
</main>
<footer class="foot">
  <div class="wrap">
    <div>
      <a class="brand" href="/"><b>The Market Desk</b><span>by Nick</span></a>
      <p style="margin-top:14px;max-width:38ch">Dubai and Abu Dhabi property, read from what is actually registered and announced. By Nikhil Suryakanth, Investment Consultant at Ownerss.</p>
    </div>
    <div>
      <h3>The lines</h3>
      <ul>
        <li><a class="legend-line" href="/editions/#dubai"><i style="--c:var(--dxb)"></i>Dubai editions</a></li>
        <li><a class="legend-line" href="/editions/#abudhabi"><i style="--c:var(--auh)"></i>Abu Dhabi editions</a></li>
        <li><a class="legend-line" href="/launches/"><i style="--c:var(--new)"></i>Upcoming launches</a></li>
      </ul>
    </div>
    <div>
      <h3>Talk to Nick</h3>
      <ul>
        <li><a href="{wa_link("Hi Nick, I'd like to book a private consultation with you. When would suit?")}">WhatsApp +971 50 761 5216</a></li>
        <li><a href="/#report">Get the latest report</a></li>
      </ul>
    </div>
    <p class="fine">© {date.today().year} The Market Desk by Nick. Market commentary for information only, not financial advice. Figures are drawn from the published sources named in each report and dated accordingly. Abu Dhabi freehold for foreign owners applies only in designated investment zones; confirm the designation for any specific property.</p>
  </div>
</footer>
<script src="/assets/site.js?v={VER}" defer></script>
</body>
</html>
"""


# ------------------------------------------------------------------ components
def line_strip(eds, here, city, open_end=True):
    c = CITY[city]
    items = []
    for e in eds:
        cls = "stop here" if e is here else "stop"
        cur = ' aria-current="page"' if e is here else ""
        items.append(f'<li class="{cls}"><a href="{ed_url(e)}"{cur}><span class="dot"></span>'
                     f'<time datetime="{e["date"]}">{short_date(e["date"])}</time><span class="t">{esc(e["title"])}</span></a></li>')
    return f"""<div class="linebar {c['cls']}">
  <div class="wrap">
    <div class="line-id"><strong><i></i>{c['line']}</strong><span class="ar" lang="ar">{c['ar']}</span></div>
    <div class="strip" aria-label="{c['line']}, recent editions">
      <ol class="stops{' open-end' if open_end else ''}" style="--n:{len(eds)}">{''.join(items)}</ol>
      <span class="train" aria-hidden="true"></span>
    </div>
  </div>
</div>"""


def station_head(e, level="h1", link=False):
    c = CITY[e["city"]]
    d = d_parse(e["date"])
    title = esc(e["title"])
    if link:
        title = f'<a href="{ed_url(e)}" style="text-decoration:none">{title}</a>'
    return f"""<div class="code" aria-hidden="true"><b>{d.day}</b><span>{d.strftime('%b')}</span></div>
<div>
  <{level}>{title}</{level}>
  <p class="strap"><span class="where">{c['name']} <span class="ar" lang="ar">{c['ar']}</span></span><time datetime="{e['date']}">{esc(e['datelong'])}</time><span>{esc(e['badge_d'])}</span></p>
</div>"""


def board(e):
    rows = []
    for k in e["kpis"]:
        rows.append(f'<tr><th scope="row"><i style="--k:{chart_colour(k.get("col", "#9C9184"))}"></i>{esc(k["label"])}</th>'
                    f'<td class="v">{esc(k["val"])}<small>{esc(k["unit"])}</small></td>'
                    f'<td class="s"><b>{esc(k["sub"])}</b>{esc(k["note"])}</td></tr>')
    return f"""<div class="board">
  <div class="board-head"><span>The numbers</span><span>{short_date(e['date'])} · {CITY[e['city']]['name']}</span></div>
  <table>{''.join(rows)}</table>
</div>"""


def ticket(report_label, pdf=None, form="report-request", heading="Get the full report",
           sub="The full edition as a PDF, with every source. Free.", button="Send me the report", extra_hidden="", anchor="report"):
    pdf_attr = f' data-pdf="/assets/{esc(pdf)}"' if pdf else ""
    tag = '<span class="pdf">PDF</span>' if pdf else '<span class="pdf">INFO</span>'
    done_dl = (f'<a class="btn" href="/assets/{esc(pdf)}" download>{ICON_DL}<span>Download the PDF</span></a>' if pdf else "")
    done_text = ("Your report is downloading. If it does not start, use the button below. I will also send new editions your way."
                 if pdf else ("Thank you. I will send you the details on WhatsApp or email, usually the same day." if form == "launch-interest"
                              else "Thank you. I will send you this report on WhatsApp or email, usually the same day."))
    return f"""<aside class="ticket" id="{anchor}"{pdf_attr}>
  <div class="ticket-head">{tag}<h2>{esc(heading)}</h2><p>{esc(sub)}</p></div>
  <form name="{form}" method="POST" action="/thanks/" data-netlify="true" netlify-honeypot="company">
    <input type="hidden" name="form-name" value="{form}">
    <input type="hidden" name="report" value="{esc(report_label)}">
    {extra_hidden}
    <input type="hidden" name="phone" value="">
    <p class="hp"><label>Company <input name="company" tabindex="-1" autocomplete="off"></label></p>
    <label class="field"><span>Name</span><input name="name" required autocomplete="name" placeholder="Your full name"></label>
    <div class="field"><span id="ph-{form}">Phone or WhatsApp</span>
      <div class="phone">
        <select name="cc" aria-label="Country code">{''.join(f'<option value="{c}"{" selected" if c == "+971" else ""}>{n} {c}</option>' for n, c in [("UAE", "+971"), ("UK", "+44"), ("India", "+91"), ("US/CA", "+1"), ("KSA", "+966"), ("Qatar", "+974"), ("Kuwait", "+965"), ("Bahrain", "+973"), ("Oman", "+968"), ("Pakistan", "+92"), ("Russia", "+7"), ("China", "+86"), ("Singapore", "+65"), ("Germany", "+49"), ("France", "+33"), ("S. Africa", "+27"), ("Australia", "+61"), ("Nigeria", "+234")])}</select>
        <input name="num" type="tel" required autocomplete="tel-national" inputmode="tel" placeholder="50 123 4567" pattern="[0-9 ()\\-]{{5,16}}" aria-labelledby="ph-{form}">
      </div>
    </div>
    <label class="field"><span>Email</span><input name="email" type="email" required autocomplete="email" placeholder="you@example.com"></label>
    <label class="consent"><input type="checkbox" name="consent" value="yes" required><span>Nick may contact me about this and future market updates. No spam; reply STOP any time.</span></label>
    <button class="btn" type="submit">{esc(button)}</button>
    <p class="form-err" role="alert" data-msg="That did not go through. Check your connection and try again, or message Nick on WhatsApp.">That did not go through. Check your connection and try again, or message Nick on WhatsApp.</p>
  </form>
  <div class="done" aria-live="polite">
    <h3>You are on the list</h3>
    <p>{done_text}</p>
    {done_dl}
    <a class="btn ghost" href="{wa_link('Hi Nick, I just requested ' + report_label + ' from your market desk.')}">{ICON_WA}<span>Message Nick</span></a>
  </div>
</aside>"""


def launch_stop(x, city):
    s = x["status"]
    now = " now" if s.lower().startswith(("now", "just")) else ""
    img = f'<img src="/assets/{esc(x["img"])}" alt="{esc(x["name"])}, {esc(x["tag"])}" loading="lazy" width="640" height="400">' if x.get("img") else ""
    price = x["price"] if len(x["price"]) < 28 else "Pricing inside"
    return f"""<li class="lstop"><a href="/launches/{slug(x['name'])}/">
  <span class="dot" aria-hidden="true"></span>
  <span class="plate">{img}</span>
  <span class="lmeta"><span class="chip status{now}">{esc(s)}</span><span class="chip">{CITY[city]['name']}</span></span>
  <h3>{esc(x['name'])}</h3>
  <span class="dev">{esc(x['dev'])} · {esc(x['tag'])}</span>
  <span class="price">{esc(price)}</span>
</a></li>"""


def launch_line(items):
    return f"""<div class="bline-wrap"><ol class="bline" style="--n:{len(items)}">{''.join(launch_stop(x, c) for x, c in items)}</ol></div>"""


# ------------------------------------------------------------------ pages
def build_home(eds, launches):
    latest = eds[0]
    city = latest["city"]
    same = [e for e in eds if e["city"] == city][:7][::-1]
    other_city = "abudhabi" if city == "dubai" else "dubai"
    other = next((e for e in eds if e["city"] == other_city), None)
    pdf = latest.get("pdf")

    other_html = ""
    if other:
        oc = CITY[other_city]
        mini = "".join(f'<div><span>{esc(k["label"])}</span><b>{esc(k["val"])}<small>{esc(k["unit"])}</small></b></div>' for k in other["kpis"][:3])
        other_html = f"""<section class="platform {oc['cls']}">
  <div class="wrap">
    <div class="p-head"><h2><i></i>Meanwhile on the {oc['name']} line</h2></div>
    <div class="interchange">
      <div class="station">{station_head(other, 'h3', link=True)}<p class="take">{esc(other['take'])}</p></div>
      <div><div class="mini-board">{mini}</div><p style="margin-top:22px"><a class="more" href="{ed_url(other)}">Read this edition {ICON_ARROW}</a></p></div>
    </div>
  </div>
</section>"""

    all_l = [(x, "dubai") for x in launches.get("dubai", [])] + [(x, "abudhabi") for x in launches.get("abudhabi", [])]
    cards = launch_line(all_l[:6])

    body = f"""{line_strip(same, latest, city)}
<section class="concourse {CITY[city]['cls']}">
  <div class="wrap">
    <div class="station">
      {station_head(latest)}
      <p class="take">{esc(latest['take'])}</p>
      <div class="hero-actions"><a class="btn only-narrow" href="#report">{ICON_DL}<span>Get the full report</span></a><a class="more" href="{ed_url(latest)}">Read the full edition, charts and sources {ICON_ARROW}</a></div>
      {board(latest)}
    </div>
    {ticket(f"{CITY[city]['name']} edition, {latest['datelong']}", pdf)}
  </div>
</section>
{other_html}
<section class="platform city-new">
  <div class="wrap">
    <div class="p-head"><h2><i></i>Opening soon</h2><p>New and upcoming launches worth knowing about, in Dubai and Abu Dhabi. Updated {esc(launches.get('updated', ''))}.</p></div>
    {cards}
    <p style="margin-top:32px"><a class="more" href="/launches/">All {len(all_l)} launches {ICON_ARROW}</a></p>
  </div>
</section>
<section class="platform dark" id="about">
  <div class="wrap about">
    <figure class="portrait"><img src="/assets/img/nick.jpg" alt="Nick, investment consultant at Ownerss" loading="lazy" width="800" height="1000"><figcaption><b>Nick</b><span>Investment Consultant · Ownerss</span></figcaption></figure>
    <div>
      <h2>Hi, I'm Nick. I read the market from the developer's side.</h2>
      <p class="lede">For four years I worked inside some of Dubai's biggest developers, including Sobha, Binghatti and BnW. I've seen how launches are priced, how payment plans are built and what really happens to a unit between launch day and handover.</p>
      <p>Today I bring that inside view to investors directly as an investment consultant at Ownerss. My job is to put your capital into the right project, at the right entry, with a clear exit in mind. Just as often, it's steering you away from the ones that only look good in a brochure.</p>
      <ul class="facts">
        <li><b>AED 347M+</b><span><strong>Capital consulted</strong>Off-plan and prime</span></li>
        <li><b>10+</b><span><strong>Nationalities</strong>India, the UK, the US and beyond</span></li>
        <li><b>4 years</b><span><strong>In Dubai real estate</strong>Developer side to advisory</span></li>
        <li><b>3</b><span><strong>Developers worked inside</strong>Sobha, Binghatti and BnW</span></li>
      </ul>
      <p style="margin-top:28px"><a class="btn light" href="{wa_link("Hi Nick, I'd like to book a private consultation with you. When would suit?")}">{ICON_WA}<span>Book a private consultation</span></a></p>
    </div>
  </div>
</section>
<section class="platform {CITY[city]['cls']}">
  <div class="wrap final">
    <div>
      <h2>Ride the line with me. New editions, straight to you.</h2>
      <p>Leave your details and I'll send you the latest {CITY[city]['name']} report now, then each new edition and launch as it lands. One message, no noise.</p>
    </div>
    {ticket("Updates list and latest report", pdf, heading="Get the next edition", sub="Latest report now, new editions as they land.", button="Send me updates", anchor="updates")}
  </div>
</section>"""
    return page("The Market Desk by Nick · Dubai & Abu Dhabi property, read daily",
                "Nick reads what is actually registered and announced in Dubai and Abu Dhabi property each day and turns it into a short, sourced read for investors.",
                body, "home", "/")


def build_edition(e, eds_city, i):
    c = CITY[e["city"]]
    lo, hi = max(0, i - 3), min(len(eds_city), i + 4)
    window = eds_city[lo:hi]
    prev_e = eds_city[i - 1] if i > 0 else None
    next_e = eds_city[i + 1] if i + 1 < len(eds_city) else None
    legend = "".join(f'<li><i style="--c:{chart_colour(col)}"></i>{esc(lbl)}</li>' for col, lbl in e.get("legend", []))
    smalls = "".join(f'<figure class="figure"><h3>{esc(s["t"])}</h3><p class="d">{esc(s["d"])}</p>{recolour_svg(s["svg"])}</figure>' for s in e.get("small", []))
    watch = "".join(f'<li><span class="dot" aria-hidden="true"></span><div><b>{esc(a)}</b><span>{esc(b)}</span></div></li>' for a, b in e.get("watch", []))
    def np(x, cls, word):
        if not x:
            return f'<span class="empty"></span>'
        return f'<a class="{cls}" href="{ed_url(x)}"><small>{word}</small><b>{short_date(x["date"])} · {esc(x["title"])}</b></a>'
    body = f"""{line_strip(window, e, e['city'], open_end=next_e is not None)}
<section class="concourse {c['cls']}" style="padding-bottom:0">
  <div class="wrap ed-grid">
    <div class="ed-main">
      <div class="station">
        {station_head(e)}
      </div>
      <p style="margin-top:18px"><a class="btn only-narrow" href="#report">{ICON_DL}<span>Get the full report</span></a></p>
      <section>
        <h2>Nick's read</h2>
        <p class="read">{esc(e['take'])}</p>
      </section>
      <section>{board(e)}</section>
      <section>
        <figure class="figure">
          <h3>{esc(e['wide_t'])}</h3>
          <p class="d">{esc(e['wide_d'])}</p>
          <ul class="legend">{legend}</ul>
          <div class="chart-d">{recolour_svg(e['wide_svg'])}</div>
          <div class="chart-m">{recolour_svg(e.get('wide_mob') or e['wide_svg'])}</div>
          <figcaption>{esc(e['wide_cap'])}</figcaption>
        </figure>
      </section>
      <section>
        <h2>The detail</h2>
        <div class="smalls">{smalls}</div>
      </section>
      <section>
        <h2>Next stops to watch</h2>
        <ul class="watch">{watch}</ul>
      </section>
      <nav class="next-prev" aria-label="Along the {c['line']}">{np(prev_e, 'pv', 'Previous stop')}{np(next_e, 'nx', 'Next stop')}</nav>
    </div>
    {ticket(f"{c['name']} edition, {e['datelong']}", e.get('pdf'), sub=("The full edition as a PDF, with every source. Free." if e.get('pdf') else "Older editions are sent on request. Leave your details and I will send it to you."))}
  </div>
</section>
<div style="height:clamp(40px,6vw,80px)"></div>"""
    title = f"{e['title']} · {c['name']}, {short_date(e['date'])} {d_parse(e['date']).year} · The Market Desk by Nick"
    return page(title, first_sentence(e["take"]), body, "editions", ed_url(e))


def build_editions_index(eds):
    cols = []
    for key in ("dubai", "abudhabi"):
        c = CITY[key]
        lst = [e for e in eds if e["city"] == key]
        out, month = [], None
        for j, e in enumerate(lst):
            m = d_parse(e["date"]).strftime("%B %Y")
            if m != month:
                out.append(f'<li class="month">{m}</li>')
                month = m
            cls = "vstop latest" if j == 0 else "vstop"
            out.append(f'<li class="{cls}"><a href="{ed_url(e)}"><span class="dot" aria-hidden="true"></span><time datetime="{e["date"]}">{short_date(e["date"])}</time><span class="t">{esc(e["title"])}</span></a></li>')
        cols.append(f"""<section class="vline {c['cls']}" id="{key}" data-city-panel="{key}">
  <h2><i class="pip" style="--c:var(--line);width:18px;height:18px"></i>{c['line']} <span class="ar" lang="ar">{c['ar']}</span></h2>
  <ol class="vstops">{''.join(out)}</ol>
</section>""")
    body = f"""<section class="page-head">
  <div class="wrap">
    <h1>Every edition, stop by stop.</h1>
    <p>{len(eds)} sourced reads on the Dubai and Abu Dhabi markets, newest first. Each stop is one day: what was registered or announced, what it means, and the numbers behind it.</p>
    <div class="tabs" role="group" aria-label="Show line">
      <button class="tab" type="button" data-city-tab="all" aria-pressed="true">Both lines</button>
      <button class="tab" type="button" data-city-tab="dubai" aria-pressed="false"><i style="--c:var(--dxb)"></i>Dubai</button>
      <button class="tab" type="button" data-city-tab="abudhabi" aria-pressed="false"><i style="--c:var(--auh)"></i>Abu Dhabi</button>
    </div>
  </div>
</section>
<div class="wrap lines">{''.join(cols)}</div>"""
    return page("All editions · The Market Desk by Nick", "Every Dubai and Abu Dhabi market edition, newest first.", body, "editions", "/editions/")


def build_launches_index(launches):
    secs = []
    for key in ("dubai", "abudhabi"):
        lst = launches.get(key, [])
        if not lst:
            continue
        c = CITY[key]
        secs.append(f"""<section class="platform city-new" style="border-top:0;padding-top:12px">
  <div class="wrap">
    <div class="p-head"><h2><i style="background:var(--new)"></i>{c['name']} <span class="ar" lang="ar" style="font-size:max(.45em,16px);color:var(--ink-3)">{c['ar']}</span></h2><p>{len(lst)} on this stretch of the line.</p></div>
    {launch_line([(x, key) for x in lst])}
  </div>
</section>""")
    body = f"""<section class="page-head city-new">
  <div class="wrap">
    <h1>The line still being built.</h1>
    <p>New and upcoming launches in Dubai and Abu Dhabi that are worth knowing about. Pricing is often on request before launch; ask and I will send what the developer has released. Updated {esc(launches.get('updated', ''))}.</p>
  </div>
</section>
{''.join(secs)}"""
    return page("Upcoming launches · The Market Desk by Nick", "New and upcoming property launches in Dubai and Abu Dhabi.", body, "launches", "/launches/")


def build_launch(x, city):
    c = CITY[city]
    m = x.get("map") or {}
    ll = f"{m.get('lat')},{m.get('lng')}" if m.get("lat") else ""
    mapbox = ""
    if ll:
        q = "q" if m.get("pin") else "ll"
        mapbox = f"""<section style="margin-top:36px"><h2 style="font-size:clamp(1.8rem,3vw,2.5rem);margin-bottom:14px">Where it sits</h2>
<div class="mapbox"><iframe title="Map of {esc(x['name'])}" loading="lazy" referrerpolicy="no-referrer-when-downgrade" src="https://maps.google.com/maps?{q}={ll}&amp;z={m.get('z', 13)}&amp;t=k&amp;hl=en&amp;output=embed"></iframe></div>
<p style="margin-top:10px;font-size:14px;color:var(--ink-3)">{'Approximate area.' if x.get('acc') == 'area' else ('Location to be confirmed.' if x.get('acc') == 'tbc' else 'Plot position from published material.')} <a href="https://www.google.com/maps/search/?api=1&amp;query={ll}">Open in Google Maps</a></p></section>"""
    img = f'<div class="ph"><img src="/assets/{esc(x["img"])}" alt="{esc(x["name"])}, {esc(x["tag"])}" width="1200" height="825"></div>' if x.get("img") else ""
    hidden = f'<input type="hidden" name="project" value="{esc(x["name"])}">'
    body = f"""<div class="wrap launch-hero city-new">
  {img}
  <div>
    <div class="meta" style="display:flex;gap:8px;flex-wrap:wrap"><span class="chip status{' now' if x['status'].lower().startswith(('now', 'just')) else ''}">{esc(x['status'])}</span><span class="chip">{c['name']} <span class="ar" lang="ar">{c['ar']}</span></span></div>
    <h1>{esc(x['name'])}</h1>
    <p style="font-size:19px;color:var(--ink-2)">{esc(x['note'])}</p>
    <ul class="specs">
      <li><span>Developer</span><b>{esc(x['dev'])}</b></li>
      <li><span>Location</span><b>{esc(x['loc'])}</b></li>
      <li><span>Type</span><b>{esc(x['type'])}</b></li>
      <li><span>Price</span><b>{esc(x['price'])}</b></li>
    </ul>
    <p style="display:flex;flex-wrap:wrap;gap:12px;margin-top:22px"><a class="btn" href="#report">Get the details {ICON_ARROW}</a><a class="btn ghost" href="{wa_link('Hi Nick, could you send me what you have on ' + x['name'] + '?')}">{ICON_WA}<span>Ask on WhatsApp</span></a></p>
  </div>
</div>
<div class="wrap launch-body city-new">
  <div>
    <div class="notice"><b>Before you commit</b><br>I check every launch against the developer's delivery record, the payment plan and what similar units resell for. Ask and I will send you my read on this one, not just the brochure.</div>
    {mapbox}
    <p style="margin-top:36px"><a class="more" href="/launches/">All launches {ICON_ARROW}</a></p>
  </div>
  {ticket(f"Launch details: {x['name']}", None, form="launch-interest", heading="Get the details", sub="Floor plans, pricing and payment plan as soon as they are released.", button="Send me the details", extra_hidden=hidden)}
</div>"""
    return page(f"{x['name']} by {x['dev']} · Upcoming launch · The Market Desk by Nick",
                f"{x['name']} by {x['dev']}, {x['loc']}. {x['note']}", body, "launches", f"/launches/{slug(x['name'])}/")


def build_thanks():
    body = """<section class="page-head"><div class="wrap"><h1>Thank you. You are on the list.</h1>
<p>Nick will be in touch, usually the same day. In the meantime, <a href="/editions/">ride the line through every edition</a>.</p></div></section>"""
    return page("Thank you · The Market Desk by Nick", "Thanks for getting in touch.", body, "", "/thanks/")


FAVICON = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="12" fill="#14171A"/><rect x="8" y="28" width="48" height="8" rx="4" fill="#E0312B"/><circle cx="32" cy="32" r="10" fill="#fff" stroke="#E0312B" stroke-width="5"/></svg>'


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
    # Old single-page links (reports/...) keep working.
    write("_redirects", "/reports/*  /assets/reports/:splat  301\n")
    urls = ["/", "/editions/", "/launches/"] + [ed_url(e) for e in eds] + \
           [f"/launches/{slug(x['name'])}/" for k in CITY for x in launches.get(k, [])]
    write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' +
          "".join(f"<url><loc>{SITE_URL}{u}</loc></url>" for u in urls) + "</urlset>")
    write("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {SITE_URL}/sitemap.xml\n")
    print(f"Built {n} edition pages ({missing} without a published PDF), {sum(len(launches.get(k, [])) for k in CITY)} launch pages into {OUT}")


if __name__ == "__main__":
    main()
