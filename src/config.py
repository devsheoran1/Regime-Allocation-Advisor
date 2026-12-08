"""All settings of the study in one place. Changing a value here changes every result."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "prices_daily.csv"
OUT = ROOT / "outputs"
FIG = OUT / "figures"
TAB = OUT / "tables"

# Universe: long-history index funds (core) and ETF equivalents (robustness check)
CORE = ["VFINX", "VGTSX", "VEIEX", "VGSIX", "VUSTX", "VFITX", "VWESX", "VWEHX", "GC=F"]
NAMES = {
    "VFINX": "US equity", "VGTSX": "Intl equity", "VEIEX": "EM equity", "VGSIX": "US REITs",
    "VUSTX": "Long Treasuries", "VFITX": "Interm. Treasuries", "VWESX": "IG credit",
    "VWEHX": "High yield", "GC=F": "Gold",
    "SPY": "US equity", "EFA": "Intl equity", "EEM": "EM equity", "VNQ": "US REITs",
    "TLT": "Long Treasuries", "IEF": "Interm. Treasuries", "LQD": "IG credit",
    "HYG": "High yield", "GLD": "Gold",
}
ETF_MAP = {"VFINX": "SPY", "VGTSX": "EFA", "VEIEX": "EEM", "VGSIX": "VNQ", "VUSTX": "TLT",
           "VFITX": "IEF", "VWESX": "LQD", "VWEHX": "HYG", "GC=F": "GLD"}
EQUITY, BOND = "VFINX", "VFITX"          # legs of the 60/40 benchmark

# Forecasting
HORIZON = 21              # trading days ahead: one month
EMBARGO = 21              # gap between the last training target and the forecast date
MIN_TRAIN_YEARS = 5       # first out-of-sample year starts after this much history
SAMPLE_EVERY = 5          # training rows are taken every 5 trading days
EWMA_LAMBDA = 0.94        # RiskMetrics (1996)
CORR_WINDOW = 252         # trailing window for correlations

# Portfolio
TARGET_VOL = 0.10         # annualised
MAX_GROSS = 1.5           # leverage cap
BORROW_SPREAD = 0.005     # borrowing cost above the T-bill rate, per year
COST_BPS = 10             # one-way transaction cost per unit of turnover
EXEC_LAG = 1              # weights decided at the close of day t trade at the close of t+1

SEED = 0
