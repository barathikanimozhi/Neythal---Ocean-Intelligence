"""Run: python check_noaa.py   Prints what NOAA actually answers, so failures can be diagnosed."""
import requests
BASE = "https://coastwatch.pfeg.noaa.gov/erddap/griddap/NOAA_DHW.csv"
for label, q in [("newest day", "CRW_SST[(last)][(8.900)][(79.000)]"),
                 ("one known day", "CRW_SST[(2026-09-01T12:00:00Z)][(8.900)][(79.000)]")]:
    try:
        r = requests.get(f"{BASE}?{q}", timeout=(10, 90), allow_redirects=True)
        print(f"\n[{label}] status {r.status_code}, final URL: {r.url[:110]}")
        print(r.text[:400])
    except requests.RequestException as exc:
        print(f"\n[{label}] could not connect: {type(exc).__name__}: {exc}")
