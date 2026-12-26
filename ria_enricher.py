import time
import pandas as pd
import requests
from bs4 import BeautifulSoup

NAME_COL = "Primary Business Name"
CITY_COL = "Main Office City"
STATE_COL = "Main Office State"
COUNTRY_COL = "Main Office Country"
AUM_COL = "Total Gross Assets of Private Funds"
WEB_COL = "Website Address"

KEYWORDS = [
    "securities-backed", "sbloc", "lending", "credit line",
    "liquidity", "margin", "borrowing", "tax-efficient", "wealth", "advisory"
]

def clean_url(raw_url: str) -> str:
    first = str(raw_url).split("|")[0].split(";")[0].split(",")[0].strip()
    if not first.lower().startswith("http"):
        first = "https://" + first
    return first

def check_website(raw_url: str) -> str:
    url = clean_url(raw_url)
    try:
        resp = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=6)
        resp.raise_for_status()
        text = BeautifulSoup(resp.text, "html.parser").get_text(" ", strip=True).lower()
        found = [kw for kw in KEYWORDS if kw in text]
        return ", ".join(found) if found else "None"
    except Exception:
        return "Error/Blocked"

def main():
    df = pd.read_csv("sec_ria_data.csv", low_memory=False, encoding="latin1")
    # Strip commas and $ signs before converting to numbers
    df[AUM_COL] = pd.to_numeric(
        df[AUM_COL].astype(str).str.replace(r"[^0-9.]", "", regex=True),
        errors="coerce"
    )

    # Filter for US firms ($500M-$5B assets) with a real website (skip social media links)
    target = df[
        (df[COUNTRY_COL].astype(str).str.upper().str.contains("UNITED STATES")) &
        (df[AUM_COL] >= 500_000_000) &
        (df[AUM_COL] <= 5_000_000_000) &
        (df[WEB_COL].notna()) &
        (~df[WEB_COL].astype(str).str.lower().str.contains("linkedin.com|x.com|twitter.com|facebook.com"))
    ].head(25).copy()

    signals = []
    for i, url in enumerate(target[WEB_COL], start=1):
        print(f"[{i}/{len(target)}] Checking {clean_url(url)}...")
        signals.append(check_website(url))
        time.sleep(0.5)

    target["Lending_Signals"] = signals
    target["High_Priority"] = target["Lending_Signals"].apply(
        lambda x: "Yes" if x not in ("None", "Error/Blocked") else "No"
    )

    out_cols = [NAME_COL, CITY_COL, STATE_COL, AUM_COL, WEB_COL, "Lending_Signals", "High_Priority"]
    target[out_cols].to_csv("enriched_rias_for_hubspot.csv", index=False)
    print(f"\nDone! Saved {len(target)} enriched firms to enriched_rias_for_hubspot.csv")

if __name__ == "__main__":
    main()
