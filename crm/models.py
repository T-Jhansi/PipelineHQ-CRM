from django.db import models
from django.utils import timezone

STATUSES = [
    ("new", "New"),
    ("contacted", "Contacted"),
    ("qualified", "Qualified"),
    ("proposal", "Proposal Sent"),
    ("won", "Won"),
    ("lost", "Lost"),
]
STATUS_KEYS = [k for k, _ in STATUSES]
SOURCES = [("website", "Website"), ("referral", "Referral"), ("linkedin", "LinkedIn"),
           ("cold_email", "Cold email"), ("event", "Event")]
OWNERS = ["Aarav", "Meera", "Rohan", "Sana"]


class Lead(models.Model):
    name = models.CharField(max_length=120)
    company = models.CharField(max_length=120, blank=True)
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=30, blank=True)
    source = models.CharField(max_length=20, choices=SOURCES, default="website")
    status = models.CharField(max_length=20, choices=STATUSES, default="new")
    value = models.PositiveIntegerField(default=0, help_text="Estimated deal value")
    owner = models.CharField(max_length=40, default=OWNERS[0])
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return self.name


class Note(models.Model):
    lead = models.ForeignKey(Lead, on_delete=models.CASCADE, related_name="notes")
    text = models.TextField()
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["-created_at", "-id"]


class FollowUp(models.Model):
    lead = models.ForeignKey(Lead, on_delete=models.CASCADE, related_name="followups")
    task = models.CharField(max_length=200)
    due = models.DateField()
    done = models.BooleanField(default=False)

    class Meta:
        ordering = ["done", "due", "id"]
