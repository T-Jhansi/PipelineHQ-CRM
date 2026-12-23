# PipelineHQ: Demo CRM (Django)

A small sales CRM built with Django and PostgreSQL/SQLite to show how a lead pipeline, follow-ups and reporting fit together.

**Live demo:** https://pipelinehq-demo.vercel.app/ (fictional sample data, no login, resets on cold start or with the "Reset demo data" link)

## Screenshots

**Dashboard**: pipeline value, won revenue, win rate, stages, sources and overdue follow-ups

![Dashboard](docs/dashboard.png)

**Pipeline board**: move deals between stages with one click

![Pipeline board](docs/pipeline.png)

**Leads**: search, filter by stage and owner, export to CSV

![Leads list](docs/leads.png)

## Features
- **Dashboard:** open pipeline value, won revenue, win rate, leads by stage and source, overdue follow-ups, recent activity
- **Pipeline board:** kanban-style columns (New, Contacted, Qualified, Proposal Sent, Won, Lost); move deals with one click
- **Leads:** search, filter by stage and owner, CSV export of the filtered list
- **Lead detail:** deal info, stage updates, notes timeline, follow-up tasks with due dates
- **Create, edit and delete** leads, with server-side validation

## Run locally
```bash
python -m venv venv && venv\Scripts\activate      # source venv/bin/activate on macOS/Linux
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```
Open http://127.0.0.1:8000/. Sample data is created automatically on first visit.

## Configuration
Copy `.env.example` to `.env`. Without `DATABASE_URL` it uses SQLite; set it to a Postgres URL for a persistent database.

## Notes
- This is a demo with no authentication. A production CRM would add login, roles and per-user data, plus audit history.
- All names, companies and numbers are fictional.
- The Vercel deployment uses a throwaway SQLite database, so changes made by visitors do not last.

Built with Django 5, Tailwind (CDN), deployed on Vercel.
