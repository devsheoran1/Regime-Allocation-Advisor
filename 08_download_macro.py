"""Public series for the dashboard macro snapshot that are not already under data/ (D63).

    python 08_download_macro.py     (needs FRED_API_KEY in .env)

Display only: nothing in data/macro_snapshot/ feeds a signal, weight or result.
"""
import hashlib
import json
import os
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "data" / "macro_snapshot"
URLS = {
    "eurostat_gdp_qoq.json": "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/namq_10_gdp"
                             "?geo=EA20&unit=CLV_PCH_PRE&na_item=B1GQ&s_adj=SCA&sinceTimePeriod=2024-Q1",
    "ameco_output_gap_ea.json": "https://api.db.nomics.world/v22/series/AMECO/AVGDGP/EA20.1.0.0.0.AVGDGP?observations=1",
    "oecd_kei_india.csv": "https://sdmx.oecd.org/public/rest/data/OECD.SDD.STES,DSD_KEI@DF_KEI,4.0/IND.M......"
                          "?startPeriod=2024-01&format=csvfile",
}


def fred_key():
    for line in (ROOT / ".env").read_text().splitlines():
        if line.startswith("FRED_API_KEY="):
            return line.split("=", 1)[1].strip().strip('"')
    return os.environ["FRED_API_KEY"]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for name, url in URLS.items():
        r = requests.get(url, timeout=90)
        r.raise_for_status()
        (OUT / name).write_bytes(r.content)
        print("OK", name)
    r = requests.get("https://api.stlouisfed.org/fred/series/observations", timeout=60,
                     params={"series_id": "INDGDPRQPSMEI", "observation_start": "2024-01-01",
                             "file_type": "json", "api_key": fred_key()})
    if r.status_code != 200:     # never echo the URL: it carries the key
        raise SystemExit(f"FRED request failed: HTTP {r.status_code}")
    obs = [{"date": o["date"], "value": o["value"]} for o in r.json()["observations"]]
    (OUT / "fred_india_gdp_yoy.json").write_text(json.dumps({"series": "INDGDPRQPSMEI", "observations": obs}))
    print("OK fred_india_gdp_yoy.json")
    sums = [f"{hashlib.sha256(f.read_bytes()).hexdigest()}  {f.name}"
            for f in sorted(OUT.iterdir()) if f.name != "SHA256.txt"]
    (OUT / "SHA256.txt").write_text("\n".join(sums) + "\n")


if __name__ == "__main__":
    main()
