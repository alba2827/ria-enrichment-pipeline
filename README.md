# SEC Form ADV RIA Enrichment Pipeline

A lightweight Python pipeline that filters US investment advisory firms from public SEC Form ADV filings (- reported assets), scrapes their websites for securities-backed lending and liquidity signals, and outputs a HubSpot-ready CSV for GTM/SDR prioritization.

## How It Works
1. **Ingest & Filter:** Reads SEC Form ADV data and isolates US firms (- assets) with active websites.
2. **Website Enrichment:** Scrapes each firm homepage for lending/liquidity keywords.
3. **CRM Export:** Flags high-priority prospects and exports enriched_rias_for_hubspot.csv.

## Quickstart
1. pip install -r requirements.txt
2. python ria_enricher.py
