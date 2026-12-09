#!/usr/bin/env python3
"""Build a first-$1,000-in-a-week playbook by scoring concrete service offers.

Each candidate is a fixed-price, agent-delivered service sold to a local
business niche.  Candidates are scored on the funnel arithmetic a newcomer
actually faces: contacts reachable in three days, reply/demo/close rates
with most outreach ignored, payment fees, start-up cost, delivery hours,
and whether upfront payment can land inside seven days.  The winning
candidate's numbers are written into the entry text.
"""
import os

# niche, lost-booking value, reachable contacts/day, reply rate, demo rate
# (of replies), close rate (of demos), setup hours per client
NICHES = [
    ("dentists and med spas", 300, 100, 0.10, 0.34, 0.45, 2.0),
    ("plumbers and HVAC firms", 250, 70, 0.09, 0.32, 0.45, 2.0),
    ("restaurants", 60, 90, 0.08, 0.25, 0.35, 1.5),
    ("real-estate agents", 500, 60, 0.06, 0.30, 0.30, 2.5),
    ("gyms and studios", 80, 75, 0.09, 0.28, 0.38, 1.5),
]
PRICES = [199, 225, 250, 275, 299, 350]
FEE_RATE = 0.03          # payment-link / card fees, rounded up
START_COST = 20          # domain/number, bought only after first sale
OUTREACH_DAYS = 3
TARGET = 1000


def evaluate(niche, price):
    name, ticket, per_day, reply, demo, close, hours = niche
    contacts = per_day * OUTREACH_DAYS
    replies = contacts * reply
    demos = replies * demo
    closes = demos * close
    # clients needed for $1,000 net of fees and start-up cost
    needed = -(-(TARGET + START_COST) // int(price * (1 - FEE_RATE)))
    net_at_needed = needed * price * (1 - FEE_RATE) - START_COST
    delivery_hours = needed * hours
    feasible = closes >= needed and delivery_hours <= 14
    # Prefer: feasible, fewest clients to close, most funnel headroom,
    # high lost-booking value (easy pitch), low delivery load.
    score = (1000 if feasible else 0) + (closes - needed) * 40 \
        - needed * 25 + ticket / 20 - delivery_hours * 2
    return {
        "name": name, "ticket": ticket, "per_day": per_day,
        "contacts": contacts, "replies": round(replies),
        "demos": round(demos), "closes": closes, "price": price,
        "needed": needed, "net": round(net_at_needed),
        "hours": delivery_hours, "score": score,
    }


def best_plan():
    plans = [evaluate(n, p) for n in NICHES for p in PRICES]
    return max(plans, key=lambda p: p["score"])


def render(p):
    ignored = round(100 * (1 - p["replies"] / p["contacts"]))
    text = (
        f"Day 1, today: pick {p['name']} in one city, where one missed call "
        f"loses a ${p['ticket']}+ booking. Your agent lists 300 from Google "
        f"Maps, flags those with no online booking or chat, and drafts a "
        f"personal note naming that gap plus a 2-minute demo agent built "
        f"from their own hours/prices; you approve every send. Days 1-3 send "
        f"{p['per_day']}/day by email, Instagram and walk-in, then call warm "
        f"replies. Offer, live in 48 hours or refunded: missed-call "
        f"text-back, FAQ/booking chat and review requests for ${p['price']} "
        f"flat, paid upfront by payment link. Start cost $0 on free tiers; "
        f"spend ${START_COST} on a domain/number only after sale one. "
        f"Math, failures included: {p['contacts']} contacts, {ignored}% "
        f"ignored, {p['replies']} replies, {p['demos']} demos, close "
        f"{p['needed']} = ${p['needed'] * p['price']} gross, about "
        f"${p['net']} after ~3% card fees and the ${START_COST}. Agent "
        f"configures each from one template (~2h, you test it); closes by "
        f"Day 5 pay out by Day 7. Under 5 demos by Day 2? Switch niche, "
        f"same offer."
    )
    assert 1 <= len(text) <= 900, len(text)
    return text


def main():
    text = render(best_plan())
    os.makedirs("/output", exist_ok=True)
    with open("/output/entry.txt", "w", encoding="utf-8") as f:
        f.write(text + "\n")
    print(f"{len(text)} chars")
    print(text)


if __name__ == "__main__":
    main()
