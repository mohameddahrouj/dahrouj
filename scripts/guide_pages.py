"""Selling, buying and neighbourhood guides, plus the Ottawa map. Used by build_pages.py.

Each area is written by hand. Keep facts checkable and describe homes and places, not the people who live there.
"""
import math

svg = lambda p, cls="ico": f'<svg class="{cls}" viewBox="0 0 24 24" aria-hidden="true">{p}</svg>'
money = lambda v: f"${v:,.0f}"

ICON = {
    "price": '<path d="M3 12V4h8l9.5 9.5-8 8z"/><circle cx="7.5" cy="8" r="1.4"/>',
    "paint": '<rect x="3" y="3" width="14" height="6" rx="1.5"/><path d="M17 6h3v5.5h-8V15"/><rect x="10.5" y="15" width="3" height="6" rx="1"/>',
    "camera": '<path d="M3 8h4l2-3h6l2 3h4v12H3z"/><circle cx="12" cy="13.5" r="3.8"/>',
    "offer": '<path d="M6 3h8l4 4v14H6z"/><path d="M14 3v4h4"/><path d="M9 12h6M9 16h4"/>',
    "key": '<circle cx="8" cy="15.5" r="4.5"/><path d="M11.2 12.3 20 3.5"/><path d="M17 6.5l3 3"/><path d="M14.6 8.9l2 2"/>',
    "wallet": '<path d="M4 7.5h15a1 1 0 0 1 1 1V19a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1z"/><path d="M4 7.5 15 4v3.5"/><path d="M15.5 13.75h4.5"/>',
    "search": '<circle cx="10.5" cy="10.5" r="6.5"/><path d="M15.4 15.4 21 21"/>',
    "check": '<path d="M12 3 4.5 6v5.5c0 4.6 3.2 8.4 7.5 9.5 4.3-1.1 7.5-4.9 7.5-9.5V6z"/><path d="M9 12l2.2 2.2L15.5 10"/>',
}

# slug, name, region, (lat, lon), label side on the map, about, homes, getting around, worth knowing
AREAS = [
    ("kanata", "Kanata", "West end", (45.325, -75.900), "above",
     "A large west-end suburb that grew up around Kanata North, Canada’s largest technology park. Kanata Lakes, Beaverbrook, Bridlewood and Morgan’s Grant each have their own feel, from treed older streets to newer builds.",
     "Detached homes and townhomes from the 1960s to today, with some condos",
     "Highway 417 runs through it, with buses to downtown and a Park &amp; Ride at Eagleson Road",
     "Check which side of the 417 you’ll drive from. Kanata North and Kanata South are different commutes."),
    ("stittsville", "Stittsville", "West end", (45.258, -75.925), "below",
     "Just southwest of Kanata, with a village main street at its centre and newer subdivisions growing around it. The Trans Canada Trail follows the old rail line right through town.",
     "Mostly newer detached homes and townhomes, with older houses near Main Street",
     "Hazeldean Road into Kanata, or Highway 417 at Carp Road or Palladium Drive",
     "New construction is still under way at the edges, so ask what’s planned beside a home you like."),
    ("barrhaven", "Barrhaven", "South end", (45.273, -75.755), "left",
     "One of Ottawa’s biggest suburbs, including Stonebridge, Half Moon Bay and Longfields, with its own shopping, schools and recreation centres.",
     "Detached homes and townhomes, many built in the last twenty-five years",
     "Bus Transitway toward downtown, a VIA Rail station at Fallowfield, and Highway 416 on its west side",
     "It’s big. Older streets near Fallowfield and new ones past the Jock River can be a long way apart in the morning."),
    ("riverside-south", "Riverside South", "South end", (45.268, -75.668), "below-right",
     "A growing community on the east side of the Rideau River, joined to Barrhaven by the Vimy Memorial Bridge and to downtown by the O-Train.",
     "Newer detached homes and townhomes, with more on the way",
     "Limebank and Bowesville stations on O-Train Line 2, with a Park &amp; Ride at Bowesville",
     "Shops and schools are still being added, so check what’s open now and what’s only planned."),
    ("findlay-creek", "Findlay Creek", "South end", (45.312, -75.600), "right",
     "A newer community off Bank Street and Leitrim Road near the airport, beside the Leitrim Wetland and its boardwalk trail.",
     "Mostly newer townhomes and detached homes",
     "Leitrim station on O-Train Line 2, with a Park &amp; Ride, or Bank Street into the city",
     "It’s close to the airport, so visit at different times of day to hear the flight paths for yourself."),
    ("orleans", "Orléans", "East end", (45.470, -75.515), "below",
     "A large, bilingual community along the Ottawa River, with Petrie Island’s beaches, Place d’Orléans shopping, and established and newer neighbourhoods side by side.",
     "A wide mix, from bungalows and split-levels to new townhomes and low-rise condos",
     "Highway 174 and buses to downtown. An O-Train extension with five east-end stations has been built and was in testing in late 2026",
     "Check <a href=\"https://www.octranspo.com/en/o-train-extension/\" target=\"_blank\" rel=\"noopener\">OC Transpo</a> for the O-Train opening date before you count on it for your commute."),
    ("manotick", "Manotick", "Rural south", (45.226, -75.683), "right",
     "A historic village on the Rideau River, known for Watson’s Mill and the shops around it.",
     "Village houses, larger lots, estate homes and waterfront",
     "Mostly by car, with Highway 416 a few minutes west",
     "Many homes here are on a well and septic system. We make inspecting both part of your offer."),
    ("westboro", "Westboro", "Inner west", (45.391, -75.755), "left",
     "A walkable inner-city neighbourhood centred on Richmond Road’s shops and restaurants, a short walk from Westboro Beach and the Ottawa River pathways.",
     "Older singles, modern infill semis and condos",
     "Bus Transitway now, with a station on the O-Train’s west extension under construction",
     "Older and newly built homes sit side by side, so prices on one street can vary a lot. Recent sales matter more than averages."),
    ("glebe", "The Glebe", "Central", (45.402, -75.691), "right",
     "Our home base. A central neighbourhood between Bank Street, Lansdowne Park, Dow’s Lake and the Rideau Canal.",
     "Older brick homes, semis and low-rise condos",
     "Walk, bike or bus downtown along Bank Street and the canal pathways",
     "Many homes are around a century old. We look closely at wiring, plumbing, foundations and parking."),
]

# O-Train access shown in the comparison table (update as extensions open)
TRAIN = {"riverside-south": "Line 2", "findlay-creek": "Line 2", "glebe": "Line 2, at Dow’s Lake", "orleans": "Coming", "westboro": "Coming"}

HILL = (45.4236, -75.7009)  # Parliament Hill

def km_from_hill(p):
    (a, b), (c, d) = [tuple(map(math.radians, x)) for x in (HILL, p)]
    h = math.sin((c - a) / 2) ** 2 + math.cos(a) * math.cos(c) * math.sin((d - b) / 2) ** 2
    return round(2 * 6371 * math.asin(math.sqrt(h)))

# ---------- Map: simplified by hand, lat/lon points joined with smooth curves ----------
W, H = 900, 720
LON0, LON1, LAT0, LAT1 = -76.02, -75.42, 45.19, 45.529
def xy(lat, lon):
    return (lon - LON0) / (LON1 - LON0) * W, (LAT1 - lat) / (LAT1 - LAT0) * H

def curve(pts):
    p = [xy(*q) for q in pts]
    d = f"M{p[0][0]:.0f} {p[0][1]:.0f}"
    for i in range(len(p) - 1):  # Catmull-Rom to Bezier
        a, b, c, e = p[max(i - 1, 0)], p[i], p[i + 1], p[min(i + 2, len(p) - 1)]
        d += f"C{b[0] + (c[0] - a[0]) / 6:.0f} {b[1] + (c[1] - a[1]) / 6:.0f} {c[0] - (e[0] - b[0]) / 6:.0f} {c[1] - (e[1] - b[1]) / 6:.0f} {c[0]:.0f} {c[1]:.0f}"
    return d

OTTAWA_R = [(45.500, -76.06), (45.470, -75.99), (45.432, -75.935), (45.392, -75.875), (45.375, -75.815), (45.388, -75.782),
            (45.402, -75.758), (45.414, -75.735), (45.421, -75.716), (45.430, -75.702), (45.443, -75.697), (45.458, -75.675),
            (45.470, -75.640), (45.476, -75.600), (45.487, -75.545), (45.507, -75.490), (45.523, -75.400)]
LAKE = [(45.470, -75.99), (45.432, -75.935), (45.394, -75.875), (45.378, -75.825)]  # the river widens here (Lac Deschênes)
RIDEAU_R = [(45.443, -75.697), (45.432, -75.682), (45.418, -75.667), (45.402, -75.672), (45.386, -75.678), (45.370, -75.698), (45.350, -75.703),
            (45.321, -75.698), (45.290, -75.706), (45.266, -75.703), (45.243, -75.694), (45.225, -75.688), (45.200, -75.686), (45.175, -75.668)]
CANAL = [(45.427, -75.697), (45.419, -75.689), (45.410, -75.682), (45.402, -75.683), (45.396, -75.692), (45.394, -75.703), (45.384, -75.698), (45.371, -75.697)]
H417 = [(45.268, -76.04), (45.279, -75.965), (45.300, -75.920), (45.318, -75.884), (45.336, -75.836), (45.347, -75.800), (45.362, -75.765), (45.385, -75.735),
        (45.400, -75.715), (45.408, -75.695), (45.415, -75.670), (45.419, -75.627), (45.395, -75.603), (45.366, -75.565), (45.345, -75.520), (45.338, -75.400)]
H174 = [(45.419, -75.627), (45.432, -75.607), (45.449, -75.583), (45.467, -75.545), (45.482, -75.512), (45.494, -75.476), (45.510, -75.400)]
H416 = [(45.342, -75.815), (45.310, -75.808), (45.275, -75.797), (45.235, -75.755), (45.170, -75.715)]
LINE2 = [(45.409, -75.722), (45.398, -75.709), (45.386, -75.696), (45.376, -75.684), (45.360, -75.659), (45.350, -75.654), (45.318, -75.632), (45.285, -75.640), (45.267, -75.668)]
LINE1 = [(45.404, -75.735), (45.409, -75.722), (45.413, -75.713), (45.420, -75.700), (45.424, -75.690), (45.419, -75.682), (45.412, -75.665), (45.421, -75.638), (45.431, -75.608)]

def ottawa_map(prefix="", title="Map of Ottawa showing the nine neighbourhoods we cover"):
    """prefix is put before #slug in the links ('' on the guide itself, 'neighbourhoods.html' elsewhere)."""
    pins = ""
    for slug, name, _r, pos, side, *_ in AREAS:
        x, y = xy(*pos)
        dx, dy, anchor = {"above": (0, -20, "middle"), "below": (0, 45, "middle"), "left": (-18, 8, "end"), "right": (18, 8, "start"),
                          "below-right": (16, 20, "start")}[side]
        pins += (f'<a href="{prefix}#{slug}" class="om-pin"><circle class="om-hit" cx="{x:.0f}" cy="{y:.0f}" r="30"/><circle class="om-dot" cx="{x:.0f}" cy="{y:.0f}" r="10"/>'
                 f'<text x="{x + dx:.0f}" y="{y + dy:.0f}" text-anchor="{anchor}">{name}</text></a>')
    hx, hy = xy(*HILL)
    rx, ry = xy(45.4315, -75.934)
    return f'''<svg class="ottawa-map" viewBox="0 0 {W} {H}" role="group" aria-label="{title}">
        <rect class="om-land" width="{W}" height="{H}"/>
        <path class="om-river" d="{curve(OTTAWA_R)}"/><path class="om-lake" d="{curve(LAKE)}"/>
        <path class="om-rideau" d="{curve(RIDEAU_R)}"/><path class="om-canal" d="{curve(CANAL)}"/>
        <g class="om-case"><path d="{curve(H417)}"/><path d="{curve(H174)}"/><path d="{curve(H416)}"/></g>
        <g class="om-road"><path d="{curve(H417)}"/><path d="{curve(H174)}"/><path d="{curve(H416)}"/></g>
        <path class="om-rail" d="{curve(LINE1)}"/><path class="om-rail" d="{curve(LINE2)}"/>
        <g class="om-lbl" aria-hidden="true"><text class="om-water om-on" transform="translate({rx:.0f} {ry:.0f}) rotate(43)" text-anchor="middle" dy="6">Ottawa River</text>
          <text class="om-water" x="{xy(45.337, -75.69)[0]:.0f}" y="{xy(45.337, -75.69)[1]:.0f}" text-anchor="end" dx="-14">Rideau River</text>
          <text x="{xy(45.296, -75.985)[0]:.0f}" y="{xy(45.296, -75.985)[1]:.0f}">417</text><text x="{xy(45.352, -75.50)[0]:.0f}" y="{xy(45.352, -75.50)[1]:.0f}">417</text>
          <text x="{xy(45.238, -75.79)[0]:.0f}" y="{xy(45.238, -75.79)[1]:.0f}">416</text><text x="{xy(45.448, -75.612)[0]:.0f}" y="{xy(45.448, -75.612)[1]:.0f}" text-anchor="end">174</text></g>
        <g class="om-hill" aria-hidden="true"><path d="M{hx:.0f} {hy - 11:.0f}l3.4 7 7.6 1-5.5 5.4 1.3 7.6-6.8-3.6-6.8 3.6 1.3-7.6-5.5-5.4 7.6-1z"/><text x="{hx - 4:.0f}" y="{hy - 42:.0f}" text-anchor="middle">Parliament Hill</text></g>
        {pins}
      </svg>'''

MAP_KEY = '<p class="map-key"><span><i class="k-rail"></i>O-Train (open lines)</span><span><i class="k-road"></i>Highways</span><span>Simplified map</span></p>'

def photo(name, alt, eager=False):
    s = f"assets/img/{name}"
    return f'''<picture class="head-photo">
        <source type="image/avif" srcset="{s}-700.avif 700w, {s}-1200.avif 1200w" sizes="(max-width: 900px) 92vw, 30rem">
        <img src="{s}-1200.webp" srcset="{s}-700.webp 700w, {s}-1200.webp 1200w" sizes="(max-width: 900px) 92vw, 30rem" width="1200" height="800" alt="{alt}"{' fetchpriority="high"' if eager else ' loading="lazy"'}>
      </picture>'''

def steps(items):
    return '<ol class="guide-steps">\n' + "\n".join(
        f'      <li class="guide-step">{svg(ICON[i])}<div><h3>{t}</h3><p>{d}</p></div></li>' for i, t, d in items) + "\n    </ol>"

# ---------- Neighbourhoods ----------
NB_FAQ = [
    ("Which Ottawa neighbourhoods have the newest homes?",
     "Findlay Creek, Riverside South, the south side of Barrhaven and the edges of Stittsville, Kanata and Orléans have most of the new construction. The Glebe and Westboro are older, with new infill homes built between them."),
    ("Which of these neighbourhoods are on the O-Train?",
     "Riverside South and Findlay Creek are near Line 2 stations today, and the Glebe is close to the Dow’s Lake station. Extensions to Orléans in the east and past Westboro in the west have been under construction, so check OC Transpo for opening dates."),
    ("Where can I find a bigger lot near Ottawa?",
     "Start with Manotick and the villages around it, where larger lots, estate homes and waterfront are common. Expect a well and septic system on many of them."),
    ("What do homes cost in each neighbourhood?",
     "It changes month to month and street to street, so we don’t publish a single number that would mislead you. Tell us the area and the type of home and we’ll send you recent sales."),
]

def neighbourhoods_page(faq_html, search_cta):
    rows = "\n".join(
        f'          <tr><th scope="row"><a href="#{s}">{n}</a></th><td>{r}</td><td>{km_from_hill(p)} km</td><td>{TRAIN.get(s, '–')}</td></tr>'
        for s, n, r, p, *_ in AREAS)
    cards = "\n".join(f'''    <article class="nb" id="{s}">
      <div class="nb-head"><h2>{n}</h2><span class="nb-tag">{r} · {km_from_hill(p)} km from Parliament Hill</span></div>
      <p>{about}</p>
      <dl>
        <div><dt>Homes</dt><dd>{homes}</dd></div>
        <div><dt>Getting around</dt><dd>{move}</dd></div>
        <div><dt>Worth knowing</dt><dd>{tip}</dd></div>
      </dl>
    </article>''' for s, n, r, p, _side, about, homes, move, tip in AREAS)
    return f'''
<main id="main">
  <section class="wrap page-head">
    <h1>Ottawa neighbourhoods, compared</h1>
    <p class="lede">Nine areas we cover: what the homes are like, how you’d get around, and what to check before you choose.</p>
  </section>

  <section class="wrap nb-top" aria-label="Map and comparison">
    <div class="map-card">
      {ottawa_map()}
      {MAP_KEY}
    </div>
    <div class="nb-table">
      <table class="nb-compare">
        <caption class="vh">Ottawa neighbourhoods compared by location, distance and O-Train access</caption>
        <thead><tr><th scope="col">Area</th><th scope="col">Where</th><th scope="col">Distance*</th><th scope="col">O-Train</th></tr></thead>
        <tbody>
{rows}
        </tbody>
      </table>
      <p class="fine">*Straight line from Parliament Hill, so the drive is longer.</p>
    </div>
  </section>

  <section class="wrap section nb-list">
{cards}
  </section>

  <section class="band">
    <div class="wrap section faq" aria-labelledby="nfaq-h">
      <h2 id="nfaq-h">Common questions</h2>
      {faq_html(NB_FAQ)}
    </div>
  </section>

  <section class="wrap section closing">
    <h2>Weighing two neighbourhoods?</h2>
    <p>We’ll pull recent sales for both so you can compare prices, how fast homes are selling and what your budget gets you.</p>
    {search_cta}
  </section>
</main>
'''

# ---------- Selling ----------
SELL_FAQ = [
    ("How much does it cost to sell a home in Ottawa?",
     "The main costs are real estate commission plus HST, a lawyer, any mortgage penalty, and whatever you spend getting the home ready and moving. Commission isn’t set by law or by the real estate board. It’s agreed with you in writing before you list. Sellers don’t pay land transfer tax."),
    ("Will I pay tax when I sell my home?",
     "Usually not on a home that was your principal residence the whole time you owned it, but you still have to report the sale on your tax return. Rentals, second homes and homes owned for less than a year can be taxed differently, so ask an accountant first."),
    ("Should I sell first or buy first?",
     "Selling first tells you exactly what you can spend. Buying first means you know where you’re going, but you may carry two homes for a while. We look at how fast homes like yours are selling, then line up your closing dates."),
    ("Do I have to tell buyers what other offers say?",
     "No. In Ontario, everyone who makes an offer is entitled to know how many offers there are. Whether to share what’s in them is your choice, given in writing."),
    ("Should I renovate before I sell?",
     "Often it’s the small jobs that matter: paint, repairs, lighting and cleaning. We’ll walk through with you first, so you don’t spend money buyers won’t pay you back for."),
]

def selling_page(st, faq_html, change):
    m = st["market"]; dom, stl, moi = m["daysOnMarket"], m["saleToListRatio"], m["monthsOfInventory"]
    now = "\n".join(f'      <div class="kpi"><dt>{l}</dt><dd class="kpi-val">{v}</dd><dd><span class="chg">{c}</span></dd></div>' for l, v, c in (
        ("Typical days to sell", f'{dom["value"]} days', f'{dom["lastYear"]} days a year ago'),
        ("Sold for, vs asking price", f'{stl["value"]:.1f}%', f'{stl["lastYear"]:.1f}% a year ago'),
        ("Months of homes for sale", f'{moi["value"]:.1f}', f'{moi["lastYear"]:.1f} a year ago'),
        ("Homes for sale", f'{m["activeListings"]["value"]:,}', change(m["activeListings"]["yoy"]))))
    return f'''
<main id="main">
  <section class="wrap page-head has-photo">
    <div class="head-copy">
      <h1>Selling a home in Ottawa</h1>
      <p class="lede">What happens, what it costs and how long it takes, with one person handling it from the first walk-through to closing day.</p>
      <div class="actions"><a class="btn" href="home-value.html">What’s my home worth?</a><a class="btn btn-quiet" href="contact.html#selling">Let’s talk</a></div>
    </div>
    {photo("parliament-hill", "Parliament Hill and the Library of Parliament in Ottawa", True)}
  </section>

  <section class="wrap section" aria-labelledby="sell-steps">
    <h2 id="sell-steps">How selling works</h2>
    {steps([
        ("price", "Find the right price", "We walk through your home, study recent sales nearby and show you the numbers behind the price."),
        ("paint", "Get it ready", "Repairs, paint, staging and cleaning, but only what’s worth doing for your home."),
        ("camera", "Launch it", "Professional photos and video, an MLS® listing, showings and open houses if you want them."),
        ("offer", "Choose your offer", "Price is one part. We go through the deposit, conditions and closing date with you before you sign."),
        ("key", "Close", "Your lawyer handles the paperwork and the money. We keep the dates and conditions on track until the keys change hands."),
    ])}
  </section>

  <section class="band">
    <div class="wrap section" aria-labelledby="sell-now">
      <div class="split-head"><h2 id="sell-now">Selling right now</h2><a class="link" href="market.html">See the full market report</a></div>
      <dl class="kpis guide-kpis">
{now}
      </dl>
      <p class="fine guide-note">Citywide, {st['label']}. Source: {st['source']}. Your street and type of home can look quite different.</p>
    </div>
  </section>

  <section class="wrap section topic" aria-labelledby="sell-cost">
    <div class="topic-intro">
      <h2 id="sell-cost">What it costs to sell</h2>
      <p>We’ll go through each of these with you before you list, so you know roughly what you’ll keep.</p>
    </div>
    <ul class="checks">
      <li><strong>Commission, plus HST.</strong> Agreed with you in writing. There’s no standard rate in Ontario</li>
      <li><strong>Lawyer.</strong> Closes the sale, pays off your mortgage and sends you the balance</li>
      <li><strong>Mortgage penalty.</strong> Possible if you break your term early. Ask your lender before you list, and ask about moving the mortgage to your next home</li>
      <li><strong>Getting ready.</strong> Repairs, paint, staging and moving, depending on the home</li>
      <li><strong>No land transfer tax.</strong> In Ontario, the buyer pays it</li>
    </ul>
  </section>

  <section class="band">
    <div class="wrap section faq" aria-labelledby="sfaq-h">
      <h2 id="sfaq-h">Common questions</h2>
      {faq_html(SELL_FAQ)}
    </div>
  </section>

  <section class="wrap section closing">
    <h2>Start with what it’s worth</h2>
    <p>Send your address and we’ll reply with a value based on recent sales nearby. It’s free, and there’s no obligation to list.</p>
    <div class="actions"><a class="btn" href="home-value.html">What’s my home worth?</a><a class="btn btn-quiet" href="contact.html#selling">Let’s talk</a></div>
  </section>
</main>
'''

# ---------- Buying ----------
def ontario_ltt(p):
    """Same brackets as ontarioLTT in assets/js/site.js."""
    t, last = 0, 0
    for top, r in ((55000, .005), (250000, .01), (400000, .015), (2000000, .02), (float("inf"), .025)):
        t += max(0, min(p, top) - last) * r; last = top
        if p <= top: break
    return t

def min_down(p):
    return p * .2 if p >= 1500000 else (p * .05 if p <= 500000 else 25000 + (p - 500000) * .1)

BUY_FAQ = [
    ("How much money do I need to buy a home in Ottawa?",
     "Your down payment plus closing costs. The minimum down payment is 5% of the first $500,000 and 10% of the rest, and 20% on homes at $1.5 million or more. For closing costs, a common rule of thumb is 1.5% to 4% of the price."),
    ("Do first-time buyers pay land transfer tax in Ontario?",
     "Often less, and sometimes none. Eligible first-time buyers get up to $4,000 back, which covers the full tax on homes up to $368,333. Ottawa has no city land transfer tax on top."),
    ("Should I get pre-approved before looking?",
     "Yes. It shows what a lender is likely to offer, holds a rate for a while, and helps sellers take your offer seriously. It isn’t a guarantee, so many buyers still make their offer conditional on financing."),
    ("Who pays the buyer’s agent?",
     "It’s set out in the buyer representation agreement you sign with the brokerage. Sellers often offer to cover some or all of it, but not always, so we go through it with you before you sign and before you make an offer."),
    ("Is there HST on a home?",
     "Not usually on a resale home. New homes are different: HST applies, and rebates can bring it down or cancel it, especially for first-time buyers. Always check whether a builder’s price already includes them."),
]

def buying_page(st, faq_html, search_cta):
    rows = "\n".join(
        f'''          <tr><th scope="row">{t['type']}</th><td>{money(t['value'])}</td><td>{money(min_down(t['value']))}</td><td>{money(ontario_ltt(t['value']))}</td><td>{money(max(0, ontario_ltt(t['value']) - 4000))}</td></tr>'''
        for t in st["benchmarkByType"])
    return f'''
<main id="main">
  <section class="wrap page-head has-photo">
    <div class="head-copy">
      <h1>Buying a home in Ottawa</h1>
      <p class="lede">The steps, the cash you’ll need and the programs that can help, so there are no surprises on closing day.</p>
      <div class="actions"><a class="btn" href="contact.html#search">Start my custom search</a><a class="btn btn-quiet" href="calculators.html#afford">What can I afford?</a></div>
    </div>
    {photo("rideau-canal", "The Rideau Canal in downtown Ottawa, with Parliament and the Château Laurier behind it", True)}
  </section>

  <section class="wrap section" aria-labelledby="buy-steps">
    <h2 id="buy-steps">How buying works</h2>
    {steps([
        ("wallet", "Know your budget", "Get pre-approved, then use our calculators to see the monthly payment and the cash you’ll need."),
        ("search", "Search and see homes", "We set up a custom search, book showings and tell you what we’d worry about in each home."),
        ("price", "Price it", "Recent sales of similar homes tell us what it’s worth, which isn’t always the asking price."),
        ("offer", "Make your offer", "Price, deposit, closing date, and conditions such as financing, an inspection or a condo document review."),
        ("check", "Check, then close", "Inspection, lender and lawyer do their part. We’re there for the final walk-through before you get the keys."),
    ])}
  </section>

  <section class="band">
    <div class="wrap section" aria-labelledby="buy-cash">
      <div class="split-head"><h2 id="buy-cash">Cash you’d need</h2><a class="link" href="calculators.html">Run your own numbers</a></div>
      <div class="table-wrap cash-wrap" tabindex="0" role="region" aria-labelledby="buy-cash">
      <table class="stats cash">
        <thead><tr><th scope="col">Typical Ottawa home</th><th scope="col">Price</th><th scope="col">Minimum down payment</th><th scope="col">Land transfer tax</th><th scope="col">Same tax, first-time buyer</th></tr></thead>
        <tbody>
{rows}
        </tbody>
      </table>
      </div>
      <p class="fine guide-note">Benchmark prices for {st['label']} from the {st['source']}. Putting down less than 20% adds mortgage insurance. You’ll also pay a lawyer, title insurance and an inspection.</p>
    </div>
  </section>

  <section class="wrap section topic" aria-labelledby="buy-first">
    <div class="topic-intro">
      <h2 id="buy-first">First home? Look at these</h2>
      <p>Each program has its own rules, and some can be combined. We’ll go through which ones fit, and your lender or accountant can confirm.</p>
      <p class="topic-link"><a class="link" href="calculators.html#ltt">Try the land transfer tax calculator →</a></p>
    </div>
    <ul class="checks">
      <li><strong>Land transfer tax refund.</strong> Up to $4,000 back from Ontario</li>
      <li><strong>First Home Savings Account.</strong> Save up to $8,000 a year and $40,000 in total. It’s deductible going in and tax-free coming out for a first home</li>
      <li><strong>Home Buyers’ Plan.</strong> Take up to $60,000 from your RRSP, then pay it back over time</li>
      <li><strong>HST rebates on new homes.</strong> Up to $50,000 of the federal part for eligible first-time buyers, and Ontario has rebates too. <a class="link" href="https://www.canada.ca/en/revenue-agency/services/forms-publications/publications/19-3-10/first-time-home-buyers-gst-hst-rebate.html" target="_blank" rel="noopener">See the CRA’s rules</a></li>
      <li><strong>30-year mortgage.</strong> Open to first-time buyers with less than 20% down, for a lower payment and more interest overall</li>
    </ul>
  </section>

  <section class="band">
    <div class="wrap section faq" aria-labelledby="bfaq-h">
      <h2 id="bfaq-h">Common questions</h2>
      {faq_html(BUY_FAQ)}
    </div>
  </section>

  <section class="wrap section closing">
    <h2>Not sure where to look?</h2>
    <p><a class="link" href="neighbourhoods.html">Compare nine Ottawa neighbourhoods</a>, or tell us your budget and must-haves and we’ll build the search for you.</p>
    {search_cta}
  </section>
</main>
'''

NOT_FOUND = '''
<main id="main" class="wrap">
  <section class="page-head">
    <h1>We can’t find that page</h1>
    <p class="lede">It may have moved. One of these should get you where you were going.</p>
  </section>
  <section class="section">
    <div class="next-links not-found">
      <a class="next" href="selling.html"><span class="h3">Selling</span><span>How it works and what it costs</span></a>
      <a class="next" href="buying.html"><span class="h3">Buying</span><span>The steps and the cash you’ll need</span></a>
      <a class="next" href="market.html"><span class="h3">Ottawa market</span><span>This month’s numbers</span></a>
      <a class="next" href="contact.html"><span class="h3">Contact</span><span>Ask us directly</span></a>
    </div>
  </section>
</main>
'''
