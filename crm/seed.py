"""Fictional sample data for the public demo. No real people or companies."""
import random
from datetime import timedelta

from django.utils import timezone

from .models import OWNERS, SOURCES, FollowUp, Lead, Note

FIRST = ["Isha", "Kabir", "Nisha", "Dev", "Tara", "Vikram", "Anaya", "Rahul", "Zoya", "Arjun",
         "Pooja", "Kunal", "Ritu", "Sameer", "Diya", "Manav", "Leena", "Farhan", "Neha", "Yash",
         "Sneha", "Aditya", "Mira", "Karan", "Ira", "Rohit", "Tanvi", "Ayaan"]
LAST = ["Sharma", "Iyer", "Khan", "Reddy", "Menon", "Patel", "Das", "Nair", "Gupta", "Bose", "Rao", "Shah"]
COMPANIES = ["Brightleaf Studio", "Northwind Traders", "Bluepeak Labs", "Cedar & Co", "Lumio Health",
             "Orbit Logistics", "Harbor Foods", "Pixelforge", "GreenRoute", "Alpine Fitness",
             "Quartz Realty", "Nimbus Cloud", "Saffron Kitchens", "Tidewater Co", "Vertex Learning"]
NOTES = ["Intro call done. Interested in a custom solution.", "Asked for pricing and a timeline.",
         "Sent the proposal. Waiting for feedback from their manager.", "Wants a demo for the wider team.",
         "Budget confirmed for this quarter.", "Needs integration with their existing tools.",
         "Compared us with two other vendors.", "Replied to the follow-up email."]
TASKS = ["Send proposal", "Follow-up call", "Share case study", "Schedule demo", "Check on contract status",
         "Send revised quote", "Intro email"]
STATUS_WEIGHTS = [("new", 6), ("contacted", 6), ("qualified", 5), ("proposal", 4), ("won", 5), ("lost", 3)]


def seed(n=29):
    rng = random.Random(7)
    pool = [s for s, w in STATUS_WEIGHTS for _ in range(w)]
    now = timezone.now()
    today = timezone.localdate()
    for i in range(n):
        first, last = FIRST[i % len(FIRST)], rng.choice(LAST)
        company = rng.choice(COMPANIES)
        lead = Lead.objects.create(
            name=f"{first} {last}", company=company,
            email=f"{first}.{last}@example.com".lower(), phone=f"+91 90000 {rng.randint(10000, 99999)}",
            source=rng.choice(SOURCES)[0], status=rng.choice(pool),
            value=rng.choice([15, 25, 40, 60, 90, 120, 200]) * 1000,
            owner=rng.choice(OWNERS), created_at=now - timedelta(days=rng.randint(0, 60), hours=rng.randint(0, 20)),
        )
        for _ in range(rng.randint(1, 3)):
            Note.objects.create(lead=lead, text=rng.choice(NOTES),
                                created_at=now - timedelta(days=rng.randint(0, 20), hours=rng.randint(0, 20)))
        if lead.status not in ("won", "lost"):
            for _ in range(rng.randint(1, 2)):
                FollowUp.objects.create(lead=lead, task=rng.choice(TASKS), due=today + timedelta(days=rng.randint(-3, 10)))
