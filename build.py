#!/usr/bin/env python3
"""Builds the static Cruise Goa site. Edit DOMAIN / data below, then run: python3 build.py"""
import datetime
import json, os, html, re
from PIL import Image

DOMAIN = "https://cruisegoa.in"
ROOT = os.path.dirname(os.path.abspath(__file__))
BRAND = "Cruise Goa"
PHONE1, PHONE2 = "+91 7498419454", "+91 7666845198"
WA = "917498419454"
EMAIL = "cruisegoa25@gmail.com"
VER = "28"

DINNER = [  # id, name, hours, was, now, time, img, note
    ("paradise", "Paradise Dinner Cruise", "2 hrs", 1900, 1199, "9:00 – 11:30 PM", "paradise-dinner", "Our most-booked night cruise"),
    ("swasthik", "Swasthik Dinner Cruise", "2.5 hrs", 1500, 1099, "9:00 – 11:30 PM", "swasthik-dinner", "Great value buffet cruise"),
    ("princessa", "Princessa Dinner Cruise", "2.5 hrs", 1900, 1199, "9:00 – 11:30 PM", "princessa-dinner", "Elegant two-deck vessel"),
    ("nirvana", "Nirvana Dinner Cruise", "2.5 hrs", 1999, 1199, "9:00 – 11:30 PM", "nirvana-dinner", "Open-deck dance floor"),
    ("vihaan", "Vihaan Dinner Cruise", "2.5 hrs", 1899, 1199, "9:00 – 11:30 PM", "vihaan-dinner", "Lively DJ & cultural show"),
    ("luxury", "Luxury Dinner Cruise", "3 hrs", 6000, 3999, "8:00 – 11:00 PM", "luxury-dinner", "Premium, intimate & upscale"),
]
SUNSET = [
    ("paradise-s", "Paradise Sunset Cruise", "1 hr", 1000, 500, "5:45 – 6:45 PM", "paradise-sunset", "Golden-hour classic"),
    ("nirvana-s", "Nirvana Sunset Cruise", "1 hr 15 min", 1200, 700, "6:00 – 7:15 PM", "nirvana-sunset", "Extra-long sunset sail"),
    ("vihaan-s", "Vihaan Sunset Cruise", "1 hr 15 min", 1200, 500, "6:00 – 7:15 PM", "vihaan-sunset", "Best value sunset"),
    ("princessa-s", "Princessa Sunset Cruise", "1 hr", 1000, 700, "6:00 – 7:00 PM", "princessa-sunset", "Two-deck river views"),
    ("carnival-s", "Carnival Sunset Cruise", "1 hr", 1000, 500, "6:15 – 7:15 PM", "carnival-sunset", "Music, dance & dusk"),
]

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
    "sun": ic('<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/>'),
    "moon": ic('<path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/>'),
    "shield": ic('<path d="M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6z"/><path d="M9 12l2 2 4-4"/>'),
    "users": ic('<circle cx="9" cy="8" r="3.5"/><path d="M2 21c0-4 3-6 7-6s7 2 7 6M16 4a3.5 3.5 0 0 1 0 7M22 21c0-3-1.5-5-4-5.7"/>'),
}
WAVE = ('<svg viewBox="0 0 2880 120" preserveAspectRatio="none" aria-hidden="true"><path fill="{c}" d="M0 60c240 0 240-40 480-40s240 40 480 40 240-40 480-40 240 40 480 40 240-40 480-40 240 40 480 40v60H0z"/></svg>')

# ---------- helpers ----------
e = html.escape
SIZES = {}
def ipath(base):
    """Short image name -> path under img/.
    Layout: img/brand/ (logos, og), img/hero/ (page banners),
    img/cruises/<cruise>-<dinner|sunset>/ (cover <name> + gallery <name>-1, -2, ...)."""
    if base.startswith("hero-") or base == "couple-yacht":
        return f"hero/{base}"
    return "cruises/" + re.sub(r"-\d+$", "", base) + "/" + base

def dims(name):
    if name not in SIZES:
        SIZES[name] = Image.open(os.path.join(ROOT, "img", name)).size
    return SIZES[name]

def img(base, alt, sizes="(max-width:600px) 100vw, 400px", lazy=True, cls="", big=False):
    p = ipath(base)
    ws = ["640", "1200"] + (["1920"] if big and os.path.exists(f"img/{p}-1920.webp") else [])
    srcset = ", ".join(f"/img/{p}-{w}.webp {dims(f'{p}-{w}.webp')[0]}w" for w in ws)
    w, h = dims(f"{p}-1200.webp")
    extra = ' loading="lazy" decoding="async"' if lazy else ' fetchpriority="high"'
    c = f' class="{cls}"' if cls else ""
    return f'<img src="/img/{p}-1200.webp" srcset="{srcset}" sizes="{sizes}" width="{w}" height="{h}" alt="{e(alt)}"{c}{extra}>'

def inr(n): return f"₹{n:,}"
def rv(d=0): return f' class="rv" style="--d:{d}s"' if d else ' class="rv"'

def kind_of(c): return "sunset" if c in SUNSET else "dinner"
def slugify(t): return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")
def curl(c): return ("/sunset-cruise-goa/" if kind_of(c) == "sunset" else "/dinner-cruise-goa/") + slugify(c[1]) + "/"
def jetty_of(c):
    return "Santa Monica Jetty, Panjim" if kind_of(c) == "sunset" else ("Captain of Ports Jetty, Panjim" if c[0] == "paradise" else "Panjim Jetty, Mandovi River")

def card(c, kind, i):
    cid, name, hrs, was, now, time, im, note = c
    off = f'<span class="badge">{round((1 - now / was) * 100)}% off</span>' if was else ""
    jetty = jetty_of(c)
    u = curl(c)
    was_s = f"<s>{inr(was)}</s>" if was else ""
    return f'''<article class="card rv" style="--d:{(i % 3) * 0.08:.2f}s" data-kind="{kind}">
<a class="ph" href="{u}" tabindex="-1" aria-hidden="true">{img(im, name + " on the Mandovi River, Goa")}{off}<span class="kind">{"Sunset" if kind == "sunset" else "Dinner"}</span></a>
<div class="bd"><h3><a href="{u}">{e(name)}</a></h3>
<ul class="meta"><li>{I["clock"]}{time}</li><li>{I["hour"]}{hrs} · {e(note)}</li><li>{I["pin"]}{jetty}</li></ul>
<a class="more-link" href="{u}">View details {I["arrow"]}</a>
<div class="ft"><div class="pr">{was_s}<b>{inr(now)}</b><small>per person</small></div>
<a href="#book" class="btn sun" data-book="{e(name)}">Book now</a></div></div></article>'''

def cards(kinds):
    out = []
    if "dinner" in kinds: out += [card(c, "dinner", i) for i, c in enumerate(DINNER)]
    if "sunset" in kinds: out += [card(c, "sunset", i) for i, c in enumerate(SUNSET)]
    return "\n".join(out)

# ---------- shared blocks ----------
NAV = [("/dinner-cruise-goa/", "Dinner Cruise"), ("/sunset-cruise-goa/", "Sunset Cruise"), ("/gallery/", "Gallery"), ("/faq/", "FAQ"), ("/contact/", "Contact")]

def header(cur):
    links = "".join(f'<a href="{h}"{" aria-current=\"page\"" if h == cur else ""}>{t}</a>' for h, t in NAV)
    return f'''<a class="skip" href="#main">Skip to content</a>
<header class="hdr"><div class="wrap">
<a class="brand" href="/" aria-label="{BRAND} home"><img src="/img/brand/logo-white.webp" width="249" height="56" alt="{BRAND}"></a>
<nav class="nav" id="nav" aria-label="Main">{links}<a href="#book" class="btn sun">Book a cruise</a></nav>
<button class="burger" aria-label="Menu" aria-expanded="false" aria-controls="nav"><span></span></button>
</div></header>'''

def options():
    o = '<optgroup label="Dinner cruises (night)">' + "".join(f"<option>{e(c[1])}</option>" for c in DINNER) + "</optgroup>"
    o += '<optgroup label="Sunset cruises (evening)">' + "".join(f"<option>{e(c[1])}</option>" for c in SUNSET) + "</optgroup>"
    return o

POLICY = [
    ("Payment", "A small deposit confirms your seats; the balance is paid before boarding. Instalment options are available for groups."),
    ("Cancellation", "Free cancellation up to 72 hours before departure. Cancellations within 72 hours carry a 50% fee; under 24 hours or no-show is non-refundable."),
    ("Weather", "If the captain cancels or changes a cruise for weather or safety, you can reschedule free or get a full refund (5–7 working days to your original payment method)."),
]

def booking():
    pol = "".join(f"<details><summary>{t}</summary><p>{p}</p></details>" for t, p in POLICY)
    return f'''<section class="sec book" id="book"><div class="wrap">
<div><div class="sec-head rv"><span class="eyebrow">Reserve your seats</span>
<h2>Book in <em class="grad">under a minute</em></h2>
<p>Pick a cruise and date — we confirm on WhatsApp with the best direct price. No hidden fees, no middlemen.</p></div>
<ul class="contact rv" style="--d:.1s">
<li><a href="https://wa.me/{WA}" target="_blank" rel="noopener"><span class="ic">{I["wa"]}</span><span><small>WhatsApp · fastest reply</small>{PHONE1}</span></a></li>
<li><a href="tel:{PHONE1.replace(" ", "")}"><span class="ic">{I["phone"]}</span><span><small>Call us · 24×7</small>{PHONE1} / {PHONE2}</span></a></li>
<li><a href="mailto:{EMAIL}"><span class="ic">{I["mail"]}</span><span><small>Email</small>{EMAIL}</span></a></li>
</ul>
<div class="policy rv" style="--d:.2s">{pol}</div></div>
<form class="form rv" id="book-form" style="--d:.15s">
<h3>Check availability</h3>
<div class="fg">
<div class="full"><label for="f-cruise">Cruise</label><select id="f-cruise" name="cruise" required>{options()}</select></div>
<div><label for="f-date">Date</label><input id="f-date" name="date" type="date" required></div>
<div><label for="f-guests">Guests</label><input id="f-guests" name="guests" type="number" min="1" max="200" value="2" required></div>
<div><label for="f-name">Your name</label><input id="f-name" name="name" autocomplete="name" required></div>
<div><label for="f-phone">Phone</label><input id="f-phone" name="phone" type="tel" autocomplete="tel" inputmode="tel" required></div>
<div class="full"><label for="f-msg">Occasion / note (optional)</label><textarea id="f-msg" name="msg" placeholder="Birthday, anniversary, veg meals, group of 20…"></textarea></div>
</div>
<button class="btn wa" type="submit">{I["wa"]} Send on WhatsApp</button>
<p class="note">Opens WhatsApp with your details pre-filled. We reply within minutes.</p>
</form></div></section>'''

FAQ_ALL = [
    ("What is the price of a dinner cruise in Goa?", "Dinner cruises on the Mandovi River start at ₹1,099 per person (Swasthik Dinner Cruise). Most popular cruises — Paradise, Princessa, Nirvana and Vihaan — are ₹1,199 with buffet dinner. The premium Luxury Dinner Cruise is ₹3,999."),
    ("What is the price of a sunset cruise in Goa?", "Sunset cruises cost ₹500 to ₹700 per person for a 1 to 1¼ hour sail on the Mandovi River from Santa Monica Jetty, Panjim."),
    ("What time does the dinner cruise start?", "Most dinner cruises board around 8:45 PM and sail 9:00 – 11:30 PM. The Luxury Dinner Cruise runs 8:00 – 11:00 PM. Please arrive 20–30 minutes early."),
    ("What time is the sunset cruise?", "Sunset cruises depart between 5:45 PM and 6:15 PM and return by 6:45 – 7:15 PM, timed to catch the sun setting over the Mandovi and the Arabian Sea."),
    ("Where do the cruises depart from?", "All cruises depart from Panjim (Panaji), North Goa, on the Mandovi River. Sunset cruises leave from Santa Monica Jetty; dinner cruises board at the Panjim jetties near the Captain of Ports. Exact boarding point is shared on confirmation."),
    ("What is included in a dinner cruise?", "A 2–3 hour river cruise with a live DJ, Goan and Portuguese folk dance performances, games, appetisers and a veg/non-veg buffet dinner. Most packages also include 2 complimentary drinks."),
    ("Is the cruise suitable for families and kids?", "Yes. Both sunset and dinner cruises are family-friendly, with seating, music, cultural shows and safety equipment on board. Couples, families, friends and corporate groups all sail with us."),
    ("Do you offer group or corporate bookings?", "Yes — we offer group discounts and can arrange birthdays, anniversaries, office parties and private charters. Message us on WhatsApp with your group size and date."),
    ("What is the cancellation policy?", "Free cancellation up to 72 hours before departure; 50% fee within 72 hours; no refund under 24 hours or for no-shows. Weather cancellations by the captain get a free reschedule or full refund."),
]
FAQ_ALL += [
    ("How do I book a cruise?", "Fill in the booking form on this website, or message us on WhatsApp or call +91 7498419454. Tell us the cruise, date and number of guests — we check availability and confirm your seats on WhatsApp within minutes."),
    ("How do I pay for my booking?", "A small deposit confirms your seats and the balance is paid before boarding. We share the payment details on WhatsApp when we confirm your booking. Instalment options are available for groups."),
    ("How far in advance should I book?", "Book 2–3 days ahead for weekends, and earlier for Christmas, New Year and the December–January peak season, when cruises sell out. On quieter weekdays, same-day bookings are often possible — message us to check."),
    ("Are there child prices?", "Child rates differ from boat to boat. Send us your children's ages on WhatsApp and we will quote the exact price for your family."),
    ("How early should I arrive at the jetty?", "Please arrive 20–30 minutes before departure. Boarding closes on time and the boat cannot wait for late guests."),
    ("Can I do a sunset cruise and a dinner cruise on the same evening?", "Yes. Sunset cruises finish by about 7:15 PM and dinner cruises board around 8:45 PM, both from Panjim — enough time for a walk along the riverfront in between."),
    ("Is vegetarian food available on the dinner cruise?", "Yes. The dinner cruise buffet always has both vegetarian and non-vegetarian dishes. Let us know about any special dietary needs when you book."),
    ("What should I wear on the cruise?", "Smart-casual is perfect. Comfortable shoes are best for the dance floor, and a light layer helps as the deck gets breezy after dark."),
    ("Do cruises run during the monsoon?", "Schedules can change with the weather during the monsoon (June–September), so please check with us on WhatsApp before planning. If the captain cancels a cruise for weather or safety, you get a free reschedule or a full refund."),
]
FAQ_CATS = [
    ("prices", "Prices & booking", [0, 1, 9, 10, 11, 12, 7]),
    ("timings", "Timings & location", [2, 3, 4, 13, 14]),
    ("onboard", "On board", [5, 15, 16, 6]),
    ("policies", "Policies & weather", [8, 17]),
]
FAQ_HOME = [0, 1, 2, 3, 4, 5]
FAQ_DINNER = [0, 2, 5, 4, 6, 7, 8]
FAQ_SUNSET = [1, 3, 4, 6, 7, 8]

def faq_items(idx, cls="rv"):
    return "".join(f'<details class="{cls}"><summary>{e(q)}</summary><div class="a"><p>{e(a)}</p></div></details>' for q, a in (FAQ_ALL[i] for i in idx))

def faq(idx):
    return f'''<section class="sec" id="faq"><div class="wrap">
<div class="sec-head c rv"><span class="eyebrow">Good to know</span><h2>Questions, <em>answered</em></h2></div>
<div class="faq">{faq_items(idx)}</div>
<p class="more rv"><a class="btn line" href="/faq/">See all {len(FAQ_ALL)} questions {I["arrow"]}</a></p></div></section>'''

def faq_ld(idx):
    return {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": FAQ_ALL[i][0], "acceptedAnswer": {"@type": "Answer", "text": FAQ_ALL[i][1]}} for i in idx]}

FOOTER = f'''<footer class="foot"><div class="wrap">
<div><a class="brand" href="/" aria-label="{BRAND} home"><img src="/img/brand/logo-white.webp" width="249" height="56" alt="{BRAND}"></a>
<p>Dinner cruises and sunset cruises on the Mandovi River, Panjim — booked directly with the boat owners. 10+ years, 10,000+ happy guests.</p></div>
<div><h4>Cruises</h4><ul><li><a href="/dinner-cruise-goa/">Dinner Cruise in Goa</a></li><li><a href="/sunset-cruise-goa/">Sunset Cruise in Goa</a></li><li><a href="/dinner-cruise-goa/luxury-dinner-cruise/">Luxury Dinner Cruise</a></li></ul></div>
<div><h4>Help</h4><ul><li><a href="/faq/">FAQ</a></li><li><a href="/gallery/">Photo gallery</a></li><li><a href="/contact/">Contact us</a></li><li><a href="/faq/#policies">Cancellation policy</a></li><li><a href="/contact/#book">Group bookings</a></li></ul></div>
<div><h4>Contact</h4><ul><li><a href="tel:{PHONE1.replace(" ", "")}">{PHONE1}</a></li><li><a href="tel:{PHONE2.replace(" ", "")}">{PHONE2}</a></li><li><a href="mailto:{EMAIL}">{EMAIL}</a></li><li>Panjim, North Goa, India</li></ul></div>
<div class="copy"><span>© <span id="yr">2026</span> {BRAND}. All rights reserved.</span><span>Prices per person, subject to availability.</span></div>
</div></footer>
<nav class="mbar" aria-label="Quick actions">
<a href="tel:{PHONE1.replace(" ", "")}">{I["phone"]}Call</a>
<a class="wa" href="https://wa.me/{WA}" target="_blank" rel="noopener">{I["wa"]}WhatsApp</a>
<a class="bk" href="#book">{I["cal"]}Book now</a></nav>
<a class="fab" href="https://wa.me/{WA}" target="_blank" rel="noopener" aria-label="Chat on WhatsApp">{I["wa"]}</a>'''

def org_ld():
    return {
        "@type": ["TravelAgency", "LocalBusiness"], "@id": DOMAIN + "/#org", "name": BRAND, "url": DOMAIN + "/",
        "logo": DOMAIN + "/img/brand/logo.webp", "image": DOMAIN + "/img/brand/og-cruise-goa.jpg",
        "telephone": PHONE1, "email": EMAIL, "priceRange": "₹500 – ₹3,999",
        "address": {"@type": "PostalAddress", "addressLocality": "Panjim", "addressRegion": "Goa", "postalCode": "403001", "addressCountry": "IN"},
        "areaServed": "Goa, India", "openingHours": "Mo-Su 00:00-23:59",
        "contactPoint": {"@type": "ContactPoint", "telephone": PHONE1, "contactType": "reservations", "availableLanguage": ["en", "hi"]},
    }

def items_ld(lst, kind):
    return {"@type": "ItemList", "name": f"{kind} cruises in Goa", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "url": DOMAIN + curl(c), "item": {
            "@type": ["Product", "TouristTrip"], "name": c[1], "image": f"{DOMAIN}/img/{ipath(c[6])}-1200.webp",
            "description": f"{c[1]} on the Mandovi River, Panjim, Goa. {c[5]}, {c[2]}. {c[7]}.",
            "touristType": ["Couples", "Families", "Groups"],
            "offers": {"@type": "Offer", "price": c[4], "priceCurrency": "INR", "availability": "https://schema.org/InStock", "url": DOMAIN + curl(c), "seller": {"@id": DOMAIN + "/#org"}}}}
        for i, c in enumerate(lst)]}

def page(path, title, desc, body, ld, hero_img):
    url = DOMAIN + path
    graph = json.dumps({"@context": "https://schema.org", "@graph": [org_ld()] + ld}, ensure_ascii=False, separators=(",", ":"))
    hero_img = ipath(hero_img) if hero_img else hero_img
    pre = f'<link rel="preload" as="image" href="/img/{hero_img}-1200.webp" imagesrcset="/img/{hero_img}-640.webp 640w, /img/{hero_img}-1200.webp 1200w{f', /img/{hero_img}-1920.webp 1920w' if os.path.exists(f'img/{hero_img}-1920.webp') else ''}" imagesizes="100vw" fetchpriority="high">' if hero_img else ""
    return f'''<!DOCTYPE html>
<html lang="en-IN" class="no-js" data-wa="{WA}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">
<meta name="theme-color" content="#111111">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta property="og:type" content="website"><meta property="og:site_name" content="{BRAND}">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}"><meta property="og:image" content="{DOMAIN}/img/brand/og-cruise-goa.jpg">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:locale" content="en_IN">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon.png?v=2" type="image/png"><link rel="apple-touch-icon" href="/apple-touch-icon.png?v=2">
<link rel="alternate" type="text/plain" href="/llms.txt" title="LLM summary">
<link rel="preload" href="/fonts/cormorant.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/fonts/jost.woff2" as="font" type="font/woff2" crossorigin>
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
</body>
</html>
'''

def words(text, start=0.25):
    out = []
    for i, w in enumerate(text.split()):
        em = w.startswith("*")
        w = w.strip("*")
        inner = f"<em>{w}</em>" if em else w
        out.append(f'<span class="w"><span style="animation-delay:{start + i * 0.09:.2f}s">{inner}</span></span>')
    return " ".join(out)

def hero(cls, bg, eyebrow, h1, lead, ctas, extra="", crumbs="", alt="Cruise boat on the Mandovi River in Goa at sunset"):
    return f'''<section class="hero{cls}">
<div class="hero-bg">{img(bg, alt, "100vw", lazy=False, big=True)}</div>
<div class="stars" aria-hidden="true"></div>
<div class="wrap hero-in">{crumbs}<span class="eyebrow">{eyebrow}</span>
<h1>{words(h1)}</h1>
<p class="lead">{lead}</p>
<div class="ctas">{ctas}</div>{extra}</div>

{"" if cls else '<a href="#experiences" class="scroll-cue" aria-label="Scroll down"></a>'}
</section>'''

MARQUEE_ITEMS = ["Sunset on the Mandovi", "Live DJ & dance floor", "Goan & Portuguese folk dance", "Buffet dinner under the stars", "Panjim bridge & casino lights", "Book direct with boat owners"]
MARQUEE = '<div class="marquee" aria-hidden="true"><div class="track">' + "".join(f"<span>{t}</span>" for t in MARQUEE_ITEMS * 2) + "</div></div>"

FEATS = [
    ("music", "Live DJ & dance floor", "Bollywood, Goan and party hits on an open deck — everyone ends up dancing."),
    ("dance", "Goan folk performances", "Traditional Goan and Portuguese dances performed live on board."),
    ("food", "Buffet dinner", "Appetisers and a generous veg & non-veg buffet on dinner cruises."),
    ("glass", "Complimentary drinks", "Two welcome drinks included with most dinner cruise packages."),
    ("camera", "Iconic river views", "Panjim's lit-up bridges, Reis Magos fort, river casinos and the sea mouth."),
    ("shield", "Safe & licensed", "Licensed vessels, life jackets, trained crew and 24×7 support."),
]

def feats():
    return "".join(f'<div class="feat rv" style="--d:{(i % 3) * .08:.2f}s"><div class="ic">{I[k]}</div><h3>{t}</h3><p>{p}</p></div>' for i, (k, t, p) in enumerate(FEATS))

def timeline(steps):
    return '<ol class="tl">' + "".join(f'<li style="--c:{c}"><time>{t}</time><b>{b}</b><p>{p}</p></li>' for t, b, p, c in steps) + "</ol>"

EVENING = [
    ("5:45 PM", "Sunset cruise boards", "Santa Monica Jetty, Panjim. Grab a deck spot on the west side.", "var(--gold)"),
    ("6:30 PM", "Golden hour", "The sun drops into the Arabian Sea as the boat turns at the river mouth.", "var(--coral)"),
    ("9:00 PM", "Dinner cruise sets sail", "Welcome drinks, DJ and Goan folk dances under the city lights.", "var(--rose)"),
    ("10:00 PM", "Buffet under the stars", "Dinner on the water, then the dance floor until 11:30 PM.", "var(--deep)"),
]

# ---------- pages ----------
def home_hero():
    """Home-only hero: inset frame, headline word that swaps per cruise, floating badge,
    social proof bottom-left, cruise dock bottom-right. Subpages keep hero()."""
    dmin = min(c[4] for c in DINNER); smin = min(c[4] for c in SUNSET)
    lux = next(c for c in DINNER if c[0] == "luxury")
    cats = [  # key, word, label, sub, price, url, bg, thumb, badge, bg alt
        ("dinner", "under the stars", "Dinner Cruise", "2.5 hrs · buffet, DJ & drinks", f"from {inr(dmin)}", "/dinner-cruise-goa/", "hero-dinner", "nirvana-dinner",
         "Boards 8:45 PM · Panjim jetty", "Dinner cruise boat lit up at dusk on the Mandovi River, Goa"),
        ("sunset", "into the sunset", "Sunset Cruise", "1 hr · DJ & Goan folk dance", f"from {inr(smin)}", "/sunset-cruise-goa/", "hero-sunset", "paradise-sunset",
         "Sails 5:45 PM · Santa Monica Jetty", "Sunset cruise sailing the Mandovi River at golden hour, Goa"),
        ("luxury", "in quiet luxury", "Luxury Cruise", "3 hrs · premium & intimate", inr(lux[4]), curl(lux), "luxury-dinner", "luxury-dinner-1",
         "8:00 – 11:00 PM · small groups", "Luxury dinner cruise on the Mandovi River, Goa"),
    ]
    bgs = "".join(
        f'<div class="hh-bg{" on" if i == 0 else ""}" data-k="{k}">{img(bg, alt, "100vw", lazy=i > 0, big=True)}</div>'
        for i, (k, w, l, sub, pr, u, bg, th, b, alt) in enumerate(cats))
    dock = "".join(f'''<div class="hh-card{" on" if i == 0 else ""}" data-k="{k}" data-w="{w}" data-b="{b}">
<button type="button" class="hh-tab" aria-pressed="{"true" if i == 0 else "false"}" aria-controls="hh-word">{img(th, "", "120px")}<span><small>{sub.split(" · ")[0]}</small><b>{l}</b></span></button>
<a class="hh-go" href="{u}"><span><small>{sub}</small><b>{pr}</b><em>per person</em></span><i aria-hidden="true">{I["arrow"]}</i><span class="sr">View {l}</span></a></div>'''
        for i, (k, w, l, sub, pr, u, bg, th, b, alt) in enumerate(cats))
    faces = "".join(img(t, "", "48px") for t in ("paradise-dinner-1", "swasthik-dinner", "nirvana-sunset"))
    return f'''<section class="hero hh" aria-label="Cruise Goa">
<div class="hh-frame">
<div class="hero-bg">{bgs}</div>
<div class="hh-badge" aria-live="polite"><span class="dot" aria-hidden="true"></span><span class="t">{cats[0][8]}</span></div>
<div class="hh-in">
<div class="hh-copy"><span class="eyebrow">Dinner &amp; sunset cruises · Mandovi River, Panjim</span>
<h1>{words("Sail the Mandovi")}<br><span class="w"><span style="animation-delay:.55s"><em id="hh-word" class="hh-word">{cats[0][1]}</em></span></span></h1>
<p class="lead">Buffet dinner, drinks, live DJ and Goan folk dance as Panjim glitters on the water. Sunset and luxury cruises too — book direct with the boat owners, best price.</p>
<div class="ctas"><a href="/dinner-cruise-goa/" class="btn sun">Explore cruises {I["arrow"]}</a><a href="https://wa.me/{WA}" class="btn ghost" target="_blank" rel="noopener">{I["wa"]} WhatsApp us</a></div>
</div>
<div class="hh-bar"><div class="hh-proof"><span class="faces" aria-hidden="true">{faces}</span><span><b>10K+ guests</b> have sailed with us</span></div>
<div class="hh-dock" role="group" aria-label="Choose a cruise">{dock}</div></div>
</div></div>
</section>'''


def home():
    dmin = min(c[4] for c in DINNER); smin = min(c[4] for c in SUNSET)
    gal = [("hero-night", "City lights on the Mandovi"), ("nirvana-sunset", "Golden hour"), ("swasthik-dinner", "Buffet under the stars"),
           ("princessa-dinner", "Dinner on deck"), ("vihaan-sunset", "Sunset sail"), ("luxury-dinner", "Luxury evenings"), ("carnival-sunset", "Music at dusk")]
    galhtml = "".join(f'<figure>{img(b, c, "(max-width:600px) 80vw, 440px")}<figcaption>{c}</figcaption></figure>' for b, c in gal)
    body = f'''{home_hero()}
{MARQUEE}
<section class="sec" id="experiences"><div class="wrap">
<div class="sec-head rv"><span class="eyebrow">Two ways to sail</span><h2>Choose your <em>evening</em></h2>
<p>Catch the sun melting into the Arabian Sea, or dine and dance under the stars — or do both on the same night.</p></div>
<div class="duo">
<a class="exp rv" href="/sunset-cruise-goa/">{img("paradise-sunset", "Sunset cruise on the Mandovi River, Goa", "(max-width:980px) 100vw, 580px")}
<div class="in"><span class="tag">Sunset · 5:45 – 7:15 PM</span><h3>Sunset Cruise</h3>
<ul><li>1 hour on the Mandovi</li><li>Live DJ</li><li>Goan folk dance</li><li>River-mouth views</li></ul>
<div class="row"><span class="price">from<b>{inr(smin)}</b></span><span class="go">{I["arrow"]}</span></div></div></a>
<a class="exp rv" style="--d:.12s" href="/dinner-cruise-goa/">{img("nirvana-dinner", "Dinner cruise with buffet and DJ in Goa", "(max-width:980px) 100vw, 580px")}
<div class="in"><span class="tag">Dinner · 9:00 – 11:30 PM</span><h3>Dinner Cruise</h3>
<ul><li>2.5 hours</li><li>Buffet dinner</li><li>2 free drinks</li><li>DJ & dance floor</li></ul>
<div class="row"><span class="price">from<b>{inr(dmin)}</b></span><span class="go">{I["arrow"]}</span></div></div></a>
</div></div></section>
<section class="sec" style="padding-top:0"><div class="wrap">
<div class="sec-head rv"><span class="eyebrow">A perfect Goa evening</span><h2>From golden hour to <em>starlight</em></h2></div>
{timeline(EVENING)}</div></section>
<section class="sec" id="cruises" style="background:var(--sand)"><div class="wrap">
<div class="sec-head rv"><span class="eyebrow">Our fleet</span><h2>All cruises & <em class="grad">today's prices</em></h2>
<p>Every price is per person, booked direct with the boat owners — no hidden fees.</p></div>
<div class="tabs" role="tablist" aria-label="Filter cruises"><button role="tab" aria-selected="true" data-f="all">All ({len(DINNER) + len(SUNSET)})</button><button role="tab" aria-selected="false" data-f="sunset">Sunset ({len(SUNSET)})</button><button role="tab" aria-selected="false" data-f="dinner">Dinner ({len(DINNER)})</button></div>
<div class="grid">{cards(["sunset", "dinner"])}</div></div></section>
<section class="sec stats"><div class="wrap">
<div class="stat"><b data-count="10" data-suffix="+">10+</b><span>Years on the Mandovi</span></div>
<div class="stat"><b data-count="10000" data-suffix="+">10,000+</b><span>Happy guests</span></div>
<div class="stat"><b data-count="15">15</b><span>Cruises to choose from</span></div>
<div class="stat"><b>24×7</b><span>Booking support</span></div>
</div></section>
<section class="sec"><div class="wrap">
<div class="sec-head c rv"><span class="eyebrow">On board</span><h2>Everything for a <em>night to remember</em></h2></div>
<div class="feats">{feats()}</div></div></section>
<section class="sec" style="padding-top:0"><div class="wrap"><div class="sec-head rv"><span class="eyebrow">Moments</span><h2>Life on the <em>river</em></h2></div></div>
<div class="gal" tabindex="0" aria-label="Photo gallery">{galhtml}</div>
<div class="wrap more rv"><a class="btn line" href="/gallery/">View full gallery {I["arrow"]}</a></div></section>
<section class="sec" style="background:var(--sand)"><div class="wrap why">
<div class="why-img rv">{img("paradise-dinner-1", "Dinner cruise boat lit up under the Panjim cable bridge at dusk on the Mandovi River", "(max-width:980px) 100vw, 600px")}<div class="chip"><b>10K+</b><span>guests have sailed with us — couples, families and office parties.</span></div></div>
<div class="rv" style="--d:.1s"><span class="eyebrow">Why book with us</span><h2>Direct from the <em>boat owners</em></h2>
<ul class="checks">
<li><div><b>Best price, no middlemen</b><span>Book direct and save up to 50% on listed prices.</span></div></li>
<li><div><b>Instant WhatsApp confirmation</b><span>Real people, replies in minutes, 24×7.</span></div></li>
<li><div><b>Flexible payments</b><span>Small deposit to reserve, balance before boarding.</span></div></li>
<li><div><b>Group & celebration packages</b><span>Birthdays, anniversaries, corporate nights — discounts for groups.</span></div></li>
</ul><a href="#book" class="btn sun">Reserve your seats {I["arrow"]}</a></div>
</div></section>
{faq(FAQ_HOME)}
{booking()}'''
    ld = [items_ld(SUNSET, "Sunset"), items_ld(DINNER, "Dinner"), faq_ld(FAQ_HOME),
          {"@type": "WebSite", "name": BRAND, "url": DOMAIN + "/", "publisher": {"@id": DOMAIN + "/#org"}}]
    return page("/", "Dinner Cruise & Sunset Cruise in Goa from ₹500 | Cruise Goa",
                f"Book a dinner cruise in Goa from {inr(dmin)} or a sunset cruise from {inr(smin)} on the Mandovi River, Panjim. Live DJ, Goan folk dance, buffet & drinks. Best direct price.",
                body, ld, "hero-dinner")

INCL_DINNER = [("food", "Buffet dinner", "Appetisers plus veg & non-veg buffet."), ("glass", "2 complimentary drinks", "On most packages."),
                ("music", "Live DJ", "Bollywood, Goan & party music."), ("dance", "Folk dance show", "Goan & Portuguese performances."),
                ("users", "Games & activities", "Couple games, crowd fun, prizes."), ("camera", "River-by-night views", "Bridges, casinos & city lights.")]
INCL_SUNSET = [("sun", "Sunset views", "River mouth, Aguada & Reis Magos."), ("music", "Live DJ", "Upbeat music on deck."),
                ("dance", "Folk dance show", "Goan & Portuguese performances."), ("users", "Dance floor", "Join the crew and dance."),
                ("camera", "Sightseeing", "Panjim waterfront, casinos & bridges."), ("shield", "Safe & licensed", "Life jackets & trained crew.")]

def subpage(kind):
    D = kind == "dinner"
    lst = DINNER if D else SUNSET
    slug = "/dinner-cruise-goa/" if D else "/sunset-cruise-goa/"
    lo = min(c[4] for c in lst)
    name = "Dinner Cruise" if D else "Sunset Cruise"
    crumbs = f'<nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a> / <span>{name} in Goa</span></nav>'
    if D:
        steps = [("8:45 PM", "Board at Panjim jetty", "Check in, find your table, welcome drinks.", "var(--gold)"),
                 ("9:00 PM", "Cast off", "Sail past the Panjim bridges and glittering river casinos.", "var(--coral)"),
                 ("9:30 PM", "Shows & DJ", "Goan & Portuguese folk dances, games, then the dance floor opens.", "var(--rose)"),
                 ("10:15 PM", "Buffet dinner", "Appetisers, veg & non-veg buffet; back at the jetty by 11:30 PM.", "var(--deep)")]
        incl = INCL_DINNER
        guide = f'''<h2>Dinner cruise in Goa: what to expect</h2>
<p>A Goa dinner cruise is a 2–3 hour evening sail on the Mandovi River from Panjim, usually 9:00 to 11:30 PM. You get a live DJ, Goan and Portuguese folk dance performances, games, appetisers, a veg and non-veg buffet and — on most packages — two complimentary drinks. Prices start at {inr(lo)} per person.</p>
<h3>Which dinner cruise should I choose?</h3>
<ul><li><b>Best value:</b> Swasthik Dinner Cruise ({inr(1099)}) with buffet dinner, live DJ and folk dance.</li>
<li><b>Most popular:</b> Paradise, Princessa, Nirvana and Vihaan — all {inr(1199)} with buffet and drinks.</li>
<li><b>Couples & special occasions:</b> the Luxury Dinner Cruise ({inr(3999)}), 8:00–11:00 PM, more space and an upscale experience.</li></ul>
<h3>Tips</h3>
<ul><li>Arrive 20–30 minutes before departure — boarding closes on time.</li><li>Weekends and December–January sell out; book 2–3 days ahead.</li><li>Smart-casual dress; the deck gets breezy after dark.</li></ul>'''
        fidx = FAQ_DINNER
        title = f"Dinner Cruise in Goa from {inr(lo)} – Mandovi River, Panjim | Cruise Goa"
        desc = f"Compare {len(DINNER)} dinner cruises in Goa from {inr(lo)}: buffet dinner, 2 free drinks, live DJ & Goan folk dance on the Mandovi River, 9–11:30 PM from Panjim. Book direct."
        h1 = "Dinner Cruise in *Goa*"
        lead = f"Dine, dance and drift past Panjim's glittering skyline. Six boats, one unforgettable night — from {inr(lo)} per person with buffet and drinks."
        bg = "hero-night"
    else:
        steps = [("5:30 PM", "Arrive at Santa Monica Jetty", "Panjim waterfront, next to the Mandovi bridge.", "var(--gold)"),
                 ("5:45 PM", "Set sail", "Cruise downstream towards Reis Magos & Aguada.", "var(--coral)"),
                 ("6:15 PM", "Sunset at the river mouth", "Watch the sun dip into the Arabian Sea — the photo moment.", "var(--rose)"),
                 ("7:00 PM", "Music & dance", "DJ and Goan folk dances as the city lights come on.", "var(--deep)")]
        incl = INCL_SUNSET
        guide = f'''<h2>Sunset cruise in Goa: what to expect</h2>
<p>A Goa sunset cruise is a one-hour sail on the Mandovi River from Santa Monica Jetty in Panjim, departing between 5:45 and 6:15 PM. The boat heads towards the river mouth so you can watch the sun set over the Arabian Sea, with a live DJ, Goan and Portuguese folk dance and an open dance floor. Prices start at {inr(lo)} per person.</p>
<h3>Which sunset cruise should I choose?</h3>
<ul><li><b>Lowest price:</b> Paradise, Vihaan and Carnival — {inr(500)} per person.</li>
<li><b>Longest sail:</b> Nirvana and Vihaan run 1 hour 15 minutes (6:00–7:15 PM).</li>
<li><b>Earliest light:</b> Paradise departs 5:45 PM — best in winter when the sun sets earlier.</li></ul>
<h3>Tips</h3>
<ul><li>Sunset in Goa is roughly 6:00 PM in winter and 7:00 PM in summer.</li><li>Grab a spot on the upper deck, west side, for photos.</li><li>Pair it with a dinner cruise the same night — both leave from Panjim.</li></ul>'''
        fidx = FAQ_SUNSET
        title = f"Sunset Cruise in Goa from {inr(lo)} – Mandovi River, Panjim | Cruise Goa"
        desc = f"Sunset cruise in Goa from {inr(lo)}: 1-hour Mandovi River sail from Santa Monica Jetty, Panjim, 5:45–7:15 PM with live DJ and Goan folk dance. Book direct on WhatsApp."
        h1 = "Sunset Cruise in *Goa*"
        lead = f"One golden hour on the Mandovi — music, folk dance and the sun sinking into the Arabian Sea. From {inr(lo)} per person."
        bg = "hero-sunset"
    inc = "".join(f'<div class="feat rv" style="--d:{(i % 3) * .08:.2f}s"><div class="ic">{I[k]}</div><h3>{t}</h3><p>{p}</p></div>' for i, (k, t, p) in enumerate(incl))
    other = ("/sunset-cruise-goa/", "Sunset Cruise") if D else ("/dinner-cruise-goa/", "Dinner Cruise")
    body = f'''{hero(" sm", bg, ("Night · 9:00 – 11:30 PM" if D else "Evening · 5:45 – 7:15 PM"), h1, lead,
    f'<a href="#cruises" class="btn sun">See {len(lst)} cruises {I["arrow"]}</a><a href="#book" class="btn ghost">Book now</a>', crumbs=crumbs)}
{MARQUEE}
<section class="sec" id="cruises"><div class="wrap">
<div class="sec-head rv"><span class="eyebrow">{len(lst)} boats · prices per person</span><h2>Pick your <em class="grad">{name.lower()}</em></h2>
<p>All cruises depart from Panjim on the Mandovi River. Prices are today's direct-booking rates.</p></div>
<div class="grid">{cards([kind])}</div></div></section>
<section class="sec" style="background:var(--sand)"><div class="wrap">
<div class="sec-head rv"><span class="eyebrow">How the evening flows</span><h2>Your {name.lower()}, <em>hour by hour</em></h2></div>
{timeline(steps)}</div></section>
<section class="sec"><div class="wrap">
<div class="sec-head c rv"><span class="eyebrow">Included</span><h2>What's <em>on board</em></h2></div>
<div class="feats">{inc}</div></div></section>
<section class="sec" style="padding-top:0"><div class="wrap prose rv">{guide}
<p><a class="btn line" href="{other[0]}">Also see: {other[1]} in Goa {I["arrow"]}</a></p></div></section>
{faq(fidx)}
{booking()}'''
    ld = [items_ld(lst, "Dinner" if D else "Sunset"), faq_ld(fidx),
          {"@type": "BreadcrumbList", "itemListElement": [
              {"@type": "ListItem", "position": 1, "name": "Home", "item": DOMAIN + "/"},
              {"@type": "ListItem", "position": 2, "name": f"{name} in Goa", "item": DOMAIN + slug}]}]
    return slug, page(slug, title, desc, body, ld, bg)

def crumbs_ld(name, slug):
    return {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": DOMAIN + "/"},
        {"@type": "ListItem", "position": 2, "name": name, "item": DOMAIN + slug}]}

def crumbs(name):
    return f'<nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a> / <span>{name}</span></nav>'

# Gallery captions per cruise, in display order. Photo n lives at img/cruises/<key>/<key>-<n>-{640,1200}.webp
CRUISE_PHOTOS = {
    "luxury-dinner": [
        "RA11 lit up on the Mandovi at night",
        "The pool and top deck from above",
        "The main dining lounge",
        "The banquet hall",
        "Velvet lounge seating",
        "The pool with a river view",
    ],
    "vihaan-dinner": [
        "Vihaan out on the river",
        "The air-conditioned lower deck",
        "Open-air top deck seating",
        "A table by the window",
    ],
    "paradise-dinner": [
        "Paradise lit up under the Atal Setu at dusk",
        "Paradise on the Mandovi at night",
        "The party on the top deck",
        "Goan folk dancers on stage",
        "The dinner buffet",
        "Sunset show on the open deck",
        "River views from the deck rail",
    ],
    "nirvana-dinner": [
        "Nirvana on the river at sunset",
        "The open top deck and covered lounge",
        "The copper buffet line",
        "A group celebration on the top deck",
    ],
    "princessa-dinner": [
        "Princessa lit up on the Mandovi under the Atal Setu",
        "Princesa de Goa glowing at the jetty",
        "Princessa on the river at night",
        "Tables set on the open top deck",
        "Dancing under the deck lights",
    ],
    "swasthik-dinner": [
        "Swastik from above, lit up on the Mandovi",
        "Swastik at dusk on the river",
        "The bow and the party on the top deck",
        "Swastik cruising at night",
        "The open top deck at night",
        "The covered dining hall",
        "The dinner buffet",
    ],
    "paradise-sunset": [
        "Paradise heading out past Miramar beach at dusk",
        "Paradise lit up against the sunset off Miramar",
        "Paradise on the open water under a purple sky",
        "Paradise on the Mandovi at golden hour",
        "Paradise cruising the Mandovi by day",
    ],
    "nirvana-sunset": [
        "Nirvana passing Reis Magos at sunset",
        "Nirvana cruising the Mandovi off Panjim",
        "Nirvana lit up for the evening on the river",
        "The open top deck at golden hour",
    ],
}


def photos(key):
    """[(base, caption), ...] for a cruise's gallery, e.g. key 'paradise-dinner'."""
    return [(f"{key}-{n}", c) for n, c in enumerate(CRUISE_PHOTOS.get(key, []), 1)]

def photo_sec(key, name):
    ph = photos(key)
    if not ph:
        return ""
    items = "".join(f'<a class="gi rv" href="/img/{ipath(b)}-1200.webp" data-cap="{e(c)}">{img(b, c, "(max-width:700px) 100vw, 33vw")}<span>{e(c)}</span></a>' for b, c in ph)
    return f'''<section class="sec pd-gal"><div class="wrap">
<div class="sec-head rv"><span class="eyebrow">Photos</span><h2>Inside the <em>{e(name)}</em></h2></div>
<div class="masonry{" two" if len(ph) % 3 else ""}">{items}</div></div></section>
<dialog class="lb" aria-label="Photo viewer"><figure><img alt=""><figcaption></figcaption></figure>
<button class="lb-x" aria-label="Close">×</button><button class="lb-p" aria-label="Previous photo">‹</button><button class="lb-n" aria-label="Next photo">›</button></dialog>'''


def detail_page(c):
    cid, name, hrs, was, now, time, im, note = c
    kind = kind_of(c); D = kind == "dinner"
    lst = DINNER if D else SUNSET
    cat_slug, cat_name = ("/dinner-cruise-goa/", "Dinner Cruise in Goa") if D else ("/sunset-cruise-goa/", "Sunset Cruise in Goa")
    slug, jetty = curl(c), jetty_of(c)
    boat = name.split()[0]
    pct = round((1 - now / was) * 100) if was else 0
    cr = f'<nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a> / <a href="{cat_slug}">{cat_name}</a> / <span>{e(name)}</span></nav>'
    words_ = name.split(); h1 = " ".join(words_[:-1]) + " *" + words_[-1] + "*"
    incl = INCL_DINNER if D else INCL_SUNSET
    if D:
        intro = (f"The {name} is a {hrs} evening sail on the Mandovi River from Panjim, {time}. "
                 f"Expect a live DJ, Goan and Portuguese folk dance, games and a veg & non-veg buffet dinner, with Panjim's lit-up bridges and river casinos all around you.")
        tips = ["Arrive 20–30 minutes before departure — boarding closes on time.", f"Boarding point: {jetty}. The exact spot is shared on confirmation.",
                "Smart-casual dress; the deck gets breezy after dark.", "Weekends and December–January sell out — book 2–3 days ahead."]
        fidx = FAQ_DINNER
    else:
        intro = (f"The {name} is a {hrs} golden-hour sail on the Mandovi River from {jetty}, {time}. "
                 f"The boat heads towards the river mouth to watch the sun set over the Arabian Sea, with a live DJ, Goan folk dance and an open dance floor.")
        tips = ["Arrive 15–20 minutes before departure to get a good deck spot.", f"Boarding point: {jetty}, next to the Mandovi bridge.",
                "Sunset is roughly 6:00 PM in winter and 7:00 PM in summer.", "Pair it with a dinner cruise the same night — both leave from Panjim."]
        fidx = FAQ_SUNSET
    wa_txt = f"Hello {BRAND}! I'd like to book the {name}."
    from urllib.parse import quote
    facts = [("clock", "Timing", time), ("hour", "Duration", hrs), ("pin", "Boarding", jetty), ("users", "Ideal for", "Couples, families, friends & groups")]
    fl = "".join(f'<li>{I[k]}<span><small>{t}</small>{e(v)}</span></li>' for k, t, v in facts)
    inc = "".join(f'<li>{I[k]}<span><b>{t}</b>{p}</span></li>' for k, t, p in incl)
    others = [o for o in lst if o is not c]
    other_cards = "\n".join(card(o, kind, i) for i, o in enumerate(others[:3]))
    was_s = f"<s>{inr(was)}</s>" if was else ""
    body = f'''{hero(" sm xs", "hero-night" if D else "hero-sunset", ("Dinner cruise · " if D else "Sunset cruise · ") + time, h1,
    f"{e(note)}. {hrs} on the Mandovi River from {inr(now)} per person.",
    f'<a href="#book" class="btn sun" data-book="{e(name)}">Book this cruise {I["arrow"]}</a><a href="https://wa.me/{WA}?text={quote(wa_txt)}" class="btn ghost" target="_blank" rel="noopener">{I["wa"]} WhatsApp</a>', crumbs=cr)}
<section class="sec pd"><div class="wrap pd-in">
<figure class="pd-ph rv">{img(im, name + " on the Mandovi River, Goa", "(max-width:900px) 100vw, 60vw", lazy=False)}{f'<span class="badge">{pct}% off</span>' if pct else ""}</figure>
<div class="pd-info rv" style="--d:.1s">
<span class="eyebrow">{"Night" if D else "Evening"} · {e(note)}</span>
<h2>{e(name)}</h2>
<div class="pr">{was_s}<b>{inr(now)}</b><small>per person · direct price</small></div>
<ul class="pd-facts">{fl}</ul>
<div class="ctas"><a href="#book" class="btn sun" data-book="{e(name)}">Check availability</a><a href="tel:{PHONE1.replace(" ", "")}" class="btn line">{I["phone"]} Call</a></div>
<p class="note">No hidden fees · Free cancellation up to 72 hours before</p>
</div></div></section>
<section class="sec pd-about"><div class="wrap pd-cols">
<div class="prose rv"><h2>About this cruise</h2><p>{intro}</p>
<h3>Good to know</h3><ul>{"".join(f"<li>{t}</li>" for t in tips)}</ul></div>
<div class="pd-inc rv" style="--d:.1s"><h3>What's included</h3><ul>{inc}</ul></div>
</div></section>
{photo_sec(im, name)}
<section class="sec" style="background:var(--sand)"><div class="wrap">
<div class="sec-head rv"><span class="eyebrow">More {"dinner" if D else "sunset"} cruises</span><h2>You may <em>also like</em></h2></div>
<div class="grid">{other_cards}</div>
<p class="more rv"><a class="btn line" href="{cat_slug}">All {len(lst)} {"dinner" if D else "sunset"} cruises {I["arrow"]}</a></p></div></section>
{faq(fidx)}
{booking()}'''
    prod = {"@type": ["Product", "TouristTrip"], "@id": DOMAIN + slug + "#trip", "name": name, "image": [f"{DOMAIN}/img/{ipath(b)}-1200.webp" for b in [im] + [b for b, _ in photos(im)]],
            "description": intro, "touristType": ["Couples", "Families", "Groups"], "brand": {"@id": DOMAIN + "/#org"},
            "offers": {"@type": "Offer", "price": now, "priceCurrency": "INR", "availability": "https://schema.org/InStock", "url": DOMAIN + slug, "seller": {"@id": DOMAIN + "/#org"}}}
    ld = [prod, faq_ld(fidx), {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": DOMAIN + "/"},
        {"@type": "ListItem", "position": 2, "name": cat_name, "item": DOMAIN + cat_slug},
        {"@type": "ListItem", "position": 3, "name": name, "item": DOMAIN + slug}]}]
    title = f"{name} Goa – {inr(now)}, {time} | {BRAND}"
    desc = (f"{name} on the Mandovi River, Panjim: {time}, {hrs}, from {inr(now)} per person. "
            + ("Buffet dinner, live DJ & Goan folk dance." if D else "Sunset views, live DJ & Goan folk dance.") + " Book direct on WhatsApp.")
    return slug, page(slug, title, desc, body, ld, "hero-night" if D else "hero-sunset")

def faq_page():
    slug = "/faq/"
    chips = "".join(f'<a href="#{cid}">{t}</a>' for cid, t, _ in FAQ_CATS)
    groups = "".join(f'''<div class="fcat" id="{cid}"><h2 class="rv">{t}</h2><div class="faq">{faq_items(idx)}</div></div>''' for cid, t, idx in FAQ_CATS)
    body = f'''{hero(" sm", "hero-night", f"{len(FAQ_ALL)} answers · updated regularly", "Frequently asked *questions*",
    "Prices, timings, boarding points, food, kids, payments and cancellations — everything to know before you sail on the Mandovi.",
    f'<a href="#questions" class="btn sun">Browse questions {I["arrow"]}</a><a href="https://wa.me/{WA}" class="btn ghost" target="_blank" rel="noopener">{I["wa"]} Ask on WhatsApp</a>', crumbs=crumbs("FAQ"))}
<section class="sec" id="questions"><div class="wrap">
<div class="fsearch rv"><label for="fq" class="sr">Search questions</label>
<input id="fq" type="search" placeholder="Search — e.g. price, kids, jetty, refund" autocomplete="off">
<nav class="chips" aria-label="FAQ topics">{chips}</nav></div>
<div class="fgroups">{groups}</div>
<p class="fnone" hidden>No matching questions. <a href="https://wa.me/{WA}" target="_blank" rel="noopener">Ask us on WhatsApp</a> — we reply within minutes.</p>
</div></section>
<section class="sec cta-band"><div class="wrap rv"><h2>Still have a <em>question?</em></h2>
<p>Real people answer 24×7 on WhatsApp and phone.</p>
<div class="ctas"><a href="https://wa.me/{WA}" class="btn wa" target="_blank" rel="noopener">{I["wa"]} WhatsApp us</a><a href="/contact/" class="btn line">All contact options {I["arrow"]}</a></div></div></section>
{booking()}'''
    ld = [faq_ld(range(len(FAQ_ALL))), crumbs_ld("FAQ", slug)]
    return slug, page(slug, "Goa Cruise FAQ – Prices, Timings, Jetty & Booking | Cruise Goa",
                      "Answers to common questions about dinner and sunset cruises in Goa: prices, timings, boarding jetty in Panjim, food, kids, payment and cancellation policy.",
                      body, ld, "hero-night")

GALLERY = [  # base, caption, kinds
    ("hero-sunset", "Golden hour on the Mandovi", "sunset"),
    ("hero-night", "Panjim lights from the river", "dinner"),
    ("paradise-sunset", "Paradise at sunset", "sunset"),
    ("nirvana-dinner", "Nirvana by night", "dinner"),
    ("couple-yacht", "Evenings for two", "sunset dinner"),
    ("nirvana-sunset", "Nirvana sunset sail", "sunset"),
    ("princessa-sunset", "Princessa on the river", "sunset"),
    ("luxury-dinner", "Luxury dinner cruise", "dinner"),
    ("vihaan-sunset", "Vihaan sunset cruise", "sunset"),
    ("paradise-dinner", "Paradise dinner cruise", "dinner"),
    ("carnival-sunset", "Music at dusk", "sunset"),
    ("princessa-dinner", "Princessa dinner deck", "dinner"),
    ("vihaan-dinner", "Vihaan dinner cruise", "dinner"),
    ("swasthik-dinner", "Swasthik dinner cruise", "dinner"),
]

def gallery_page():
    slug = "/gallery/"
    ns = sum("sunset" in k for _, _, k in GALLERY); nd = sum("dinner" in k for _, _, k in GALLERY)
    items = "".join(f'''<a class="gi rv" style="--d:{(i % 3) * .07:.2f}s" href="/img/{ipath(b)}-1200.webp" data-kind="{k}" data-cap="{e(c)}">{img(b, c + " – cruise on the Mandovi River, Goa", "(max-width:600px) 50vw, (max-width:980px) 33vw, 380px", big=b.startswith("hero"))}<span>{e(c)}</span></a>'''
                    for i, (b, c, k) in enumerate(GALLERY))
    body = f'''{hero(" sm", "hero-sunset", f"{len(GALLERY)} photos", "Life on the *river*",
    "Golden-hour sails, glittering night skylines and dance floors on the water — a look at our boats on the Mandovi River.",
    f'<a href="#photos" class="btn sun">View photos {I["arrow"]}</a><a href="#book" class="btn ghost">Book now</a>', crumbs=crumbs("Gallery"))}
<section class="sec" id="photos"><div class="wrap">
<div class="tabs" role="tablist" aria-label="Filter photos"><button role="tab" aria-selected="true" data-f="all">All ({len(GALLERY)})</button><button role="tab" aria-selected="false" data-f="sunset">Sunset ({ns})</button><button role="tab" aria-selected="false" data-f="dinner">Dinner ({nd})</button></div>
<div class="masonry">{items}</div></div></section>
<dialog class="lb" aria-label="Photo viewer"><figure><img alt=""><figcaption></figcaption></figure>
<button class="lb-x" aria-label="Close">×</button><button class="lb-p" aria-label="Previous photo">‹</button><button class="lb-n" aria-label="Next photo">›</button></dialog>
<section class="sec cta-band"><div class="wrap rv"><h2>Picture yourself <em>on board</em></h2>
<p>Sunset cruises from {inr(min(c[4] for c in SUNSET))} · dinner cruises from {inr(min(c[4] for c in DINNER))}.</p>
<div class="ctas"><a href="/sunset-cruise-goa/" class="btn line">Sunset cruises {I["arrow"]}</a><a href="/dinner-cruise-goa/" class="btn line">Dinner cruises {I["arrow"]}</a></div></div></section>
{booking()}'''
    ld = [{"@type": "ImageGallery", "name": "Cruise Goa photo gallery", "url": DOMAIN + slug,
           "image": [{"@type": "ImageObject", "contentUrl": f"{DOMAIN}/img/{ipath(b)}-1200.webp", "caption": c} for b, c, _ in GALLERY]},
          crumbs_ld("Gallery", slug)]
    return slug, page(slug, "Photo Gallery – Sunset & Dinner Cruises in Goa | Cruise Goa",
                      "Photos of our sunset cruises and dinner cruises on the Mandovi River, Panjim, Goa — boats, decks, golden hour and night skyline.",
                      body, ld, "hero-sunset")

JETTIES = [
    ("Santa Monica Jetty", "Sunset cruises", "Panjim waterfront, near the Mandovi bridge, Panaji, Goa", "5:45 – 6:15 PM departures", "Santa Monica Jetty Panjim Goa"),
    ("Panjim Jetty (near Captain of Ports)", "Dinner cruises", "Panjim waterfront, near the Captain of Ports, Panaji, Goa", "8:00 – 9:00 PM departures", "Captain of Ports Jetty Panaji Goa"),
]

def contact_page():
    slug = "/contact/"
    tel1, tel2 = PHONE1.replace(" ", ""), PHONE2.replace(" ", "")
    cc = [("wa", "WhatsApp", "Fastest reply — usually within minutes", PHONE1, f"https://wa.me/{WA}", True),
          ("phone", "Call us · 24×7", "Bookings, groups and day-of help", PHONE1, f"tel:{tel1}", False),
          ("phone", "Alternate number", "If the first line is busy", PHONE2, f"tel:{tel2}", False),
          ("mail", "Email", "Corporate events & private charters", EMAIL, f"mailto:{EMAIL}", False)]
    ccards = "".join(f'''<a class="cc rv" style="--d:{i * .07:.2f}s" href="{h}"{' target="_blank" rel="noopener"' if ext else ""}><span class="ic">{I[k]}</span><small>{t}</small><b>{v}</b><span class="sub">{s}</span></a>'''
                     for i, (k, t, s, v, h, ext) in enumerate(cc))
    jet = "".join(f'''<article class="jetty rv" style="--d:{i * .1:.2f}s"><span class="tag">{w}</span><h3>{n}</h3>
<ul class="meta"><li>{I["pin"]}{a}</li><li>{I["clock"]}{t} · arrive 20–30 min early</li></ul>
<a class="btn line" href="https://www.google.com/maps/search/?api=1&amp;query={q.replace(" ", "+")}" target="_blank" rel="noopener">Get directions {I["arrow"]}</a></article>'''
                   for i, (n, w, a, t, q) in enumerate(JETTIES))
    body = f'''{hero(" sm", "hero-night", "We reply 24×7", "Contact *us*",
    "Questions, group bookings or a special celebration on the river — reach the boat owners directly by WhatsApp, phone or email.",
    f'<a href="https://wa.me/{WA}" class="btn sun" target="_blank" rel="noopener">{I["wa"]} WhatsApp us</a><a href="tel:{tel1}" class="btn ghost">{I["phone"]} Call now</a>', crumbs=crumbs("Contact"))}
<section class="sec"><div class="wrap">
<div class="sec-head rv"><span class="eyebrow">Talk to a real person</span><h2>Get in <em>touch</em></h2></div>
<div class="ccards">{ccards}</div></div></section>
<section class="sec" style="background:var(--sand)"><div class="wrap">
<div class="sec-head rv"><span class="eyebrow">Where to board</span><h2>Our <em>jetties</em> in Panjim</h2>
<p>All cruises leave from Panjim (Panaji) on the Mandovi River. We confirm the exact boarding point on WhatsApp with your booking.</p></div>
<div class="jetties">{jet}</div></div></section>
{booking()}
{faq([4, 13, 9, 7, 8])}'''
    ld = [{"@type": "ContactPage", "name": "Contact Cruise Goa", "url": DOMAIN + slug, "about": {"@id": DOMAIN + "/#org"}},
          crumbs_ld("Contact", slug)]
    return slug, page(slug, "Contact Cruise Goa – WhatsApp, Phone & Jetty Locations",
                      f"Contact Cruise Goa 24×7 on WhatsApp or call {PHONE1}. Book dinner and sunset cruises in Panjim, Goa, and find our Santa Monica and Panjim jetties.",
                      body, ld, "hero-night")

def notfound():
    body = hero(" sm", "hero-night", "404", "Lost at *sea*", "This page has drifted away. Let's get you back on board.",
                f'<a href="/" class="btn sun">Back home</a><a href="/dinner-cruise-goa/" class="btn ghost">Dinner cruises</a>')
    return page("/404.html", "Page not found | Cruise Goa", "Page not found.", body, [], "hero-night").replace(
        '<meta name="robots" content="index,follow,max-image-preview:large">', '<meta name="robots" content="noindex">')

def llms():
    L = [f"# {BRAND}", "", "> Dinner cruises and sunset cruises on the Mandovi River, Panjim, Goa, India. Book directly with the boat owners by WhatsApp or phone.", "",
         f"- Phone / WhatsApp: {PHONE1}, {PHONE2}", f"- Email: {EMAIL}", "- Location: Panjim (Panaji), North Goa, India", "- Experience: 10+ years, 10,000+ guests, 24x7 support", "",
         "## Dinner cruises (night, buffet dinner, DJ, Goan folk dance, 2 complimentary drinks on most packages)", ""]
    L += [f"- [{c[1]}]({DOMAIN}{curl(c)}): {inr(c[4])} per person" + (f" (was {inr(c[3])})" if c[3] else "") + f", {c[5]}, {c[2]}" for c in DINNER]
    L += ["", "## Sunset cruises (evening, 1 hour, Santa Monica Jetty, Panjim; DJ, folk dance, dance floor, sightseeing)", ""]
    L += [f"- [{c[1]}]({DOMAIN}{curl(c)}): {inr(c[4])} per person (was {inr(c[3])}), {c[5]}, {c[2]}" for c in SUNSET]
    L += ["", "## Policies", ""] + [f"- {t}: {p}" for t, p in POLICY]
    L += ["", "## Pages", "", f"- [Home]({DOMAIN}/): overview of all cruises and booking",
          f"- [Dinner Cruise in Goa]({DOMAIN}/dinner-cruise-goa/): all dinner cruises, timings, inclusions, FAQ",
          f"- [Sunset Cruise in Goa]({DOMAIN}/sunset-cruise-goa/): all sunset cruises, timings, inclusions, FAQ",
          f"- [FAQ]({DOMAIN}/faq/): all questions on prices, booking, timings, on-board experience and policies",
          f"- [Gallery]({DOMAIN}/gallery/): photos of our sunset and dinner cruise boats",
          f"- [Contact]({DOMAIN}/contact/): phone, WhatsApp, email, boarding jetties and booking form", "",
          "## FAQ", ""] + [f"**{q}**\n{a}\n" for q, a in FAQ_ALL]
    return "\n".join(L) + "\n"

HTACCESS = """Options -Indexes
ErrorDocument 404 /404.html
<IfModule mod_rewrite.c>
RewriteEngine On
RewriteCond %{HTTPS} off
RewriteRule ^ https://%{HTTP_HOST}%{REQUEST_URI} [L,R=301]
</IfModule>
<IfModule mod_deflate.c>
AddOutputFilterByType DEFLATE text/html text/css application/javascript text/plain application/json image/svg+xml application/xml
</IfModule>
<IfModule mod_expires.c>
ExpiresActive On
ExpiresByType image/webp "access plus 1 year"
ExpiresByType image/jpeg "access plus 1 year"
ExpiresByType image/png "access plus 1 year"
ExpiresByType font/woff2 "access plus 1 year"
ExpiresByType text/css "access plus 1 year"
ExpiresByType application/javascript "access plus 1 year"
ExpiresByType text/html "access plus 0 seconds"
</IfModule>
<IfModule mod_headers.c>
Header always set X-Content-Type-Options "nosniff"
Header always set Referrer-Policy "strict-origin-when-cross-origin"
<FilesMatch "\\.(webp|jpg|png|woff2|css|js)$">
Header set Cache-Control "public, max-age=31536000, immutable"
</FilesMatch>
</IfModule>
AddType font/woff2 .woff2
AddType image/webp .webp
"""

def write(rel, s):
    p = os.path.join(ROOT, rel); os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", encoding="utf-8").write(s)

if __name__ == "__main__":
    write("index.html", home())
    for k in ("dinner", "sunset"):
        slug, h = subpage(k); write(slug.strip("/") + "/index.html", h)
    for slug, h in (faq_page(), gallery_page(), contact_page()):
        write(slug.strip("/") + "/index.html", h)
    for c in DINNER + SUNSET:
        slug, h = detail_page(c); write(slug.strip("/") + "/index.html", h)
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
    urls = ["/", "/dinner-cruise-goa/", "/sunset-cruise-goa/"] + [curl(c) for c in DINNER + SUNSET] + ["/gallery/", "/faq/", "/contact/"]
    today = datetime.date.today().isoformat()
    write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"<url><loc>{DOMAIN}{u}</loc><lastmod>{today}</lastmod><changefreq>weekly</changefreq><priority>{'1.0' if u == '/' else ('0.9' if 'cruise' in u else '0.7')}</priority></url>\n" for u in urls) + "</urlset>\n")
    write(".htaccess", HTACCESS)
    print("built")
