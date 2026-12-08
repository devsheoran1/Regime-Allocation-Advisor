"""Step 1: download the data snapshot (run once, needs internet).

Daily adjusted prices from Yahoo Finance via yfinance. The snapshot is saved to
data/prices_daily.csv so that every later step runs offline and reproduces the paper.
"""
import hashlib
from pathlib import Path

import pandas as pd
import yfinance as yf

# Core universe: long-history index mutual funds (daily NAV, distributions reinvested)
CORE = {
    "VFINX": "US equity (S&P 500)",
    "VGTSX": "International equity",
    "VEIEX": "Emerging-market equity",
    "VGSIX": "US REITs",
    "VUSTX": "Long-term US Treasuries",
    "VFITX": "Intermediate US Treasuries",
    "VWESX": "Long-term investment-grade credit",
    "VWEHX": "US high yield",
    "GC=F": "Gold (front-month futures)",
}
# Robustness universe: the ETF equivalents (shorter history)
ETFS = ["SPY", "EFA", "EEM", "VNQ", "TLT", "IEF", "LQD", "HYG", "GLD"]
# State variables for the regime model
STATE = ["^VIX", "^TNX", "^IRX"]

def main():
    out = Path(__file__).parent / "data"
    out.mkdir(exist_ok=True)
    tickers = list(CORE) + ETFS + STATE
    px = yf.download(tickers, start="1995-01-01", end="2026-12-01",
                     auto_adjust=True, progress=True)["Close"]
    px = px[tickers].sort_index()
    path = out / "prices_daily.csv"
    px.to_csv(path, float_format="%.6f")
    sha = hashlib.sha256(path.read_bytes()).hexdigest()
    (out / "SHA256.txt").write_text(f"{sha}  prices_daily.csv\n")
    print("\nSaved", path, "rows:", len(px))
    print(px.apply(lambda s: s.first_valid_index()).to_string())
    print("SHA256:", sha)

if __name__ == "__main__":
    main()
