from django.urls import path

from . import views

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("pipeline/", views.pipeline, name="pipeline"),
    path("leads/", views.leads, name="leads"),
    path("leads/export.csv", views.export_csv, name="export_csv"),
    path("leads/new/", views.lead_form, name="lead_new"),
    path("leads/<int:pk>/", views.lead_detail, name="lead_detail"),
    path("leads/<int:pk>/edit/", views.lead_form, name="lead_edit"),
    path("leads/<int:pk>/status/", views.set_status, name="set_status"),
    path("leads/<int:pk>/note/", views.add_note, name="add_note"),
    path("leads/<int:pk>/followup/", views.add_followup, name="add_followup"),
    path("leads/<int:pk>/delete/", views.delete_lead, name="delete_lead"),
    path("followups/<int:pk>/toggle/", views.toggle_followup, name="toggle_followup"),
    path("reset/", views.reset_demo, name="reset_demo"),
]
