#!/usr/bin/env python3
"""Static site generator for Dinner Cruise Goa (cruisegoa.in).

Run `python3 build.py` from this folder. Never hand-edit the generated HTML.
"""
import datetime
import json, os, html, re
from urllib.parse import quote
from PIL import Image

DOMAIN = "https://cruisegoa.in"
ROOT = os.path.dirname(os.path.abspath(__file__))
BRAND = "Dinner Cruise Goa"
PHONE1 = "+91 7666845198"; WA = "917666845198"; EMAIL = "cruisegoa25@gmail.com"
TEL = PHONE1.replace(" ", "")
VER = "61"
THEME = "#F4F4FB"
OG = "/img/brand/og-dinner-cruise-goa.jpg"

DINNER = [  # id, name, hours, was, now, time, img, note
    ("paradise", "Paradise Dinner Cruise", "2.5 hrs", 1900, 1199, "9:00 – 11:30 PM", "paradise-dinner", "Our most-booked night cruise"),
    ("swasthik", "Swasthik Dinner Cruise", "2.5 hrs", 1500, 1099, "9:00 – 11:30 PM", "swasthik-dinner", "Great value buffet cruise"),
    ("princessa", "Princessa Dinner Cruise", "2.5 hrs", 1900, 1199, "9:00 – 11:30 PM", "princessa-dinner", "Elegant two-deck vessel"),
    ("nirvana", "Nirvana Dinner Cruise", "2.5 hrs", 1999, 1199, "9:00 – 11:30 PM", "nirvana-dinner", "Open-deck dance floor"),
    ("vihaan", "Vihaan Dinner Cruise", "2.5 hrs", 1899, 1199, "9:00 – 11:30 PM", "vihaan-dinner", "Lively DJ & cultural show"),
    ("luxury", "Luxury Dinner Cruise", "3 hrs", 6000, 3999, "8:00 – 11:00 PM", "luxury-dinner", "Premium, intimate & upscale"),
]
META_DESC = {
    "paradise": "Our most-booked night cruise: 2.5 hours on the Mandovi from Panjim with buffet dinner, 2 drinks, live DJ and Goan folk show. ₹1,199 per person, book direct.",
    "swasthik": "Great-value dinner cruise at ₹1,099: 2.5 hours on the Mandovi from Panjim with buffet, 2 drinks, DJ and folk dance. Confirm on WhatsApp.",
    "princessa": "Sail the Mandovi on Princessa, an elegant two-deck boat: buffet dinner, 2 drinks, live DJ and Goan folk show, 9–11:30 PM from Panjim. ₹1,199 per person.",
    "nirvana": "Nirvana's open-deck dance floor under the stars: buffet dinner, 2 drinks, DJ and Goan folk show on a 2.5-hour Panjim night cruise. ₹1,199 per person.",
    "vihaan": "A lively night out on the Mandovi: Vihaan's DJ and cultural show, buffet dinner and 2 drinks, 9–11:30 PM from Panjim. ₹1,199 per person, book direct.",
    "luxury": "Our premium dinner cruise: a 3-hour, more intimate evening on the Mandovi with upscale dining, DJ and folk show, 8–11 PM from Panjim. ₹3,999 per person.",
}
LO = min(c[4] for c in DINNER)
HI = max(c[4] for c in DINNER)

# ---------- icons ----------
def ic(p, fill=False):
    a = 'fill="currentColor"' if fill else 'fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"'
    return f'<svg viewBox="0 0 24 24" {a} aria-hidden="true">{p}</svg>'

I = {
    "clock": ic('<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>'),
    "pin": ic('<path d="M12 21s-7-6.2-7-11a7 7 0 0 1 14 0c0 4.8-7 11-7 11z"/><circle cx="12" cy="10" r="2.5"/>'),
    "hour": ic('<path d="M6 3h12M6 21h12M7 3c0 5 10 5 10 9s-10 4-10 9M17 3c0 5-10 5-10 9"/>'),
    "phone": ic('<path d="M5 3h4l2 5-2.5 1.5a11 11 0 0 0 6 6L16 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 5a2 2 0 0 1 2-2z"/>'),
    "mail": ic('<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 7l9 6 9-6"/>'),
    "arrow": ic('<path d="M5 12h14M13 6l6 6-6 6"/>'),
    "cal": ic('<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M16 3v4M8 3v4M3 10h18"/>'),
    "wa": ic('<path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm5.3 14.1c-.2.6-1.3 1.2-1.8 1.3-.5.1-1 .1-1.7-.1a14 14 0 0 1-6.9-6c-.5-.8-1-2-.9-2.9.1-.9.7-1.5 1-1.8.3-.3.6-.3.8-.3h.6c.2 0 .4 0 .6.5l.9 2.1c.1.2.1.4 0 .6l-.4.6-.4.4c-.1.1-.3.3-.1.6.2.3.8 1.3 1.7 2.1 1.2 1 2.1 1.3 2.4 1.5.3.1.5.1.7-.1l1-1.2c.2-.3.4-.2.7-.1l2 1c.3.1.5.2.5.3.1.2.1.8-.1 1.4z"/>', True),
    "music": ic('<path d="M9 18V5l12-2v13"/><circle cx="6" cy="18" r="3"/><circle cx="18" cy="16" r="3"/>'),
    "food": ic('<path d="M4 3v8a3 3 0 0 0 3 3v7M7 3v8M10 3v8M17 21V3c-2 0-4 2-4 6v5h4"/>'),
    "glass": ic('<path d="M8 3h8l-1 7a3 3 0 0 1-6 0zM12 13v8M8 21h8"/>'),
    "dance": ic('<circle cx="12" cy="4.5" r="2"/><path d="M12 7v6l-4 8M12 13l4 8M7 10l5-3 5 3"/>'),
    "camera": ic('<path d="M4 7h3l2-3h6l2 3h3v13H4z"/><circle cx="12" cy="13" r="4"/>'),
    "moon": ic('<path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/>'),
    "shield": ic('<path d="M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6z"/><path d="M9 12l2 2 4-4"/>'),
    "users": ic('<circle cx="9" cy="8" r="3.5"/><path d="M2 21c0-4 3-6 7-6s7 2 7 6M16 4a3.5 3.5 0 0 1 0 7M22 21c0-3-1.5-5-4-5.7"/>'),
    "check": ic('<path d="M5 12.5l4.5 4.5L19 7.5"/>'),
    "star": ic('<path d="M12 3l2.7 5.6 6.1.9-4.4 4.3 1 6.1L12 17l-5.4 2.9 1-6.1-4.4-4.3 6.1-.9z"/>', True),
    "left": ic('<path d="M15 6l-6 6 6 6"/>'),
    "right": ic('<path d="M9 6l6 6-6 6"/>'),
    "x": ic('<path d="M6 6l12 12M18 6L6 18"/>'),
}

# Brand mark: coral tile, cream crescent moon, ink wave
MARK = ('<svg class="mk" viewBox="0 0 40 40" aria-hidden="true"><rect width="40" height="40" rx="12" fill="#e9b54f"/>'
        '<path d="M18.4 7A9 9 0 1 0 27.6 18.6A7.5 7.5 0 0 1 18.4 7Z" fill="#fbf4ef"/>'
        '<path d="M7 31c3 0 3-2.2 6.5-2.2S17 31 20 31s3-2.2 6.5-2.2S30 31 33 31" fill="none" stroke="#2a0e1f" stroke-width="2.6" stroke-linecap="round"/></svg>')

def wordmark(cls="brand"):
    return f'<a class="{cls}" href="/" aria-label="{BRAND} — home"><img class="logo" src="/img/brand/logo-full-112.webp" srcset="/img/brand/logo-full-56.webp 177w, /img/brand/logo-full-112.webp 354w, /img/brand/logo-full-168.webp 531w" sizes="(max-width:600px) 138px, 164px" width="354" height="112" alt="{BRAND}" decoding="async"></a>'

# ---------- helpers ----------
e = html.escape
SIZES = {}

def ipath(base):
    """Short image name -> path under img/ (hero/<name> or cruises/<cruise>/<name>)."""
    if base.startswith("hero-") or base == "couple-yacht":
        return f"hero/{base}"
    return "cruises/" + re.sub(r"-\d+$", "", base) + "/" + base

def dims(name):
    if name not in SIZES:
        SIZES[name] = Image.open(os.path.join(ROOT, "img", name)).size
    return SIZES[name]

def img(base, alt, sizes="(max-width:600px) 100vw, 400px", lazy=True, cls="", big=False):
    p = ipath(base)
    ws = ["640", "1200"] + (["1920"] if big and os.path.exists(os.path.join(ROOT, f"img/{p}-1920.webp")) else [])
    srcset = ", ".join(f"/img/{p}-{w}.webp {dims(f'{p}-{w}.webp')[0]}w" for w in ws)
    w, h = dims(f"{p}-1200.webp")
    extra = ' loading="lazy" decoding="async"' if lazy else ' fetchpriority="high"'
    c = f' class="{cls}"' if cls else ""
    return f'<img src="/img/{p}-1200.webp" srcset="{srcset}" sizes="{sizes}" width="{w}" height="{h}" alt="{e(alt)}"{c}{extra}>'

def inr(n): return f"₹{n:,}"
def slugify(t): return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")
def curl(c): return "/cruises/" + slugify(c[1]) + "/"
def off(c): return round((1 - c[4] / c[3]) * 100)
def jetty_of(c): return "Captain of Ports Jetty, Panjim" if c[0] == "paradise" else "Panjim Jetty, Mandovi River"
def wa_link(text): return f"https://wa.me/{WA}?text={quote(text)}"

def head(eyebrow, h2, lead="", center=False):
    p = f"<p>{lead}</p>" if lead else ""
    return f'<div class="head{" c" if center else ""} rv"><span class="kicker">{eyebrow}</span><h2>{h2}</h2>{p}</div>'

# ---------- cards ----------
def card(c, n=1, d=0):
    k, name, hrs, was, now, time, im, note = c
    u = curl(c)
    first, rest = name.split(" ", 1)
    sizes = "(max-width:700px) 100vw, (max-width:1100px) 50vw, 560px"
    return f'''<article class="boat rv" style="--d:{d:.2f}s">
<a class="boat-media" href="{u}" tabindex="-1" aria-hidden="true">{img(im, f"{name} on the Mandovi River, Goa", sizes)}</a>
<div class="boat-body">
<p class="boat-no"><span>No. {n:02d}</span>{e(note)}</p>
<h3><a href="{u}"><span>{e(first)}</span> {e(rest)}</a></h3>
<dl class="boat-meta"><div><dt>Sails</dt><dd>{time}</dd></div><div><dt>Duration</dt><dd>{hrs}</dd></div><div><dt>Per person</dt><dd class="price"><s>{inr(was)}</s> <b>{inr(now)}</b></dd></div></dl>
<p class="boat-act"><a class="lnk" href="#book" data-book="{e(name)}">Reserve {I["arrow"]}</a><a class="lnk mute" href="{u}">The boat</a></p>
</div></article>'''

def bento(lst, feature=True, start=1):
    return '<div class="fleet">' + "".join(card(c, n=start + i, d=(i % 2) * .1) for i, c in enumerate(lst)) + "</div>"

# ---------- policies / booking ----------
POLICY = [
    ("Payment", "A small deposit confirms your seats; the balance is paid before boarding. Instalment options are available for groups."),
    ("Cancellation", "Free cancellation up to 72 hours before departure. Cancellations within 72 hours carry a 50% fee; under 24 hours or no-show is non-refundable."),
    ("Weather", "If the captain cancels or changes a cruise for weather or safety, you can reschedule free or get a full refund (5–7 working days to your original payment method)."),
]

def booking():
    opts = "".join(f"<option>{e(c[1])}</option>" for c in DINNER)
    pol = "".join(f'<details><summary>{t}</summary><p>{p}</p></details>' for t, p in POLICY)
    return f'''<section class="sec book" id="book"><div class="wrap book-in">
<div class="book-side rv">
<span class="kicker">Reserve your seats</span>
<h2>Book in under a <em>minute</em></h2>
<p>Pick a cruise and date — we confirm on WhatsApp with the best direct price. No hidden fees, no middlemen.</p>
<ul class="reach">
<li><a href="https://wa.me/{WA}" target="_blank" rel="noopener"><small>WhatsApp · fastest</small>{PHONE1}</a></li>
<li><a href="tel:{TEL}"><small>Call 24×7</small>{PHONE1}</a></li>
<li><a href="mailto:{EMAIL}"><small>Email</small>{EMAIL}</a></li>
</ul>
<div class="pol">{pol}</div>
</div>
<form class="form rv" id="book-form" style="--d:.1s">
<h3>Check availability <small>Tonight or any night</small></h3>
<div class="f full"><label for="f-cruise">Cruise</label><select id="f-cruise" name="cruise" required>{opts}</select></div>
<div class="f"><label for="f-date">Date</label><input id="f-date" name="date" type="date" required></div>
<div class="f"><label for="f-guests">Guests</label><input id="f-guests" name="guests" type="number" min="1" max="200" value="2" required></div>
<div class="f"><label for="f-name">Your name</label><input id="f-name" name="name" autocomplete="name" required></div>
<div class="f"><label for="f-phone">Phone</label><input id="f-phone" name="phone" type="tel" autocomplete="tel" inputmode="tel" required></div>
<div class="f full"><label for="f-msg">Occasion / note (optional)</label><textarea id="f-msg" name="msg" rows="3" placeholder="Birthday, anniversary, veg meals, group of 20…"></textarea></div>
<button class="btn wa full" type="submit">{I["wa"]} Send on WhatsApp</button>
<p class="fnote full">Opens WhatsApp with your details pre-filled. We reply within minutes.</p>
</form>
</div></section>'''

# ---------- FAQ ----------
FAQ_ALL = [
    ("What is the price of a dinner cruise in Goa?", "Dinner cruises on the Mandovi River start at ₹1,099 per person (Swasthik Dinner Cruise). Most popular cruises — Paradise, Princessa, Nirvana and Vihaan — are ₹1,199 with buffet dinner. The premium Luxury Dinner Cruise is ₹3,999."),
    ("What time does the dinner cruise start?", "Most dinner cruises board around 8:45 PM and sail 9:00 – 11:30 PM. The Luxury Dinner Cruise runs 8:00 – 11:00 PM. Please arrive 20–30 minutes early."),
    ("Where do the dinner cruises depart from?", "All dinner cruises depart from Panjim (Panaji), North Goa, on the Mandovi River. Most boats board at the Panjim jetties near the Captain of Ports. Exact boarding point is shared on confirmation."),
    ("What is included in a dinner cruise?", "A 2–3 hour river cruise with a live DJ, Goan and Portuguese folk dance performances, games, appetisers and a veg/non-veg buffet dinner. Most packages also include 2 complimentary drinks."),
    ("Is the dinner cruise suitable for families and kids?", "Yes. Our dinner cruises are family-friendly, with seating, music, cultural shows and safety equipment on board. Couples, families, friends and corporate groups all sail with us."),
    ("Do you offer group or corporate bookings?", "Yes — we offer group discounts and can arrange birthdays, anniversaries, office parties and private charters. Message us on WhatsApp with your group size and date."),
    ("What is the cancellation policy?", "Free cancellation up to 72 hours before departure; 50% fee within 72 hours; no refund under 24 hours or for no-shows. Weather cancellations by the captain get a free reschedule or full refund."),
    ("How do I book a dinner cruise?", "Fill in the booking form on this website, or message us on WhatsApp or call +91 7666845198. Tell us the cruise, date and number of guests — we check availability and confirm your seats on WhatsApp within minutes."),
    ("How do I pay for my booking?", "A small deposit confirms your seats and the balance is paid before boarding. We share the payment details on WhatsApp when we confirm your booking. Instalment options are available for groups."),
    ("How far in advance should I book?", "Book 2–3 days ahead for weekends, and earlier for Christmas, New Year and the December–January peak season, when cruises sell out. On quieter weekdays, same-day bookings are often possible — message us to check."),
    ("Are there child prices?", "Child rates differ from boat to boat. Send us your children's ages on WhatsApp and we will quote the exact price for your family."),
    ("How early should I arrive at the jetty?", "Please arrive 20–30 minutes before departure. Boarding closes on time and the boat cannot wait for late guests."),
    ("Is vegetarian food available on the dinner cruise?", "Yes. The dinner cruise buffet always has both vegetarian and non-vegetarian dishes. Let us know about any special dietary needs when you book."),
    ("What should I wear on the cruise?", "Smart-casual is perfect. Comfortable shoes are best for the dance floor, and a light layer helps as the deck gets breezy after dark."),
    ("Do cruises run during the monsoon?", "Schedules can change with the weather during the monsoon (June–September), so please check with us on WhatsApp before planning. If the captain cancels a cruise for weather or safety, you get a free reschedule or a full refund."),
]
FAQ_CATS = [
    ("prices", "Prices & booking", [0, 7, 8, 9, 10, 5]),
    ("timings", "Timings & location", [1, 2, 11]),
    ("onboard", "On board", [3, 12, 13, 4]),
    ("policies", "Policies & weather", [6, 14]),
]
FAQ_HOME = [0, 1, 2, 3, 4, 5]
FAQ_DINNER = [0, 1, 3, 2, 4, 5, 6]
FAQ_CONTACT = [2, 9, 7, 5, 6]

def faq_items(idx, cls="rv"):
    return "".join(f'<details class="{cls}"><summary>{e(q)}</summary><div class="a"><p>{e(a)}</p></div></details>' for q, a in (FAQ_ALL[i] for i in idx))

def faq(idx):
    return f'''<section class="sec faq-sec" id="faq"><div class="wrap faq-grid">
<div class="faq-side rv"><span class="kicker">Good to know</span><h2>Questions, <em>answered</em></h2>
<p>Still unsure? Real people reply on WhatsApp in minutes, any time of day.</p>
<a class="btn ghost" href="/faq/">See all {len(FAQ_ALL)} questions {I["arrow"]}</a></div>
<div class="faq">{faq_items(idx)}</div>
</div></section>'''

def faq_ld(idx):
    return {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": FAQ_ALL[i][0], "acceptedAnswer": {"@type": "Answer", "text": FAQ_ALL[i][1]}} for i in idx]}

# ---------- chrome ----------
NAV = [("/cruises/", "Cruises"), ("/gallery/", "Gallery"), ("/faq/", "FAQ"), ("/contact/", "Contact")]

def header(path):
    links = "".join(f'<a href="{u}"{" aria-current=\"page\"" if path.startswith(u) else ""}>{t}</a>' for u, t in NAV)
    return f'''<a class="skip" href="#main">Skip to content</a>
<header class="hdr"><div class="hdr-in">
{wordmark()}
<nav class="nav" id="nav" aria-label="Main">{links}<a class="btn sm nav-cta" href="#book">Book a cruise</a></nav>
<button class="burger" type="button" aria-label="Menu" aria-controls="nav" aria-expanded="false"><span></span><span></span></button>
</div></header>'''

FOOTER = f'''<footer class="ftr">
<div class="wrap ftr-cta">
<p class="ftr-big">The river is <em>waiting</em>.</p>
<div class="ctas"><a class="btn" href="#book">Book a cruise {I["arrow"]}</a><a class="btn ghost-l" href="https://wa.me/{WA}" target="_blank" rel="noopener">{I["wa"]} WhatsApp us</a></div>
</div>
<div class="wrap ftr-grid">
<div class="ftr-brand">{wordmark("brand")}<p>Dinner cruises on the Mandovi River, Panjim — booked directly with the boat owners. 10+ years, 10,000+ happy guests.</p></div>
<div><h4>Cruises</h4><ul><li><a href="/cruises/">All dinner cruises</a></li>{"".join(f'<li><a href="{curl(c)}">{e(c[1])}</a></li>' for c in DINNER)}</ul></div>
<div><h4>Help</h4><ul><li><a href="/faq/">FAQ</a></li><li><a href="/gallery/">Photo gallery</a></li><li><a href="/contact/">Contact &amp; jetty</a></li><li><a href="/faq/#policies">Cancellation policy</a></li><li><a href="/contact/#book">Group bookings</a></li></ul></div>
<div><h4>Contact</h4><ul><li><a href="tel:{TEL}">{PHONE1}</a></li><li><a href="mailto:{EMAIL}">{EMAIL}</a></li><li>Panjim, North Goa, India</li></ul></div>
</div>
<div class="wrap ftr-base"><p>© <span id="yr">2026</span> {BRAND}. All rights reserved.</p><p>Prices per person, subject to availability.</p></div>
</footer>
<nav class="mbar" aria-label="Quick actions"><a href="tel:{TEL}">{I["phone"]}<span>Call</span></a><a class="wa" href="https://wa.me/{WA}" target="_blank" rel="noopener">{I["wa"]}<span>WhatsApp</span></a><a class="bk" href="#book">{I["cal"]}<span>Book now</span></a></nav>
'''

# ---------- structured data ----------
def org_ld():
    return {
        "@type": ["TravelAgency", "LocalBusiness"], "@id": DOMAIN + "/#org", "name": BRAND, "url": DOMAIN + "/",
        "logo": DOMAIN + "/img/brand/logo-full.png", "image": DOMAIN + OG,
        "telephone": PHONE1, "email": EMAIL, "priceRange": f"{inr(LO)} – {inr(HI)}",
        "address": {"@type": "PostalAddress", "addressLocality": "Panjim", "addressRegion": "Goa", "postalCode": "403001", "addressCountry": "IN"},
        "areaServed": "Goa, India", "openingHours": "Mo-Su 00:00-23:59",
        "contactPoint": {"@type": "ContactPoint", "telephone": PHONE1, "contactType": "reservations", "availableLanguage": ["en", "hi"]},
    }

def items_ld(lst):
    return {"@type": "ItemList", "name": "Dinner cruises in Goa", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "url": DOMAIN + curl(c), "item": {
            "@type": ["Product", "TouristTrip"], "name": c[1], "image": f"{DOMAIN}/img/{ipath(c[6])}-1200.webp",
            "description": f"{c[1]} on the Mandovi River, Panjim, Goa. {c[5]}, {c[2]}. {c[7]}.",
            "touristType": ["Couples", "Families", "Groups"],
            "offers": {"@type": "Offer", "price": c[4], "priceCurrency": "INR", "availability": "https://schema.org/InStock", "url": DOMAIN + curl(c), "seller": {"@id": DOMAIN + "/#org"}}}}
        for i, c in enumerate(lst)]}

def crumbs_ld(*trail):
    items = [("Home", "/")] + list(trail)
    return {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": DOMAIN + u} for i, (n, u) in enumerate(items)]}

def crumbs(*trail):
    parts = ['<a href="/">Home</a>'] + [f'<a href="{u}">{e(n)}</a>' for n, u in trail[:-1]] + [f'<span aria-current="page">{e(trail[-1][0])}</span>']
    return '<nav class="crumbs" aria-label="Breadcrumb">' + '<i>/</i>'.join(parts) + "</nav>"

# ---------- page shell ----------
def og_card(path, photo, title, accent, detail, alt):
    """Render a 1200x630 social card for this page; returns (url path, alt). Falls back to the brand card."""
    slug = path.strip("/").replace("/", "-") or "home"
    rel = f"/img/og/{slug}.jpg"
    try:
        import og
        og.card(ROOT, os.path.join(ROOT, f"img/{ipath(photo)}-1200.webp"), os.path.join(ROOT, rel.lstrip("/")), title, accent, detail, DOMAIN.split("//")[1])
        return rel, alt
    except ImportError:
        return OG, alt

def page(path, title, desc, body, ld, hero_img, robots="index,follow,max-image-preview:large", og=None):
    url = DOMAIN + path
    og_img, og_alt = og or (OG, f"{BRAND} – dinner cruise on the Mandovi River, Panjim")
    graph = json.dumps({"@context": "https://schema.org", "@graph": [org_ld()] + ld}, ensure_ascii=False, separators=(",", ":"))
    pre = ""
    if hero_img:
        h = ipath(hero_img)
        big = f", /img/{h}-1920.webp 1920w" if os.path.exists(os.path.join(ROOT, f"img/{h}-1920.webp")) else ""
        pre = f'<link rel="preload" as="image" href="/img/{h}-1200.webp" imagesrcset="/img/{h}-640.webp 640w, /img/{h}-1200.webp 1200w{big}" imagesizes="(max-width:900px) 100vw, 50vw" fetchpriority="high">'
    return f'''<!DOCTYPE html>
<html lang="en-IN" class="no-js" data-wa="{WA}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">
<meta name="theme-color" content="{THEME}">
<meta name="robots" content="{robots}">
<meta property="og:type" content="website"><meta property="og:site_name" content="{BRAND}">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}"><meta property="og:image" content="{DOMAIN}{og_img}"><meta property="og:image:type" content="image/jpeg">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="{e(og_alt)}"><meta property="og:locale" content="en_IN">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{e(title)}"><meta name="twitter:description" content="{e(desc)}">
<meta name="twitter:image" content="{DOMAIN}{og_img}"><meta name="twitter:image:alt" content="{e(og_alt)}">
<link rel="icon" href="/favicon.png?v=7" type="image/png"><link rel="apple-touch-icon" href="/apple-touch-icon.png?v=7">
<link rel="alternate" type="text/plain" href="/llms.txt" title="LLM summary">
<link rel="preload" href="/assets/fonts/bricolage.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/assets/fonts/instrument-italic.woff2" as="font" type="font/woff2" crossorigin>
{pre}
<link rel="stylesheet" href="/assets/style.css?v={VER}">
<script type="application/ld+json">{graph}</script>
</head>
<body>
{header(path)}
<main id="main">
{body}
</main>
{FOOTER}
<script src="/assets/app.js?v={VER}" defer></script>
<script type="module" src="/assets/motion.js?v={VER}"></script>
</body>
</html>
'''

def words(text, start=0.2):
    out = []
    for i, w in enumerate(text.split()):
        m = re.fullmatch(r"\*(.+?)\*(\W*)", w)
        inner = f"<em>{m[1]}</em>{m[2]}" if m else w
        out.append(f'<span class="w"><span style="animation-delay:{start + i * 0.08:.2f}s">{inner}</span></span>')
    return " ".join(out)

def hero(cls, bg, eyebrow, h1, lead, ctas, extra="", crumbs_html="", trust=(), alt="Dinner cruise boat lit up on the Mandovi River in Goa at night"):
    ticker = "".join(f'<span>{t}</span>{I["star"]}' for t in ["Buffet dinner", "2 drinks included", "Live DJ", "Goan folk dance", "Panjim jetty", "Every night of the year"])
    trust_html = ('<ul class="hero-trust">' + "".join(f'<li>{I["check"]}{t}</li>' for t in trust) + "</ul>") if trust else ""
    return f'''<section class="hero{cls}">
<div class="az" aria-hidden="true"></div>
<div class="wrap hero-in">
<div class="hero-copy">
{crumbs_html}
<p class="eyebrow">{eyebrow}</p>
<h1>{words(h1)}</h1>
<p class="lead">{lead}</p>
<div class="ctas">{ctas}</div>
{trust_html}</div>
<figure class="hero-arch">
<div class="arch-img hero-bg">{img(bg, alt, "(max-width:900px) 100vw, 50vw", lazy=False, big=True)}</div>
<svg class="seal" viewBox="0 0 120 120" aria-hidden="true"><defs><path id="sealp" d="M60 60m-46 0a46 46 0 1 1 92 0a46 46 0 1 1-92 0"/></defs><text><textPath href="#sealp" textLength="287" lengthAdjust="spacing">PANJIM · MANDOVI RIVER · GOA · EVERY NIGHT · </textPath></text><path class="seal-star" d="M60 44l4 12 12 4-12 4-4 12-4-12-12-4 12-4z"/></svg>
</figure>
{extra}
</div>
</section>
<div class="marquee" aria-hidden="true"><div class="mq-track">{ticker}{ticker}</div></div>'''

# ---------- shared content ----------
INCL = [
    ("food", "Buffet dinner", "Appetisers plus veg & non-veg buffet."),
    ("glass", "2 complimentary drinks", "On most packages."),
    ("music", "Live DJ", "Bollywood, Goan & party music."),
    ("dance", "Folk dance show", "Goan & Portuguese performances."),
    ("users", "Games & activities", "Couple games, crowd fun, prizes."),
    ("camera", "River-by-night views", "Bridges, casinos & city lights."),
]

def incl_grid(items=INCL):
    return '<ul class="incl">' + "".join(f'<li class="rv" style="--d:{(i % 3) * .07:.2f}s"><span class="n">{i + 1:02d}</span><b>{t}</b><small>{p}</small></li>' for i, (k, t, p) in enumerate(items)) + "</ul>"

STEPS = [
    ("8:45 PM", "Board at Panjim jetty", "Check in, find your table, welcome drinks."),
    ("9:00 PM", "Cast off", "Sail past the Panjim bridges and glittering river casinos."),
    ("9:30 PM", "Shows & DJ", "Goan & Portuguese folk dances, games, then the dance floor opens."),
    ("10:15 PM", "Buffet dinner", "Appetisers, veg & non-veg buffet; back at the jetty by 11:30 PM."),
]

def timeline(steps=STEPS):
    return '<ol class="tl">' + "".join(f'<li style="--i:{i}"><time>{t}</time><b>{b}</b><p>{p}</p></li>' for i, (t, b, p) in enumerate(steps)) + "</ol>"

STATS = [(10, "+", "Years on the Mandovi"), (10000, "+", "Happy guests"), (len(DINNER), "", "Dinner cruises"), (None, "24×7", "Booking support")]

def stats():
    out = []
    for n, suf, label in STATS:
        v = f'<b>{suf}</b>' if n is None else f'<b data-count="{n}" data-suffix="{suf}">{n:,}{suf}</b>'
        out.append(f"<li>{v}<span>{label}</span></li>")
    return '<ul class="stats rv">' + "".join(out) + "</ul>"

WHY = [
    ("Best price, no middlemen", "Book direct and save up to 50% on listed prices."),
    ("Instant WhatsApp confirmation", "Real people, replies in minutes, 24×7."),
    ("Flexible payments", "Small deposit to reserve, balance before boarding."),
    ("Group & celebration packages", "Birthdays, anniversaries, corporate nights — discounts for groups."),
]

# ---------- pages ----------
def home():
    ticket = f'''<dl class="hero-meta">
<div><dt>From</dt><dd>{inr(LO)} <small>per person</small></dd></div>
<div><dt>Boarding</dt><dd>8:45 PM, nightly</dd></div>
<div><dt>On board</dt><dd>Buffet, 2 drinks, DJ &amp; folk show</dd></div>
<div><dt>Departs</dt><dd>Panjim jetty, Mandovi</dd></div>
</dl>'''
    ctas = f'<a class="btn" href="/cruises/">Compare cruises {I["arrow"]}</a><a class="btn ghost-l" href="https://wa.me/{WA}" target="_blank" rel="noopener">{I["wa"]} WhatsApp</a>'
    h = hero(" home", "hero-dinner", "Panjim · every night of the year", "Dine on the *river*, dance under the *stars*",
             f"Six dinner cruises on Goa's Mandovi River — buffet, drinks, live DJ and Goan folk dance. From {inr(LO)} per person, booked direct.", ctas, ticket,
             trust=("Instant WhatsApp confirmation", "Small deposit to reserve"))
    why = "".join(f'<li class="rv" style="--d:{i * .07:.2f}s"><span class="ck">{i + 1:02d}</span><div><b>{t}</b><p>{p}</p></div></li>' for i, (t, p) in enumerate(WHY))
    strip = [("hero-night", "Panjim lights from the river"), ("swasthik-dinner", "Swasthik dinner cruise"), ("princessa-dinner", "Princessa dinner deck"),
             ("luxury-dinner", "Luxury dinner cruise"), ("nirvana-dinner", "Nirvana by night"), ("vihaan-dinner", "Vihaan dinner cruise"), ("paradise-dinner", "Paradise dinner cruise")]
    reel = "".join(f'<figure>{img(b, c + " – dinner cruise on the Mandovi River, Goa", "(max-width:700px) 70vw, 340px")}<figcaption>{c}</figcaption></figure>' for b, c in strip)
    body = f'''{h}
<section class="band"><div class="wrap">{stats()}</div></section>
<section class="sec" id="cruises"><div class="wrap">
<div class="head-row">{head("The fleet", "Pick your <em>boat</em> for the night", "Every cruise sails from Panjim with dinner, music and the city lights. Prices are per person, booked direct.")}
<a class="btn ghost rv" href="/cruises/">All cruises {I["arrow"]}</a></div>
{bento(DINNER)}
</div></section>
<section class="sec night"><div class="wrap night-in">
<div>{head("Your evening", "Three hours, <em>one</em> unforgettable night", "Here's how a typical dinner cruise unfolds on the Mandovi.")}</div>
{timeline()}
</div></section>
<section class="sec"><div class="wrap">
{head("On board", "Everything's <em>included</em>", "No surprise add-ons. One price covers the cruise, the food and the fun.", True)}
{incl_grid()}
</div></section>
<section class="sec why"><div class="wrap why-in">
<figure class="why-img rv">{img("paradise-dinner-1", "Dinner cruise boat lit up under the Panjim cable bridge at dusk on the Mandovi River", "(max-width:800px) 100vw, 560px")}
<figcaption><b>10K+</b> guests have sailed with us — couples, families and office parties.</figcaption></figure>
<div>{head("Why book with us", "Straight from the <em>boat owners</em>")}<ul class="why-list">{why}</ul>
<a class="btn" href="#book">Reserve your seats {I["arrow"]}</a></div>
</div></section>
<section class="sec reel-sec"><div class="wrap head-row">{head("Gallery", "Nights on the <em>Mandovi</em>")}<a class="btn ghost rv" href="/gallery/">Full gallery {I["arrow"]}</a></div>
<div class="reel" tabindex="0" aria-label="Photo strip">{reel}</div></section>
{faq(FAQ_HOME)}
{booking()}'''
    ld = [items_ld(DINNER), faq_ld(FAQ_HOME),
          {"@type": "WebSite", "@id": DOMAIN + "/#web", "url": DOMAIN + "/", "name": BRAND, "publisher": {"@id": DOMAIN + "/#org"}, "inLanguage": "en-IN"}]
    return page("/", f"Dinner Cruise Goa | Mandovi River Night Cruise from {inr(LO)}",
                f"Dine, dance and sail the Mandovi River at night. Buffet, 2 drinks, live DJ and Goan folk show on 6 boats from Panjim. From {inr(LO)} – book on WhatsApp.",
                body, ld, "hero-dinner")

def cruises_page():
    ctas = f'<a class="btn" href="#fleet">See all {len(DINNER)} cruises {I["arrow"]}</a><a class="btn ghost-l" href="#book">Book now</a>'
    h = hero(" sub", "hero-night", f"{len(DINNER)} boats · from {inr(LO)}", "Dinner Cruise in *Goa*",
             f"Dine, dance and drift past Panjim's glittering skyline. Six boats, one unforgettable night — from {inr(LO)} per person with buffet and drinks.",
             ctas, crumbs_html=crumbs(("Dinner Cruises", "/cruises/")))
    by = {c[0]: c for c in DINNER}
    lk = lambda k: f'<a href="{curl(by[k])}">{by[k][1].split()[0]}</a>'
    body = f'''{h}
<section class="sec" id="fleet"><div class="wrap">
{head("Compare", "All dinner <em>cruises</em>", "Same river, different vibe. Choose by budget, boat or occasion.")}
{bento(DINNER)}
</div></section>
<section class="sec night"><div class="wrap night-in">
<div>{head("Your evening", "How the night <em>unfolds</em>")}</div>
{timeline()}
</div></section>
<section class="sec"><div class="wrap">
{head("Included", "What every ticket <em>covers</em>", "", True)}
{incl_grid()}
</div></section>
<section class="sec tint"><div class="wrap guide rv">
<h2>Dinner cruise in Goa: what to expect</h2>
<p class="big-p">A Goa dinner cruise is a 2–3 hour evening sail on the Mandovi River from Panjim, usually 9:00 to 11:30 PM. You get a live DJ, Goan and Portuguese folk dance performances, games, appetisers, a veg and non-veg buffet and — on most packages — two complimentary drinks. Prices start at {inr(LO)} per person.</p>
<div class="guide-cols">
<div><h3>Which dinner cruise should I choose?</h3>
<ul><li><b>Best value:</b> {lk("swasthik")} ({inr(by["swasthik"][4])}) — buffet dinner, live DJ and folk dance.</li>
<li><b>Most popular:</b> {lk("paradise")}, {lk("princessa")}, {lk("nirvana")} and {lk("vihaan")} — all {inr(1199)} with buffet and drinks.</li>
<li><b>Couples &amp; special occasions:</b> {lk("luxury")} ({inr(by["luxury"][4])}) — 8:00–11:00 PM, more space and an upscale experience.</li></ul></div>
<div><h3>Tips</h3>
<ul><li>Arrive 20–30 minutes before departure.</li><li>Weekends and December–January sell out — book 2–3 days ahead.</li><li>Smart-casual dress; bring a light layer for the breezy deck.</li></ul></div>
</div></div></section>
{faq(FAQ_DINNER)}
{booking()}'''
    ld = [items_ld(DINNER), faq_ld(FAQ_DINNER), crumbs_ld(("Dinner Cruises", "/cruises/"))]
    return "/cruises/", page("/cruises/", f"Compare {len(DINNER)} Goa Dinner Cruises – Prices & Timings",
                f"Every dinner cruise in Panjim side by side: timings, duration and direct prices from {inr(LO)} to {inr(HI)}. Buffet, drinks, DJ and folk show on all {len(DINNER)} boats.",
                body, ld, "hero-night",
                og=og_card("/cruises/", "hero-night", f"Compare {len(DINNER)} cruises", "on the Mandovi", f"Prices {inr(LO)} – {inr(HI)} · Timings · Panjim", f"Goa dinner cruise boats lit up at night on the Mandovi River"))

CRUISE_PHOTOS = {
    "luxury-dinner": ["RA11 lit up on the Mandovi at night", "The pool and top deck from above", "The main dining lounge", "The banquet hall", "Velvet lounge seating", "The pool with a river view"],
    "vihaan-dinner": ["Vihaan out on the river", "The air-conditioned lower deck", "Open-air top deck seating", "A table by the window"],
    "paradise-dinner": ["Paradise lit up under the Atal Setu at dusk", "Paradise on the Mandovi at night", "The party on the top deck", "Goan folk dancers on stage", "The dinner buffet", "Evening show on the open deck", "River views from the deck rail"],
    "nirvana-dinner": ["Nirvana on the river at dusk", "The open top deck and covered lounge", "The copper buffet line", "A group celebration on the top deck"],
    "princessa-dinner": ["Princessa lit up on the Mandovi under the Atal Setu", "Princesa de Goa glowing at the jetty", "Princessa on the river at night", "Tables set on the open top deck", "Dancing under the deck lights"],
    "swasthik-dinner": ["Swastik from above, lit up on the Mandovi", "Swastik at dusk on the river", "The bow and the party on the top deck", "Swastik cruising at night", "The open top deck at night", "The covered dining hall", "The dinner buffet"],
}

def photos(key):
    return [(f"{key}-{n}", c) for n, c in enumerate(CRUISE_PHOTOS.get(key, []), 1)]

LIGHTBOX = f'''<dialog class="lb" aria-label="Photo viewer"><figure><img src="data:," alt=""><figcaption></figcaption></figure>
<button class="lb-x" type="button" aria-label="Close">{I["x"]}</button><button class="lb-p" type="button" aria-label="Previous photo">{I["left"]}</button><button class="lb-n" type="button" aria-label="Next photo">{I["right"]}</button></dialog>'''

def gal_items(lst, alt_suffix=""):
    return "".join(f'<a class="gi rv" href="/img/{ipath(b)}-1200.webp" data-cap="{e(c)}">{img(b, c + alt_suffix, "(max-width:600px) 50vw, 33vw")}<span>{e(c)}</span></a>' for b, c in lst)

def photo_sec(key, name):
    ph = photos(key)
    if not ph: return ""
    return f'''<section class="sec pd-gal"><div class="wrap">
{head("On board", f"Inside the <em>{e(name.split()[0])}</em>", f"{len(ph)} photos — tap to enlarge.")}
<div class="masonry">{gal_items(ph, f" – {name}, Goa")}</div>
</div>{LIGHTBOX}</section>'''

def detail_page(c):
    k, name, hrs, was, now, time, im, note = c
    u = curl(c); jetty = jetty_of(c)
    intro = f"The {name} is a {hrs} evening sail on the Mandovi River from Panjim, {time}. Expect a live DJ, Goan and Portuguese folk dance, games and a veg & non-veg buffet dinner, with Panjim's lit-up bridges and river casinos all around you."
    tips = ["Arrive 20–30 minutes before departure — boarding closes on time.",
            f"Boarding point: {jetty}. The exact spot is shared on confirmation.",
            "Smart-casual dress; the deck gets breezy after dark.",
            "Weekends and December–January sell out — book 2–3 days ahead."]
    wa_txt = f"Hello {BRAND}! I'd like to book the {name}."
    facts = [("clock", "Timing", time), ("hour", "Duration", hrs), ("pin", "Boarding", jetty), ("users", "Ideal for", "Couples, families & groups")]
    ws = name.split(); h1 = " ".join(ws[:-1] + ["*" + ws[-1] + "*"])
    ctas = f'<a class="btn" href="#book" data-book="{e(name)}">Book this cruise {I["arrow"]}</a><a class="btn ghost-l" href="{wa_link(wa_txt)}" target="_blank" rel="noopener">{I["wa"]} WhatsApp</a>'
    bg = "hero-luxury" if k == "luxury" else "hero-night"
    h = hero(" sub", bg, f"Dinner cruise · {time}", h1,
             f"{note}. {hrs} on the Mandovi River from {inr(now)} per person.", ctas,
             crumbs_html=crumbs(("Dinner Cruises", "/cruises/"), (name, u)))
    spec = "".join(f'<li><small>{t}</small><span>{e(v)}</span></li>' for i, t, v in facts)
    others = [x for x in DINNER if x[0] != k][:3]
    gal = [f"{DOMAIN}/img/{ipath(b)}-1200.webp" for b, _ in photos(im)]
    body = f'''{h}
<section class="spec-wrap"><div class="wrap spec rv">
<ul class="spec-facts">{spec}</ul>
<div class="spec-price"><p class="price"><s>{inr(was)}</s><b>{inr(now)}</b><small>per person · direct price</small></p>
<p class="spec-note">No hidden fees · free cancellation up to 72 hours before</p></div>
</div></section>
<section class="sec"><div class="wrap about">
<div class="about-copy rv"><span class="kicker">About this cruise</span><h2>An evening on the <em>{e(ws[0])}</em></h2><p class="big-p">{intro}</p>
<figure class="about-img">{img(im, f"{name} on the Mandovi River, Goa", "(max-width:800px) 100vw, 640px")}</figure></div>
<aside class="tips rv" style="--d:.1s"><h3>Good to know</h3><ul>{"".join(f"<li>{t}</li>" for t in tips)}</ul>
<a class="btn full" href="#book" data-book="{e(name)}">Reserve seats {I["arrow"]}</a></aside>
</div></section>
<section class="sec tint"><div class="wrap">
{head("What's included", "One ticket, the <em>whole night</em>", "", True)}
{incl_grid()}
</div></section>
{photo_sec(im, name)}
<section class="sec"><div class="wrap">
<div class="head-row">{head("Keep browsing", "You may also <em>like</em>")}<a class="btn ghost rv" href="/cruises/">All {len(DINNER)} dinner cruises {I["arrow"]}</a></div>
<div class="fleet three">{"".join(card(x, n=DINNER.index(x) + 1, d=i * .08) for i, x in enumerate(others))}</div>
</div></section>
{faq(FAQ_DINNER)}
{booking()}'''
    prod = {"@type": ["Product", "TouristTrip"], "@id": DOMAIN + u + "#trip", "name": name, "url": DOMAIN + u,
            "image": [f"{DOMAIN}/img/{ipath(im)}-1200.webp"] + gal, "description": intro, "brand": {"@id": DOMAIN + "/#org"},
            "touristType": ["Couples", "Families", "Groups"],
            "offers": {"@type": "Offer", "price": now, "priceCurrency": "INR", "availability": "https://schema.org/InStock", "url": DOMAIN + u, "seller": {"@id": DOMAIN + "/#org"}}}
    ld = [prod, faq_ld(FAQ_DINNER), crumbs_ld(("Dinner Cruises", "/cruises/"), (name, u))]
    return u, page(u, f"{name} Goa – {inr(now)} per person, {hrs}",
                   META_DESC[c[0]],
                   body, ld, bg,
                   og=og_card(u, im, " ".join(name.split()[:-1]), name.split()[-1].lower() + " in Goa", f"{inr(now)} per person · {hrs} · {time}", f"{name} on the Mandovi River, Panjim, Goa"))

def faq_page():
    chips = "".join(f'<a href="#{k}">{t}</a>' for k, t, _ in FAQ_CATS)
    groups = "".join(f'<div class="fcat" id="{k}"><h2>{t}</h2><div class="faq">{faq_items(idx)}</div></div>' for k, t, idx in FAQ_CATS)
    h = hero(" sub", "hero-night", f"{len(FAQ_ALL)} answers", "Frequently asked *questions*",
             "Prices, timings, boarding points, food, kids, payments and cancellations — everything to know before you sail on the Mandovi.",
             f'<a class="btn" href="#questions">Browse answers {I["arrow"]}</a><a class="btn ghost-l" href="https://wa.me/{WA}" target="_blank" rel="noopener">{I["wa"]} Ask on WhatsApp</a>',
             crumbs_html=crumbs(("FAQ", "/faq/")))
    body = f'''{h}
<section class="sec" id="questions"><div class="wrap narrow">
<div class="fsearch rv"><label class="vh" for="fq">Search questions</label><input id="fq" type="search" placeholder="Search — e.g. price, kids, jetty, refund" autocomplete="off"></div>
<nav class="chips" aria-label="Categories">{chips}</nav>
<div class="fgroups">{groups}</div>
<p class="fnone" hidden>No matching questions. Ask us on <a href="https://wa.me/{WA}" target="_blank" rel="noopener">WhatsApp</a> — we reply within minutes.</p>
</div></section>
<section class="sec"><div class="wrap"><div class="cta-band rv"><div><h2>Still have a <em>question</em>?</h2><p>Real people answer 24×7 on WhatsApp and phone.</p></div>
<div class="ctas"><a class="btn" href="https://wa.me/{WA}" target="_blank" rel="noopener">{I["wa"]} WhatsApp</a><a class="btn ghost-l" href="tel:{TEL}">{I["phone"]} Call</a></div></div></div></section>
{booking()}'''
    ld = [faq_ld(range(len(FAQ_ALL))), crumbs_ld(("FAQ", "/faq/"))]
    return "/faq/", page("/faq/", f"Goa Dinner Cruise FAQ – Timings, Food, Kids & Refunds",
                         "Everything to know before you board: what time to reach the Panjim jetty, what's on the buffet, drinks, kids' prices, dress code, payment and cancellation.",
                         body, ld, "hero-night",
                         og=og_card("/faq/", "couple-yacht", "Before you board", "everything to know", "Timings · Food · Kids · Refunds", "Couple on a Goa river cruise deck at sunset"))

GALLERY = [
    ("hero-night", "Panjim lights from the river"), ("nirvana-dinner", "Nirvana by night"), ("couple-yacht", "Evenings for two"),
    ("luxury-dinner", "Luxury dinner cruise"), ("paradise-dinner", "Paradise dinner cruise"), ("princessa-dinner", "Princessa dinner deck"),
    ("vihaan-dinner", "Vihaan dinner cruise"), ("swasthik-dinner", "Swasthik dinner cruise"), ("hero-dinner", "Dinner on the Mandovi"),
    ("hero-luxury", "Luxury evenings"),
]

def gallery_page():
    allp = GALLERY + [p for key in CRUISE_PHOTOS for p in photos(key)]
    h = hero(" sub", "hero-dinner", f"{len(allp)} photos", "Nights on the *Mandovi*",
             "Lit-up decks, buffet tables, folk dancers and Panjim's skyline after dark — a look at our dinner cruise boats.",
             f'<a class="btn" href="#photos">View photos {I["arrow"]}</a><a class="btn ghost-l" href="#book">Book a cruise</a>',
             crumbs_html=crumbs(("Gallery", "/gallery/")))
    body = f'''{h}
<section class="sec" id="photos"><div class="wrap">
<div class="masonry">{gal_items(allp, " – dinner cruise on the Mandovi River, Goa")}</div>
</div>{LIGHTBOX}</section>
{booking()}'''
    ld = [{"@type": "ImageGallery", "name": f"{BRAND} photo gallery", "url": DOMAIN + "/gallery/",
           "image": [{"@type": "ImageObject", "contentUrl": f"{DOMAIN}/img/{ipath(b)}-1200.webp", "caption": c} for b, c in allp]},
          crumbs_ld(("Gallery", "/gallery/"))]
    return "/gallery/", page("/gallery/", f"Goa Dinner Cruise Photos – Boats, Buffet & Night Shows",
                             "See the boats before you book: lit-up decks, the buffet spread, the DJ floor and Goan folk dancers on the Mandovi River at night in Panjim.",
                             body, ld, "hero-dinner",
                             og=og_card("/gallery/", "hero-dinner", "Photos from the river", "boats, buffet & shows", "Mandovi River · Panjim · Goa", "Guests dining on a Goa dinner cruise deck at night"))

JETTIES = [("Panjim Jetty (near Captain of Ports)", "Dinner cruises", "Panjim waterfront, near the Captain of Ports, Panaji, Goa", "8:00 – 9:00 PM departures", "Captain of Ports Jetty Panaji Goa")]

def contact_page():
    cards = [
        ("wa", "WhatsApp", PHONE1, f"https://wa.me/{WA}", "Fastest reply — usually within minutes"),
        ("phone", "Call us · 24×7", PHONE1, f"tel:{TEL}", "Bookings, groups and day-of help"),
        ("mail", "Email", EMAIL, f"mailto:{EMAIL}", "Corporate events & private charters"),
    ]
    cc = "".join(f'<a class="cc rv" style="--d:{i * .08:.2f}s" href="{h}"{" target=\"_blank\" rel=\"noopener\"" if k == "wa" else ""}><small>{t}</small><b>{v}</b><p>{p}</p></a>' for i, (k, t, v, h, p) in enumerate(cards))
    jt = "".join(f'''<div class="jetty rv"><div><small>{t}</small><h3>{n}</h3><p>{a}</p><p class="muted">{hr}</p>
<a class="btn ghost" href="https://www.google.com/maps/search/?api=1&amp;query={quote(q)}" target="_blank" rel="noopener">Open in Google Maps {I["arrow"]}</a></div></div>''' for n, t, a, hr, q in JETTIES)
    h = hero(" sub", "hero-luxury", "We reply 24×7", "Contact *us*",
             "Questions, group bookings or a special celebration on the river — reach the boat owners directly by WhatsApp, phone or email.",
             f'<a class="btn" href="https://wa.me/{WA}" target="_blank" rel="noopener">{I["wa"]} WhatsApp</a><a class="btn ghost-l" href="tel:{TEL}">{I["phone"]} Call now</a>',
             crumbs_html=crumbs(("Contact", "/contact/")))
    body = f'''{h}
<section class="sec"><div class="wrap"><div class="ccs">{cc}</div></div></section>
<section class="sec tint"><div class="wrap jetty-row">
<div>{head("Where we sail from", "Find the <em>jetty</em>", "All cruises leave from Panjim (Panaji) on the Mandovi River. We confirm the exact boarding point on WhatsApp with your booking.")}</div>
{jt}
</div></section>
{booking()}
{faq(FAQ_CONTACT)}'''
    ld = [{"@type": "ContactPage", "name": f"Contact {BRAND}", "url": DOMAIN + "/contact/", "about": {"@id": DOMAIN + "/#org"}},
          faq_ld(FAQ_CONTACT), crumbs_ld(("Contact", "/contact/"))]
    return "/contact/", page("/contact/", f"Contact & Book – {BRAND} | WhatsApp 24×7",
                             f"Book or ask anything on WhatsApp or call {PHONE1}, any time of day. Directions to the Panjim boarding jetty, plus group and party bookings.",
                             body, ld, "hero-luxury",
                             og=og_card("/contact/", "hero-luxury", "Book your cruise", "on WhatsApp, 24×7", f"Call {PHONE1} · Panjim jetty", "Luxury dinner cruise boat on the Mandovi River, Goa"))

def notfound():
    body = f'''<section class="nf"><div class="wrap">
<p class="nf-code">404</p><h1>Lost at <em>sea</em></h1><p>This page has drifted away. Let's get you back on board.</p>
<div class="ctas"><a class="btn" href="/">Back to home {I["arrow"]}</a><a class="btn ghost-l" href="/cruises/">See all dinner cruises</a></div>
</div></section>'''
    return page("/404.html", f"Page not found | {BRAND}", "This page could not be found.", body, [], None, robots="noindex,follow")

def llms():
    L = [f"# {BRAND}", "", "> Dinner cruises on the Mandovi River, Panjim, Goa, India. Book directly with the boat owners by WhatsApp or phone.", "",
         f"- Phone / WhatsApp: {PHONE1}", f"- Email: {EMAIL}", "- Location: Panjim (Panaji), North Goa, India", "- Experience: 10+ years, 10,000+ guests, 24x7 support", "",
         "## Dinner cruises (night, buffet dinner, DJ, Goan folk dance, 2 complimentary drinks on most packages)", ""]
    L += [f"- [{c[1]}]({DOMAIN}{curl(c)}): {inr(c[4])} per person (was {inr(c[3])}), {c[5]}, {c[2]}" for c in DINNER]
    L += ["", "## Policies", ""] + [f"- {t}: {p}" for t, p in POLICY]
    L += ["", "## Pages", "", f"- [Home]({DOMAIN}/): overview of all dinner cruises and booking",
          f"- [Dinner cruises]({DOMAIN}/cruises/): compare all dinner cruises, timings, inclusions, FAQ",
          f"- [FAQ]({DOMAIN}/faq/): all questions on prices, booking, timings, on-board experience and policies",
          f"- [Gallery]({DOMAIN}/gallery/): photos of our dinner cruise boats",
          f"- [Contact]({DOMAIN}/contact/): phone, WhatsApp, email, boarding jetty and booking form", "",
          "## FAQ", ""] + [f"**{q}**\n{a}\n" for q, a in FAQ_ALL]
    return "\n".join(L) + "\n"

HTACCESS = """Options -Indexes
ErrorDocument 404 /404.html
<IfModule mod_rewrite.c>
RewriteEngine On
RewriteCond %{HTTPS} off
RewriteRule ^ https://%{HTTP_HOST}%{REQUEST_URI} [L,R=301]
# Old URLs -> new URLs
RewriteRule ^dinner-cruise-goa/?$ /cruises/ [L,R=301]
RewriteRule ^dinner-cruise-goa/(.+)$ /cruises/$1 [L,R=301]
RewriteRule ^sunset-cruise-goa(/.*)?$ /cruises/ [L,R=301]
</IfModule>
<IfModule mod_deflate.c>
AddOutputFilterByType DEFLATE text/html text/css application/javascript text/plain application/json image/svg+xml application/xml
</IfModule>
<IfModule mod_expires.c>
ExpiresActive On
ExpiresByType image/webp "access plus 1 year"
ExpiresByType image/jpeg "access plus 1 year"
ExpiresByType image/png "access plus 1 year"
ExpiresByType text/css "access plus 1 year"
ExpiresByType application/javascript "access plus 1 year"
ExpiresByType text/html "access plus 0 seconds"
</IfModule>
<IfModule mod_headers.c>
Header always set X-Content-Type-Options "nosniff"
Header always set Referrer-Policy "strict-origin-when-cross-origin"
<FilesMatch "\\.(webp|jpg|png|css|js)$">
Header set Cache-Control "public, max-age=31536000, immutable"
</FilesMatch>
</IfModule>
AddType image/webp .webp
"""

def write(rel, s):
    p = os.path.join(ROOT, rel); os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", encoding="utf-8").write(s)

if __name__ == "__main__":
    try:  # default brand card (home page + schema image), same style as the per-page cards
        import og
        og.card(ROOT, os.path.join(ROOT, "img/hero/hero-night-1200.webp"), os.path.join(ROOT, OG.lstrip("/")),
                "Dine on the river,", "dance under the stars", f"Mandovi River · Panjim · From {inr(LO)}", DOMAIN.split("//")[1])
    except ImportError:
        pass
    write("index.html", home())
    for slug, h in [cruises_page(), faq_page(), gallery_page(), contact_page()] + [detail_page(c) for c in DINNER]:
        write(slug.strip("/") + "/index.html", h)
    write("404.html", notfound())
    write("llms.txt", llms())
    bots = (
        # OpenAI
        "GPTBot", "OAI-SearchBot", "ChatGPT-User",
        # Anthropic
        "ClaudeBot", "Claude-User", "Claude-SearchBot", "anthropic-ai",
        # Perplexity
        "PerplexityBot", "Perplexity-User",
        # Google, Apple, Microsoft, Amazon, Meta
        "Googlebot", "Google-Extended", "GoogleOther", "Applebot", "Applebot-Extended",
        "Bingbot", "Amazonbot", "meta-externalagent", "meta-externalfetcher", "FacebookBot",
        # Others
        "DuckAssistBot", "MistralAI-User", "cohere-ai", "cohere-training-data-crawler",
        "YouBot", "CCBot", "Bytespider", "PetalBot", "Timpibot", "ImagesiftBot", "Diffbot",
    )
    write("robots.txt", "# Every crawler, including AI search and assistant bots, may crawl the whole site.\n"
          "User-agent: *\nAllow: /\n\n" + "".join(f"User-agent: {b}\nAllow: /\n\n" for b in bots)
          + f"Sitemap: {DOMAIN}/sitemap.xml\n")
    urls = ["/", "/cruises/"] + [curl(c) for c in DINNER] + ["/gallery/", "/faq/", "/contact/"]
    today = datetime.date.today().isoformat()
    write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"<url><loc>{DOMAIN}{u}</loc><lastmod>{today}</lastmod><changefreq>weekly</changefreq><priority>{'1.0' if u == '/' else ('0.9' if u.startswith('/cruises/') else '0.7')}</priority></url>\n" for u in urls) + "</urlset>\n")
    write(".htaccess", HTACCESS)
    print("built")
