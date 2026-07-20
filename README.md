# CSLB Permit Monitor

A small Python monitoring service and Streamlit dashboard for tracking public permit records associated with **CSLB License #981578**.

## What it does

- Runs a daily permit check from `main.py` or an on-demand check from the Streamlit dashboard.
- Normalizes permit records into SQLite with `permit_number`, `city`, `address`, `issue_date`, `license_number`, `contractor_name`, `permit_type`, `status`, `source_url`, `first_seen`, and `last_seen` fields.
- Sends an email alert for newly discovered permits and keeps alerts pending for retry if SMTP delivery fails.
- Provides a dashboard with totals, searchable permit history, and CSV export.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp config.yaml config.local.yaml
```

Update `config.local.yaml` with SMTP credentials and enabled jurisdictions.

## Run once

```bash
python main.py --config config.local.yaml --once
```

## Run daily

`main.py` uses APScheduler and the `run_time` value in the config file.

```bash
python main.py --config config.local.yaml
```

For production, run the command under systemd, Windows Task Scheduler, a VPS process manager, or a GitHub Actions scheduled workflow.

## Dashboard

```bash
streamlit run streamlit_app.py
```

## Scraper implementation note

The included scraper registry uses safe placeholders for Los Angeles, Los Angeles County, Glendale, Pasadena, and Burbank. Many permit portals require JavaScript, CAPTCHA handling, address-based searches, or official API access. Replace each placeholder in `permit_monitor/scrapers/static_sources.py` with a portal-specific scraper after confirming the portal's terms of use and available search parameters.
