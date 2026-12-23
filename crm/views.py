import csv

from django.db.models import Count, Q, Sum
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .models import OWNERS, SOURCES, STATUS_KEYS, STATUSES, FollowUp, Lead, Note
from .seed import seed


def _ensure_data():
    if not Lead.objects.exists():
        seed()


def dashboard(request):
    _ensure_data()
    qs = Lead.objects.all()
    counts = {r["status"]: r["n"] for r in qs.values("status").annotate(n=Count("id"))}
    total = qs.count()
    won, lost = counts.get("won", 0), counts.get("lost", 0)
    open_value = qs.exclude(status__in=["won", "lost"]).aggregate(s=Sum("value"))["s"] or 0
    won_value = qs.filter(status="won").aggregate(s=Sum("value"))["s"] or 0
    conversion = round(100 * won / (won + lost)) if (won + lost) else 0
    funnel = [{"key": k, "label": l, "n": counts.get(k, 0),
               "pct": round(100 * counts.get(k, 0) / total) if total else 0} for k, l in STATUSES]
    src_label = dict(SOURCES)
    sources = [{"label": src_label.get(r["source"], r["source"]), "n": r["n"]}
               for r in qs.values("source").annotate(n=Count("id")).order_by("-n")]
    today = timezone.localdate()
    due = FollowUp.objects.filter(done=False).select_related("lead").order_by("due")[:8]
    recent = Note.objects.select_related("lead")[:6]
    return render(request, "crm/dashboard.html", {
        "total": total, "open_value": open_value, "won_value": won_value, "conversion": conversion,
        "funnel": funnel, "sources": sources, "due": due, "recent": recent, "today": today,
        "overdue": FollowUp.objects.filter(done=False, due__lt=today).count(), "nav": "dashboard",
    })


def pipeline(request):
    _ensure_data()
    cols = []
    for i, (k, label) in enumerate(STATUSES):
        items = Lead.objects.filter(status=k)
        cols.append({"key": k, "label": label, "items": items, "total": items.aggregate(s=Sum("value"))["s"] or 0,
                     "prev": STATUS_KEYS[i - 1] if i > 0 else None,
                     "next": STATUS_KEYS[i + 1] if i < len(STATUS_KEYS) - 1 else None})
    return render(request, "crm/pipeline.html", {"cols": cols, "nav": "pipeline"})


def _filtered(request):
    qs = Lead.objects.all()
    q = request.GET.get("q", "").strip()
    status = request.GET.get("status", "")
    owner = request.GET.get("owner", "")
    if q:
        qs = qs.filter(Q(name__icontains=q) | Q(company__icontains=q) | Q(email__icontains=q))
    if status in STATUS_KEYS:
        qs = qs.filter(status=status)
    if owner in OWNERS:
        qs = qs.filter(owner=owner)
    return qs, q, status, owner


def leads(request):
    _ensure_data()
    qs, q, status, owner = _filtered(request)
    return render(request, "crm/leads.html", {"leads": qs, "q": q, "status": status, "owner": owner,
                                              "statuses": STATUSES, "owners": OWNERS, "nav": "leads",
                                              "querystring": request.GET.urlencode()})


def export_csv(request):
    qs, *_ = _filtered(request)
    resp = HttpResponse(content_type="text/csv")
    resp["Content-Disposition"] = 'attachment; filename="leads.csv"'
    w = csv.writer(resp)
    w.writerow(["Name", "Company", "Email", "Phone", "Source", "Status", "Value", "Owner", "Created"])
    for l in qs:
        w.writerow([l.name, l.company, l.email, l.phone, l.get_source_display(), l.get_status_display(),
                    l.value, l.owner, l.created_at.date()])
    return resp


def lead_form(request, pk=None):
    lead = get_object_or_404(Lead, pk=pk) if pk else None
    error = ""
    if request.method == "POST":
        name = request.POST.get("name", "").strip()
        if not name:
            error = "Name is required."
        else:
            lead = lead or Lead()
            lead.name = name[:120]
            lead.company = request.POST.get("company", "").strip()[:120]
            lead.email = request.POST.get("email", "").strip()[:254]
            lead.phone = request.POST.get("phone", "").strip()[:30]
            src = request.POST.get("source", "website")
            lead.source = src if src in dict(SOURCES) else "website"
            st = request.POST.get("status", "new")
            lead.status = st if st in STATUS_KEYS else "new"
            try:
                lead.value = max(0, int(request.POST.get("value") or 0))
            except ValueError:
                lead.value = 0
            ow = request.POST.get("owner", OWNERS[0])
            lead.owner = ow if ow in OWNERS else OWNERS[0]
            lead.save()
            return redirect("lead_detail", pk=lead.pk)
    return render(request, "crm/lead_form.html", {"lead": lead, "error": error, "sources": SOURCES,
                                                  "statuses": STATUSES, "owners": OWNERS, "nav": "leads"})


def lead_detail(request, pk):
    lead = get_object_or_404(Lead, pk=pk)
    return render(request, "crm/lead_detail.html", {"lead": lead, "statuses": STATUSES, "today": timezone.localdate(),
                                                    "nav": "leads"})


@require_POST
def set_status(request, pk):
    lead = get_object_or_404(Lead, pk=pk)
    st = request.POST.get("status")
    if st in STATUS_KEYS:
        lead.status = st
        lead.save(update_fields=["status"])
    if request.POST.get("next") == "pipeline":
        return redirect("pipeline")
    return redirect("lead_detail", pk=pk)


@require_POST
def add_note(request, pk):
    lead = get_object_or_404(Lead, pk=pk)
    text = request.POST.get("text", "").strip()
    if text:
        Note.objects.create(lead=lead, text=text[:2000])
    return redirect("lead_detail", pk=pk)


@require_POST
def add_followup(request, pk):
    lead = get_object_or_404(Lead, pk=pk)
    task = request.POST.get("task", "").strip()
    due = request.POST.get("due", "")
    if task and due:
        try:
            FollowUp.objects.create(lead=lead, task=task[:200], due=due)
        except Exception:
            pass
    return redirect("lead_detail", pk=pk)


@require_POST
def toggle_followup(request, pk):
    f = get_object_or_404(FollowUp, pk=pk)
    f.done = not f.done
    f.save(update_fields=["done"])
    if request.POST.get("back") == "dashboard":
        return redirect("dashboard")
    return redirect("lead_detail", pk=f.lead_id)


@require_POST
def delete_lead(request, pk):
    get_object_or_404(Lead, pk=pk).delete()
    return redirect("leads")


@require_POST
def reset_demo(request):
    Lead.objects.all().delete()
    seed()
    return redirect("dashboard")
